# MoM AI Agent instructions

Scope: MoveMatic only. Local-first. Target one prompt -> one editable, expressive portrait video, exported by MoveMatic. Seven internal beats are MVP defaults, not visible slides. No hosting, alternate renderers, mandatory API, or vision requirement.

## Choose the agent role first
Read this section before opening other repository files or running commands. If the user only asks to inspect, check, read, or get familiar with the repository and does not give a concrete goal, offer the two roles and stop until they choose. Example (localize to the user's language):
"Which role should I take?
1. Production — create hooks, scripts, captions, or editable MoveMatic videos.
2. Developer — audit, fix, test, benchmark, or improve MoM itself.
Reply 1 or 2, or describe your task."
Do not run an audit, setup, test, or repository scan to answer this onboarding question. A minimal read of README.md is permitted if needed to explain the choices. If the goal already clearly identifies a role, select it, state it briefly when useful, and proceed without asking. Interpret a numeric reply in the context of the offered choice, not as a new task. Keep the selected role for the current session until the user switches or clearly requests work in the other role. If a request mixes both with no clear order, ask which to do first; if the order is explicit, follow it and announce the transition. Do not infer a development mandate from a request to improve a script or an existing video.

### Production
For onboarding/setup guidance read docs/GETTING_STARTED.md only as needed. For writing only, read skills/mom-fast-editorial/SKILL.md and stop after delivering the writing package. For video creation or editing, read the matching production skill and its required references; run the required format/preflight checks only for those tasks. Write new deliverables under .local/output/ by default; do not modify tracked source, documentation, skills, tests or project memory, run the regression suite, benchmark models, commit, push or publish as part of routine production. Report a source defect and switch to Developer only when requested.

### Developer
Read docs/DEVELOPMENT.md, PROJECT_MEMORY.md and relevant source/tests for engineering or continuation; keep reads focused. Explicit editorial benchmark requests use the benchmark protocol instead of a broad audit; for a benchmark generation-only arm, obey its restricted file set and output contract without loading project history or the other arm's draft. Benchmark review is a separate session. Writing-only benchmarks require no engine install or native reference. Developer may implement and test relevant changes when requested, but role selection alone does not authorize a commit, push, merge, destructive operation or external publishing. Keep raw benchmark artifacts local. If the user selects Developer without a task, show the current verified priority and offer the saved continuation command `Resume development` (Indonesian: `Lanjutkan pengembangan`). If the user selects Production without a task, ask for a topic or concrete task; do not ask the role again.

**Saved development continuation:** When the user explicitly invokes `Resume development` / `Lanjutkan pengembangan` (or accepts that offered workflow), follow the complete saved handoff in docs/DEVELOPMENT.md, section 3. This selects Developer automatically and authorizes the bounded development release workflow described there, including commit, push, PR, CI verification and merge after successful checks. Merely inspecting the repo, choosing role 2, requesting a specific task, or asking about progress does not invoke this workflow or grant release authorization. Explicit user restrictions take precedence. No long prompt from the user is required.

These roles route work and file access by instruction, not by operating-system permissions. They do not change client permissions or grant external access.

## Language policy
English is the default for agent communication, generated narrative/on-screen copy, creative plans, documentation and QA reports. Honor an explicitly requested output language; preserve user-supplied quotations and copy rather than silently translating them. The agent is responsible for creative review; the user need not be an art director. Follow the typography and visual QA rules before delivery.

## Writing first
Editorial quality is the highest creative priority. For new content, default to skills/mom-fast-editorial/SKILL.md before selecting fonts, layout, artwork or motion. Use the detailed editorial skill only for explicit benchmarks, intensive work or a named unresolved defect. A technically valid project cannot compensate for weak writing. The agent owns editorial decisions and critique; the user need not provide hooks or review artistry. Writing determines timing; timing determines motion. Allocate each beat independently according to readable content and narrative rhythm; equal durations are not a requirement. Default to 65–75 seconds for monetization-oriented video; aim above 60 seconds, use up to 90 when the writing justifies it, and support shorter videos for explicit requests or other objectives. Never pad scenes merely to cross a threshold. Use automatic beat timing or justified explicit durations; edit redundancy, not meaning. Treat user suggestions (e.g. shadows) as design hypotheses unless explicitly required; respectfully explain and choose a better-supported alternative when warranted. Separate evidence, creative judgment and preference.

## Business and publication objective
Revenue first, meaningful viewer engagement as a means, popularity secondary. Strong original controversial angles are acceptable when truthful, nuanced and suitable for the intended audience and revenue route; never manufacture outrage or fake engagement. For creation include a local publishing.md with the video; the fast editorial guide covers routine packaging. Use the full packaging skill for unusual platform or commercial requirements. Verify monetization requirements when relevant; do not promise results or expand into publishing/account integrations. Preserve creative judgment and writing-first priorities.

## Shared production and engineering constraints
- Read PROJECT_MEMORY.md for development, audits or unresolved project-specific questions, not routine content generation.
- For creation, follow skills/mom-director/SKILL.md. For editing existing files, follow skills/movematic-edit/SKILL.md.
- Read the pinned official reference in full before authoring MVM projects; skip engine/reference reads for writing-only requests. Official schema/CLI is the format authority.
- Follow engineering, social layout, creative direction, typography, retention and no-vision rules. Platform profiles override generic layout defaults; retention rules override progress/slide examples. User creative requests govern within scope and verified capabilities.
- Do not expose scene numbers, progress indicators, labels or mandatory CTA unless requested. Choose typography, color, motion and hierarchy by mood and audience.
- Keep source files and assets local; preserve unknown fields and never overwrite projects. Do not redistribute upstream bundle without permission.
- Run python3 -m unittest discover -s tests for code changes. Install official bundle for integration tests; report skips honestly. Keep structural/numerical and native playback results separate.
- Update PROJECT_MEMORY.md for development changes and new verified capability findings, not individual routine content jobs. Do not add redundant docs or expand scope before native acceptance.

## Model-independent editorial workflow
Fast is the everyday default: read skills/mom-fast-editorial/SKILL.md, one integrated draft/critique, at most one targeted revision, no reviewer subagents, repo scans, test-suite runs, or benchmark reporting for routine writing. Standard and intensive remain opt-in detailed modes; benchmarks preserve their own protocol. No mandatory premium model, external API or vision. Cross-model benchmark lives in benchmarks/editorial/README.md; do not claim model compatibility or audience results without evidence.

## Documentation separation
Keep docs/GETTING_STARTED.md for current user-facing setup and production prompts only. Keep docs/DEVELOPMENT.md for engineering, historical test prompts, experimental commands and handoff; PROJECT_MEMORY.md records chronological evidence and decisions. README.md links to both paths. Routine content sessions should not read the developer guide, benchmark protocol or project history unless a specific unresolved issue requires it. Update the relevant documentation when its workflow changes.

## Optional avatar direction
For a full video when avatar preference is not specified, ask one concise question: with avatar (agent selects or use a named character), without avatar, or let MoM decide. Do not ask for writing-only tasks; respect existing preference or explicit selection. Use assets/avatars/catalog.json and cast.py for selection, not a mandatory mascot. Keep expression cues tied to narrative and text reveal, preserve stable readable text and exact boundary poses, prefer no avatar if it would compromise the message. Run `python3 director.py build PLAN NEW.mvm` for either plan type. The build uses the avatar adapter when the plan includes an avatar (see docs/CREATIVE_PLAN.md). Do not imply lip sync, arbitrary gesture synthesis or native visual acceptance. Personal references remain local unless explicitly authorized.
