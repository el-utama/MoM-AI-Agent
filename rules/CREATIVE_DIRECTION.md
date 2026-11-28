# Creative direction: basic functionality, expressive design
Default is a polished motion editorial, not static uniform cards. Follow user style and accessibility needs; use restraint rather than effects for their own sake.
- Identify semantic emphasis per scene (typically one or two words/phrases). Choose accent color, font contrast, size, weight, negative space or a drawn underline to convey meaning. Keep palette coherent across scenes; do not rely on color alone.
- Upstream reference describes layer-wide textColor, fontName/fontSize, textColorGradient; no per-character rich-text runs documented in inspected layer schema. For differently colored words within a phrase use independent text layers with transparent fills, measured widths, baseline alignment and explicit spaces; group when needed. Prefer separate lines for mixed font sizes. Do not invent rich-text fields. Native baseline and font availability must be verified.
- For a colored pill use text layer's own fill/cornerRadius/padding (upstream label guidance). For backgrounds prefer scene backgroundGradient or a subtle gradientField. Use shadows only for contrast. Draw purposeful underline accents with line/shape layers. Never add progress bars or scene counters by default.
- Use staggered word/line fade/slide via span effects, short scale emphasis via pulse or keyframes, or drawOn for line accents. Animate keywords in sync with meaning; maintain stable reading interval and avoid excessive simultaneous motion. Preserve visible handoff frames for transitions.
- Per scene plan focal point, emphasis, palette, typography, layout, background, effect timing, stable read time and transition intent. Vary compositions while maintaining a design system. No vision required to plan these properties.
- Validate measured text bounds, alignment, safe-zone, contrast, overlap, motion extents and timing; report uncertainties. Do not claim native rendering or aesthetic quality from structural checks.
Source for supported primitives: supplied official MoveMatic reference/movematic.md (Layer, SpanEffect, Pulse, Gradient, Recipes). Creative defaults are project guidance, not official specs.

## Continuity requirement
Follow RETENTION_DESIGN.md; scene numbers and roles are internal metadata. No visible progress bars or slide counters by default. Plan and check outgoing/incoming visual states at every scene boundary.
