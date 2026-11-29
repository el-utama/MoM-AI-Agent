---
name: mom-director
description: Compile approved editorial packages into editable MoveMatic portrait videos, preserving the approved copy and minimizing local reasoning.
---
# Production-only default
Read this skill directly from the repository, not the client registry. Read AGENTS.md. Do not inspect old jobs or project history.

- **Approved external JSON package:** save the supplied package verbatim to a new local file, then run `python produce.py PACKAGE.json NEW_JOB_DIR` from the repository. The compiler verifies the pinned engine, freezes the supplied copy, builds the MVM and writes package.json, approved.json, plan.json, script.md, publishing.md, qa.json and video.mvm. No separate plan generation, preflight call, creative review, caption writing, engine source reading, or raw format authoring is needed. Package is text-led with optional native geometric art; no avatar. Report actual QA, not invented visual inspection. On rejection, report the exact error; do not alter the approved package to make it pass unless the user explicitly requests a specific correction. Use a fresh job folder.
- **No approved copy/package:** offer the repository's `templates/EXTERNAL_EDITORIAL.md` and ask for the approved result. Do not generate the script unless explicitly asked. The user may use any capable AI; no provider integration needed.
- **Approved plain-text script:** use docs/CREATIVE_PLAN.md for visual-only V2 planning. Freeze exact words into seven internal beats. Preserve supplied publishing copy (do not invent missing copy). Choose a coherent visual concept, phrase-level emphasis/motion and native art only where meaningful. Use focus for dense copy; do not make seven static cards. Run `python director.py build PLAN NEW.mvm --script APPROVED.json`. At most two targeted layout/timing retries; stop on repeated failure, never delete words or overwrite. Read detailed rules only for a specific unresolved problem.
- **Explicit local writing/full creative request:** use skills/mom-fast-editorial/SKILL.md first, then the above plain-script route. No reviewer subagents or repo scans.

No arbitrary raw effects, imported artwork, gradient or 3D in V2. The new art vocabulary is bounded editable rectangles/ellipses translating, scaling and fading within a dedicated region, plus focus-only per-phrase composition and bounded kinetic text entrances; it is not a full motion graphics engine. Avoid repetitive decorative objects. Native visual acceptance is separate from numerical QA. The pinned reference is tracked at references/movematic; no install required for current clones.

## Legacy/avatar/custom work
V1 explicit lines and optional avatar adapter remain supported when explicitly requested. Follow the V1 contract and relevant rules in docs/CREATIVE_PLAN.md; read the official reference before raw edits or legacy format work. Preserve copy. Do not use legacy/raw custom work as an unbounded escape from V2 failures.
