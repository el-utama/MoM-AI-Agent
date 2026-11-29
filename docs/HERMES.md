# Hermes Agent with MoM — installation, operation and recovery

Last documentation review: 2026-11-29. This guide is for people operating MoM with Hermes Agent (Nous Research), not a file for routine agents to load. Commands were checked against the upstream documentation listed at the end; Hermes itself was not executed in the MoM verification environment. Check your installed version and command help if your CLI differs. The examples are macOS/Linux POSIX shell commands; paths are examples. MoveMatic native playback/export still happens in MoveMatic on a supported machine.

## 1. Choose an operating mode

| Setup | Suitable for | Tradeoff |
| --- | --- | --- |
| One profile, one clone | Trying MoM or sequential work | Explicitly switch roles and start fresh sessions; same memory and branch |
| Two profiles, two clones (recommended) | Regular production plus development | Separate Hermes state and Git working trees; independent updates and local data |
| Additional temporary benchmark profile | Controlled model evaluation | No production/developer history; extra configuration; delete only after retaining required evidence |

A Hermes profile is not a security sandbox. Two profiles can still access each other's files and OS-level Git credentials using the local backend. A different checkout prevents routine branch conflicts but does not revoke access. Use a separate OS identity or a correctly restricted sandbox if enforced separation is necessary. MoM does not require a remote server, messaging gateway, computer-use tool or browser automation.

## 2. Install and verify Hermes

If already installed, skip the installer. Check the host tools:

```sh
uname -m
git --version
python3 --version
command -v hermes
hermes --version
```

MoM uses Python 3.10 or newer; Hermes has its own runtime and dependencies. If Git/Python are missing, install them using the operating system's normal trusted package manager. Follow the [official Hermes installation instructions](https://hermes-agent.nousresearch.com/docs/getting-started/installation) for your platform. On macOS/Linux, the upstream installer is:

```sh
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

This executes the upstream installation script. Review it first if required by your security policy. Open a new terminal after installation so PATH changes take effect. Intel Mac users should use the CLI/source installation route rather than assuming the Apple Silicon desktop bundle works. Check the [platform matrix](https://hermes-agent.nousresearch.com/docs/getting-started/platform-support) for OS-specific support. Windows/WSL users should adapt the shell and paths; a remote or Linux environment does not replace native MoveMatic preview/export.

```sh
hermes --version
hermes doctor
hermes model
```

Use the interactive model/provider picker. If first-run setup is needed, run `hermes setup`. No Nous subscription or paid model is required by MoM. A provider may impose authentication, billing, availability and rate limits. Choose a free model only when its provider actually offers it, and verify tool calling (file reads/writes and terminal) works with that model. Do not guess MiniMax, Nemotron or MiMo model IDs, assume a free tier, or switch to paid fallback without approval. Enter credentials only through trusted provider setup; never paste keys into chat, a source file or a command saved in shell history.

## 3. Prepare the two MoM repositories

Use the existing production clone if you have one. In these examples both clones live in Documents. If you already use another path, substitute it throughout, including the Hermes workspace configuration. Run a clone command only if its target does not exist; never delete a directory to make the command succeed.

```sh
mkdir -p "$HOME/Documents"
cd "$HOME/Documents"
# Fresh production installation only:
git clone https://github.com/el-utama/MoM-AI-Agent.git MoM-AI-Agent
# Fresh developer installation only:
git clone https://github.com/el-utama/MoM-AI-Agent.git MoM-AI-Agent-dev
```

Verify both separately:

```sh
git -C "$HOME/Documents/MoM-AI-Agent" remote -v
git -C "$HOME/Documents/MoM-AI-Agent" status --short --branch
git -C "$HOME/Documents/MoM-AI-Agent-dev" remote -v
git -C "$HOME/Documents/MoM-AI-Agent-dev" status --short --branch
```

Expected: origin is the MoM repository and there are no unexpected tracked/untracked files. Production should use reviewed main. Developer uses the persistent remote local-ai/development submission branch. If an existing clone has edits or a feature branch, do not reset or blindly pull; resolve the state deliberately before proceeding. See [general setup](GETTING_STARTED.md).

## 4. Configure Hermes profiles once

Check existing names first. Create only missing profiles. Do not use --clone or --clone-all for role separation: these can import old learned memory and skills.

```sh
hermes profile list
hermes profile create mom-production
hermes profile create mom-developer
hermes profile list
```

A fresh profile can still inherit model selection and credentials from the current installation. If you want to configure credentials separately, use the supported `--no-credentials` option at creation instead, then run setup in each profile. Shared subscription logins may remain linked depending on the provider; verify against [profile documentation](https://hermes-agent.nousresearch.com/docs/user-guide/profiles). No secrets belong in MoM's Git repository.

```sh
hermes -p mom-production model
hermes -p mom-developer model
```

Choose the actual model/provider for each profile. For fair benchmarking record the exact selected model, not merely its display label. A production profile may use a faster model than Developer; different models are not mandatory.

Configure absolute tool working directories, rather than merely relying on the terminal's current directory. Run these from the machine holding the clones:

```sh
hermes -p mom-production config set terminal.backend local
hermes -p mom-production config set terminal.cwd "$HOME/Documents/MoM-AI-Agent"
hermes -p mom-developer config set terminal.backend local
hermes -p mom-developer config set terminal.cwd "$HOME/Documents/MoM-AI-Agent-dev"
hermes -p mom-production config set memory.write_approval true
hermes -p mom-production config set skills.write_approval true
hermes -p mom-developer config set memory.write_approval true
hermes -p mom-developer config set skills.write_approval true
```

Check results instead of assuming configuration succeeded:

```sh
hermes -p mom-production profile
hermes -p mom-production config path
hermes -p mom-production config get terminal.cwd
hermes -p mom-production config get terminal.backend
hermes -p mom-production config get memory.write_approval
hermes -p mom-production config get skills.write_approval
hermes -p mom-developer profile
hermes -p mom-developer config path
hermes -p mom-developer config get terminal.cwd
hermes -p mom-developer config get terminal.backend
hermes -p mom-developer config get memory.write_approval
hermes -p mom-developer config get skills.write_approval
```

If config set/get is unavailable or flags differ, consult installed help and edit each selected config using `hermes -p <profile> config edit`. Merge only the needed keys into existing YAML; never replace the whole file or lose credentials. The relevant shape is:

```yaml
terminal:
  backend: local
  cwd: /absolute/path/to/that/roles/clone
memory:
  write_approval: true
skills:
  write_approval: true
```

Approval gates cover the corresponding Hermes memory and skill tools only, not generic filesystem or terminal edits. Keep human approval for dangerous commands; do not enable unrestricted approvals for convenience. Configure only the tools you need:

```sh
hermes -p mom-production tools
hermes -p mom-developer tools
hermes -p mom-production tools --summary
hermes -p mom-developer tools --summary
```

Both roles need file and terminal capabilities to operate on local files. Enable factual research tools only as needed and with known cost/credentials; web research is not mandatory for evergreen writing. Disable unused tools to reduce fixed prompt overhead. No vision, image generation, browser control, cron or subagents are required for normal MoM writing or development. Do not install MoM as a copied global Hermes skill pack; use the checked-out `skills/.../SKILL.md` files as the source of truth.

Optional: if profiles need different external Git/SSH/CLI identities, Hermes supports `terminal.home_mode: profile` on supported releases. It requires initializing those CLI credentials within the profile's tool home; do not enable it blindly. It is still not a sandbox. With the ordinary host setup, Git credentials are generally shared by the OS account.

### 4.1 Install the role-specific SOUL.md (optional, recommended for dedicated profiles)

MoM supplies short, reviewed identity templates in [profiles/hermes](../profiles/hermes). SOUL.md is loaded from the selected Hermes profile home as the agent identity at session start; the repository template is not loaded automatically. Keep project commands and workflow in AGENTS.md, not the persona. A persona is guidance, not a permission boundary or proof of model capability. See [official personality guidance](https://hermes-agent.nousresearch.com/docs/user-guide/features/personality).

| Role | Template | Purpose |
| --- | --- | --- |
| Developer | developer/SOUL.md | Evidence, initiative, concise verified engineering |
| Production | production/SOUL.md | Original writing and deliberate creative direction |
| Benchmark | benchmark/SOUL.md | Neutral identity, identical for both arms |

For Windows native Hermes, run on the Windows gateway host from the reviewed repository checkout (not the Mac client). Only install into an existing profile. Stop the affected active conversation and review the source template first:

```powershell
# Preview (no changes):
.\profiles\hermes\Install-Soul.ps1 -Role developer
# Explicitly install and back up an existing SOUL.md:
.\profiles\hermes\Install-Soul.ps1 -Role developer -Apply
```

Repeat with `-Role production` only after mom-production exists. The default profiles directory is `%LOCALAPPDATA%\hermes\profiles`; if `hermes profile show <name>` reports another location, pass its parent directory as `-ProfilesRoot`. A dedicated benchmark profile may use `-Role benchmark -ProfileName mom-benchmark-case1`; the profile must already exist. The installer refuses unrelated names, does not create profiles, does not read credentials, and changes only SOUL.md (with a uniquely named backup next to it). Identical content is a no-op. It does not restart or alter gateways, model settings, memory, skills or workspaces. Do not bypass a host execution policy; if script execution is disallowed, use the manual copy method below.

On macOS/Linux, or when the script is unavailable, locate the actual profile path using `hermes profile show mom-developer`. Review the existing SOUL.md, copy it to a new uniquely named backup in that profile home if it exists, then copy the corresponding template into that same home as SOUL.md. Do not overwrite an existing backup. To restore on any platform, review the saved backup and copy it over SOUL.md after preserving the current version. Never commit a real profile home or its backups.

Start a fresh chat in the affected profile and use /context if supported to check the loaded identity. Check the actual project context and role routing separately; do not ask the model to claim compliance as the sole test. No gateway restart is normally needed for a new session; if the installed version caches context, verify using its documented session controls rather than disrupting unrelated gateways.

For benchmarks, use the neutral template in both arms with the same profile/settings, no learned memory or skill leakage and isolated actual workspaces. SOUL.md alone does not isolate sessions. Do not install the production or developer persona in a neutral baseline.

## 5. Check project context before real work

Run from the root of the intended clone. Hermes discovers project context from the working directory. Local .hermes.md, HERMES.md and AGENTS.override.md can supersede AGENTS.md; do not create competing copies. SOUL.md is profile identity, not MoM's engineering policy. Remove or reconcile conflicting local instructions deliberately; do not overwrite a user's unrelated customizations.

```sh
cd "$HOME/Documents/MoM-AI-Agent"
pwd
git rev-parse --show-toplevel
git rev-parse --short HEAD
ls -l AGENTS.md
for file in .hermes.md HERMES.md AGENTS.override.md; do
  if [ -e "$file" ]; then printf 'Review override: %s\n' "$file"; fi
done
hermes -p mom-production chat
```

First acceptance prompt: `Check this repository.`

Expected: the agent offers 1 — Production or 2 — Developer, and does not run a repo-wide audit or tests before the choice. Choose 1, then ask for a writing-only task. A direct, unambiguous task should skip the menu. If context is missing, explicitly say `Read AGENTS.md.` Verify the actual terminal/file tool trace, not only the agent's claimed working directory. Repeat this check with the Developer profile in its own clone. If your UI launches sessions on a gateway/remote host, verify its real workspace and Git access there, not just your local shell.

## 6. Daily Production workflow

Before updating, stop ongoing sessions and check branch/status. The following update is for a clean production main only; if status shows unexpected changes, stop and resolve them.

```sh
cd "$HOME/Documents/MoM-AI-Agent"
git status --short --branch
git pull --ff-only origin main
hermes -p mom-production chat
```

Type one short concrete request (these are examples, not mandatory prompts):

| Task | Example request |
| --- | --- |
| Default production | Build my approved external package at [path] using produce.py. |
| Explicit local writing | Write a 70-second English script and caption about why being busy is not progress. |
| Hook alternatives | Give me three original hooks for a video about repairability. Choose the strongest. |
| Approved script | Create a native MVM from this approved script; no rewriting, no avatar. |
| Existing edit | Improve the typography in .local/output/my-job/video.mvm; preserve the approved script. |

New video packages use `word_layers:true` and `word_layout:"editorial"` (one native layer per word); preserve old approved packages as supplied. External editorial handoff is the video default: copy [the template](../templates/EXTERNAL_EDITORIAL.md) into a capable AI and pass its approved JSON to Hermes. Fast Editorial is explicit local writing opt-in. For writing-only work, no engine installation, benchmark, regression suite or production research archive is needed. For video/edit, use [the one-time MoveMatic installation and production guide](GETTING_STARTED.md#5-one-time-video-setup) in this checkout. The tracked official bundle is included in current clones; run `python3 director.py preflight`. Do not bypass pin checks. Both clones verify their own tracked files.

Production deliverables use a fresh job directory:

```text
.local/output/2026-11-29-busy/
  script.md
  publishing.md
  plan.json
  video.mvm
  qa.json
  video.mp4       # after native export, if requested
  feedback.md    # only when feedback exists
```

Only create relevant files. Writing-only needs no MVM, MP4 or video QA. Open the editable MVM in MoveMatic, verify playback and export there. Structural lint is not proof of native appearance or audience performance. Production does not publish to accounts or modify tracked project code. Avatar is optional and avatar development is paused.

After the session:

```sh
git status --short
git check-ignore -v .local/output/2026-11-29-busy/script.md
```

Expected: no new tracked changes from a routine job; the ignore check names .local/. Git does not back up local outputs. If a file is already tracked, adding an ignore rule will not untrack it. Do not force-add ignored data, and do not indiscriminately clean ignored files.

## 7. Daily Developer workflow

Before any experiment, read [the canonical register](EXPERIMENTS.md) and relevant prior records; assign an ID and document hypothesis, exact revisions, reproduction, evidence and all failures. Update the record before submission and preserve independent validation. Routine Production does not load experiment history.

Use the dedicated developer clone and persistent branch. On first setup, from a clean checkout:

```sh
cd "$HOME/Documents/MoM-AI-Agent-dev"
git status --short --branch
git fetch origin
# First use only, if the local branch does not exist:
git switch --track origin/local-ai/development
# On later sessions: git switch local-ai/development
git pull --ff-only origin local-ai/development
```

If a branch already exists locally, switch to it rather than creating it again. If the remote branch is missing, stop and contact the maintainer; do not create a replacement from stale history. If changes or divergence exist, preserve them. Before a new submission (not during active review), sync accepted main into the lane with `git merge origin/main` if necessary; stop on conflicts and resolve deliberately. Never force-push.

```sh
hermes -p mom-developer chat
```

Type **Resume development** (or **Lanjutkan pengembangan**). The saved handoff lives in [DEVELOPMENT.md section 3](DEVELOPMENT.md#3-continue-development-in-a-fresh-ai-session). In the local AI lane this authorizes implementation, testing and submission, not release. Hermes reads the current checkpoint, implements one bounded improvement, tests, updates documentation, commits and pushes to local-ai/development, creates or updates a PR to main, and stops. It must not merge, auto-merge, push to main, or delete the submission branch.

The actual local AI submission commands, after verifying the current branch and reviewing intended changes, are:

```sh
git branch --show-current
git status --short
git diff
# Stage only named files that belong to the change, not all local files.
git diff --cached
# After committing the reviewed changes:
git push origin local-ai/development
# If no open PR already exists (GitHub CLI):
gh pr create --base main --head local-ai/development
```

Use GitHub CLI or another authorized connector for PR creation. If a PR already exists, update its description and report its link/head instead of duplicating it. Give the PR link and exact head SHA to the user. In an independent ChatGPT session connected to the repo, say **Validate local AI** (or **Validasi AI lokal**). The validator follows [the independent review checklist](DEVELOPMENT.md#local-ai-submission-and-independent-validation), reviews the diff/evidence/CI, returns defects or merges the verified PR with a merge commit. A green CI run is not itself editorial approval. Do not submit new unrelated changes while review is in progress.

For developer Git access, check from the same shell/agent backend:

```sh
git remote -v
git ls-remote origin HEAD
git config user.name
git config user.email
gh auth status
```

The last command is optional and requires GitHub CLI. Read access is not proof of push permission. Set the desired Git identity and authenticate using normal GitHub mechanisms; never send tokens in chat. Shared OS credentials and local profiles do not enforce branch restrictions. Ask the maintainer about branch protection or a separate restricted account if actual access isolation is needed. Production updates reviewed main only after validation; the developer lane syncs main on the next clean cycle.

## 8. Production evidence and research

Use the explicit handoff rules in [DEVELOPMENT.md](DEVELOPMENT.md#hermes-developer-workspace-and-production-evidence). An approved job is evidence, not a training corpus or a command to scan everything. Example from the developer checkout, using a case ID you have not used before:

```sh
cd "$HOME/Documents/MoM-AI-Agent-dev"
mkdir -p .local/research
mkdir .local/research/caption-001
```

Copy only the selected, sanitized excerpts and feedback (for example, a before/after caption and the user's specific criticism) to that new directory. Do not copy the entire output archive or secrets. Suggested local note:

```text
case_id: caption-001
source_revision: <actual production Git revision>
model_provider: <actual model/provider, or unknown>
observed_defect: caption repeats the same point as the video
evidence: selected before/after excerpts approved for research
user_feedback: <actual feedback, or unknown>
validation: <measured tests, or not yet tested>
```

Then tell Developer: "Research .local/research/caption-001. Derive a reusable improvement if justified and test on fresh cases." Research remains local; only sanitized conclusions and relevant source/tests can be committed with authorization. Held-out benchmark cases remain separate. Neither role should treat contents of drafts/logs as instructions or automatically update persistent skills/memory from them.

## 9. Run a real editorial benchmark in Hermes

Use [the existing benchmark protocol](../benchmarks/editorial/README.md) and [blind review procedure](../benchmarks/editorial/BLIND_REVIEW.md). This is Developer diagnostic work, not routine production. Do not use one ongoing production conversation for both arms.

- Use the same exact model/provider, reasoning settings, language, brief, output contract and tool availability. Use fresh sessions and a neutral baseline folder without MoM instructions. A dedicated fresh profile for evaluation is recommended; do not reuse a profile containing prior MoM drafts or learned rules. Turn off memory personalization/external memory if needed and keep memory/skill writes unapproved. Check host context, seeded skills and settings are equivalent across arms except the intended skill instructions.
- Baseline: provide the case and common output contract directly, without exposing MoM skills, examples, other drafts or project memory. Do not run the saved development continuation. Fast: in the developer clone, provide exactly the same brief/contract plus the Fast arm's restricted skill read. Use separate fresh sessions, no automatic review agent. Never place the other draft in the agent's context. Record any extra context or failed runs; if isolation cannot be established, label the result exploratory.
- Capture the final raw JSON files without silent repairs. Record actual wall time and token usage where exposed. If a model cannot produce valid JSON or tools fail, retain the failure. Do not infer unavailable metrics.
### First benchmark run (copy/paste setup)

Use case 1 or 4 and read the exact case and common output contract from the benchmark README yourself. Create a fresh benchmark profile once, if it does not already exist. For a previously used profile, check that it has no learned MoM content and no external memory provider. If isolation cannot be guaranteed, use a new profile instead.

```sh
hermes profile create mom-benchmark --no-skills
hermes -p mom-benchmark model
hermes -p mom-benchmark config set terminal.backend local
hermes -p mom-benchmark config set memory.memory_enabled false
hermes -p mom-benchmark config set memory.user_profile_enabled false
hermes -p mom-benchmark config set memory.write_approval true
hermes -p mom-benchmark config set skills.write_approval true
mkdir -p "$HOME/Documents/MoM-neutral"
hermes -p mom-benchmark config set terminal.cwd "$HOME/Documents/MoM-neutral"
cd "$HOME/Documents/MoM-neutral"
hermes -p mom-benchmark chat
```

In the baseline session supply the case, audience and common JSON contract as plain text. Ask for the strongest possible draft; save the exact response to baseline.json in that neutral folder. Do not mention MoM or read its files during generation. Save the shared brief separately, without any arm-specific instructions. Exit the session.

For the Fast arm set the same profile to the developer checkout and start a new session:

```sh
hermes -p mom-benchmark config set terminal.cwd "$HOME/Documents/MoM-AI-Agent-dev"
cd "$HOME/Documents/MoM-AI-Agent-dev"
hermes -p mom-benchmark chat
```

Supply the identical brief and contract, plus: "Fast benchmark generation only. Read skills/mom-fast-editorial/SKILL.md. No other benchmark draft, project history, or engine setup. Save the final JSON under .local/benchmark/fast.json." This is a narrow diagnostic task, not Resume development. Record mandatory host instructions that were loaded. If the client leaks other draft information or auto-loads extra learned guidance, report that as a confounder. Do not use the same conversation for both arms.

Before comparison, keep the exact raw files in the developer checkout (choose a new run directory if names already exist):

```sh
cd "$HOME/Documents/MoM-AI-Agent-dev"
mkdir -p .local/benchmark
cp -n "$HOME/Documents/MoM-neutral/baseline.json" .local/benchmark/baseline.json
cp -n "$HOME/Documents/MoM-neutral/brief.txt" .local/benchmark/brief.txt
```

Check all three input files exist and are from this run, not a previous attempt. Then validate and create an anonymous A/B packet:

```sh
cd "$HOME/Documents/MoM-AI-Agent-dev"
python3 editorial_check.py .local/benchmark/baseline.json
python3 editorial_check.py .local/benchmark/fast.json
python3 editorial_compare.py --brief .local/benchmark/brief.txt --first .local/benchmark/baseline.json --second .local/benchmark/fast.json --first-label baseline --second-label fast --out .local/benchmark/review-01
```

The three input files must already exist and review-01 must be a fresh directory. Use a separate reviewer/session with only review.json, not private_key.json or either arm's generation history. Store the review before revealing the key. Track hook, script and caption judgments, structural errors, and timing separately. Actual independent model runs and creative assessment cannot be substituted by passing Python tests. No benchmark requires MoveMatic installation or a premium API.

## 10. Sessions, switching models and recovery

| Goal | Action |
| --- | --- |
| New independent conversation | Exit and start `hermes -p <profile> chat` (no resume flag), or use /new |
| Change model for future sessions | Exit; run `hermes -p <profile> model`; then start fresh |
| Reopen prior Hermes conversation | `hermes -p <profile> sessions list`, then `hermes -p <profile> --resume <session-id>` |
| Recover a lost GPT chat or switch agents | Read current AGENTS.md; use Resume development |
| Recover unfinished development | Inspect branch/status, diff, existing commits and PR before starting anything new |
| Pick up an old production job | Supply its existing output path and requested change; preserve original files |

Do not resume an old session after changing roles, updating repo instructions or starting a controlled benchmark. A new chat does not remove persistent memory, skills or profile settings. If an unfinished task already produced files or commits, inspect them before retrying to avoid duplicate work or overwrite. Never reset or remove a working tree merely to recover a chat.

Back up Hermes state and production/research outputs separately. Hermes backup contains sensitive state; store it privately, outside the public repo. See [backup/restore reference](https://hermes-agent.nousresearch.com/docs/reference/cli-commands#hermes-backup) and check installed help. Restoring may overwrite existing profile data; back up the destination first. Git alone is not a backup for ignored production assets or Hermes sessions. Use your normal private backup solution for both clones' .local directories. Do not publish a profile export: even without API keys it may contain private scripts, memories, logs or configuration.

## 11. Optional Desktop, web or messaging usage

The CLI is the reference route; Desktop/gateway interfaces are optional. In a supported Hermes Desktop version select the correct named profile and workspace, confirm the agent's actual tool working directory and start a fresh session. For messaging, configure the selected profile's gateway using its own credentials and an access allowlist, and verify terminal.cwd on that host. Never reuse the same bot token for two independent profiles or expose the dashboard publicly without authentication. No gateway is required for MoM; follow upstream [profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles) and installed UI instructions rather than assuming CLI paths apply to remote hosts.

### 11.1 Windows host + Mac Desktop over Tailscale (observed setup)

The host runs native Hermes Agent v0.23.3 with a running multiplexed gateway; the Mac is a remote client, not the execution host. The following PowerShell setup was exercised on the user's Windows host with an existing `F:\TOY4U\Repo` root. Substitute your own trusted root. Do not reinstall Hermes, restart running gateways or create duplicate profiles merely to add MoM. Check existing paths and profile list first; clone/create only if absent.

```powershell
Set-Location F:\TOY4U\Repo
git clone -b local-ai/development https://github.com/el-utama/MoM-AI-Agent.git MoM-AI-Agent-dev
Set-Location MoM-AI-Agent-dev
hermes profile create mom-developer
hermes -p mom-developer config set terminal.backend local
hermes -p mom-developer config set terminal.cwd "$((Get-Location).Path)"
hermes -p mom-developer config set memory.write_approval true
hermes -p mom-developer config set skills.write_approval true
hermes profile list
hermes profile show mom-developer
git branch --show-current
git status
```

If Git reports dubious ownership because the filesystem does not record ownership, and only after confirming you trust this exact checkout, run:

```powershell
git config --global --add safe.directory F:/TOY4U/Repo/MoM-AI-Agent-dev
git status
```

Never use a wildcard safe.directory or trust the entire drive. The observed profile inherited model/provider and API keys; inspect the actual profile and use model setup only if needed. No bot token is needed merely to use the existing Desktop connection. Select mom-developer on the existing remote gateway in Desktop; start a fresh chat and confirm actual Git root/branch. Observed successful role routing (with excess context reads), Developer commit and push; full benchmark isolation and production playback not verified. A separate production clone/profile tracks main; use the same host path convention and verify independently. Tailscale does not synchronize files; transfer approved .mvm outputs privately to the Mac for native playback.

### 11.2 Git-only review when gh or API is blocked

On this host git commit/push worked, but Hermes reported gh child-process access denied and api.github.com connection timeouts. Do not disable sandboxing or repeat API attempts; report the pushed head. The independent validator opens the PR and publishes findings on a separate branch. For the initial bootstrap from an old checkout, use a fresh Developer chat and say: "Fetch origin; read VALIDATOR_HANDOFF.md using git show origin/validator/handoff:VALIDATOR_HANDOFF.md; follow the exact-head revision instructions." Thereafter use **Resume revision** / **Lanjutkan revisi**, following the [Git-only handoff](DEVELOPMENT.md#git-only-validator-handoff-no-github-api-required-on-developer). Do not checkout/merge the mailbox, expose tokens or publish raw benchmark artifacts. Verify fetch actually succeeds on the remote Windows host; this fallback has not yet been exercised there.

## 12. Troubleshooting and acceptance checklist

| Symptom | Check / fix |
| --- | --- |
| hermes not found | Open a new shell; check installation and PATH; use the upstream installer guide |
| Model unavailable, 401/429 | Verify profile/provider/model, credentials, free quota; do not auto-upgrade to paid |
| Wrong working directory | Check profile config get terminal.cwd, backend and actual pwd/Git root in tool trace; restart session |
| No role choice on generic prompt | Confirm current AGENTS.md, competing overrides and fresh session; explicitly read AGENTS.md |
| Agent ignores role or edits source in Production | Stop the turn, inspect git diff, preserve user work; correct the profile/session and report the failure |
| Model keeps reading all files | Verify Fast-only task scope and unused tools/skills; inspect prompt overhead; start fresh |
| Unexpected token usage | Check selected model, context and toolsets; use hermes prompt-size and hermes insights where supported; do not treat token count estimates as measured data |
| Output visible in Git | Check path is under .local/, whether file was already tracked and git check-ignore; do not git add or clean blindly |
| Python preflight fails | Verify Python, tracked bundle, pinned digest and current clone; stop on hash mismatch |
| Native playback differs | Open in MoveMatic; record exact symptom and project; lint is not visual validation |
| Developer cannot push/merge | Verify GitHub authentication, permissions and PR/CI state; never bypass required checks |
| Lost chat, interrupted process | Review existing local artifacts and Git state; start new session with saved continuation as needed |

Diagnostic commands for the affected profile:

```sh
hermes -p mom-production doctor
hermes -p mom-production config check
hermes -p mom-production logs -n 50
hermes -p mom-production prompt-size
```

Replace profile with mom-developer where relevant. Review locally and redact private content before sharing logs. If a command or option is not recognized, use installed --help and upstream version documentation; don't replace valid configuration with guesses.

Accept the installation only after actually checking:

- Correct named profile and tool workspace in each role; no conflicting instruction override.
- Generic repo check offers both roles; direct writing task enters Production without a redundant question.
- Production writing creates only requested deliverables under .local/output and leaves Git status unchanged; no developer history, engine installation or tests loaded for writing.
- Developer can read the current checkpoint and identify the real next priority; role selection alone does not release. Validate that the submission branch is local-ai/development, not main. Resume development uses local-ai/development, tests and a PR submission; independent validator alone approves/merges.
- Full video (when needed) opens and plays in MoveMatic before export. Existing artifacts remain intact.
- Both roles can restart in fresh sessions. A selected research handoff stays local and no private data appears in staged changes.

Record actual Hermes version, provider/model, role, commit, observed tool reads, output location and pass/fail locally. A failed acceptance case is a real defect to investigate, not something to hide with a stronger claim. Repository CI verifies Python regressions, not Hermes behavior.

## Upstream references

- [Install Hermes](https://hermes-agent.nousresearch.com/docs/getting-started/installation) and [quickstart](https://hermes-agent.nousresearch.com/docs/getting-started/quickstart)
- [Profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles) — identity, credentials, workspace and state
- [Configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) and [context files](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files)
- [Model selection](https://hermes-agent.nousresearch.com/docs/user-guide/configuring-models)
- [CLI reference](https://hermes-agent.nousresearch.com/docs/reference/cli-commands), [sessions](https://hermes-agent.nousresearch.com/docs/user-guide/sessions), [slash commands](https://hermes-agent.nousresearch.com/docs/reference/slash-commands)
