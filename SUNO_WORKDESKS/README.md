# DON'T RUN CODE IN THE CONVERSATION UNLESS IT'S NECESSARY FOR BUILDING NEW ARCHIVE INFRASTRUCTURE. LET THE CODE RUN IN THE ARCHIVE; IF YOU DON'T KNOW HOW TO DO THAT, READ THE READMES.

# Suno Workdesks

This directory contains the Suno-focused music workspaces and their supporting tools. It is a navigation surface, not a separate authority layer.

## Active workshop

- [Suno LLM Workshop v0.1](SUNO_LLM_WORKSHOP_v0.1/README.md) — current workshop entry point.
- [Music workdesk onboarding and continuity](SUNO_LLM_WORKSHOP_v0.1/14_ONBOARDING_AND_CONTINUITY.md) — cold-start reading order, evidence practices, workflow orientation, and handoff.
- [Action plan](SUNO_LLM_WORKSHOP_v0.1/01_ACTION_PLAN.md) — planned and active work; verify status against actual artifacts.
- [Tools README](SUNO_LLM_WORKSHOP_v0.1/tools/README.md) — executable tools, compiler behavior, and repository execution route.

## Assistant continuity desk

- [Gracklejack's Desk](GRACKLEJACK/README.md) — assistant identity, scope boundaries, and compact continuity handoff. This supplements rather than replaces the workshop's existing maps, ledgers, and operating protocol.

## Execution

For Lyrics/Styles generation and all other repository-backed tasks, use the unified two-touch Workbench documented in the [repository README](../README.md#2a-run-repository-work-through-the-unified-workbench) and [`tools/WORKBENCH.md`](../tools/WORKBENCH.md). Drop one plain-text task package in one `[workbench]` issue; retrieve the single compiled pickup artifact. The package parser supports generation, analysis, document retrieval, tests, index maintenance, and architecture edits, with task dependencies. Generated outputs are returned in the pickup package, not committed to corpus source directories.

## Scope boundary

The music workdesk adapts general operational practices such as source-first navigation, bounded execution, provenance, artifact collection, and continuity. It does not inherit HsH's subject-matter authority, physics-specific controls, worker/scheduler machinery, or multi-repository control plane.
