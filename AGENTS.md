# Agent instructions

## Scope
- MoveMatic (.mvm) only; local-first Python 3.10+ and standard library by default.
- Target: editable 7-scene vertical TikTok projects, exported by MoveMatic.
- No alternate renderers, hosting, mandatory API keys, or unrelated features without explicit approval.

## Workflow
- Read PROJECT_MEMORY.md and docs/MVM_FORMAT.md before changing code.
- Inspect existing code and tests; keep changes small and evidence-driven.
- Preserve original files, unknown fields, embedded assets, IDs, layout and animation unless explicitly editing them.
- Never overwrite source projects. Reject ambiguous edits and unsupported formats.
- Use synthetic fixtures; never commit real .mvm files, personal assets, credentials or API keys.
- Run python3 -m unittest discover -s tests before committing; report failures and unrun tests.
- Distinguish structural validation from native MoveMatic visual validation. Never claim a native test passed without actual confirmation.
- Change one unverified capability at a time; request native verification when necessary.
- Update PROJECT_MEMORY.md after meaningful changes, experiments, decisions or user feedback. Record evidence, unresolved issues and next step. Keep it concise and factual.
- Update docs/MVM_FORMAT.md when format observations are verified; label hypotheses.
- Avoid unrelated refactors and scope expansion.

## Knowledge and skill routing
Read knowledge/README.md and rules/ENGINEERING.md at startup. For visual tasks read rules/VISUAL_QA.md. Select the relevant skills/*/SKILL.md explicitly if your client does not auto-discover skills. Treat official UI documentation separately from verified serialized mappings. Follow knowledge/RESEARCH_PROTOCOL.md for new capabilities.

## Official engine and vision-independent workflow (supersedes legacy authoring instructions)
Use knowledge/OFFICIAL_ENGINE.md as the primary authoring path and read the locally installed upstream reference in full. Follow rules/NO_VISION.md and skills/movematic-no-vision/SKILL.md. Legacy mom.py is regression-only. Upstream CLI uses zero-based scene indices. Do not redistribute upstream files without license permission. Do not require AI vision.

## Social placement routing
For social videos read skills/social-layout/SKILL.md, rules/SOCIAL_LAYOUT.md and knowledge/social/platforms.json before choosing canvas or positioning content. Platform presets override earlier generic safe-zone defaults. Distinguish ads guidance from organic UI and project heuristics; never claim guaranteed visibility.

## Creative direction
For authoring, follow rules/CREATIVE_DIRECTION.md and skills/movematic-creative-direction/SKILL.md. MVP limits technical scope, not visual polish. Use semantic highlights and purposeful motion; preserve legibility and no-vision compatibility.

## Retention-driven motion
Follow rules/RETENTION_DESIGN.md for all video authoring. It overrides earlier progress-bar examples and slide-like defaults. Scene numbering is internal only; never add visible counters or progress indicators unless requested. Aim for narrative and visual continuity across scene boundaries.
