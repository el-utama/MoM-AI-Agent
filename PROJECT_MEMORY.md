# Project memory

## Goal and constraints
Build MoM AI Agent for MoveMatic only: AI-assisted creation of editable 7-scene TikTok videos (1080x1920, target 30–45 seconds). Local-first, no hosting, no required Claude or other API. User explicitly rejected expanding to other video engines before MoveMatic succeeds.

## Current baseline
- Repository: el-utama/MoM-AI-Agent, main.
- Initial CLI: mom.py inspect/text; targeted text replacement, structural validation, no-overwrite output; synthetic unit tests included.
- Format notes: docs/MVM_FORMAT.md. Observed MVM header and version 2 JSON; not a complete official schema.
- Original user sample: two scenes, vertical canvas, embedded background, distinct typography and animations. Keep it local.

## Experiment log
1. Initial seven-scene generator: rejected by user; layout incorrect. Do not reuse its coordinate assumptions.
2. Two-scene layout test: user saw no obvious change; edit was too subtle.
3. Visible text test: user explicitly confirmed success. Two headline changes while retaining the original project design. This establishes manual text-edit compatibility, not general scene-generation compatibility.
4. Initial repository files committed. Native validation of CLI output and execution of the exact committed test suite have not yet been confirmed.

## Decisions
- Preserve existing design before adding generative layout.
- Treat native MoveMatic preview as the acceptance gate for visual features.
- Do not commit user MVM samples or embedded images.
- No alternate framework or broad multi-provider architecture at this stage.

## Next steps
1. Run committed unit tests and verify CLI output in MoveMatic.
2. Inspect and test typography, color and positioning one property at a time.
3. Test duration, keyframes, scene cloning and transitions individually.
4. Only after successful native validation, generate seven-scene projects and add AI-directed planning.

## Open issues
Coordinate semantics, auto-layout behavior, asset references, scene/layer ID requirements, timing, keyframes, transitions and preview poster refresh remain unverified.

## Knowledge expansion (2026-11-28)
Added knowledge index, official source registry, app concepts, research protocol, engineering and visual QA rules, and four portable skills. Discovered official MoveMatic skill ZIP and native sample documents (Showcase.mvm, AllFeatures.mvm); official documentation inspected, ZIP retrieval failed, sample files not inspected. Next: acquire official skill and samples locally, inspect license and format reference, reconcile with observed schema before implementing new edits. No runtime changes or new native validation in this documentation update.

## Official skill acquisition (2026-11-28)
User supplied movematic.zip. Inspected archive, upstream SKILL.md, reference conventions/recipes and CLI source portions. Bundled schema and font metrics enable provider-independent file generation. Official CLI new and validate --lint passed on empty 1080x1920 scene. Native preview not tested. Tutorial web index reviewed, individual videos not watched. Added official engine guide, tutorial index, no-vision rules and skill. Primary authoring now upstream CLI; legacy editor retained for regression. No upstream license file found; keep package local. Next: inspect full reference/schema, test real text and multi-scene patch, build deterministic numeric QA, obtain native acceptance.

## Social layout knowledge (2026-11-28)
Added machine-readable platform presets, social layout skill and rules. Official sources checked for TikTok ads, Meta Reels ads, YouTube Shorts/ads, LinkedIn ads, Pinterest, Snapchat Stories and X. Only Meta Reels ad margin percentages are directly sourced in numeric profiles; other margins are provisional project heuristics. Cover crops and actual platform overlays require verification. No runtime QA or native rendering tests added in this change.

## Creative direction requirement (2026-11-28)
User rejected overly plain storyboard concept and specifically requested different colors for emphasized words (e.g. masih / hati). MVP must include semantic highlights, typography hierarchy and purposeful native effects rather than uniform static cards. Inspected upstream layer and effect reference: per-layer text styling, gradients, span effects, pulses and line growth are documented; inline rich-text runs are not documented. Use separate measured editable text layers for mixed-color phrases. Added creative direction rule and skill; implementation and native tests pending.

## Retention-driven continuity (2026-11-28)
User explicitly rejected 01/07 and visible slide progression. Seven scenes remain internal structure only; video must feel continuous. Default no progress bars, counters, scene-role labels or slide navigation. Added rules/RETENTION_DESIGN.md and routed creative, storyboard, no-vision and QA workflows to it. Native transition continuity is still untested.
