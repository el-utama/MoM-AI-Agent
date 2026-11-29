# Retention-driven motion design

User requirement: seven scenes are internal authoring units, not visible slides. The output should feel like one continuous video.

## Defaults
- Never add scene counters (01/07), progress indicators, scene-role labels, page numbers, or slide navigation motifs unless explicitly requested. These are internal metadata, not artwork.
- Keep continuity through recurring visual anchors, consistent palette, background, typography and aligned positions. Let compositions evolve with the narrative rather than resetting every scene.
- Use progressive reveals, semantic highlights, meaningful timing, and selective contrast shifts. Carry a question or idea naturally into its resolution; do not manufacture misleading suspense.
- Plan outgoing and incoming states together: retained objects, position, scale, color, opacity and timing. Match background and anchor states at joins unless a deliberate cut serves the story. Verify shared-layer and transition semantics using the official reference and native tests; never assume cross-scene persistence.
- Avoid repetitive entrance/outro patterns, unnecessary fades to blank, template-like cards and compulsory CTA. A deliberate cut can work better than an elaborate transition.
- Preserve readability and safe zones through motion. Leave sufficient stable reading time per semantic phrase; a complete reread after the final reveal is not necessary in V2. Use focus replacement or progressive stack when motivated by the story. Do not optimize retention by hiding essential information or rushing copy.
- End naturally; optional loop continuity only when suitable. No guarantee of audience retention without real performance data.

## Non-vision QA
For every boundary, document outgoing/incoming focal point, retained elements, background, positions and transition intent. Compare numerical states and timing where supported. Flag abrupt unintended resets, repeated motion and blank gaps. Native playback and human acceptance remain required to verify perceived continuity. Internal scene indices in CLI reports are fine; never display them in the video by default.

## Narrative depth and editorial copy
The user prefers substantive English storytelling over disconnected, minimal quote cards. When the topic benefits from it, plan an editorial headline plus explanatory copy for each internal beat: a specific opening tension, concrete everyday observations, progressive development, a nuanced reframing/payoff, and an earned ending. Each beat must add meaning rather than paraphrase the previous one. An authentic dilemma or question can invite reflection; engagement prompts are optional. Do not mechanically reuse a relationship-story structure for other topics. Avoid universal psychological diagnoses, unsupported causal claims and exaggerated absolutes; distinguish a creative interpretation from an established fact.
Treat content depth and playback duration as separate requirements. Estimate total readable words and stable display time before layout. Do not squeeze full-length carousel copy into an arbitrary duration by shrinking type or rushing reveals. If original copy is supplied for use, preserve it; propose a longer runtime or explicitly distinguish a condensed adaptation. The current compiler supports seven beats, 21–90 s total, 3–15 s each; default 65–75 s for monetization-oriented work, justify >75 s and preserve shorter formats for other objectives. Add substance, never padding. These are implementation and creative defaults, not universal platform requirements. Report unsupported durations rather than bypassing validation. For video, reveal supporting text in meaningful clauses and preserve enough stable reading time. A headline/subtext hierarchy does not require visible slide boundaries or role labels.

## Opening momentum
Aim for a readable opening hook within roughly 2–3 seconds when the content permits. Introduce the next meaningful idea immediately; a longer internal scene is acceptable only when copy, motion and narrative progression continue inside it. Allocate stable reading windows per clause; do not make viewers wait through an empty or unchanged opening. These are editorial heuristics, not measured audience-retention guarantees.
