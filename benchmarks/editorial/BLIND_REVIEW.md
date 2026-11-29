# Local blind comparison

Use the existing README protocol and cases. This is opt-in diagnostic tooling only; Fast Editorial Mode is unchanged. No model calls or automatic creative scoring.

1. Run baseline and Fast in separate fresh sessions using the same case, model, language, audience, output contract and settings. Use case 1 and 4 first. Record model ID, host, arm, wall time and tokens (if available) privately. Save each raw JSON draft and the common brief locally. Do not silently repair failed drafts or discard them.
2. Run `python3 editorial_check.py` on each draft. Save errors and warnings separately; do not provide them to the blind reviewer before review.
3. Create the randomized packet (use a fresh output directory):

```sh
python3 editorial_compare.py --brief .local/benchmark/brief.txt --first .local/benchmark/baseline.json --second .local/benchmark/fast.json --first-label baseline --second-label fast --out .local/benchmark/review-01
```

4. Give only `review.json` to a separate reviewer/session. Prompt: "Review both candidates against the supplied brief and rubric. Follow all review instructions. Assess hook, script and caption separately. Quote the drafts and explain the judgments. Return the completed review only." Save the review before consulting `private_key.json`. The tool removes run labels, checker output and extra metadata fields, but cannot hide identity clues inside actual prose or sources; inspect the packet for accidental disclosure without silently altering content.
5. Reveal the key; record preference and rationale for each component, fatal issues, structural results and generation/review time separately. Repeat on the same cases for other models. If both drafts fail, do not declare a winner. A reviewer score is a proxy, not a retention or revenue measurement. A second reviewer is optional for disputed decisions.

Keep generated drafts, run keys and reviews local. Do not load benchmark files for routine creation. Do not infer model rankings until comparable runs exist.
