# MoM AI Agent

Unofficial, local-first MoveMatic project editor. Scope: editable seven-scene TikTok videos, rendered in MoveMatic. No hosting or alternative video engines.

## Initial CLI
Python 3.10+, standard library only.

```sh
python3 mom.py inspect test.mvm
python3 mom.py text test.mvm output.mvm --scene 1 --layer 2 --value 'New headline'
python3 -m unittest discover -s tests
```

Indices are one-based. Output must be new. Ambiguous text is rejected. Preview output in MoveMatic before export.

## Roadmap
1. Validate text edits and preservation of original structure.
2. Test typography, layout, timing and keyframes individually.
3. Validate scene cloning and transitions, then seven-scene projects.
4. Add AI-directed storyboard and editing with visual acceptance tests.

Only targeted text editing has been confirmed in the native app in the prior manual experiment. This CLI has structural tests, not native rendering tests. No AI provider integration yet. See docs/MVM_FORMAT.md.

## Agent onboarding
Read AGENTS.md, PROJECT_MEMORY.md and knowledge/README.md. Rules live in rules/ and portable task workflows in skills/. Clients that do not discover skills automatically should read the relevant SKILL.md explicitly. Official references and acquisition status are in knowledge/SOURCES.md.

## Official engine (preferred)
Install the user-supplied official MoveMatic skill locally as .local/movematic/; see knowledge/OFFICIAL_ENGINE.md. The old mom.py CLI is retained for regression. Follow rules/NO_VISION.md and skills/movematic-no-vision/SKILL.md for text-only agents. Numeric QA automation and native visual verification remain pending.

## Social layouts
Use skills/social-layout/SKILL.md and knowledge/social/platforms.json for platform-specific production sizes and safe-zone guidance. Presets are not universal guarantees; automated geometry checking is not yet implemented.
