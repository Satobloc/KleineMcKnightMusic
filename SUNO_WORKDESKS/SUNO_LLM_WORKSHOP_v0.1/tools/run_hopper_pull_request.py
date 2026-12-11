#!/usr/bin/env python3
"""Execute one validated, bounded hopper-pull request.

This is repository execution plumbing only. It does not interpret or import
SAT/H(s)H theory, scientific premises, or theory-development workflow state.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


WORKSHOP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = WORKSHOP_ROOT.parents[1]
SAMPLER = WORKSHOP_ROOT / "tools" / "rhyme_association_pull.py"
SYLLABLE_SAMPLER = WORKSHOP_ROOT / "tools" / "syllable_overlap_pull.py"
WORD_SAMPLER = WORKSHOP_ROOT / "tools" / "word_rhyme_pull.py"
ALLOWED_KEYS = {
    "schema_version", "operation", "per_hopper", "stanza_count", "volume_mix",
    "seed", "rhyme_rate", "no_rhyme", "json_mode",
}


def fail(message: str) -> None:
    raise SystemExit(f"REQUEST_REJECTED: {message}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    request_path = args.request.resolve()
    try:
        request_path.relative_to(REPO_ROOT)
    except ValueError:
        fail("request file must be inside this repository")

    try:
        request = json.loads(request_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read valid JSON request: {exc}")

    if not isinstance(request, dict):
        fail("top-level request must be a JSON object")
    unknown = sorted(set(request) - ALLOWED_KEYS)
    if unknown:
        fail(f"unsupported request keys: {', '.join(unknown)}")
    if request.get("schema_version") != 1:
        fail("schema_version must be 1")
    if request.get("operation") not in {"sentence_pull", "document_pair_syllable_rhyme", "document_pair_word_rhyme"}:
        fail("unsupported operation")

    operation = request.get("operation")
    per_hopper = request.get("per_hopper", 1)
    volume_mix = request.get("volume_mix", 0.5)
    seed = request.get("seed")
    rhyme_rate = request.get("rhyme_rate", 0.65)
    no_rhyme = request.get("no_rhyme", False)
    json_mode = request.get("json_mode", "structured")
    stanza_count = request.get("stanza_count", 6)

    if isinstance(per_hopper, bool) or not isinstance(per_hopper, int) or not 1 <= per_hopper <= 500:
        fail("per_hopper must be an integer from 1 to 500")
    if isinstance(volume_mix, bool) or not isinstance(volume_mix, (int, float)) or not 0 <= volume_mix <= 1:
        fail("volume_mix must be a number from 0 to 1")
    if isinstance(rhyme_rate, bool) or not isinstance(rhyme_rate, (int, float)) or not 0 <= rhyme_rate <= 1:
        fail("rhyme_rate must be a number from 0 to 1")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        fail("seed must be an integer or null")
    if isinstance(stanza_count, bool) or not isinstance(stanza_count, int) or not 3 <= stanza_count <= 50:
        fail("stanza_count must be an integer from 3 to 50")
    if not isinstance(no_rhyme, bool):
        fail("no_rhyme must be true or false")
    if json_mode not in {"structured", "raw"}:
        fail("json_mode must be structured or raw")

    corpus = REPO_ROOT / "corpus"
    if not corpus.is_dir():
        fail("expected repository corpus/ directory is missing")

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if operation == "document_pair_word_rhyme":
        if seed is None:
            fail("document_pair_word_rhyme requires an explicit integer seed")
        cmd = [sys.executable, str(WORD_SAMPLER), "--corpus", str(corpus), "--out", str(out), "--seed", str(seed), "--json-mode", json_mode, "--stanza-count", str(stanza_count)]
    elif operation == "document_pair_syllable_rhyme":
        if seed is None:
            fail("document_pair_syllable_rhyme requires an explicit integer seed")
        cmd = [sys.executable, str(SYLLABLE_SAMPLER), "--corpus", str(corpus), "--out", str(out), "--seed", str(seed)]
    else:
        cmd = [sys.executable, str(SAMPLER), "--corpus", str(corpus), "--out", str(out), "--per-hopper", str(per_hopper), "--volume-mix", str(volume_mix), "--rhyme-rate", str(rhyme_rate)]
        if seed is not None:
            cmd.extend(["--seed", str(seed)])
        if no_rhyme:
            cmd.append("--no-rhyme")

    subprocess.run(cmd, cwd=REPO_ROOT, check=True)

    manifest_path = out / "pull_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["execution"] = {
        "runner": "run_hopper_pull_request.py",
        "runner_schema_version": 1,
        "request_path": request_path.relative_to(REPO_ROOT).as_posix(),
        "request": request,
        "repository": os.environ.get("GITHUB_REPOSITORY", "local"),
        "source_commit": os.environ.get("GITHUB_SHA") or subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip(),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "workflow_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "completed_utc": datetime.now(timezone.utc).isoformat(),
        "output_policy": "derived artifact only; source corpus is read-only",
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    pulls_path = out / "pulls.txt"
    if not pulls_path.is_file() or pulls_path.stat().st_size == 0:
        fail("sampler did not produce a nonempty pulls.txt")
    print(f"REQUEST_COMPLETED: {pulls_path}")
    print(f"MANIFEST: {manifest_path}")


if __name__ == "__main__":
    main()
