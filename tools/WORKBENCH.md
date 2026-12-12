# Workbench

The Workbench is a small text-command coordinator. Existing repository scripts remain the workers; `tools/workbench.py` reads the instruction text, validates the batch, runs independent workers concurrently, and gathers their outputs into one package directory.

## Commands

One addressed block per job. Arguments are ordinary command-line arguments. The next `@` address starts the next job. Nothing executes until the final `!RUN`.

```text
@lyrics --seed 42 --max-chars 5000
@styles --seed 42 --max-chars 1000
@modular-styles --seed 42 --max-cycles 5

!RUN
```

Available worker addresses:

- `@lyrics` — six-stanza cross-hopper Lyrics pull.
- `@styles` — random Styles field.
- `@modular-styles` — modular Styles pipeline.
- `@analyze path/to/suno-export.json` — analyze a Suno export JSON file. The input path is required.

The options after an address are passed to that worker as arguments. Use each worker's `--help` for its supported options.

Run from the repository root:

```bash
python tools/workbench.py instructions.txt --out ./workbench-package
```

The coordinator defaults to four concurrent workers (configurable from one to eight). Each job gets its own output folder. `PACKAGE.txt` summarizes completion and captures worker output. The package is created locally in the runner's workspace; the coordinator does not commit generated results.

## Code changes

A patch is an addressed job with a repository-relative existing target, a mode, and a fenced code block:

```text
@patch SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/example.py
MODE: replace-function
TARGET: function_name
[[CODE]]
def function_name():
    return "replacement"
[[/CODE]]

!RUN
```

Supported modes:

- `replace-file` — replace the complete target file.
- `replace-function` — replace exactly one Python function or async function named by `TARGET`.

Patch targets must already exist inside the repository. Symlinks and paths inside `.git` are rejected. Python replacements are syntax-checked before being applied. Patches run sequentially before worker jobs, so workers see the patched workspace. The coordinator does not commit changes; review the diff and commit deliberately.

## Deliberate limits in this first version

- One coordinator file; worker scripts remain independent.
- No database, broker, JSON job manifest, or arbitrary shell execution.
- Jobs in a batch are independent and may run concurrently. Dependency chaining is not implemented yet.
- The coordinator writes a local package. Do not publish the package as a public Actions artifact if it may contain private creative material. Hosted trigger and private pickup should be connected only after the delivery destination is chosen.
