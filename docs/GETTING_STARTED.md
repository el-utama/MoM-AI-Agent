# Getting started and prompt cookbook
Human-facing operating guide; do not load this entire file into every production session. English is the project and generated-content default; explicitly request another language as needed.

## 1. First download (clone once)
On a Mac with Git, Python 3.10+ and your chosen AI client installed:
```sh
cd ~/Documents
git clone https://github.com/el-utama/MoM-AI-Agent.git
cd MoM-AI-Agent
git status
python3 --version
```
If already cloned, use your actual checkout instead. No model or provider is installed by cloning.

## 2. Update an existing checkout
```sh
cd ~/Documents/MoM-AI-Agent
git status --short
git pull --ff-only
git log -1 --oneline
```
Preserve local changes; resolve conflicts deliberately. Never force/reset to update. Start a fresh AI session after updating so outdated instructions do not remain in context.

## 3. Open your AI client
If OpenCode is installed, run `opencode` from the repository root and select your available model. For Origami or Hermes, set this repository as the working directory using your installed client. Explicitly name the skill in the prompt; automatic discovery is not required. Specific client versions/discovery behavior are unverified. User-tested writing model: MiniMax-M3.1-Flash in OpenCode. Nemotron/MiMo remain unbenchmarked.

## 4. Daily writing only (Fast default)
No MoveMatic setup needed. Recommended reusable prompt:
```text
Follow skills/mom-fast-editorial/SKILL.md.
Create an English editorial script about [TOPIC].
Include a strong hook, substantive storytelling, title, meaningful caption, and optional pinned comment.
Target 65–75 seconds for monetization-oriented work, with an opening that develops immediately.
Writing only. No video generation, repository modifications, subagents, benchmark reports, or unnecessary file reads.
```
Replace topic/language/duration as appropriate. Verify factual claims. Fast is default, not a speed or quality guarantee.

## 5. One-time video setup
Download the official pinned skill archive (source in knowledge/SOURCES.md):
https://bendansby.com/apps/movematic/movematic-skill.zip

If saved in Downloads with this filename:
```sh
python3 director.py install "$HOME/Downloads/movematic-skill.zip"
python3 director.py preflight
```
Use actual archive path. If installed already, only run preflight. If hashes mismatch, stop and investigate; upstream updates may require reviewing and updating pins. Never bypass the hashes or overwrite the local bundle. Install MoveMatic itself for native playback/export. Optional initial/development tests: `python3 -m unittest discover -s tests`. Report skipped integration tests when bundle absent; do not run the suite for everyday writing.

## 6. Full content package
Recommended production prompt:
```text
Follow AGENTS.md and skills/mom-director/SKILL.md.
Create a complete English vertical video about [TOPIC] for [PLATFORM].
Use Fast Editorial Mode first. Target 65–75 seconds for monetization-oriented work, with a short hook, meaningful storytelling, variable timing and stable reading positions. Choose elegant minimalism and purposeful motion within verified native capabilities.
Deliver an editable .mvm, final script, publishing.md (title, meaningful caption, optional cover copy, keywords/hashtags and pinned comment), and concise QA report.
Save to a fresh folder under .local/output/. Do not modify source code, publish anything, fabricate facts or guarantee monetization.
Run required native-format validation and distinguish unverified playback and artistic limitations.
```
Current general compiler: measured typography, solid colors, semantic emphasis, fade/word reveals, optional underline. Isolated semantic exchange is not integrated; native spatial choreography is pending. Do not invent unsupported plan fields or claim a polished arbitrary video engine. Open .mvm in MoveMatic, verify playback then export MP4. Native playback and aesthetics are not established by lint.
Deterministic smoke test:
```sh
mkdir -p .local/output
python3 director.py build examples/editorial_long.json .local/output/editorial_long.mvm
```
Choose fresh filenames; overwrite is rejected.

## 7. Continue development in a fresh AI session
Only for engineering, not daily content:
```text
Read AGENTS.md, PROJECT_MEMORY.md, README.md and the relevant source/test files.
Continue MoM from the latest verified state, not from scratch.
Identify the implemented capabilities, native user feedback, experimental features and the next smallest useful task.
Keep Fast Editorial Mode default. Preserve MoveMatic-only, local-first, no mandatory premium API or vision, readable typography, elegant minimalism, transformative typography and spatial choreography as the preferred artistic direction, and revenue-oriented complete content packaging.
Implement and test one bounded improvement. Preserve approved work; don't repeat rejected designs or invent validation. Record verified results and limitations in PROJECT_MEMORY.md.
Do not commit or push unless explicitly asked.
```
Checkpoint at guide creation: semantic exchange study works in user's MoveMatic playback; next investigate native spatial choreography independently, then integrate proven techniques. Read the latest project memory rather than treating this checkpoint as perpetual.

## 8. Reproduce the semantic exchange study
After native setup:
```sh
mkdir -p .local/output
python3 choreography.py examples/semantic_exchange.json .local/output/semantic_exchange.mvm
```
12-second isolated typography study. User reports it works in MoveMatic. No claim of detailed easing/aesthetic acceptance or general full-length integration.

## 9. Historical test prompts
These are verbatim prompts previously provided in conversation, not a verified record of every character the user actually submitted.

### Enhanced standard (initial long version)
```text
Read AGENTS.md and benchmarks/editorial/README.md.

Run the enhanced editorial benchmark for case 1 using the standard workflow.

Produce the strongest possible hook, narrative, title, and meaningful caption. Critique and revise your writing before delivery.

Save the benchmark JSON locally and validate it using editorial_check.py.

Do not generate a video yet. Do not modify repository source files. Do not invent research, performance metrics, or audience reactions.
```

### Enhanced standard (after first clone guidance)
```text
Read AGENTS.md and benchmarks/editorial/README.md.

Run the enhanced editorial benchmark for case 1 using the standard workflow.

Focus on hook quality, narrative depth, originality, and meaningful captions.

Validate the result using editorial_check.py. Do not generate a video or modify repository source files yet.
```
Reported MiniMax-M3.1-Flash result: 190 words, 72.5s, structural pass, reviewer noted depth/progression/caption overlap. User reported >10 minutes; previous session audit reported 13m28s overall (not reverified here). No baseline.

### Fast retest after commit 81a2069
```text
Follow skills/mom-fast-editorial/SKILL.md.

Create an English editorial script about why hard work doesn't guarantee wealth.

Include a powerful hook, substantive storytelling, a title, meaningful caption, and optional pinned comment.

Target 65–75 seconds.

Writing only. No video generation, repository modifications, subagents, benchmark reports, or unnecessary file reads.
```
Same model, user-reported 20 seconds; more cohesive multiplier metaphor and complementary caption. Output was prose rather than validated benchmark JSON. This is an encouraging practical result, not a controlled speed or model comparison; duration/layout still required production validation. Do not infer audience retention or revenue. Full benchmark protocol: benchmarks/editorial/README.md.

## 10. Documentation map and maintenance
- AGENTS.md: mandatory operating rules and constraints.
- PROJECT_MEMORY.md: chronological decisions, verified results, limitations and next development priority (load for development only).
- skills/mom-fast-editorial/SKILL.md: default writing and publishing workflow.
- skills/mom-director/SKILL.md: video production workflow.
- benchmarks/editorial/README.md: opt-in controlled writing evaluation.
- This guide: first clone, update, setup and reusable/historical prompts.

Record new reproducible commands, important prompts, evidence and user feedback when they change the workflow. Label historical versus current instructions, reported versus verified results, and experiments versus implemented capabilities. Keep routine prompts compact. Do not commit private logs, scripts, analytics, generated MVMs or upstream archives. This guide is a curated operational record, not a full transcript.
