# MoM AI Agent

Unofficial local-first workflow: one creative prompt -> AI-authored plan -> editable MoveMatic project. The AI client is the creative director; Python handles measured layout and generation. No provider API or vision is required for a candidate.

English is the default for the agent and generated narrative, unless the user requests another language. The historical Indonesian example is retained as a regression fixture, not a language default. The AI agent owns creative decisions and review; the user verifies native playback and may express preferences.

## Start here
[Getting started and prompt cookbook](docs/GETTING_STARTED.md): first clone, updates, AI-client setup, daily writing, full video prompts, development handoff and exact historical benchmark prompts.

## Setup
Use Python 3.10+ and the official MoveMatic skill ZIP supplied by the developer. The pinned bundle is installed locally and not redistributed.

```sh
python3 director.py install /path/to/movematic.zip
python3 director.py preflight
python3 -m unittest discover -s tests
```

## Create a project
Give a capable coding agent the repository and a natural-language video prompt; ask it to follow skills/mom-director/SKILL.md. It writes a creative plan and calls the compiler. Example without AI:

```sh
python3 director.py build examples/relationship.json relationship.mvm
```

For an English automatic-timing example, run `python3 director.py build examples/editorial_timing.json editorial.mvm`. The report includes each beat duration and runtime classification. For a longer English sample, run `python3 director.py build examples/editorial_long.json editorial_long.mvm`. Runtime above 75 seconds must be justified by the writing; never pad for eligibility.

Open the new .mvm in MoveMatic, preview, then export MP4. The CLI does not itself call an LLM or render MP4. Use a new output filename. See docs/CREATIVE_PLAN.md for the plan contract.

## Current scope
Seven internal beats, preferably 65–75 planned seconds for monetization-oriented work (supported range 21–90; each beat 3–15 seconds or automatic content-aware timing), TikTok/crosspost 9:16, solid palettes, context-based measured font pairs, editable multi-color text, fade/word reveals and optional animated underline. Bounded numerical checks cover this compiler's subset only. Full animation geometry, automatic continuity verification, target Mac font availability and general native playback remain unverified. Native v0.2 playback and the v0.3 experimental circles' cross-scene continuity were confirmed by the user; typography and artistic quality still need improvement. Legacy mom.py is regression-only.

Read AGENTS.md and PROJECT_MEMORY.md for rules and evidence.

## Fast writing (default)
For a writing-only request, point the agent to `skills/mom-fast-editorial/SKILL.md`. It delivers script and publishing copy in one focused workflow, without engine setup, reviewer subagents or benchmark reports. For a video, the director uses the same fast guide first and still performs native-format checks. Detailed modes and benchmarking are opt-in. No guarantee of a particular generation time.

## Free-model editorial testing
See [the editorial benchmark](benchmarks/editorial/README.md) for a local A/B protocol, held-out briefs and `python3 editorial_check.py draft.json`. This checks structure, not creativity. No provider calls are made. Exact free-model compatibility is not yet measured.

## Experimental motion studies
Run `python3 choreography.py examples/semantic_exchange.json semantic_exchange.mvm` after installing the pinned bundle. This standalone 12-second native study tests word exchange with stationary reading holds and conservative swept-box collision checks. It is not a generic full-length motion compiler. User reports this study works in native MoveMatic playback; detailed easing and aesthetics remain unverified. Do not force this motif onto unrelated narratives.
