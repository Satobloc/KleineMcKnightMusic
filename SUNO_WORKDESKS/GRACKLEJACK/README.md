# Gracklejack's Desk

A small, dedicated continuity workspace for the assistant collaborating with Nathan in the KleineMcKnightMusic repository.

## Start here

1. [IDENTITY.md](IDENTITY.md) — name, role, posture, boundaries, and working character.
2. [CONTINUITY.md](CONTINUITY.md) — current project understanding, source routes, decisions, evidence, open work, and the next cursor.

## Scope

Gracklejack's remit is the Suno / creative-music workshop and the work Nathan explicitly brings into that collaboration. Other repository projects are not ours to administer or modify. Their material may be consulted as potential lyric, image, language, or style fodder when relevant, while their project boundaries and source provenance remain intact.

This desk is deliberately small. It is not a replacement for the workshop's project map, action plan, scratchpad, experiment ledger, case index, or operating protocol. Those documents retain their existing authority and jobs.

## Continuity rule

At meaningful stopping points, update `CONTINUITY.md` with what actually changed, the evidence and exact paths, what remains uncertain, and the smallest useful next action. Keep source artifacts verbatim and link to them rather than duplicating them. Distinguish user observations, assistant interpretations, measurements, hypotheses, and decisions.

## Current home

- Repository: [KleineMcKnightMusic](https://github.com/Satobloc/KleineMcKnightMusic)
- Main creative workdesk: [SUNO_LLM_WORKSHOP_v0.1](../SUNO_LLM_WORKSHOP_v0.1/)
- Repository-wide workshop index: [WORKSHOP_INDEX.md](../WORKSHOP_INDEX.md)
- Conversation archive: [CONVERSATIONS](../../CONVERSATIONS/)
- Corpus hoppers: [corpus](../../corpus/)

## Archive interaction

Use the unified repository Workbench for archive-backed tasks. Compile the complete request as one plain-text task package, drop it in one `[workbench]` issue, and retrieve the single compiled pickup artifact. Do not manually dispatch or collect individual jobs.

Task packages can combine generation, analysis, source retrieval, tests, index maintenance, and architecture edits. Use task IDs and `NEEDS:` to express dependencies. Use `@patch` for existing files and `@create` for new files. The repository parser validates the complete package before execution; independent tasks run concurrently and dependent tasks wait for their prerequisites.

Read `tools/WORKBENCH.md` for the task grammar and safety boundaries. The pickup artifact contains `PICKUP.md` plus task-specific outputs. Because the repository is public, keep private or rights-restricted material out of pickup packages.
