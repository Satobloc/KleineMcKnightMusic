#!/usr/bin/env python3
"""Text-addressed repository workbench with dependency-aware batch execution.

No shell commands are accepted from request text. Workers, tests, and maintenance
operations are selected from local registries; code changes use bounded file
creation or AST-checked Python function replacement.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures
import datetime as dt
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "SUNO_WORKDESKS" / "SUNO_LLM_WORKSHOP_v0.1" / "tools"
ROOT_TOOLS = ROOT / "tools"
WORKERS = {
    "lyrics": [sys.executable, str(TOOLS / "word_rhyme_pull.py"), "--corpus", str(ROOT / "corpus"), "--stanza-count", "6"],
    "styles": [sys.executable, str(TOOLS / "random_style_word_puller.py"), "--corpus", str(ROOT / "corpus")],
    "modular-styles": [sys.executable, str(TOOLS / "modular_styles_pipeline.py"), "--corpus", str(ROOT / "corpus")],
    "analyze": [sys.executable, str(ROOT_TOOLS / "analyze_suno_corpus.py")],
}
TESTS = {
    "workbench": [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_workbench.py", "-v"],
    "music-pullers": [sys.executable, "-m", "unittest", "discover", "-s", "SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tests", "-p", "test_*.py", "-v"],
}
BEGIN, END = "[[CODE]]", "[[/CODE]]"


def parse(source: str) -> list[dict]:
    jobs, current, triggered = [], None, False
    known = set(WORKERS) | {"patch", "create", "document", "index", "test"}

    def finish(job):
        if not job:
            return
        if job["kind"] in {"patch", "create"}:
            if job["in_code"] or not job["code"]:
                raise ValueError(f"Task {job['id']}: requires a closed {BEGIN}...{END} block.")
            if job["kind"] == "patch" and job["mode"] not in {"replace-file", "replace-function"}:
                raise ValueError(f"Task {job['id']}: patch MODE must be replace-file or replace-function.")
            if job["kind"] == "patch" and job["mode"] == "replace-function" and not job["target"]:
                raise ValueError(f"Task {job['id']}: replace-function requires TARGET.")
            if len(job["args"]) != 1:
                raise ValueError(f"Task {job['id']}: {job['kind']} requires exactly one repository-relative path.")
        if job["kind"] == "document" and not job["args"]:
            raise ValueError(f"Task {job['id']}: @document requires a path.")
        if job["kind"] == "test" and (len(job["args"]) != 1 or job["args"][0] not in TESTS):
            raise ValueError(f"Task {job['id']}: @test accepts one registered profile: {', '.join(TESTS)}.")
        if job["kind"] == "index" and job["args"]:
            raise ValueError(f"Task {job['id']}: @index takes no arguments.")
        jobs.append(job)

    for number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            if current and current["kind"] in {"patch", "create"} and current["in_code"]:
                current["code"].append(raw)
            continue
        if line == "!RUN":
            finish(current)
            current = None
            triggered = True
            if any(x.strip() and not x.lstrip().startswith("#") for x in source.splitlines()[number:]):
                raise ValueError("!RUN must be the final non-comment line.")
            break
        if line.startswith("@"):
            finish(current)
            tokens = shlex.split(line[1:])
            if not tokens:
                raise ValueError(f"Line {number}: empty task address.")
            if tokens[0] in known:
                address, args, task_id = tokens[0], tokens[1:], f"task-{len(jobs)+1:02d}"
            elif len(tokens) >= 2 and tokens[1] in known:
                task_id, address, args = tokens[0], tokens[1], tokens[2:]
            else:
                raise ValueError(f"Line {number}: unknown task address in {tokens[0]!r}.")
            if any(j["id"] == task_id for j in jobs):
                raise ValueError(f"Duplicate task id: {task_id}")
            current = {"id": task_id, "address": address, "args": args, "line": number,
                       "needs": [], "code": [], "in_code": False, "mode": None, "target": None}
            current["kind"] = address if address in {"patch", "create", "document", "index", "test"} else "worker"
            continue
        if current is None:
            raise ValueError(f"Line {number}: text must belong to an @task block.")
        if current["kind"] in {"patch", "create"} and current["in_code"] and line != END:
            current["code"].append(raw)
        elif line.startswith("NEEDS:"):
            if current["needs"]:
                raise ValueError(f"Task {current['id']}: duplicate NEEDS declaration.")
            current["needs"] = [x.strip() for x in line.split(":", 1)[1].split(",") if x.strip()]
        elif current["kind"] in {"patch", "create"}:
            if line.startswith("MODE:") and current["kind"] == "patch":
                current["mode"] = line.split(":", 1)[1].strip()
            elif line.startswith("TARGET:") and current["kind"] == "patch":
                current["target"] = line.split(":", 1)[1].strip()
            elif line == BEGIN:
                if current["in_code"]:
                    raise ValueError(f"Line {number}: nested code block.")
                current["in_code"] = True
            elif line == END:
                if not current["in_code"]:
                    raise ValueError(f"Line {number}: closing code block without opening block.")
                current["in_code"] = False
            elif current["in_code"]:
                current["code"].append(raw)
            else:
                raise ValueError(f"Line {number}: unexpected edit-task metadata.")
        else:
            current["args"].extend(shlex.split(line))
    if not triggered:
        raise ValueError("No !RUN trigger. Nothing was executed.")
    if not jobs:
        raise ValueError("The batch contains no tasks.")
    ids = {j["id"] for j in jobs}
    for job in jobs:
        missing = set(job["needs"]) - ids
        if missing:
            raise ValueError(f"Task {job['id']} depends on unknown task(s): {sorted(missing)}")
        if job["id"] in job["needs"]:
            raise ValueError(f"Task {job['id']} cannot depend on itself.")
    targets = [j["args"][0] for j in jobs if j["kind"] in {"patch", "create"}]
    if len(targets) != len(set(targets)):
        raise ValueError("A batch may edit each target path only once; combine edits into one task.")
    # Reject dependency cycles before any task can mutate the workspace.
    pending, done = jobs[:], set()
    while pending:
        ready = [j for j in pending if set(j["needs"]) <= done]
        if not ready:
            raise ValueError("Task dependency cycle detected.")
        for job in ready:
            done.add(job["id"])
            pending.remove(job)
    return jobs


def safe_path(relative: str, must_exist: bool = True) -> Path:
    relative_path = Path(relative)
    if relative_path.is_absolute():
        raise ValueError("Task paths must be repository-relative.")
    candidate = ROOT / relative_path
    path = candidate.resolve()
    if ROOT not in path.parents or ".git" in path.parts:
        raise ValueError(f"Path must remain inside the repository: {relative}")
    cursor = candidate
    while cursor != ROOT:
        if cursor.is_symlink():
            raise ValueError("Symlink paths are not permitted.")
        cursor = cursor.parent
    if must_exist and not path.is_file():
        raise ValueError(f"Expected an existing repository file: {relative}")
    if not must_exist and path.exists():
        raise ValueError(f"Create target already exists: {relative}")
    return path


def patched_content(job: dict, path: Path) -> str:
    original = path.read_text(encoding="utf-8")
    replacement = "\n".join(job["code"])
    if not replacement.endswith("\n"):
        replacement += "\n"
    if job["mode"] == "replace-file":
        result = replacement
    else:
        tree = ast.parse(original)
        matches = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == job["target"]]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one function {job['target']!r}; found {len(matches)}.")
        node = matches[0]
        lines = original.splitlines(keepends=True)
        result = "".join(lines[:node.lineno - 1]) + replacement + "".join(lines[node.end_lineno:])
    if path.suffix == ".py":
        compile(result, str(path), "exec")
    return result


def run_edit(job: dict, output: Path) -> tuple[str, int, str]:
    relative = job["args"][0]
    if job["kind"] == "create":
        path = safe_path(relative, must_exist=False)
        path.parent.mkdir(parents=True, exist_ok=True)
        result = "\n".join(job["code"])
        if not result.endswith("\n"):
            result += "\n"
    else:
        path = safe_path(relative)
        result = patched_content(job, path)
    if len(result.encode("utf-8")) > 2_000_000:
        raise ValueError("Edit exceeds the 2 MB task limit.")
    if path.suffix == ".py":
        compile(result, str(path), "exec")
    path.parent.mkdir(parents=True, exist_ok=True)
    before = path.read_text(encoding="utf-8") if path.exists() else ""
    path.write_text(result, encoding="utf-8")
    import difflib
    diff = "".join(difflib.unified_diff(before.splitlines(True), result.splitlines(True),
                                       fromfile=relative if before else "/dev/null",
                                       tofile=relative))
    folder = output / job["id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / (Path(relative).name + ".diff")).write_text(diff, encoding="utf-8")
    return job["id"], 0, f"{job['kind']} applied: {relative}\n{diff}"


def run_document(job: dict, output: Path) -> tuple[str, int, str]:
    relative, *options = job["args"]
    path = safe_path(relative)
    if path.stat().st_size > 5_000_000:
        raise ValueError("Document pickup rejects files larger than 5 MB.")
    content = path.read_text(encoding="utf-8-sig")
    selector = value = None
    cursor = 0
    while cursor < len(options):
        if options[cursor] not in {"--lines", "--section"} or cursor + 1 >= len(options) or selector:
            raise ValueError("Use one selector: --lines START-END or --section HEADING.")
        selector, value = options[cursor], options[cursor + 1]
        cursor += 2
    if selector == "--lines":
        start, end = map(int, value.split("-", 1))
        lines = content.splitlines()
        if start < 1 or end < start or end > len(lines):
            raise ValueError(f"Line range must be within 1-{len(lines)}.")
        content = "\n".join(lines[start - 1:end]) + "\n"
        detail = f"lines {start}-{end}"
    elif selector == "--section":
        lines = content.splitlines()
        heading = value.strip().casefold()
        start = next((i for i, line in enumerate(lines) if line.lstrip().startswith("#") and line.lstrip("#").strip().casefold() == heading), None)
        if start is None:
            raise ValueError(f"Markdown heading not found: {value}")
        level = len(lines[start]) - len(lines[start].lstrip("#"))
        end = next((i for i in range(start + 1, len(lines)) if lines[i].lstrip().startswith("#") and len(lines[i]) - len(lines[i].lstrip("#")) <= level), len(lines))
        content = "\n".join(lines[start:end]).rstrip() + "\n"
        detail = f"section {value}"
    else:
        detail = "complete file"
    folder = output / job["id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / Path(relative).name).write_text(content, encoding="utf-8")
    return job["id"], 0, f"Packaged {detail} from {relative} ({len(content)} characters)."


def execute(job: dict, output: Path) -> tuple[str, int, str]:
    kind, address = job["kind"], job["address"]
    if kind in {"patch", "create"}:
        return run_edit(job, output)
    if kind == "document":
        return run_document(job, output)
    if kind == "index":
        result = subprocess.run([sys.executable, str(ROOT_TOOLS / "index_repository.py")], cwd=ROOT,
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return job["id"], result.returncode, result.stdout
    if kind == "test":
        result = subprocess.run(TESTS[job["args"][0]], cwd=ROOT, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        folder = output / job["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "test.log").write_text(result.stdout, encoding="utf-8")
        return job["id"], result.returncode, result.stdout[-12000:]
    argv = list(WORKERS[address]) + job["args"]
    folder = output / job["id"]
    folder.mkdir(parents=True, exist_ok=True)
    if address in {"lyrics", "styles", "modular-styles"}:
        argv += ["--out", str(folder)]
    result = subprocess.run(argv, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (folder / "worker.log").write_text(result.stdout, encoding="utf-8")
    return job["id"], result.returncode, result.stdout[-12000:]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instruction_file", type=Path)
    parser.add_argument("--out", type=Path, default=Path("workbench-package"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.workers <= 8:
        parser.error("--workers must be between 1 and 8")
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    try:
        jobs = parse(args.instruction_file.read_text(encoding="utf-8"))
    except Exception as exc:
        failure = (f"# Workbench Pickup\\n\\n- Status: FAILED BEFORE EXECUTION\\n"
                   f"- Error: {type(exc).__name__}: {exc}\\n")
        (output / "PICKUP.md").write_text(failure, encoding="utf-8")
        (output / "PACKAGE.txt").write_text(failure, encoding="utf-8")
        print(failure)
        return 2
    pending, completed, results = jobs[:], set(), {}
    while pending:
        ready = [j for j in pending if set(j["needs"]) <= completed]
        if not ready:
            raise RuntimeError("No runnable tasks remain; dependency graph is blocked.")
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(args.workers, len(ready))) as pool:
            futures = {pool.submit(execute, job, output): job for job in ready}
            for future in concurrent.futures.as_completed(futures):
                job = futures[future]
                try:
                    name, code, detail = future.result()
                except Exception as exc:
                    name, code, detail = job["id"], 1, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
                results[name] = (code, detail)
        for job in ready:
            pending.remove(job)
            if results[job["id"]][0] == 0:
                completed.add(job["id"])
            else:
                # Dependants are marked blocked; independent ready jobs still complete.
                completed.add(job["id"] + "::failed")
        # Fail fast on dependency failure, but preserve already completed independent work.
        blocked = [j for j in pending if any(n not in completed for n in j["needs"]) and any(n in results and results[n][0] != 0 for n in j["needs"])]
        for job in blocked:
            results[job["id"]] = (2, "BLOCKED: prerequisite task failed.")
            pending.remove(job)
    lines = ["# Workbench Pickup", "", f"- Completed: {dt.datetime.now(dt.timezone.utc).isoformat()}",
             f"- Tasks: {len(jobs)}", f"- Source revision: {subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True).stdout.strip()}", ""]
    failed = False
    for job in jobs:
        code, detail = results.get(job["id"], (2, "BLOCKED: prerequisite did not complete."))
        status = "OK" if code == 0 else ("BLOCKED" if code == 2 else "FAILED")
        failed |= code != 0
        lines.extend([f"## {job['id']} — {status}", f"- Task: @{job['address']} {' '.join(job['args'])}", f"- Needs: {', '.join(job['needs']) or 'none'}", "", detail.rstrip(), ""])
    changed = subprocess.run(["git", "status", "--short"], cwd=ROOT, text=True, capture_output=True).stdout.strip()
    lines.extend(["## Repository changes", "", changed or "No working-tree changes.", ""])
    pickup = "\n".join(lines)
    (output / "PICKUP.md").write_text(pickup, encoding="utf-8")
    (output / "PACKAGE.txt").write_text(pickup, encoding="utf-8")
    print(pickup)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
