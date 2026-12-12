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

For the Lyrics/Styles random hopper compiler, use the issue-driven Workbench command documented in the [repository README](../README.md#2a-run-the-lyricsstyles-compiler-through-the-workbench). The workflow runs against an exact repository revision, validates bounded inputs, uses all immediate corpus hoppers except the explicitly marked `NO-PULL_REF_HOPPER` by default, writes generated output to an isolated runner directory, displays the two fields in job logs, and uploads the output plus provenance manifest. That hopper can be opted into explicitly. Generated pulls are not committed to source directories.

## Scope boundary

The music workdesk adapts general operational practices such as source-first navigation, bounded execution, provenance, artifact collection, and continuity. It does not inherit HsH's subject-matter authority, physics-specific controls, worker/scheduler machinery, or multi-repository control plane.
