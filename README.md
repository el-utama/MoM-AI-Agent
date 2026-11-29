# MoM AI Agent 

**FROZEN (2026-11-29):** owner elected to move new motion-graphics production to Remotion. Preserve this repository and its verified MoveMatic baseline as a reference; no new feature development, synthetic experiments, routine resume-development work, or automatic migration of the MVM compiler. Only resume MoveMatic engineering on an explicit owner request for a concrete blocker. Existing projects remain usable. Native playback verified for E-026; professional artistic acceptance was not achieved. Remotion is a separate evaluation, not a proven replacement yet.

[Official MoveMatic reference and pinned bundle](docs/MOVEMATIC_REFERENCE.md) — included in the repository; no separate ZIP installation in current clones.

Unofficial local-first workflow: approved editorial/art-direction package -> deterministic compilation -> editable MoveMatic project. Default: [copy the external AI template](templates/EXTERNAL_EDITORIAL.md) into ChatGPT, Gemini or another capable AI; then [hand the result to the local agent](templates/LOCAL_PRODUCTION.md) or run `python produce.py PACKAGE.json NEW_JOB_DIR` directly. Local writing remains explicit opt-in. The AI client is the creative director; Python handles measured layout and generation. No provider API or vision is required for a candidate.

English is the default for the agent and generated narrative, unless the user requests another language. The historical Indonesian example is retained as a regression fixture, not a language default. The AI agent owns creative decisions and review; the user verifies native playback and may express preferences.

## Start here — choose the AI agent's role

| Using MoM | Developing MoM |
| --- | --- |
| [User guide](docs/GETTING_STARTED.md) | [Developer guide](docs/DEVELOPMENT.md) |
| Clone, update, setup, writing, video and editing prompts | Architecture, tests, experiments, historical prompts and development handoff |

Open the repository in your AI client and say: **Read AGENTS.md and help me get started.** If your goal is not specified, the agent should offer Production (1) or Developer (2) before doing other work. You can also state a concrete goal immediately; the agent routes it without another question.

- Production: "Build my approved package at [path] into a native MVM." Read only production resources; no source changes or regression suite.
- Developer: **"Resume development"** (or **"Lanjutkan pengembangan"**). Runs the [saved development handoff](docs/DEVELOPMENT.md#3-continue-development-in-a-fresh-ai-session), including testing and submission for review when running in the local AI lane. For a specific task, state it instead; release operations require authorization.

No need to copy a long prompt or retain an old AI chat. On a new client, make sure it reads AGENTS.md from the current checkout; then use the short continuation command. If it does not automatically load project rules, say `Read AGENTS.md. Resume development.`

These are workflow roles, not separate accounts or permission systems. A client that does not automatically load AGENTS.md should be told to read it explicitly. Avatar use remains optional; avatar development is paused.

## Local AI development and validation

Local AI developer checkout: `local-ai/development`. Production checkout: reviewed `main`. Local agents submit PRs and stop; the independent validator checks the exact submitted revision. In a validator session, say **Validate local AI** / **Validasi AI lokal**. See the [branch and validation workflow](docs/DEVELOPMENT.md#local-ai-submission-and-independent-validation). If GitHub API is unavailable on the local client, push once and report the SHA. The validator publishes exact-head findings in the separate read-only `validator/handoff` branch; use **Resume revision** / **Lanjutkan revisi** after a review (see [Git-only handoff](docs/DEVELOPMENT.md#git-only-validator-handoff-no-github-api-required-on-developer)). A merge commit preserves the long-lived submission branch; no auto-merge or direct main pushes from local AI.

## Hermes Agent

[Complete Hermes handbook](docs/HERMES.md): installation, providers, separate Production/Developer profiles and workspaces, short session commands, local outputs, research handoff, benchmark isolation, recovery and troubleshooting. No Hermes-specific runtime dependency is required by MoM. Optional [Hermes SOUL.md templates and Windows installer](docs/HERMES.md#41-install-the-role-specific-soulmd-optional-recommended-for-dedicated-profiles) provide role identities without duplicating repository policy.

## Experiment accountability

[Canonical experiment register](docs/EXPERIMENTS.md) · [Record template](templates/EXPERIMENT_RECORD.md). Every experiment, including failures and rejected native exports, must be documented before developer handoff. The current E-024 checkpoint verifies all-word architecture, not artistic acceptance. Developers review relevant prior evidence before trying a new approach; ordinary production stays lightweight.

## Final typography excerpt (E-026)

Run `python typography_study.py .local/output/typography-final` for a 14-second native excerpt using the actual production compiler. New packages use `word_layers:true` and `word_layout:"editorial"` (ordered reveals, compact spacing, line alignment and animated underline). Legacy packages remain reproducible. Native excerpt playback verified from the user's export; remaining composition limitations are documented in [E-026](docs/EXPERIMENTS.md#e-026--targeted-typography-closeout). Technical engine baseline frozen; this excerpt is not an artistically accepted reference.

## Independent word choreography

Every new external template uses `word_layers:true`: one native editable text layer per word, sparse per-word role, color, highlight, motion and timing overrides, measured safe motion slots and strict copy read-back. Older packages remain reproducible. Run `python produce.py examples/word_choreography_package.json .local/output/word-study` for the same 68-second script as the previous export. Native visual acceptance is still required.

## Motion study after native feedback

The previous native export was rejected for small typography and static composition. Run `python produce.py examples/motion_study_package.json .local/output/motion-study` for the same script with larger type, animated gradient angle, sustained drift and selective native drawOn. Compare actual export before considering this visually accepted. No external AI calls.

## Visual design demonstration

[Visual design package](examples/visual_design_package.json) is an authored native-format design study: background gradients, inline marker highlights, contrasting hierarchy, glyph gradients and a semantic lamp motif. Compile with `python produce.py examples/visual_design_package.json .local/output/visual-design-check`. [Motion art direction](knowledge/design/motion-art-direction.md) teaches the external and visual-only agents how to construct compositions; native visual acceptance remains separate.

## Production-ready baseline

Run `python produce.py examples/external_package.json .local/output/release-check` for a complete offline smoke job using the pinned engine. Open the resulting video.mvm in MoveMatic to confirm real playback, typography and visual quality before publishing. Optional verified artwork match cuts connect selected scenes; full shared-layer choreography remains outside the supported scope. This is a technical smoke baseline, not an artistically accepted template. See E-022–024 in the experiment register for later rejected visual candidates.

## Current scope
Seven internal beats, preferably 65–75 planned seconds for monetization-oriented work (supported range 21–90; each beat 3–15 seconds or automatic content-aware timing), TikTok/crosspost 9:16, solid/gradient palettes, context-based measured font pairs, native marker/inline and glyph-gradient emphasis, editable semantic typography with hero/display/body hierarchy, focus/stack layouts, phrase-level cut/fade/word/rise/sweep/scale motion and focus-only per-phrase composition, optional narrative-linked native rectangle/ellipse artwork with bounded translation/scale/opacity, and approved-script read-back. Legacy V1 retains animated underlines and avatar support. Bounded numerical checks cover this compiler's subset only. Full animation geometry, automatic continuity verification, target Mac font availability and general native playback remain unverified. Native v0.2 playback and the v0.3 experimental circles' cross-scene continuity were confirmed by the user; typography and artistic quality still need improvement. Legacy mom.py is regression-only.


## Current artistic experiment
The standalone semantic exchange study has user-confirmed native playback. It is not integrated into the general compiler. See the developer guide for reproduction and limitations. The separate spatial choreography study also has user-reported native playback. Neither study is integrated into the general compiler; detailed aesthetics and arbitrary 3D behavior remain unverified. See the developer guide.

### Reusable character experiment
ORBIT is a native editable avatar rig and five-scene animation stress test, built entirely from shape/group layers. Generator and reproduction steps are in the developer guide. Not integrated into general production yet; native playback verification pending.

## Optional avatar library
[Ten native editable characters](assets/avatars/README.md) with six expression presets and a bounded seven-beat avatar-video adapter. Use or omit an avatar according to the user's preference and narrative. Source-controlled reusable rig construction, local MVM export. Structural tests passed; actual cast playback and visual quality still need native preview. See the user guide for production and the developer guide for tests.
