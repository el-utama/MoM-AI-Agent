# Visual acceptance rules
Project defaults, not MoveMatic specifications:
- Vertical 1080x1920, seven scenes, target 30–45 seconds unless user specifies otherwise.
- Preserve approved design; avoid center-origin assumptions or blind layout duplication.
- Check text wrapping, clipping, contrast, font availability, alignment, safe margins against actual TikTok UI, reading time and consistency.
- Preview each scene at entry, midpoint and exit; review transitions and full runtime.
- Do not equate valid JSON or Finder thumbnail with correct native playback.
- Report unverified aspects explicitly; do not declare a video ready until native preview passes.

## Continuity requirement
Follow RETENTION_DESIGN.md; scene numbers and roles are internal metadata. No visible progress bars or slide counters by default. Plan and check outgoing/incoming visual states at every scene boundary.
