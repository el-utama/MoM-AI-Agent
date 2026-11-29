---
name: mom-editorial-writing
description: Develop original, substantive short-form video narratives and critique them before MoveMatic visual authoring; no vision or external AI service required.
---
# Detailed writing-first workflow
For routine production use skills/mom-fast-editorial/SKILL.md instead. This detailed workflow is for explicit standard/intensive requests and benchmark runs; do not load it automatically in fast mode.
English by default. Follow the requested language, audience, subject and tone. The user supplies a topic or brief, not a mandatory hook, plot or artistic judgment.

1. Establish the central thesis in one sentence, the intended audience, the viewer's reason to care and the insight or payoff. For factual subjects verify material claims with reliable sources when available; if unavailable, qualify uncertainty. For relationship/psychological content, distinguish observed behavior from inferred motives; do not diagnose strangers or present speculation as fact.
2. Develop two genuinely different narrative angles and at least three distinct opening approaches. Select the one that promises a specific worthwhile payoff, sounds natural, and does not depend on misleading suspense or exaggerated certainty. Do not display alternatives unless requested.
3. Write a complete coherent draft before planning visuals. Each internal beat must have a distinct narrative function. Use a headline and meaningful supporting copy when the topic warrants it: the supporting copy should illustrate, explain, complicate or advance the headline rather than repeat it. Prefer tangible actions, concrete examples, contrasts, and original insight over generic aphorisms. Develop tension or understanding progressively; use a reframing only if earned. End with a payoff, implication, authentic dilemma or question, not a compulsory CTA. Seven beats are a production default, not a universal writing formula.
4. Critique and revise the draft against the editorial gate below. For long copy, estimate reading time per beat and total stable display time using the project reading heuristic (up to 3 words/sec, slower for dense material). Time needed is a lower-bound estimate, not a guarantee. Do not shorten the user's supplied text without permission, hide copy, shrink text below readability limits, or rush motion to fit the compiler. For original writing, reconcile runtime and depth by editing redundancy first; when needed report that longer runtime or a richer supported layout is required. Keep full editorial draft distinct from any condensed on-screen adaptation.
5. Allocate duration per beat: estimate stable reading time from its actual visible copy and complexity; allow time for entry/reveal and transitions where they consume readable time. Short beats can be brief; dense beats need longer. Avoid identical timing by default, but use it if justified by content. Respect requested runtime and platform limits; report incompatible requirements rather than compressing unreadably. Default to 65–75 seconds for monetization-oriented work; extend beyond 75 only when warranted, and retain shorter formats for explicit requests or different objectives. Add substantive insight rather than repetition or dead time to reach the intended length. The current seven-beat compiler accepts unequal 3–15 second beats and 21–90 planned seconds total. Use seconds: "auto" for conservative 2.5 words/sec plus reveal allowance, or justified explicit seconds; manual timing must meet the 3 words/sec cap. Longer or shorter requirements outside this supported range need a tested extension.
6. Hand the selected narrative, emphasis candidates and timing requirements to the master director. Visual design should support the meaning of the words. Never add visible scene labels/counters.

# Editorial quality gate
For each criterion record pass/revise and a concrete textual reason; revise weak passages before authoring. This is qualitative self-review, not a validated performance score.

- Hook: clear and specific, creates a relevant unresolved tension or promise without misleading the viewer.
- Substance: each beat contributes new information, observation, or emotional development; no redundant quote cards.
- Specificity: meaningful detail, concrete situations or credible evidence where appropriate.
- Progression: logical or emotional links between beats; the script reads naturally as one continuous piece.
- Nuance: calibrated claims, no invented facts, diagnoses, or unwarranted absolutes.
- Voice: natural idiomatic language, precise verbs, varied sentence rhythm; avoid clichés, filler and formulaic AI phrasing.
- Payoff: opening promise resolved; ending follows from the content.
- Delivery: realistic reading budget, meaningful line breaks and emphasis, no content sacrificed silently for layout.

Do not call writing good simply because it passes a technical validator. No claims of measured retention without actual analytics. The agent is responsible for editorial judgment; user review is optional. If source material is provided, retain its meaning and explicit constraints. A positive relationship example is a preference reference for depth, not a mandatory template or permission to publish the user's copy.

## Engagement objective
Read knowledge/editorial/engagement-and-revenue.md. Prefer angles that give viewers a worthwhile reason to watch, share, save or discuss, and suit the intended revenue route. Controversy may challenge a belief or expose a genuine dilemma but is optional; do not manufacture hostility, mislead, or treat comments as equivalent to income. Coordinate hook and payoff with the publication copy skill.

## Compact execution for constrained models
Read knowledge/editorial/writing-patterns.md and only one relevant section of knowledge/editorial/reference-drafts.md. Keep examples as craft references, not reusable copy. Detailed standard: 2 angles, 3 distinct hooks, one complete draft, critique, at most one revision. Intensive: up to 3 angles, 5 hooks, at most 3 revisions; escalate only for a named defect. Preserve the brief and evidence across passes; do not dump every reference into the prompt. If defects remain after the budget, report them rather than pretending the editorial gate passed. When testing models, use benchmarks/editorial/README.md; editorial_check.py verifies only structural constraints of the benchmark JSON. Production still follows the creative-plan contract and QA. No automatic evaluator or paid model is required. Self-critique is not independent evaluation.
