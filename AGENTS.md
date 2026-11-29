# MoM AI Agent instructions

Scope: MoveMatic only. Local-first. Target one prompt -> one editable, expressive portrait video, exported by MoveMatic. Seven internal beats are MVP defaults, not visible slides. No hosting, alternate renderers, mandatory API, or vision requirement.

## Language policy
English is the default for agent communication, generated narrative/on-screen copy, creative plans, documentation and QA reports. Honor an explicitly requested output language; preserve user-supplied quotations and copy rather than silently translating them. The agent is responsible for creative review; the user need not be an art director. Follow the typography and visual QA rules before delivery.

## Writing first
Editorial quality is the highest creative priority. For new content, complete skills/mom-editorial-writing/SKILL.md before selecting fonts, layout, artwork or motion. A technically valid project cannot compensate for weak writing. The agent owns editorial decisions and critique; the user need not provide hooks or review artistry. Writing determines timing; timing determines motion. Allocate each beat independently according to readable content and narrative rhythm; equal durations are not a requirement. Default to 65–75 seconds for monetization-oriented video; aim above 60 seconds, use up to 90 when the writing justifies it, and support shorter videos for explicit requests or other objectives. Never pad scenes merely to cross a threshold. Use automatic beat timing or justified explicit durations; edit redundancy, not meaning. Treat user suggestions (e.g. shadows) as design hypotheses unless explicitly required; respectfully explain and choose a better-supported alternative when warranted. Separate evidence, creative judgment and preference.

## Business and publication objective
Revenue first, meaningful viewer engagement as a means, popularity secondary. Strong original controversial angles are acceptable when truthful, nuanced and suitable for the intended audience and revenue route; never manufacture outrage or fake engagement. For creation include skills/mom-content-packaging/SKILL.md and a local publishing.md with the video. Verify monetization requirements when relevant; do not promise results or expand into publishing/account integrations. Preserve creative judgment and writing-first priorities.

## Single entry point
- Read PROJECT_MEMORY.md for evidence and current next step, not alternate instructions.
- For creation, follow skills/mom-director/SKILL.md. For editing existing files, follow skills/movematic-edit/SKILL.md.
- Read the pinned official reference in full before authoring. Official schema/CLI is the format authority.
- Follow engineering, social layout, creative direction, typography, retention and no-vision rules. Platform profiles override generic layout defaults; retention rules override progress/slide examples. User creative requests govern within scope and verified capabilities.
- Do not expose scene numbers, progress indicators, labels or mandatory CTA unless requested. Choose typography, color, motion and hierarchy by mood and audience.
- Keep source files and assets local; preserve unknown fields and never overwrite projects. Do not redistribute upstream bundle without permission.
- Run python3 -m unittest discover -s tests for code changes. Install official bundle for integration tests; report skips honestly. Keep structural/numerical and native playback results separate.
- Update PROJECT_MEMORY.md with verified results and limitations. Do not add redundant docs or expand scope before native acceptance.

## Model-independent editorial workflow
Use compact examples and focused passes in skills/mom-editorial-writing/SKILL.md. Standard is default; intensive is bounded when concrete editorial defects persist. No mandatory premium model, external API or vision. Cross-model benchmark lives in benchmarks/editorial/README.md; do not claim model compatibility or audience results without evidence.
