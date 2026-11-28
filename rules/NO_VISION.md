# No-vision authoring contract
Vision is optional. Require only text reasoning, file access and Python execution (or a human operating CLI).
- Prefer known solid backgrounds or explicitly described user-approved assets. Never infer photo content or contrast from filename.
- Plan scene roles, copy, time and bounding rectangles before patching. Use explicit top-left layout and parent-relative coordinates per upstream reference, account for transforms, anchors and groups. Avoid complex dynamic layouts until verified.
- Default portrait project policy: 1080x1920, content rectangle x=90..900, y=160..1550 (conservative project heuristic, not official TikTok UI specification). Keep key text within it; decorative backgrounds may bleed. Recheck against actual platform.
- Use one or two font families; size hierarchy around 1.4x; short headlines, wrapped body with explicit width; prefer upstream measured fonts. After Trim fitting, inspect actual box size and reposition. Unknown glyph metrics, wrapping, effects and fonts are uncertainties.
- Compute bounding rectangles and pairwise collisions for simultaneously visible text. Permit intentional background overlays only. Check margins, alignment, contrast on known solid fills (target 4.5:1 for body), and reading time (initial heuristic <= 3 words/sec during stable visibility).
- Prefer simple fades/slides; reserve stable reading interval; account for scene pauses and transitions. Do not assert total time from scene durations alone.
- Validate using upstream CLI with lint, inspect warnings and generated geometry. Record structural, numeric layout, and native visual results separately. Numeric checks cannot certify aesthetics or image legibility.
- A human may preview/export in MoveMatic; absence of AI vision is not a blocker to producing a candidate. Do not require a screenshot-capable model. No unverified promise of native visual quality.
