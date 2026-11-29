# Social typography and text protection
Research reviewed 2026-11-29. Distinguish source guidance, MoM design heuristics, and native-tested behavior.

## Research and implications
- Adobe Express social graphics: https://www.adobe.com/express/learn/blog/design-tips-for-social-media-graphics — clear hierarchy, consistent styles, spacing and mobile-first readability. Choose type for the subject and audience; avoid ornamental detail that disappears on a phone.
- UC Davis social accessibility: https://communicationsguide.ucdavis.edu/departments/social-media/best-practices/accessibility/graphics — sufficient contrast, smaller-device review, meaningful text display time and no reliance on color alone.
- W3C WCAG 2.2 SC 1.4.3: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html — 4.5:1 for ordinary text and 3:1 for qualifying large text. This is a web accessibility reference, not a TikTok-specific regulation. MoM conservatively targets at least 4.5:1 for all essential text; do not translate WCAG point thresholds directly into video canvas pixels. W3C halo technique: https://www.w3.org/WAI/WCAG21/Techniques/general/G18
- Nielsen Norman Group: https://www.nngroup.com/articles/text-over-images/ — overlays, local background blur and text shadows/outlines can improve separation; consider worst-case imagery. UX guidance adapted to moving media, not a measured social-video retention result.
- Material Design imagery: https://m1.material.io/style/imagery.html — localized translucent scrims and context-dependent opacity; avoid unnecessarily obscuring imagery. No fixed opacity works everywhere.
- TikTok performance ad guidance: https://ads.tiktok.com/resources/help/article/creative-best-practices?lang=en — use text overlays for context; recommends 5–10 words/sec in its ad context. Do not adopt that as a reading-speed requirement for dense silent editorial videos. MoM retains its conservative <=3 words/sec stable reading heuristic and adjusts downward for dense material.

## Decision policy (MoM heuristics)
1. Choose a legible face, weight, meaningful line breaks and contrasting text/accent colors; move text to a quiet background region before adding effects. On light solid backgrounds, dark typography often looks cleaner than white typography with a heavy shadow.
2. Use no shadow where separation is already strong. For moderate complexity, try a subtle native shadow only if it improves separation or suits depth. Do not rely on an unmeasured shadow to rescue failed contrast.
3. Prefer a localized dark/light scrim or opaque text backing for unreliable contrast; use the weakest treatment that meets the required contrast. Use blur on background art (or a decorative duplicate), not on readable glyphs. Blur reduces detail, not necessarily luminance. A tint may still be needed.
4. Reserve outlines/glows for deliberate styles; never assume a layer box stroke is a glyph outline. Do not invent unsupported text-stroke properties. Highlight meaning through color plus size, weight or emphasis where useful; avoid uniform heavy effects and keep semantic accent colors legible.
5. Assess effective foreground/background contrast across all visible times, including gradients, moving art and transitions, not merely scene background color. For known opaque colors use WCAG relative luminance; for known layers account for alpha and compositing. For unknown imagery or blend behavior mark unverified, request actual native review or use a known opaque backing. A geometric/contrast calculation is not proof of aesthetics. Consider shadow/blur extents when checking clipping/safe zones; never count them as text bounds.
6. Review at simulated phone size, use actual native preview where available, and report uncertainty honestly. No AI vision required for choosing conservative construction.

## Official MoveMatic implementation
Source: supplied pinned official bundle, reference/movematic.md, Typography & composition and Layer fields (lines 31–43, 141–187). Documented, not native-tested here.
- Layer shadow and textShadow enums: none, low, medium, high. The reference says shadow falls on glyphs when fill alpha is zero, otherwise shadow falls on the box and textShadow on glyphs.
- blur is Gaussian blur radius in points applied to the layer. Use it on background/decorative layers, not a readable text layer.
- Text layers support fill, padding, cornerRadius, fontName, fontSize, letterSpacing, lineHeight, and textColorGradient; Trim is for single-line text, wrapped copy requires explicit width/height.
- Use actual enum values, no invented custom radius/offset/color for shadow or glyph-outline fields. Native appearance and bounds of presets still need testing.
- V2 now implements measured opaque marker backing, inline emphasis and two-color background/glyph gradients, with conservative contrast bounds across the full endpoint color envelope. General shadow/scrim/blur and arbitrary compositing remain unsupported. Native metrics and appearance still require playback.
