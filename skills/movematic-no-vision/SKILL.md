---
name: movematic-no-vision
description: Author and check editable MoveMatic scenes without image or video understanding.
---
Read AGENTS.md, PROJECT_MEMORY.md, knowledge/OFFICIAL_ENGINE.md, rules/NO_VISION.md and local upstream reference in full. Use the official CLI. Plan a text storyboard and numeric layout; inspect measured boxes and layer tree after patch. Check overlap, bounds, reading time and contrast on known fills. Run validate --lint and resolve relevant warnings. Return project plus scene-by-scene text report and uncertainties. Native preview remains a human acceptance gate. Do not use an alternate renderer or require vision. Numeric QA automation is planned, not yet implemented.

## Continuity requirement
Follow rules/RETENTION_DESIGN.md; scene numbers and roles are internal metadata. No visible progress bars or slide counters by default. Plan and check outgoing/incoming visual states at every scene boundary.
