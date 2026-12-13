# DON'T RUN CODE IN THE CONVERSATION UNLESS IT'S NECESSARY FOR BUILDING NEW ARCHIVE INFRASTRUCTURE. LET THE CODE RUN IN THE ARCHIVE; IF YOU DON'T KNOW HOW TO DO THAT, READ THE READMES.

# KleineMcKnightMusic

A personal music-making workshop and experimental workspace. The repository contains source material, research and archive collections, Suno workdesks, creative tools, scripts, and generated working artifacts.

This README is the practical entry point: how to use the repository, what tools are available, and how work is carried out here.

## How to use the repository

### 1. Find source material

- `corpus/` contains the text and other material organized into hopper directories. Tools discover eligible hopper directories from this tree.
- `ARCHIVE_ACCESS/`, `EXTERNAL_MINING/`, `PROJECTS/`, `CONVERSATIONS/`, and the workdesk directories contain supporting material and project-specific context.
- Browse the relevant directory before changing or interpreting its contents. Preserve source files unless a task explicitly calls for changing them.

### 2. Run a tool

Prefer a repository workflow when a GitHub Actions workflow exists for the task. A workflow runs against a checked-out repository revision and returns its results as downloadable artifacts.

The request-driven hopper pull is the current example:

1. Edit `SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/requests/hopper_pull_request.json`.
2. Commit the request-file change to the repository. A push that changes this exact file triggers `.github/workflows/hopper-pull.yml`.
3. Open the resulting **Hopper Pull** run in the repository's Actions tab.
4. Download its artifact. It contains `pulls.txt` and `pull_manifest.json`.
5. Read the pull output; use the manifest to inspect source paths, selected fields, character spans, rhyme information, and execution provenance.

A new seed is a simple way to request a different randomized sample. The workflow runs on the exact commit that triggered it. Changes to the sampler or corpus alone do not trigger this workflow; the request JSON must also change.

[Open repository Actions](../../actions)

### 2a. Run repository work through the unified Workbench

For chat-driven repository work, open one GitHub Issue titled `[workbench] <short purpose>` and put a complete plain-text task package in its body. The Workbench accepts mixed task types in one package: generation, analysis, document retrieval, tests, index maintenance, and architecture edits.

Example:

```text
@lyrics lyrics --max-chars 5000
@styles styles --max-chars 1000
@review document tools/WORKBENCH.md
@parser-test test workbench
NEEDS: review

!RUN
```

The parser validates all task addresses and dependencies before execution. Independent tasks run concurrently; `NEEDS:` makes a task wait for its prerequisites. Code changes use bounded `@patch` or `@create` blocks; arbitrary shell commands are not accepted.

The issue body is the single drop. The hosted workflow checks out the exact issue-event revision, runs the repository coordinator, commits requested source changes to `main`, and uploads one compiled pickup artifact. The hosted Workbench refreshes the index in the same commit as task edits; the existing Repository Index workflow handles ordinary user pushes. Retrieve that artifact for `PICKUP.md` and all requested outputs. No per-task issues or manual script invocations are required.

The workflow is authorized only for issues opened by repository owner `Satobloc`. The artifact is available to repository readers; do not place private or rights-restricted material in a public-repository pickup package. See [the Workbench specification](tools/WORKBENCH.md) for task syntax, supported task types, safety boundaries, and pickup contents.

### 3. Configure a hopper-pull request

The request file currently uses this schema:

```json
{
  "schema_version": 1,
  "operation": "document_pair_word_rhyme",
  "seed": 202612111222,
  "json_mode": "structured",
  "stanza_count": 6
}
```

Supported operations:

- `sentence_pull`: sample sentences across hoppers using the balanced sentence sampler.
- `document_pair_syllable_rhyme`: make a document-pair pull using syllable overlap.
- `document_pair_word_rhyme`: find cross-document phonetic rhymes and build short song-line stanzas.

Request fields depend on the operation. The runner validates the schema and rejects unknown keys or invalid values. Common controls include:

| Field | Purpose |
|---|---|
| `schema_version` | Request schema; currently `1`. |
| `operation` | Selects the pull operation. |
| `seed` | Integer random seed; required for both document-pair operations. |
| `stanza_count` | Number of stanzas for word-rhyme pulls; 3–50, default 6. |
| `json_mode` | JSON corpus handling: `structured` or `raw`. |
| `per_hopper` | Number of sentence pulls per hopper; 1–500. |
| `volume_mix` | Sentence-sampling balance between uniform-document and document-volume weighting; 0–1. |
| `rhyme_rate` | Rhyme-candidate rate for sentence pulls; 0–1. |
| `no_rhyme` | Disable rhyme candidates for sentence pulls. |

Only include fields accepted by the selected operation and the request validator.

## Available tools

Tool locations and workflow definitions are the authoritative inventory. This is a quick index of the current, visible tools.

### Repository-level tools — `tools/`

| Tool | Use |
|---|---|
| `source_hopper.py` | Acquire and organize source material into the repository's hopper structure. |
| `analyze_suno_corpus.py` | Analyze the Suno corpus. |
| `check_well_fuck_continuity.py` | Check continuity for the Well Fuck project. |
| `source_queries.yaml` | Source-query configuration used by source acquisition. |

### Suno workdesk tools — `SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/`

| Tool | Use |
|---|---|
| `random_hopper_compiler.py` | Compile randomized text fragments from hopper directories into prompt-oriented pulls. |
| `random_style_word_puller.py` | Pull randomized style words from source material. |
| `interpret_prompt_residue.py` | Explore possible readings of prompt strings and their structural, numeric, and phonetic features. |
| `prompt_fodder_stats.py` | Report basic text and word statistics for files, directories, or standard input. |
| `rhyme_association_pull.py` | Sample source sentences across hoppers and attach exploratory association/rhyme candidates. |
| `syllable_overlap_pull.py` | Find document-pair material using syllable overlap. |
| `word_rhyme_pull.py` | Find phonetic rhymes across documents and extract raw character windows for song-line drafts. |
| `run_hopper_pull_request.py` | Validate a request JSON and dispatch the selected sampler; records run provenance in the manifest. |

More detailed usage notes for the Suno workdesk tools are in [the workdesk tools README](SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/README.md). The toolbox registry is at `toolbox/registry.yaml`.

### GitHub Actions workflows

- `.github/workflows/hopper-pull.yml`: request-driven hopper pulls; triggered by a change to the hopper-pull request JSON.
- `.github/workflows/hopper-compiler-trial.yml`: hopper compiler trial.
- `.github/workflows/source-hopper-checks.yml`: source-hopper checks.
- `.github/workflows/well-fuck-continuity.yml`: Well Fuck continuity workflow.
- `.github/workflows/well-fuck-corpus-acquire.yml`: Well Fuck corpus acquisition workflow.
- `.github/workflows/workbench-command.yml`: workbench command workflow.

Check each workflow file for its trigger, inputs, permissions, and outputs before using it. Do not assume every script has a corresponding hosted workflow.

## Working conventions

### Repository is the execution environment

- For computational or generation tasks with a repository workflow, initiate the GitHub Actions workflow and let the repository runner do the work.
- Retrieve and inspect the resulting artifacts. Do not recreate the generator, run expensive processing in the chat session, or move computation into an unrelated local environment.
- **Run, collect, display in a code window, with commentary if useful.** This is the default delivery sequence for generated text and code outputs: execute the task in the repository, collect the resulting artifact, and present the actual result in a code window in the conversation. Commentary is optional, brief, and separate from the output. Do not substitute instructions for the user to run the workflow themselves when the task can be carried through.
- Keep conversation output focused on the requested result. Provide code, logs, and implementation details only when they are relevant to a requested change or diagnosis.

### Source material and excerpts

- Treat the corpus as source material. Generated pulls are derived working outputs, not replacements for their sources.
- Preserve provenance. Use the generated manifest to trace output back to source documents and fields.
- Do not silently exclude metadata, explanatory prose, labels, notes, or other text categories. If text is in an eligible source, it may contribute to a pull unless the user specifies a filter.
- For the word-rhyme puller, rhyme detection is phonetic/lexical, while excerpt extraction is character-based: take a raw character window ending at the rhyme-bearing word, without stopping at word, sentence, punctuation, underscore, line, or divider boundaries. Flatten whitespace to a single line.
- The word-rhyme sampler uses a different two-rhyme scheme in each stanza (all six four-line schemes are used once per six-stanza run). Its draft line lengths are randomized; chorus and bridge roles are assigned from the shortest and longest pulled stanzas, respectively.

### Make changes deliberately

- Follow the task as stated. Do not add filters, exclusions, editorial rules, or semantic assumptions that have not been requested.
- Keep changes in this repository scoped to the task. Build or adapt tools here when needed rather than importing unrelated project policies.
- Other repositories may be consulted as architectural references when requested, but their domain assumptions, rules, and operational parameters do not automatically apply here.
- Keep generated outputs out of source directories. Use workflow artifacts for generated results unless a task explicitly calls for a committed output.
- When changing a tool, update the relevant usage documentation and request/workflow configuration if behavior or inputs change.

### Results and review

- A successful workflow run is not itself a review of the creative result. Inspect the actual output.
- Present complete requested outputs without silently omitting lines or rearranging their structure. Keep commentary brief and separate from the generated text.
- Use manifests and logs for diagnosis when output is incomplete, surprising, or needs provenance checking.
