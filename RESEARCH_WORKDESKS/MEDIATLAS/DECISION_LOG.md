# Decision Log

## 2026-12-08 — Initial workspace structure

- **Decision:** Establish MediAtlas as a self-contained research workspace at `RESEARCH_WORKDESKS/MEDIATLAS/` within KMcKM.
- **Reason:** KMcKM can host adjacent experimental and research workspaces without making every project part of the music engine. A distinct research workdesk is clearer than placing MediAtlas in the legacy `PROJECTS/` area or mixing it into music-specific hoppers.
- **Scope:** New files are confined to this directory. No repository-wide rules, existing music directories, project workflows, or other project files are changed.
- **Interoperability:** Cross-pollination with music work is permitted when deliberately useful. MediAtlas records do not constrain creative work; creative outputs do not automatically establish factual research claims.
- **Method:** Use a flexible, exploratory model with visible evidence status and uncertainty. The four layers are organizing lenses, not a mandatory ontology.
- **Status:** Initial scaffold only. No substantive source corpus, country profile, automation, or data pipeline was created.

## 2026-12-08 — Implementation and code-reuse latitude

- **Decision:** MediAtlas may borrow, reproduce, adapt, or selectively reuse scripts and architectural patterns from other repositories, including the user's other repositories, and may develop its own project-specific tools and structures.
- **Reason:** Existing code may solve practical problems faster than rebuilding from scratch, while adaptation can remove assumptions or constraints that do not fit this project.
- **Conditions:** Inspect behavior, dependencies, provenance, applicable licenses/terms, and embedded assumptions before reuse. Preserve useful attribution. Do not import another project's governance, ontology, validation regime, or workflow by default.
- **Architecture:** Keep the initial structure light. Add or revise components in response to actual research and operational needs rather than anticipated complexity.
- **Boundary:** These permissions apply to MediAtlas. They do not impose MediAtlas conventions or limitations on other projects. Cross-pollination is welcome where useful.
