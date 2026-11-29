# Creative plan — V2 default for text-led production

For the default external workflow use [the copy-paste template](../templates/EXTERNAL_EDITORIAL.md) and `python3 produce.py PACKAGE NEW_JOB_DIR`. The compiler verifies the engine itself, so do not run separate preflight for this command. For manual V2 plans use `python3 director.py preflight` once if setup is uncertain. Normal production writes the approved copy to a separate new JSON file first, then a compact art-direction plan. The compiler handles measured wrapping, phrase scheduling, and read-back verification against the frozen copy. Do not manually calculate pixels, line sizes or reveal seconds.

```sh
python3 director.py build plan.json video.mvm --script approved.json
```

`approved.json` is exactly seven beat strings (or an object with a beats array of strings or objects containing copy). Freeze the approved source before planning. Preserve words, punctuation and order; whitespace normalization is the only allowed difference. Never change the approved file to make a build pass. If a user supplies Markdown or prose, transcribe it exactly into seven beats before planning. The compiler refuses missing script, changed copy, unsupported fields and overwritten outputs.

V2 plan:

- `version: 2`, `platform: "tiktok_vertical"` or crosspost_vertical, `style` from knowledge/design/typography.json, `palette` with background/text/accent opaque RGB colors. Contrast 4.5:1 minimum.
- Exactly seven beats with `copy` (identical to the corresponding frozen beat), optional `seconds` (auto or 3–15), `layout` (focus or stack), `align` (left or center), `vertical` (0–1 safe-area placement), `motion` (cut, fade, word, rise), `handoff` (cut/fade; final cut).
- Optional `phrases`: one to eight objects with `text`, optional `role` (hero/display/body), optional `color` (text/accent), optional `motion` (cut/fade/word/rise, overrides the beat default for this phrase), optional `lines` (one to five objects with text and optional role/color inherited from the phrase). Semantic lines must join to the exact phrase; each can wrap further if required. Use hero for a short focal phrase or word, not entire paragraphs. Display/body choose the selected font pair; hero uses the display face at a larger size. Join phrase text with spaces to recover the exact beat copy. Prefer semantic clauses, not arbitrary chunks or every word; if omitted, fallback segmentation uses punctuation and word counts. Focus fits each phrase independently so a dense later phrase does not shrink the opening. Stack fits together. The compiler wraps each phrase with measured metrics, preserves hierarchy and font floors, and refuses impossible fit rather than deleting words.
- **focus** (default) replaces each phrase with a readable window. Choose cut, fade, word (native staggered word fade, .65s total, staggered rows in reading order), or rise (24px upward movement with fade, .45s). Rise is focus-only to avoid overlapping retained text. This allows reuse of the same visual region at different times. **stack** progressively accumulates phrases; cut, whole-phrase fade (.35s), or word. The opening phrase remains static and readable at entry in every mode. Use intentional variety across the story, not a compulsory alternation.
- Auto timing budgets 2.5 words/sec plus entrance fades, quarter-second rounding, minimum 3s. Explicit durations distribute reading time across phrases, cap at 3 words/sec after fades. First phrase visible at entry; later phrases arrive after the preceding phrase has a reading window. Each phrase is read once, not all words again after last reveal. Total 21–90s including nonoverlapping transitions; 65–75s preferred when justified. If it cannot fit, extend within supported limits or request an approved split; never silently condense.
- The actual official CLI read-back is checked for measured bounds, simultaneous collisions, contrast, authored scene fields, opaque visible text/group state, expected font/text, phrase visibility and reading windows, and exact approved copy. The report includes last reveal, animated text layer count and per-phrase reading windows. Rise uses native y keyframes, verifies both endpoints and monotonic easing; no native render is implied. No native render is implied.
- Current V2 supports focus/stack with optional bounded native geometric art, semantic lines, hero scale, cuts, fades, word-stagger and bounded rise; not arbitrary artwork, arbitrary motion paths, images, gradients, avatar tracks or arbitrary geometry. Avatar and existing explicit line/reveal plans continue on V1 below. Do not invent raw format fields. See [official reference lookup](MOVEMATIC_REFERENCE.md).

Working synthetic example: [plan](../examples/production_v2.json), [frozen script](../examples/production_v2_script.json). Use the schema, not its topic or artistic direction as a template.

```sh
python3 director.py build examples/production_v2.json .local/output/new-video.mvm --script examples/production_v2_script.json
```

### Native graphic art (optional per beat)

`art` reserves a separate 320px top or bottom region plus 48px gap. The compiler automatically adjusts the narrative region; focus layout is recommended for denser copy. The artwork is editable, not rasterized. Example shape:

```json
{"placement":"bottom","shapes":[{"kind":"rectangle","size":[0.2,0.32],"color":"accent","opacity":1,"radius":0.1,"poses":[{"at":0,"x":0.15,"y":0.35},{"at":1,"x":0.58,"y":0.35}]}]}
```

- 1–6 rectangles/ellipses; normalized size and top-left positions, each dimension .04–1, x+width and y+height <=1.
- Color text/accent; opacity .15–1; optional rectangle radius 0–.5 of shorter dimension. Poses start at phrase 0 and strictly increase, using valid zero-based phrase indices. Constant size, native x/y keyframes with monotonic easing at phrase changes (up to .45s). Shapes may deliberately overlap each other; they cannot overlap narrative. Safe swept bounds and authored read-back are checked. No automatic visual interpretation of shape meaning, custom path, gradient, scale animation or cross-scene sharing.
- Choose a meaningful evolving relationship rather than fill blank space with decoration. Omit art when typography alone is stronger. Numerical QA does not establish native artwork aesthetics.

## V1 compatibility (explicit lines and reveal times)
The agent writes JSON; director.py compiles it using the pinned official engine. See examples/relationship.json for a working plan. This is a documented contract, not a separately enforced JSON Schema.

- platform: tiktok_vertical or crosspost_vertical.
- style: key from knowledge/design/typography.json. Choose by mood/tone/audience; not mechanically by topic.
- palette: opaque #RRGGBB background, text and accent (both text colors must meet 4.5:1 contrast against background).
- beats: exactly seven; total planned time (scene durations + non-overlap fade durations) 21–90 seconds; default target 65–75 for monetization-oriented work, justify >75, retain shorter output for other objectives. The compiler classifies duration but does not enforce program eligibility. Each beat seconds 3–15 or "auto" (default when omitted). V1 auto uses all displayed words at 2.5 words/sec plus the latest reveal/effect allowance, rounded up to a quarter second, minimum 3 seconds. Explicit seconds are preserved if valid and meet the conservative 3 words/sec reading cap. No automatic shortening. Other beat fields: align left/center, vertical 0–1 (position within safe rectangle), handoff cut/fade (last beat cut).
- lines: one to five; role display/body; runs one to eight with text and optional color text/accent. Runs are separate same-font boxes separated by a space. Punctuation goes with its word. Only glyphs covered by upstream metrics are accepted. Newline not allowed.
- reveal: local seconds, first line 0; effect none/fade/word. Fade duration fixed .35 s. Opening frame stays visible. Underline true draws a left-origin growth under last accent run over .4 s.
- The compiler fits each line within the selected safe rectangle using measured metrics and role-dependent minimum sizes. Long copy or insufficient reading time is rejected; revise layout or extend time rather than altering approved copy. V1 text builds also check read-back against plan copy; use --script for an independent approved source. The V1 timing model requires a conservative full reread after last reveal; use V2 for progressive reading windows. Output is written only after official lint and bounded numerical QA succeed.
- No images, arbitrary keyframes, gradients, shared layers, complex effects, inline rich text or full motion continuity engine in this compiler version. Unrecognized fields in the plan, palette, beats, lines, or text runs cause a build error that identifies their location. Paths use zero-based array indices. Native preview and actual fonts must still be checked.

## Optional avatar extension (avatar_video.py)
An optional top-level avatar object selects character (one catalog ID) and cues (exactly seven arrays of {time, mood}). Each array starts at time 0, later times must equal that beat's line reveal times and be strictly increasing within scene duration. Allowed moods: neutral, happy, surprised, skeptical, sad, determined. See examples/avatar_video.json. Use `python3 director.py build PLAN NEW.mvm` for both plan types. When the avatar object is present, the build runs the avatar adapter. Omit the avatar field for text-only production. The adapter reserves a 390px lower safe area, preserves cross-scene pose, allows a short response after cuts, and runs sampled bounds checks, text QA and official lint. Reflow over-dense copy or omit avatar with user preference; never sacrifice readability. No arbitrary pose fields, imported images, lip sync or verified native render.
