# KleineMcKnightMusic

A modular composition and music-systems workshop.

The project brings together formal musical modeling, musical knowledge, generative systems, audio processing, execution backends, and controlled creative experiments. It is not limited to one generator or one production workflow.

## Working principles

- Calculate musical structure in our own tools where exactness matters.
- Translate formal structures into perceptual language when prompting generative systems.
- Keep source observations, hypotheses, and interpretations distinct.
- Preserve original prompts and source artifacts verbatim.
- Record tool versions, settings, dependencies, licenses, and verification status.
- Treat examples and prototypes as untrusted until tested.
- Keep private lyrics, conversations, and rights-restricted material out of this public repository.

## Start here

- [TASKHEAD — Core Grammar & Reserved Sets](TASKHEAD.md): shared workflow grammar for intent, followthrough, continuity, cursors, checkpoints, pointers, and reusable notation.

- [Toolbox inventory](docs/TOOLBOX.md)
- [Toolbox registry](toolbox/registry.yaml)
- [Source manifest](toolbox/source_manifest.yaml)
- [Adoption and verification criteria](docs/TOOLBOX_METHOD.md)

## Architecture

The workshop has three connected planes:

1. **Music engine:** timing, rhythm, harmony, melody, prosody, arrangement, and formal composition.
2. **Musical knowledge:** genres, traditions, instruments, techniques, terminology, and perceptual descriptions.
3. **Experimental system:** prompts, model/version/settings, generated outputs, evaluation, and reproducibility.

A shared MusicBlueprint will eventually connect these planes to multiple backends, including Sonic Pi, MIDI/symbolic music, audio analysis, and generative services.

## Secondary creative-systems workspace

- [Well, Fuck. — Stochastic Speleological Civilization Simulator](SIMULATION_WORKDESKS/WELL_FUCK/README.md): a separate experimental project exploring emergent cavern environments, settlements, language, and culture. It uses this repository as a creative-systems home without changing the scope or authority of the music workshop.

## Status

This repository is being initialized as a public-facing project. The toolbox inventory is an initial, evidence-tagged catalog, not an endorsement of every listed tool or a claim that all integrations are implemented.
