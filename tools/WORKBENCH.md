# Workbench

The Workbench is the repository's single batch coordinator. A task package is plain text; `tools/workbench.py` parses it, validates the complete task graph before execution, runs independent tasks concurrently, respects declared dependencies, and compiles one pickup package.

## Drop / pickup loop

1. Create one GitHub issue titled `[workbench] <short purpose>`; put the complete task package in its body.
2. The hosted workflow checks out the exact issue-event revision, runs the package, commits requested repository edits to `main`, and uploads one `workbench-pickup-<issue>-<run>` artifact. The hosted Workbench refreshes `.workbench/INDEX.md` inside the same commit as task edits (GitHub's `GITHUB_TOKEN` push does not retrigger other workflows). The Repository Index workflow continues to handle ordinary user pushes. Workbench batches serialize with each other and rebase over concurrent indexer commits.
3. Retrieve that single artifact. `PICKUP.md` is the concise handoff; task folders contain requested documents, worker outputs, logs, and diffs.

The issue body is the drop. The compiled artifact is the pickup. No per-task issues, manual script calls, or separate archive browsing are needed.

## Task syntax

One addressed block per task. A task ID is optional; without one, the parser assigns `task-01`, `task-02`, etc. The next `@` starts another task. Nothing executes until the final `!RUN`.

```text
@lyrics lyrics --max-chars 5000
@styles styles --max-chars 1000

!RUN
```

The first token after `@` is interpreted as a task address for legacy syntax (`@lyrics`) or as a task ID when followed by a known address (`@pull lyrics`). Dependencies are declared by ID:

```text
@inspect document tools/WORKBENCH.md
@tests test workbench
NEEDS: inspect
@index index
NEEDS: tests

!RUN
```

Independent tasks run concurrently, up to four by default. Tasks with `NEEDS` wait for every prerequisite. Dependency cycles, unknown IDs, duplicate edit targets, unknown addresses, malformed code blocks, and invalid test profiles are rejected before execution. If a prerequisite fails, dependent tasks are marked BLOCKED; independent work is still collected.

## Registered task types

- `@lyrics [worker arguments]` — six-stanza cross-hopper Lyrics pull.
- `@styles [worker arguments]` — random Styles field.
- `@modular-styles [worker arguments]` — modular Styles pipeline.
- `@analyze path/to/export.json [arguments]` — Suno export analysis.
- `@document path [--section HEADING | --lines START-END]` — package a complete UTF-8 text file, one Markdown section, or inclusive line range.
- `@patch existing/path` — edit an existing file with `MODE: replace-file` or `MODE: replace-function`; function replacement requires `TARGET: function_name`.
- `@create new/path` — create a new file. Existing targets are rejected; use `@patch` for edits.
- `@test workbench` — run the Workbench parser regression suite.
- `@test music-pullers` — run the music workdesk Python test suite.
- `@index` — refresh the repository index from tracked and non-ignored untracked files.

Code edits use a fenced block:

```text
@replace patch tools/example.py
MODE: replace-function
TARGET: function_name
[[CODE]]
def function_name():
    return "replacement"
[[/CODE]]

!RUN
```

Patch targets must already exist inside the repository. Python replacements are syntax-checked. Create and patch paths reject symlinks, paths outside the repository, and `.git`; individual edit payloads are limited to 2 MB. A batch may edit a given path only once. No arbitrary shell, Python expression, or free-form command task is accepted.

Worker arguments are passed as argument vectors, never shell strings. Consult each worker's `--help` for its supported options. The task package can mix generation, analysis, retrieval, tests, index maintenance, and architecture edits.

## Pickup contents and privacy

- `PICKUP.md` / `PACKAGE.txt`: task statuses, dependencies, outputs, repository changes, and hosted receipt.
- Per-task folders: requested document copies, generated text, worker/test logs, and edit diffs.
- Repository changes are committed to `main`; generated pickup contents remain in the Actions artifact and are not automatically committed.
- The hosted artifact is available to repository readers. Do not request private or rights-restricted source material in a public-repository pickup artifact. Keep sensitive outputs out of the package or use an appropriately private execution destination.

## Index

`tools/index_repository.py` builds `.workbench/INDEX.md` from Git-tracked and non-ignored untracked files. It records paths, file kinds, byte sizes, content hash prefixes, and Markdown headings or a short text cue; it inventories binary files without embedding their contents. The hosted Workbench refreshes and commits the index together with requested repository edits. The Repository Index workflow remains responsible for ordinary user pushes; an index-only commit is excluded from its own trigger.

## Local execution

For infrastructure development or local reproduction, run from the repository root:

```bash
python tools/workbench.py instructions.txt --out ./workbench-package
```

The coordinator defaults to four concurrent tasks (configurable from one to eight). The hosted issue workflow is the normal chat-facing route.
