# Cross-model editorial benchmark v1
No provider integration, API key, vision, or paid model required. Run inside the same local checkout using OpenCode, Origami, Hermes, or any agent capable of reading local files. Their actual skill loading and model compatibility are not verified. Explicitly point the agent to the files instead of relying on auto-discovery.

## Protocol
This is an explicit diagnostic workflow, not the normal production path. Preserve the detailed standard arm for comparison; test fast as a separate arm with the same case and output contract. In fast arm load only skills/mom-fast-editorial/SKILL.md after mandatory host instructions; no reviewer subagent inside generation. For fair comparison evaluate completed drafts separately and record generation wall time apart from review time.
Use the same case, target audience, language, output contract, approximate budget and tool availability in both arms. Start fresh sessions; do not show the other draft. Baseline: give the case and output contract, ask for the strongest draft without repository examples/workflow. If the host automatically loads AGENTS.md, use a neutral folder for baseline. Enhanced: additionally read the editorial writing skill, content packaging skill, and selected reference files; record which were loaded. Use standard mode first. Test intensive mode separately only if useful. Record exact model ID/provider, host, settings, date, elapsed time, token usage if exposed, and errors. Randomize labels A/B; compare blind if possible. Reviewers should quote actual strengths and defects. An AI reviewer is a proxy, not independent ground truth; do not ask a model to grade its own answer as sole evidence. Evaluate repeated runs if budget permits; do not infer broad model rankings from one case.

## Common output contract
Save a single JSON file (no markdown fences) with title, hook, thesis, caption (all strings), beats (seven objects with copy and numeric seconds), optional pinned_comment, evidence (list of claim/source/status records), editorial_notes. First beat is hook only and should equal hook; prefer 3 seconds. Total >60 and <=90, prefer 65–75s. Keep copy readable and substantial; no filler, fake research, or padded waits. English. If evidence is unavailable, use qualified observations or explicit hypothetical examples, not invented facts. The first benchmark tests writing only, not native artwork. Do not generate a video yet.

Set `evidence` to an array of objects with `claim`, `source` and `status`. Use nonempty strings for the claim and status. Use a nonempty source string when citing material and `null` when no source is available. Use `[]` when there are no evidence records. The checker also accepts older drafts that omit `evidence`. It checks record structure, and reviewers assess whether the source supports the claim.

## Run structural checks
```
python3 editorial_check.py draft.json
```
A pass means the required shape, approximate word budget and planned runtime were checked. It does not establish legibility after animation, factual accuracy, originality, commercial success, or good writing. Actual creative-plan and native QA remain required.

For the optional local randomized reviewer packet, see [BLIND_REVIEW.md](BLIND_REVIEW.md).

## Blind review rubric
Use 0 = fails, 1 = adequate but specific weakness, 2 = strong, for each: hook specificity and honest promise; depth and concrete examples; progression without repetition; nuance/evidence; natural voice; earned ending; caption adds value; instruction compliance and pacing. Cite a passage and explain each judgment. Flag fatal issues separately (invented evidence, unsupported high-stakes claims, misleading hook, unreadable pacing). No aggregate score can override a fatal issue. Do not call these validated engagement predictions. Record preference A/B/tie and reasons; unknown remains unknown. Track structural pass rate separately. Keep actual results local and private.

## Cases (held out from reference drafts)
1. Hard work versus economic opportunity: challenge the idea that effort guarantees wealth without dismissing effort or inventing statistics.
2. The pressure to be productive during rest: make a thoughtful distinction between recovery and avoidance.
3. Why a good argument may not change a person's mind: avoid diagnosing strangers or generalizing across everyone.
4. A family group chat sharing a sensational headline: make the story concrete and constructive without inventing current news.
5. Why repairability matters when choosing an everyday product: explain a practical tradeoff without unsupported brand or price claims.
6. The difference between being busy and making progress: a specific professional observation, no generic productivity speech.
7. A controversial current news topic supplied at run time: verify facts from reliable sources; if no browsing or source packet is available, mark this case blocked rather than fabricate.

For a quick initial comparison use cases 1 and 4. Full suite is optional. Use separate benchmark sessions for each model and arm. One user-reported enhanced standard MiniMax-M3.1-Flash case 1 run passed structural checks and received a proxy review with reservations; no baseline, so no comparative conclusions. Do not treat it as a validated performance benchmark.
