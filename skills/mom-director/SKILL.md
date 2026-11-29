---
name: mom-director
description: Turn a natural-language prompt into one expressive editable MoveMatic portrait video using local Python and no required vision.
---
Read AGENTS.md, PROJECT_MEMORY.md, rules/{CREATIVE_DIRECTION,RETENTION_DESIGN,TYPOGRAPHY,SOCIAL_LAYOUT,NO_VISION,VISUAL_QA}.md, docs/CREATIVE_PLAN.md and the official local reference in full. Preflight with python3 director.py preflight; if missing, install the user's official pinned ZIP. Do not silently download or substitute code.

1. Infer platform, audience, language, emotional intent, factual constraints and desired visual tone. Default TikTok, seven internal beats, 30–45 seconds. For factual topics verify uncertain claims when possible.
2. Write an original continuous narrative. Avoid visible numbering, template labels, progress bars, and forced CTA. Plan coherent palette, context-appropriate style, line hierarchy, emphasis, staggered reveals and intentional cuts/fades. Opening text visible at joins; no unnecessary fade to blank.
3. Write plan JSON following docs/CREATIVE_PLAN.md; choose fonts from knowledge/design/typography.json by context, not topic alone. Use measured word runs and optional accent underline. Keep user copy/intent. No need for vision or external images.
4. Run python3 director.py build PLAN NEW.mvm. If errors, revise the specific offending plan (reflow/shorten, timing, contrast, palette). Retry at most three times before reporting the blocker. Never use force, bypass lint, or overwrite input/output.
5. Return the .mvm, concise design and timing description, numerical QA status and explicit native preview requirement. Do not call it publish-ready until actual playback is accepted; don't require an AI screenshot. The agent authors the plan; the compiler is not an LLM.

## Creative responsibility
The agent owns hook and narrative selection; the user need not be a hook expert. Internally consider several opening approaches (specific relatable tension, surprising truthful contrast, concrete question, or outcome), choose the one that makes a clear promise and delivers a natural payoff. Evaluate specificity, relevance, clarity in the first seconds, honest curiosity, progression and absence of filler. Do not promise or invent retention metrics. Plan a topic-relevant visual metaphor or object, depth/background treatment and meaningful motion before authoring; avoid generic decorations and the assumption that text-only is sufficient. The current general compiler cannot yet realize arbitrary objects/gradients; report that limitation rather than inventing unsupported plan fields. The relationship art study is an experiment, not a default template. Ask the user to check native playback and aesthetic preference, not to perform the agent's creative judgment.
