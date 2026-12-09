# MediAtlas Workspace Map

This map describes the current project workspace. It is deliberately small and can evolve as the work reveals what it needs.

## Main areas

| Path | Purpose |
|---|---|
| `README.md` | Project purpose, design philosophy, and overall plan |
| `RESEARCH_METHOD.md` | General research and inference practices |
| `MULTILINGUAL_RESEARCH.md` | Directed and discovery-oriented multilingual work |
| `RECORD_MODEL.md` | Provisional record types and relationships |
| `RESEARCH_QUESTIONS.md` | Questions under investigation and their status |
| `ACTIVE_TRAY.md` | The current bounded operation and its immediate context |
| `WORK_QUEUE.md` | Candidate tasks, priorities, and deferred work |
| `DECISION_LOG.md` | Decisions, changes, and rationale |
| `OPERATION_LOG.md` | Completed operations and receipts |
| `sources/README.md` | Source intake and source-record guidance |
| `environments/README.md` | Profiles of media environments and communities |
| `pathways/README.md` | Connections, barriers, and circulation routes |
| `traffic/README.md` | Concrete cases of information or cultural material in motion |
| `field_notes/README.md` | Exploratory observations, leads, and unresolved questions |
| `templates/` | Optional starting formats for recurring record types |

## Suggested record families

- **Source records:** where an item came from, what it says, language, author/publisher, date, access date, and rights/access notes.
- **Environment profiles:** a working description of a media environment, its communities, institutions, vectors, internal diversity, and uncertainties.
- **Pathway records:** a hypothesized or evidenced connection between environments, including mechanisms and barriers.
- **Traffic/circulation cases:** a concrete item or phenomenon, its observed origin and destinations, transformations, and evidence for each step.
- **Field notes:** exploratory material that is not yet ready to be treated as a structured finding.
- **Process records:** what a research operation did, its inputs, outputs, search languages, and limitations.

A record can link to other records by stable IDs. Do not force an observation into a record type that does not fit.

## Data handling

Keep original source artifacts separate from our summaries and interpretations. Prefer durable links and bibliographic metadata over copying entire third-party works. Where a source file can lawfully be stored, preserve its original form and record its provenance. Keep derived notes linked to the source records they rely on.

The initial workspace uses Markdown and CSV for human-readable records. Structured formats or databases can be introduced later if actual scale or analysis needs justify them.

## Continuity and retrieval

The repository is an external working memory and continuity environment, not just a document archive or a conventional task list.

- Start at the project entry point and active tray, then follow links to the context needed for the current question.
- Link questions, source records, environment profiles, pathways, circulation cases, decisions, and deferred tasks when they materially depend on one another.
- Record enough provenance and operation history that a future session can understand what was done, what was found, and what remains unresolved.
- When resuming work, inspect the current state and relevant linked context rather than assuming that an old status is still current.
- When a recurring retrieval or coordination problem appears, add the smallest useful index, link, record, or script that solves it.
- Make dormant and stale work discoverable without forcing it to remain active.

Folders provide organization; indexes provide orientation; links provide continuity; status records show workflow state; history makes work recoverable. These mechanisms should remain lightweight enough that maintaining them does not become a separate project.

## Tools and implementation

There is no requirement to keep all tooling inside this directory or to use only newly written code. When useful, inspect scripts and patterns in other repositories, reproduce or adapt selected parts, and build MediAtlas-specific utilities. Before reusing code, understand its dependencies, license, inputs, outputs, and embedded assumptions. Reuse the useful mechanism without automatically importing the source project's boundaries or governance. Keep project-specific tooling here when that makes it easier to understand and maintain; shared tools may be used when they genuinely serve multiple projects and do not impose MediAtlas rules on them.

Do not create a tools directory, framework, or automation simply to make the scaffold look complete. Add infrastructure in response to concrete research or operational needs.

## Scope boundary

All conventions in this directory apply to MediAtlas only. Nothing here changes the meaning, permissions, creative latitude, or operating practices of other KMcKM projects.
