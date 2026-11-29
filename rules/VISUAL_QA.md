# Visual acceptance rules
Project defaults, not MoveMatic specifications:
- Vertical 1080x1920 and seven internal beats are MVP defaults. Runtime follows the writing, reading budget and target platform; default to 65–75 seconds for monetization-oriented work, extending up to 90 if justified. Shorter formats remain available for other objectives. The current compiler supports 21–90 seconds and 3–15 seconds per beat, not arbitrary runtime. Durations may vary by beat.
- Preserve approved design; avoid center-origin assumptions or blind layout duplication.
- Check text wrapping, clipping, effective contrast (including moving/gradient backgrounds), font availability, alignment, safe margins against actual TikTok UI, reading time and consistency. Review any shadow, blur or scrim for a concrete purpose; do not count an unmeasured effect as a contrast pass. See knowledge/design/social-typography.md.
- Check V2 approved-copy read-back and individual phrase reading windows; inspect last reveal and long static holds rather than rewarding front-loaded text. Timing QA does not prove artistic quality.
- Preview each scene at entry, midpoint and exit; review transitions and full runtime.
- Do not equate valid JSON or Finder thumbnail with correct native playback.
- Report unverified aspects explicitly; do not declare a video ready until native preview passes.

## Continuity requirement
Follow RETENTION_DESIGN.md; scene numbers and roles are internal metadata. No visible progress bars or slide counters by default. Plan and check outgoing/incoming visual states at every scene boundary.

## Creative self-review (vision optional)
The agent owns this review; do not delegate artistic judgment or hook selection to the user. Before delivery, compare two viable creative directions briefly and choose one for a stated reason. Check the opening promise and payoff, copy clarity, typography pairing/hierarchy/line breaks, optical spacing, focal point, negative space, palette, motivated visual metaphor, object/text balance, timing and boundary continuity. Look for generic template repetition, decoration without meaning, and disconnected art. Revise concrete weaknesses before compiling or recompile after bounded QA failures. No-vision agents use explicit design intent, measured rectangles, font metadata and numeric reports; do not claim to have seen a render or verified optical balance from geometry alone. If vision is available, optionally inspect actual native captures; never make it a dependency. A user native test confirms operation/playback, not necessarily aesthetic excellence. Record user feedback precisely, and never invent audience retention scores. Report unassessed artistic or native details honestly.
