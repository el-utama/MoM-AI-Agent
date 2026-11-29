# User guide — getting started and production
For content creators, not developers. Read only the section needed for your task. English is the project and generated-content default; explicitly request another language as needed.

## 0. Select Production
Start the AI client in the repository and say "Read AGENTS.md and help me get started." If no concrete task is given, choose **1 — Production** when offered. If you already have a writing, video or editing task, state it directly; the agent should not ask for the role again. Production does not read project history or benchmark protocols, modify tracked source, run the regression suite, or publish to your accounts. For writing only it reads the Fast Editorial skill without MoveMatic setup. To change MoM itself, explicitly switch to Developer.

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
If OpenCode is installed, run `opencode` from the repository root and select your available model. For Origami or Hermes, set this repository as the working directory using your installed client. Explicitly tell the client to read AGENTS.md if it does not load it automatically; you may name the skill for a direct task. Specific client versions/discovery behavior are unverified. User-tested writing model: MiniMax-M3.1-Flash in OpenCode. Nemotron/MiMo remain unbenchmarked.

### Hermes Agent — recommended setup

Use the local terminal backend on the machine holding the repository. Start from its root; Hermes discovers project context from the working directory. Check that no local `.hermes.md`, `HERMES.md` or `AGENTS.override.md` overrides the project's instructions. Do not start MoM with rules ignored. Use the existing model/provider that you have configured; no specific premium model is required.

For occasional use, start `hermes chat` in the repository and choose Production or Developer when the goal is ambiguous. For regular use, two separate Hermes profiles and two independent checkouts are recommended (create each only once):

```sh
hermes profile create mom-production
hermes profile create mom-developer
hermes profile list
cd ~/Documents
# Keep the existing MoM-AI-Agent clone for production.
git clone https://github.com/el-utama/MoM-AI-Agent.git MoM-AI-Agent-dev
```

Configure the model for each profile if needed with `hermes -p mom-production model` and `hermes -p mom-developer model`. Do not clone an existing Hermes profile's learned memory just to create the two roles. Check the startup profile and working directory before proceeding. If using a remote backend or messaging gateway, set the correct workspace in that profile's `terminal.cwd` instead of assuming the local Mac path is available.

Production terminal:
```sh
cd ~/Documents/MoM-AI-Agent
git status --short
git pull --ff-only
hermes -p mom-production chat
```

First prompt: "Act as Production for MoM. Read AGENTS.md. Use the Fast Editorial skill for writing. Save new deliverables under .local/output/; do not change the repository or your persistent skills from routine jobs."

For Developer setup and controlled use of production evidence, see [DEVELOPMENT.md](DEVELOPMENT.md#hermes-developer-workspace-and-production-evidence). Profiles separate Hermes state, not filesystem privileges. Do not run two concurrent agents using the same Hermes profile or working tree. Restart sessions after Git updates. Avoid stale imported copies of MoM skills: the current checkout is the canonical source.

Hermes can learn across sessions. To review proposed memory and skill changes rather than allowing automatic writes, set `memory.write_approval: true` and `skills.write_approval: true` in each profile configuration where supported. These gates cover the corresponding Hermes tools, not arbitrary file writes; do not store unpublished scripts, analytics or credentials in persistent memory. For details see [Hermes context files](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files), [profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles), and [configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration). Commands follow the official documentation; actual Hermes client/model behavior has not been tested here.

### Where production files go

Create one fresh job directory under `.local/output/`. For example:
```text
.local/output/2026-11-29-rest/
  script.md
  publishing.md
  plan.json
  video.mvm
  video.mp4
  qa.json
  feedback.md
```
Only create files relevant to the task; writing-only work does not need a plan, MVM, MP4 or native QA. Export native MP4 into the same job directory if desired. `.local/` is already gitignored, so these files do not appear in ordinary Git status when untracked. Do not place generated copy, logs or MP4 files in the repository root; do not force-add ignored files. Keep backups separately; Git does not back up ignored content. See `git status --short` after production. Existing tracked files remain tracked even when ignored.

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
Use actual archive path. If installed already, only run preflight. If hashes mismatch, stop and investigate; upstream updates may require reviewing and updating pins. Never bypass the hashes or overwrite the local bundle. Install MoveMatic itself for native playback/export. For developer tests, see [the development guide](DEVELOPMENT.md). Do not run the regression suite for everyday writing.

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
Current general compiler: measured typography, solid colors, semantic emphasis, fade/word reveals, optional underline. Advanced choreography is still experimental and is not part of the general production compiler. Do not invent unsupported plan fields or claim a polished arbitrary video engine. Open .mvm in MoveMatic, verify playback then export MP4. Native playback and aesthetics are not established by lint.
Choose a new output folder for each project. For everyday work, use the production prompts above; never ask the AI to change engine code or run benchmark diagnostics unless you intend to develop MoM.

## 7. Edit an existing video
```text
Follow AGENTS.md and skills/movematic-edit/SKILL.md.
Edit [PATH TO MVM] to [REQUESTED CHANGE].
Preserve approved writing, timing, and unrelated layers. Write a new .mvm, never overwrite the source. Run required validation and report what still needs native preview.
```

## 8. Where to go next
- For writing only, use section 4.
- For a new complete video package, use sections 5–6.
- For editing, use section 7.
- For engineering, historical tests, benchmark prompts and continuing development, switch to [DEVELOPMENT.md](DEVELOPMENT.md). Do not load that guide or PROJECT_MEMORY.md into routine content sessions.

## 9. Optional avatars
MoM may ask whether you want a character, no character, or want it to decide. You can specify this directly in your full video prompt to avoid another question. Choose from [the avatar catalog](../assets/avatars/catalog.json): ORBIT, Mika, Leo, Nia, Kai, Sora, Momo, Pip, Fenn or Boo. The agent selects expressions to support the narrative and keeps text readable. Example addition to the production prompt: "Use Mika, with expression changes synchronized to meaningful typography reveals. Keep the character secondary to the words." Or simply "No avatar." Run `python3 director.py build PLAN NEW.mvm`. Include an avatar object in the plan to build with a character, or omit that field for a text-only video. This is a bounded native-layer capability; no generated images or lip sync, and actual native playback still needs checking. Export a reusable editable character locally with `python3 cast.py .local/output/mika.mvm --character mika` after creating the output folder. Use a fresh filename.
