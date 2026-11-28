# Retention-driven motion design

User requirement: seven scenes are internal authoring units, not visible slides. The output should feel like one continuous video.

## Defaults
- Never add scene counters (01/07), progress indicators, scene-role labels, page numbers, or slide navigation motifs unless explicitly requested. These are internal metadata, not artwork.
- Keep continuity through recurring visual anchors, consistent palette, background, typography and aligned positions. Let compositions evolve with the narrative rather than resetting every scene.
- Use progressive reveals, semantic highlights, meaningful timing, and selective contrast shifts. Carry a question or idea naturally into its resolution; do not manufacture misleading suspense.
- Plan outgoing and incoming states together: retained objects, position, scale, color, opacity and timing. Match background and anchor states at joins unless a deliberate cut serves the story. Verify shared-layer and transition semantics using the official reference and native tests; never assume cross-scene persistence.
- Avoid repetitive entrance/outro patterns, unnecessary fades to blank, template-like cards and compulsory CTA. A deliberate cut can work better than an elaborate transition.
- Preserve readability and safe zones through motion. Leave sufficient stable reading time. Do not optimize retention by hiding essential information or rushing copy.
- End naturally; optional loop continuity only when suitable. No guarantee of audience retention without real performance data.

## Non-vision QA
For every boundary, document outgoing/incoming focal point, retained elements, background, positions and transition intent. Compare numerical states and timing where supported. Flag abrupt unintended resets, repeated motion and blank gaps. Native playback and human acceptance remain required to verify perceived continuity. Internal scene indices in CLI reports are fine; never display them in the video by default.
