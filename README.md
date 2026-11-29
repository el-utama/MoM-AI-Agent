# MoM AI Agent

Unofficial local-first workflow: one creative prompt -> AI-authored plan -> editable MoveMatic project. The AI client is the creative director; Python handles measured layout and generation. No provider API or vision is required for a candidate.

English is the default for the agent and generated narrative, unless the user requests another language. The historical Indonesian example is retained as a regression fixture, not a language default. The AI agent owns creative decisions and review; the user verifies native playback and may express preferences.

## Choose your path

| Using MoM | Developing MoM |
| --- | --- |
| [User guide](docs/GETTING_STARTED.md) | [Developer guide](docs/DEVELOPMENT.md) |
| Clone, update, setup, writing, video and editing prompts | Architecture, tests, experiments, historical prompts and development handoff |

For daily content creation, follow the user guide. No development history or benchmark is required. For code changes and continuation, follow the developer guide and PROJECT_MEMORY.md.

## Current scope
Seven internal beats, preferably 65–75 planned seconds for monetization-oriented work (supported range 21–90; each beat 3–15 seconds or automatic content-aware timing), TikTok/crosspost 9:16, solid palettes, context-based measured font pairs, editable multi-color text, fade/word reveals and optional animated underline. Bounded numerical checks cover this compiler's subset only. Full animation geometry, automatic continuity verification, target Mac font availability and general native playback remain unverified. Native v0.2 playback and the v0.3 experimental circles' cross-scene continuity were confirmed by the user; typography and artistic quality still need improvement. Legacy mom.py is regression-only.


## Current artistic experiment
The standalone semantic exchange study has user-confirmed native playback. It is not integrated into the general compiler. See the developer guide for reproduction and limitations. The separate spatial choreography study also has user-reported native playback. Neither study is integrated into the general compiler; detailed aesthetics and arbitrary 3D behavior remain unverified. See the developer guide.

### Reusable character experiment
ORBIT is a native editable avatar rig and five-scene animation stress test, built entirely from shape/group layers. Generator and reproduction steps are in the developer guide. Not integrated into general production yet; native playback verification pending.

## Optional avatar library
[Ten native editable characters](assets/avatars/README.md) with six expression presets and a bounded seven-beat avatar-video adapter. Use or omit an avatar according to the user's preference and narrative. Source-controlled reusable rig construction, local MVM export. Structural tests passed; actual cast playback and visual quality still need native preview. See the user guide for production and the developer guide for tests.
