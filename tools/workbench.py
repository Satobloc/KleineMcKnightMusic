#!/usr/bin/env python3
"""Small text-command coordinator for repository workers.

Commands are one addressed block per worker. Nothing runs until !RUN.
Worker commands are argv lists, never shell strings.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures
import datetime as dt
import os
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
    "lyrics": [sys.executable, str(TOOLS / "word_rhyme_pull.py"),
               "--corpus", str(ROOT / "corpus"), "--stanza-count", "6"],
    "styles": [sys.executable, str(TOOLS / "random_style_word_puller.py"),
               "--corpus", str(ROOT / "corpus")],
    "modular-styles": [sys.executable, str(TOOLS / "modular_styles_pipeline.py"),
                       "--corpus", str(ROOT / "corpus")],
    "analyze": [sys.executable, str(ROOT_TOOLS / "analyze_suno_corpus.py")],
}
BEGIN = "[[CODE]]"
END = "[[/CODE]]"


def parse(text: str) -> list[dict]:
    jobs, current, triggered = [], None, False
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            if current and current["kind"] == "patch" and current["in_code"]:
                current["code"].append(raw)
            continue
        if line == "!RUN":
            if current:
                jobs.append(current)
                current = None
            triggered = True
            if any(x.strip() for x in text.splitlines()[number:]):
                raise ValueError("!RUN must be the final non-comment line.")
            break
        if line.startswith("@"):
            if current:
                jobs.append(current)
            address, _, rest = line[1:].partition(" ")
            if not address:
                raise ValueError(f"Line {number}: empty address.")
            current = {"address": address, "args": shlex.split(rest), "line": number}
            if address == "patch":
                current.update(kind="patch", mode=None, target=None, code=[], in_code=False)
            elif address in WORKERS:
                current["kind"] = "worker"
            elif address == "document":
                current["kind"] = "document"
            else:
                raise ValueError(f"Line {number}: unknown address @{address}.")
            continue
        if current is None:
            raise ValueError(f"Line {number}: text must belong to an @address block.")
        if current["kind"] == "patch":
            if line.startswith("MODE:"):
                current["mode"] = line.split(":", 1)[1].strip()
            elif line.startswith("TARGET:"):
                current["target"] = line.split(":", 1)[1].strip()
            elif line == BEGIN:
                if current["in_code"]:
                    raise ValueError(f"Line {number}: nested {BEGIN}.")
                current["in_code"] = True
            elif line == END:
                if not current["in_code"]:
                    raise ValueError(f"Line {number}: {END} without {BEGIN}.")
                current["in_code"] = False
            elif current["in_code"]:
                current["code"].append(raw)
            elif line:
                raise ValueError(f"Line {number}: unexpected patch metadata.")
        else:
            current["args"].extend(shlex.split(line))
    if current:
        jobs.append(current)
    if not triggered:
        raise ValueError("No !RUN trigger. Nothing was executed.")
    if not jobs:
        raise ValueError("The batch contains no jobs.")
    for job in jobs:
        if job["kind"] == "document" and not job["args"]:
            raise ValueError("Use @document path/to/file [--lines START-END | --section HEADING].")
        if job["kind"] == "patch":
            if job["in_code"] or not job["code"]:
                raise ValueError(f"Patch at line {job['line']} needs a closed {BEGIN}...{END} block.")
            if job["mode"] not in {"replace-file", "replace-function"}:
                raise ValueError("Patch MODE must be replace-file or replace-function.")
            if len(job["args"]) != 1:
                raise ValueError("Use exactly one repository-relative target path after @patch.")
            if job["mode"] == "replace-function" and not job["target"]:
                raise ValueError("replace-function requires TARGET: function_name.")
    return jobs


def safe_target(relative: str) -> Path:
    unresolved = ROOT / relative
    if unresolved.is_symlink():
        raise ValueError("Symlinks cannot be patched.")
    path = unresolved.resolve()
    if ROOT not in path.parents or not path.is_file():
        raise ValueError(f"Patch target must be an existing file inside the repository: {relative}")
    if ".git" in path.parts:
        raise ValueError("Symlinks and .git paths cannot be patched.")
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
        matches = [node for node in ast.walk(tree)
                   if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and node.name == job["target"]]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one function {job['target']!r}; found {len(matches)}.")
        node = matches[0]
        lines = original.splitlines(keepends=True)
        start, end = node.lineno - 1, node.end_lineno
        result = "".join(lines[:start]) + replacement + "".join(lines[end:])
    if path.suffix == ".py":
        compile(result, str(path), "exec")
    return result


def run_worker(job: dict, output: Path, index: int) -> tuple[str, int, str]:
    address = job["address"]
    folder = output / f"{index:02d}-{address}"
    folder.mkdir(parents=True, exist_ok=True)
    argv = list(WORKERS[address])
    argv += job["args"]
    if address in {"lyrics", "styles", "modular-styles"}:
        argv += ["--out", str(folder)]
    result = subprocess.run(argv, cwd=ROOT, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, check=False)
    (folder / "worker.log").write_text(result.stdout, encoding="utf-8")
    return address, result.returncode, result.stdout


def run_patch(job: dict, output: Path) -> tuple[str, int, str]:
    path = safe_target(job["args"][0])
    before = path.read_text(encoding="utf-8")
    after = patched_content(job, path)
    # Stage in a temporary sibling, syntax-check, and only then replace the file.
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     prefix=".workbench-", delete=False) as handle:
        temp = Path(handle.name)
        handle.write(after)
    try:
        if path.suffix == ".py":
            subprocess.run([sys.executable, "-m", "py_compile", str(temp)],
                           cwd=ROOT, check=True, capture_output=True, text=True)
        diff = subprocess.run(["git", "diff", "--no-index", "--", str(path), str(temp)],
                              cwd=ROOT, text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT).stdout
        shutil.copyfile(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    folder = output / "patches"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / (path.name + ".diff")).write_text(diff, encoding="utf-8")
    return "patch:" + job["args"][0], 0, "Validated and applied in the checked-out workspace.\n" + diff


def run_document(job: dict, output: Path, index: int) -> tuple[str, int, str]:
    if len(job["args"]) < 1:
        raise ValueError("@document requires a repository-relative file path.")
    relative, *options = job["args"]
    path = safe_target(relative)
    if path.is_symlink() or path.stat().st_size > 5_000_000:
        raise ValueError("Document pickup rejects symlinks and files larger than 5 MB.")
    try:
        content = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Document pickup currently requires a UTF-8 text file.") from exc

    selector = None
    value = None
    cursor = 0
    while cursor < len(options):
        option = options[cursor]
        if option not in {"--lines", "--section"} or cursor + 1 >= len(options):
            raise ValueError("Use --lines START-END or --section HEADING.")
        if selector is not None:
            raise ValueError("Choose only one document selector.")
        selector, value = option, options[cursor + 1]
        cursor += 2

    if selector == "--lines":
        try:
            start_text, end_text = value.split("-", 1)
            start, end = int(start_text), int(end_text)
        except (ValueError, AttributeError):
            raise ValueError("--lines must use START-END, for example --lines 12-40.")
        lines = content.splitlines()
        if start < 1 or end < start or end > len(lines):
            raise ValueError(f"Line range must be within 1-{len(lines)}.")
        content = "\\n".join(lines[start - 1:end]) + "\\n"
        detail = f"lines {start}-{end}"
    elif selector == "--section":
        heading = value.strip().casefold()
        lines = content.splitlines()
        start = next((i for i, line in enumerate(lines)
                      if line.lstrip().startswith("#")
                      and line.lstrip("#").strip().casefold() == heading), None)
        if start is None:
            raise ValueError(f"Markdown heading not found: {value}")
        level = len(lines[start]) - len(lines[start].lstrip("#"))
        end = len(lines)
        for i in range(start + 1, len(lines)):
            candidate = lines[i]
            if candidate.lstrip().startswith("#"):
                candidate_level = len(candidate) - len(candidate.lstrip("#"))
                if candidate_level <= level:
                    end = i
                    break
        content = "\\n".join(lines[start:end]).rstrip() + "\\n"
        detail = f"section {value}"
    else:
        detail = "complete file"

    folder = output / f"{index:02d}-document"
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / Path(relative).name
    destination.write_text(content, encoding="utf-8")
    return "document:" + relative, 0, f"Packaged {detail} ({len(content)} characters) as {destination.name}."



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instruction_file", type=Path)
    parser.add_argument("--out", type=Path, default=Path("workbench-package"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.workers <= 8:
        parser.error("--workers must be between 1 and 8")
    instructions = args.instruction_file.read_text(encoding="utf-8")
    jobs = parse(instructions)
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    results = []
    # Apply code edits first, in input order, before workers read the workspace.
    worker_jobs = []
    for index, job in enumerate(jobs, 1):
        if job["kind"] == "patch":
            try:
                results.append(run_patch(job, output))
            except Exception as exc:
                results.append(("patch-error", 1, f"{type(exc).__name__}: {exc}"))
        else:
            worker_jobs.append((index, job))
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_document if job["kind"] == "document" else run_worker,
                                job, output, index)
                   for index, job in worker_jobs]
        for future in concurrent.futures.as_completed(futures):
            try:
                results.append(future.result())
            except Exception as exc:
                results.append(("job-error", 1, f"{type(exc).__name__}: {exc}"))
    results.sort(key=lambda item: item[0])
    summary = [f"Workbench package — {dt.datetime.now(dt.timezone.utc).isoformat()}",
               f"Jobs: {len(jobs)}", ""]
    failed = False
    for name, code, detail in results:
        summary.extend([f"## {name} — {'OK' if code == 0 else 'FAILED'}",
                        detail.rstrip(), ""])
        failed |= code != 0
    (output / "PACKAGE.txt").write_text("\n".join(summary), encoding="utf-8")
    print(f"Package written to {output}")
    print(f"{len(jobs)} jobs; {'one or more failed' if failed else 'all succeeded'}.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
