# Creative plan v0.4
The agent writes JSON; director.py compiles it using the pinned official engine. See examples/relationship.json for a working plan. This is a documented contract, not a separately enforced JSON Schema.

- platform: tiktok_vertical or crosspost_vertical.
- style: key from knowledge/design/typography.json. Choose by mood/tone/audience; not mechanically by topic.
- palette: opaque #RRGGBB background, text and accent (both text colors must meet 4.5:1 contrast against background).
- beats: exactly seven; total planned time (scene durations + non-overlap fade durations) 21–60 seconds; prefer 25–45, justify >45. Each beat seconds 3–15 or "auto" (default when omitted). Auto uses all displayed words at 2.5 words/sec plus the latest reveal/effect allowance, rounded up to a quarter second, minimum 3 seconds. Explicit seconds are preserved if valid and meet the conservative 3 words/sec reading cap. No automatic shortening. Other beat fields: align left/center, vertical 0–1 (position within safe rectangle), handoff cut/fade (last beat cut).
- lines: one to five; role display/body; runs one to eight with text and optional color text/accent. Runs are separate same-font boxes separated by a space. Punctuation goes with its word. Only glyphs covered by upstream metrics are accepted. Newline not allowed.
- reveal: local seconds, first line 0; effect none/fade/word. Fade duration fixed .35 s. Opening frame stays visible. Underline true draws a left-origin growth under last accent run over .4 s.
- The compiler fits each line within the selected safe rectangle using measured metrics and role-dependent minimum sizes. Long copy or insufficient reading time is rejected; revise the plan rather than forcing it. Output is written only after official lint and bounded numerical QA succeed.
- No images, arbitrary keyframes, gradients, shared layers, complex effects, inline rich text or full motion continuity engine in this compiler version. Do not add unsupported properties to a plan. Native preview and actual fonts must still be checked.
