---
name: movematic-edit
description: Safely inspect and edit existing MoveMatic MVM documents with the pinned official CLI.
---
Read AGENTS.md, knowledge/OFFICIAL_ENGINE.md and the full pinned reference at references/movematic/reference/movematic.md (use director.py reference if unsure). Read this repository skill directly; do not search the client registry or load project history for routine editing. Run python3 director.py preflight. Use official CLI info/read to obtain actual IDs, patch a fresh output path (zero-based scene indices), validate --lint and compare intended changes. Never use --force, overwrite, or modify the source. Check shared-layer mirroring, unknown fields and font/layout changes. Legacy mom.py is regression-only. Native playback validation remains separate. The director compiler is for new projects, not arbitrary existing files.
