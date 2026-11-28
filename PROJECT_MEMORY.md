# Project memory — active state (2026-11-28)

## Goal
MoveMatic only. One natural-language prompt -> one expressive continuous editable vertical video, seven internal beats, target 30–45 seconds. Local-first, no required API/vision, no alternate renderers. User wants semantic highlighting, fonts matched to topic/mood, meaningful effects and NO visible 01/07, progress bars or slide feel.

## Evidence and decisions
- Original two-scene project: manual visible text test confirmed by user; earlier seven-scene layout attempt rejected. No native validation of new generated scenes yet.
- Official ZIP supplied by user: reference/schema/font metrics/CLI inspected and pinned locally. No explicit redistribution license found. Official tutorial listing/manual reviewed, videos not all watched. Showcase/AllFeatures not acquired.
- Deep audit at 75723ca: legacy instructions conflicted with official path; official lint accepted some bad bounds/collision/timing examples; numerical QA required. Native render still unavailable.
- Social presets distinguish heuristic masks vs official ad guidance; do not guarantee organic placement visibility.
- 2026-11-28 refactor: canonical master skill, context-aware font pairs using upstream measured names, pinned local installer/preflight, director.py plan compiler, bounded QA and example. Seven-scene relationship candidate produced locally, planned 35.75s, Georgia/Avenir Next, two-color words, reveals and animated underlines, no counters. Official lint valid without warnings. Local 6 tests passed (2 legacy + 4 director); negative cases collision, unsafe bounds, timing, contrast and overwrite. Actual native appearance, font availability and perceived continuity unverified. No generated .mvm or upstream bundle committed.

## Next acceptance gate
Open candidate MoM_Relationship_MVP_v02.mvm in MoveMatic, verify seven scenes, fonts, word spacing, colors, underlines, playback, transitions, total runtime and natural narrative continuity. Save round trip if useful. Record actual user feedback before extending effects.
Current compiler is restricted to solid palettes, simple measured text lines and underlines, cut/fade, TikTok/crosspost portrait. It is not an arbitrary MVM QA engine or LLM service; agent authors the plan and handles revisions. No fully autonomous repair or end-to-end native acceptance yet.
