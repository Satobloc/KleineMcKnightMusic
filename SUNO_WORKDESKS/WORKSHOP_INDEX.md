# KleineMcKnightMusic Workshop Index

**Status:** Initial central index, 2026-12-06  
**Scope:** Navigation across the music workshop, its workdesks, source archives, corpus/hoppers, research, tools, records, and existing indexes.  
**Purpose:** Provide one practical starting point while preserving the distinct jobs and authority of existing documents.

This is a navigation and cross-reference document, not a replacement for specialized project maps, source manifests, experiment ledgers, case indexes, hopper READMEs, or source artifacts. Existing material remains in place. Links and descriptions should be updated as the repository changes.

## 1. Start here

| If you need to… | Start with | Role |
|---|---|---|
| Understand the repository as a whole | [Root README](../README.md) | Repository purpose, architecture, working principles |
| Find repository/archive routes and retrieval rules | [Archive Access README](../ARCHIVE_ACCESS/README.md) | Broad archive navigation, search contract, source discipline |
| Inspect the machine-readable repository map | [Repository Map](../ARCHIVE_ACCESS/REPOSITORY_MAP.yaml) | Compact route map and evidence/boundary metadata |
| Resume the Suno LLM workshop | [Workshop Onboarding and Continuity](SUNO_LLM_WORKSHOP_v0.1/14_ONBOARDING_AND_CONTINUITY.md) | Cold-start route and continuity |
| Navigate the Suno workshop's working documents | [Workshop Project Map](SUNO_LLM_WORKSHOP_v0.1/00_PROJECT_MAP.md) | Domain-specific live-document map |
| Capture rough material, examples, oddities, and experimental transformations | [Workshop Scratchpad](WORKSHOP_SCRATCHPAD.md) | Central provisional holding area; preserve source material before deciding whether or how to formalize it |
| Understand how workshop work is conducted | [Operating Protocol](SUNO_LLM_WORKSHOP_v0.1/13_OPERATING_PROTOCOL.md) | Evidence standards, workflow, creative-material fidelity |
| Explore prompt-workbench ideas and prior creative concepts | [Creative Prompt Workbench Concepts Tracker](CREATIVE_PROMPT_WORKBENCH_CONCEPTS_TRACKER.md) | Living idea register and cross-reference to related creative work |
| Find source conversations | [Conversation Archive README](../CONVERSATIONS/README.md) | Conversation archive contents and handling |
| Find externally mined ideas/research | [External Mining README](../EXTERNAL_MINING/README.md) | External research quarry and its subcollections |
| Find corpus/hopper conventions | [Corpus README](../corpus/README.md) and [Corpus Method](../corpus/SUNO_CORPUS_METHOD.md) | Corpus structure, intake and rights/evidence boundaries |
| Find tools and tool-adoption rules | [Toolbox Inventory](../docs/TOOLBOX.md) and [Toolbox Method](../docs/TOOLBOX_METHOD.md) | Tool catalog and evaluation criteria |

## 2. Existing indexes and index-like documents

The repository already contains multiple documents that perform indexing, mapping, cataloging, or continuity functions. They are complementary, not interchangeable.

| Existing document | Scope / contents | Relationship to this index |
|---|---|---|
| [ARCHIVE_ACCESS/README.md](../ARCHIVE_ACCESS/README.md) | Human-readable archive access layer; cold start, retrieval rules, first-order source routes, search/report contract, initial repository inventory, future infrastructure work | Broadest existing archive guide; this document adds a more navigable workshop-facing directory and crosswalk |
| [ARCHIVE_ACCESS/REPOSITORY_MAP.yaml](../ARCHIVE_ACCESS/REPOSITORY_MAP.yaml) | Machine-readable primary routes, evidence types, boundaries, and initial scan metadata | Structured route map; preserve as machine-readable companion |
| [ARCHIVE_ACCESS/SEARCH_CONTRACT.yaml](../ARCHIVE_ACCESS/SEARCH_CONTRACT.yaml) | Search/report expectations and scope/coverage requirements | Governs search reporting; not a content catalog |
| [SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/00_PROJECT_MAP.md](SUNO_LLM_WORKSHOP_v0.1/00_PROJECT_MAP.md) | Suno workshop's internal documents, tools, ledgers, and source references | Domain-specific project map nested beneath this broader index |
| [SUNO_WORKDESKS/WORKSHOP_SCRATCHPAD.md](WORKSHOP_SCRATCHPAD.md) | Provisional capture of material encountered or transformed during workshop work, including malformed examples, creative accidents, and repair experiments | Working holding area; not a canonical specification or curated idea register |
| [SUNO_WORKDESKS/CREATIVE_PROMPT_WORKBENCH_CONCEPTS_TRACKER.md](CREATIVE_PROMPT_WORKBENCH_CONCEPTS_TRACKER.md) | Creative aims, ideas, methods, open questions, observations, prior brainstorming and prompt-history mining leads | Idea and creative-history register; not a repository directory |
| [SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/08_CASE_STUDY_INDEX.csv](SUNO_LLM_WORKSHOP_v0.1/08_CASE_STUDY_INDEX.csv) | Prompt evolution and listening-history cases | Case-level index; consult for specific prompt/result lineages |
| [SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/06_EXPERIMENT_LEDGER.csv](SUNO_LLM_WORKSHOP_v0.1/06_EXPERIMENT_LEDGER.csv) | Experiments, comparisons, and generation runs | Experiment record, not a general source index |
| [SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/07_MODEL_BEHAVIOR_REGISTRY.csv](SUNO_LLM_WORKSHOP_v0.1/07_MODEL_BEHAVIOR_REGISTRY.csv) | Version-qualified model observations, hypotheses, and counterexamples | Behavior evidence register; not a prompt or source catalog |
| [CONVERSATIONS/README.md](../CONVERSATIONS/README.md) | Conversation export inventory and continuity notes | Index to conversation sources; raw exports remain primary artifacts |
| [EXTERNAL_MINING/README.md](../EXTERNAL_MINING/README.md) | External mining records, subfolders, evidence labels, and intake/rights guidance | Index to external research and idea mines |
| [docs/SOURCE_MINING_ARCHITECTURE.md](../docs/SOURCE_MINING_ARCHITECTURE.md) | Source-mining data flow, hopper roles, evidence classification, and scraper constraints | Architecture/method description; use with source indexes and manifests |
| [corpus/README.md](../corpus/README.md) and [corpus/SUNO_CORPUS_METHOD.md](../corpus/SUNO_CORPUS_METHOD.md) | Corpus organization, hopper/source conventions, curation and method | Corpus-specific navigation and method |
| Hopper-level READMEs and local indexes, where present, under [corpus/](../corpus/) | Local descriptions and instructions for individual source collections | Local indexes remain authoritative for their own hopper |
| [toolbox/registry.yaml](../toolbox/registry.yaml) | Tool inventory/registry | Machine-readable tool catalog |
| [toolbox/source_manifest.yaml](../toolbox/source_manifest.yaml) | Registered sources and metadata | Machine-readable source manifest; not a complete repository file listing |
| [docs/TOOLBOX.md](../docs/TOOLBOX.md) | Human-readable tool inventory | Tool navigation |
| [docs/FUTURE_PROMPT_WORKBENCH_DESIGN_SEED.md](../docs/FUTURE_PROMPT_WORKBENCH_DESIGN_SEED.md) | Future workbench design concepts | Design seed, not an index |

**Initial finding:** there is already substantial index-like infrastructure. The gap is not absence of indexes; it is that they are distributed across different scopes and do not yet provide a single, human-readable crosswalk to the repository's major work areas and their specialized indexes.

## 3. Repository map by major work area

### 3.1 Core music workshop

- [SUNO_WORKDESKS/](.) — Suno and creative prompt workdesks.
- [Suno LLM Workshop v0.1](SUNO_LLM_WORKSHOP_v0.1/README.md) — build, break, test, hear, and revise conceptual song systems.
- [Workshop Project Map](SUNO_LLM_WORKSHOP_v0.1/00_PROJECT_MAP.md) — detailed internal route map.
- [Workshop Scratchpad](WORKSHOP_SCRATCHPAD.md) — rough captures and experimental working material.
- [Creative Prompt Workbench Concepts Tracker](CREATIVE_PROMPT_WORKBENCH_CONCEPTS_TRACKER.md) — creative concept register and related-source map.

### 3.2 Other workdesks and project areas

- [Simulation Workdesks](../SIMULATION_WORKDESKS/) — separate creative-systems work, including [Well, Fuck](../SIMULATION_WORKDESKS/WELL_FUCK/README.md).
- [Sonic Pi Scripts](../SONIC_PI_SCRIPTS/) — reusable scripts and audio-production utilities.
- [Projects](../PROJECTS/) — project-specific material, including [Hatchlings](../PROJECTS/HATCHLINGS/).

These areas belong to the same repository but are not automatically subordinate to the Suno workshop. Use their own README or project documentation where available.

### 3.3 Source archives and research

- [CONVERSATIONS/](../CONVERSATIONS/) — raw conversation exports, derived notes, maps, and related artifacts.
- [EXTERNAL_MINING/](../EXTERNAL_MINING/) — externally discovered research, examples, ideas, and source-derived mining records.
- [corpus/](../corpus/) — curated hoppers and source collections, including prompt, lyric, structure, genre, sample, community, research, product, and other material.
- [ARCHIVE_ACCESS/](../ARCHIVE_ACCESS/) — repository access maps, search contract, and archive-navigation rules.

### 3.4 Tools, tests, and documentation

- [tools/](../tools/) — repository utilities and source-discovery tools.
- [tests/](../tests/) — tests for repository tools and workflows.
- [toolbox/](../toolbox/) — tool and source registries.
- [docs/](../docs/) — architecture, design seeds, source-mining methods, tool documentation, and operating concepts.
- [.github/](../.github/) — repository automation and workflow configuration.

## 4. Suno LLM Workshop document directory

The workshop's [Project Map](SUNO_LLM_WORKSHOP_v0.1/00_PROJECT_MAP.md) remains the detailed internal directory. This compact list makes the principal documents visible from the repository-wide index.

| Path | Function |
|---|---|
| [00_PROJECT_MAP.md](SUNO_LLM_WORKSHOP_v0.1/00_PROJECT_MAP.md) | Internal navigation |
| [01_ACTION_PLAN.md](SUNO_LLM_WORKSHOP_v0.1/01_ACTION_PLAN.md) | Current work queue; verify status before assuming completion |
| [02_WORKING_THEORY.md](SUNO_LLM_WORKSHOP_v0.1/02_WORKING_THEORY.md) | Confidence-qualified working theory |
| [03_TASTE_MODEL.md](SUNO_LLM_WORKSHOP_v0.1/03_TASTE_MODEL.md) | Aesthetic attractors and counterforces |
| [04_PROMPT_GRAMMAR.md](SUNO_LLM_WORKSHOP_v0.1/04_PROMPT_GRAMMAR.md) | Prompt notation and field-behavior concepts |
| [05_SONG_ARCHITECTURE.md](SUNO_LLM_WORKSHOP_v0.1/05_SONG_ARCHITECTURE.md) | Pre-prompt composition/rupture worksheet |
| [06_EXPERIMENT_LEDGER.csv](SUNO_LLM_WORKSHOP_v0.1/06_EXPERIMENT_LEDGER.csv) | Experiment and generation-run records |
| [07_MODEL_BEHAVIOR_REGISTRY.csv](SUNO_LLM_WORKSHOP_v0.1/07_MODEL_BEHAVIOR_REGISTRY.csv) | Model-behavior observations and hypotheses |
| [08_CASE_STUDY_INDEX.csv](SUNO_LLM_WORKSHOP_v0.1/08_CASE_STUDY_INDEX.csv) | Prompt/case genealogy and listening history |
| [09_SOURCE_POOLS.md](SUNO_LLM_WORKSHOP_v0.1/09_SOURCE_POOLS.md) | Source families and recombination material |
| [10_OPEN_QUESTIONS.md](SUNO_LLM_WORKSHOP_v0.1/10_OPEN_QUESTIONS.md) | Unresolved questions |
| [11_VOCALICS.md](SUNO_LLM_WORKSHOP_v0.1/11_VOCALICS.md) | Vocal-space exploration |
| [12_HSH_ARCHIVE_IMPORTS.md](SUNO_LLM_WORKSHOP_v0.1/12_HSH_ARCHIVE_IMPORTS.md) | Archive-derived music/Suno concepts and transferable methods |
| [13_OPERATING_PROTOCOL.md](SUNO_LLM_WORKSHOP_v0.1/13_OPERATING_PROTOCOL.md) | Working and evidence protocol |
| [14_ONBOARDING_AND_CONTINUITY.md](SUNO_LLM_WORKSHOP_v0.1/14_ONBOARDING_AND_CONTINUITY.md) | Cold-start and continuity guide |
| [experiments/](SUNO_LLM_WORKSHOP_v0.1/experiments/) | Experiment-specific material |
| [tools/](SUNO_LLM_WORKSHOP_v0.1/tools/) | Workshop-specific tools and their documentation |

## 5. Existing source-mining and hopper architecture

Use [Source Mining Architecture](../docs/SOURCE_MINING_ARCHITECTURE.md) for the intended intake flow and [External Mining README](../EXTERNAL_MINING/README.md) for the separate external quarry.

The corpus contains multiple distinct source families. Examples include:

- Prompt material: [Prompt_Hopper](../corpus/Prompt_Hopper/), [Prompt_Examples_Hopper](../corpus/Prompt_Examples_Hopper/), [Grab_Bag](../corpus/Grab_Bag/).
- Text and language: [Lyrics_Hopper](../corpus/Lyrics_Hopper/), [Writing_Voice](../corpus/Writing_Voice/).
- Musical organization: [Structure_Hopper](../corpus/Structure_Hopper/), [Genre_Hopper](../corpus/Genre_Hopper/).
- Audio and samples: [Sample_Hopper](../corpus/Sample_Hopper/), [Audio_Case_Hopper](../corpus/Audio_Case_Hopper/).
- External observations and references: [Community_Hopper](../corpus/Community_Hopper/), [Research_Hopper](../corpus/Research_Hopper/), [Product_Hopper](../corpus/Product_Hopper/), [Source_Hopper](../corpus/Source_Hopper/), [Tooling_Hopper](../corpus/Tooling_Hopper/).

The list above is a route map, not a claim that every named directory has been freshly audited in this pass. Follow each hopper's own README and inspect source artifacts before relying on contents.

## 6. Indexing layers — keep their jobs distinct

The repository benefits from several layers rather than one giant undifferentiated catalog:

1. **Repository index (this document):** where the major work areas and existing maps/indexes are, and which route to take.
2. **Project maps:** internal navigation within a particular workdesk or project.
3. **Source manifests and repository maps:** machine-readable source/route metadata.
4. **Hopper indexes and READMEs:** local organization of source collections.
5. **Case and experiment indexes:** identifiable prompt/result histories and experiments.
6. **Idea/concept trackers:** creative possibilities, methods, open questions, and conceptual relationships.
7. **Scratchpad:** provisional captures of source material, oddities, examples, and transformations that should remain available for exploration before formal classification or adoption.
8. **Raw source artifacts:** authoritative originals; indexes do not replace them.

A result in an index is a discovery lead, not proof that the underlying source was fully reviewed or that its contents support a particular claim.

## 7. Coverage, confidence, and known gaps

This is an initial centralization pass, not a complete recursive audit.

- The [Archive Access README](../ARCHIVE_ACCESS/README.md) records an earlier recursive Git tree scan of 862 entries, including directories, on 2026-11-18. That is a historical snapshot, not a current count.
- The [Repository Map](../ARCHIVE_ACCESS/REPOSITORY_MAP.yaml) and [Search Contract](../ARCHIVE_ACCESS/SEARCH_CONTRACT.yaml) already provide machine-readable navigation/search expectations.
- The workshop project map, conversation README, external mining README, corpus documentation, and specialist CSV indexes provide substantial local indexing.
- The [Creative Prompt Workbench Concepts Tracker](CREATIVE_PROMPT_WORKBENCH_CONCEPTS_TRACKER.md) has its own more detailed cross-reference for prompt-workbench ideas, prior brainstorming, and historical prompt collections.
- The [Workshop Scratchpad](WORKSHOP_SCRATCHPAD.md) is now the central provisional capture point for material encountered or transformed during ongoing work.

Not yet completed here:

- Fresh recursive inventory of every current repository path.
- Link validation for every path in this document and every nested index.
- Full inventory of all hopper-level README/index files.
- Reconciliation of source manifests, repository map, and actual repository tree.
- Duplicate/content-hash reconciliation.
- Confirmation that all described directories and tools remain present and active.

Do not interpret a missing entry here as evidence that a source does not exist. Use the live repository tree and search contract when completeness matters.

## 8. Maintenance notes

When adding or changing repository structure:

- Add major work areas and important navigation documents here.
- Update the relevant local project map or hopper README as well.
- Keep machine-readable maps/manifests synchronized when their scope changes.
- Prefer links and concise descriptions over copying entire documents.
- Record whether an item is verified, a discovery lead, or an unreviewed source.
- Preserve duplicates and historical versions unless a separate, explicit reconciliation establishes what they are; do not silently delete or collapse them.
- Keep privacy, licensing, and rights boundaries visible when linking or describing source collections.
- Put material encountered, extracted, compiled, structured, or transformed during work into the [Workshop Scratchpad](WORKSHOP_SCRATCHPAD.md) when it may have value as an example, test case, repair opportunity, or creative seed—even if it is broken or apparently irrelevant.

## 9. Initial index review log

- **2026-12-06:** Created this repository/workshop-level index after inspecting the root, workdesk, workshop, docs, archive-access, conversation, and external-mining directory listings and reading the principal existing navigation/index documents. Identified substantial pre-existing index-like material; this document centralizes the routes and explains their separate roles. Full recursive inventory and link validation remain open.
- **2026-12-07:** Added the central [Workshop Scratchpad](WORKSHOP_SCRATCHPAD.md) as a provisional holding area for source material, rough captures, malformed examples, and experimental transformations.


## 10. Initial musical coverage kit — 2026-12-07

The first practical set of artifacts for converting arbitrary prompt-box material into musically interpretable material is now present in the Suno workshop:

- [Musical Correspondence Inventory](SUNO_LLM_WORKSHOP_v0.1/15_MUSICAL_CORRESPONDENCE_INVENTORY.md) — basic musical objects, established musical relationships, and source structures available for correlation.
- [Input-to-Music Interpretation Menu](SUNO_LLM_WORKSHOP_v0.1/16_INPUT_TO_MUSIC_INTERPRETATION_MENU.md) — optional decoding conventions, including the `--ar 3:2` family.
- [Prompt-residue interpreter](SUNO_LLM_WORKSHOP_v0.1/tools/interpret_prompt_residue.py) — prototype that preserves input and prints multiple candidate musical readings.
- [Prompt-fodder statistics](SUNO_LLM_WORKSHOP_v0.1/tools/prompt_fodder_stats.py) — basic descriptive breakdown of text files, directories, or standard input.
- [Workshop tools README](SUNO_LLM_WORKSHOP_v0.1/tools/README.md) — usage notes.

**Working sequence:** establish this small coverage kit first; then begin pulling random strings from the different hoppers. Extend the correspondence inventory, interpretation menu, and scripts when actual hopper material presents an opportunity. This is an opportunistic build sequence, not a requirement to finish a comprehensive theory before sampling.

## 11. Pulling systems and first hopper sample — 2026-12-07

The first sentence-level sampler and pulling-lane design are now in the Suno workshop:

- [Pulling System Design](SUNO_LLM_WORKSHOP_v0.1/17_PULLING_SYSTEM_DESIGN.md) — total-random baseline, optional rhyme augmentation, always-available semantic/topical association, and a document-balanced random selection rule.
- [Sentence-level hopper sampler](SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py) — one sentence per hopper by default; supports repeated pulls, weighted document selection, reproducible seeds, source provenance, and a preference for distinct documents within a hopper.
- [Tools README](SUNO_LLM_WORKSHOP_v0.1/tools/README.md) — run instructions and controls.
- [Workshop Scratchpad, Entry 003](WORKSHOP_SCRATCHPAD.md) — preliminary pilot observations, source-family watchlist, and known extraction issues.

The first pilot is exploratory only. It is not a statistical sample, and the committed sampler still needs a full local execution test. The source families noted so far are leads for closer inspection, not a finalized index.