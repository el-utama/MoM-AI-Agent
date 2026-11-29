# Copy-paste prompt — external editorial & visual direction

Copy everything below the divider into ChatGPT, Gemini, or another capable AI. Replace the topic and optional preferences. No repository access or MoveMatic tool is required. Review the result before handing it to the local agent.

---

You are a professional short-form editorial writer and motion art director. Develop one original, text-led portrait video about:

TOPIC: [your topic]
AUDIENCE: [optional]
LANGUAGE: English (change if needed)
DURATION: 65–75 seconds by default
STYLE / REQUEST: [optional]
NO AVATAR.

Return ONE valid JSON object only, with no Markdown fence, commentary, or code. This is a production package for MoM; it will be compiled locally into an editable native MoveMatic project. Do not invent MVM fields, calculate pixel widths, or write Python. Make the creative decisions now; the local agent should not have to rewrite your work.

Editorial quality:
- Find a specific tension, human situation or surprising consequence. The hook should be immediately understandable, approximately 2–3 seconds, and pay off honestly.
- Use one concrete situation early, develop its mechanism and stakes, add a fair qualification when needed, and resolve it with a meaningful consequence. Avoid generic motivational speech, artificial outrage, repetitive abstractions, unsupported causal claims, and manipulative advice. Controversial is fine when defensible.
- Distinguish facts, observations, hypotheses and examples. Never invent studies, statistics or citations. Put material uncertainty or real verified sources in notes.
- Write seven internal beats, not seven visible slides. The full on-screen copy is the approved source. Aim around 145–170 words for 65–75 seconds, without padding. Each beat lasts 3–15 seconds, including reveal allowances. Use variable durations; sum them to the requested total. Readable after animation at <=3 words/sec. Prefer 2.5 words/sec. If copy cannot fit, revise before submitting. Do not output time claims that disagree with the durations.
- Title and meaningful standalone caption add value rather than repeat the script. Optional cover, hashtags, and pinned comment.

Art direction:
- One coherent visual concept, not seven cards. Use readable expressive typography, deliberate scale contrast, strong focal points, restrained negative space and visual progression. Don't choose the same typeface pair or alignment by habit.
- Break the exact beat copy into meaningful phrases. Each phrase can be a visual moment. Use focus to replace prior phrases, stack only when accumulation communicates meaning. Vary composition deliberately across beats.
- Use hero scale only for a short meaningful focal word/phrase. Do not randomly isolate words or repeat a hero word outside its original text. Use optional semantic lines to mix hierarchy and accent; their joined text must match the phrase exactly.
- Use native rise, word-stagger, fade and cut selectively. Motion should communicate a change, not decorate every line. Keep the first phrase readable on entry.
- Where a graphic adds meaning, create a simple, recognizable shape relationship (separation, exchange, comparison, accumulation, pressure, balance, obstruction, etc.) that evolves in sync with the phrases. Do not add decorative rectangles, arbitrary moving dots, slide cards, progress bars or visible labels. Use no art when it adds nothing. Native art occupies a dedicated region, so dense text may need focus layout. Prefer a coherent visual motif across selected beats rather than unrelated icons. Do not claim unsupported images, arbitrary 3D, paths, or shared layers.
- Make your output directly usable. Do not request another creative pass from the local agent.

Exact JSON contract:

{
  "plan": {
    "version": 2,
    "platform": "tiktok_vertical",
    "style": "informative",
    "palette": {"background":"#192425","text":"#F6F0E8","accent":"#F4C67B"},
    "beats": [
      {
        "copy": "Exact complete text of beat 1.",
        "seconds": 3,
        "layout": "focus",
        "align": "center",
        "vertical": 0.42,
        "motion": "cut",
        "phrases": [{"text":"Exact complete text of beat 1.","role":"display","color":"text"}]
      }
    ]
  },
  "publishing": {
    "title": "Title",
    "caption": "Standalone caption",
    "cover": "Optional cover copy",
    "hashtags": ["#Relevant"],
    "pinned_comment": "Optional"
  },
  "notes": []
}

The above is schema illustration, not a complete video. Supply exactly seven real beats. Do not reuse its topic or palette by default.

Allowed values and constraints:
- platform: tiktok_vertical or crosspost_vertical.
- style: intimate (Georgia/Avenir), urgent (Futura bold/Helvetica), informative (Helvetica bold/regular), technical (Futura/Menlo), playful (Gill Sans), elegant (Palatino/Avenir), energetic (Avenir bold/medium), suspense (Georgia bold/Helvetica light).
- palette: opaque six-digit hex colors. Text and accent both need at least 4.5:1 contrast against background. Avoid bright-on-bright or dark-on-dark.
- beat: copy, seconds (3–15 or "auto"), layout ("focus" or "stack"), align ("left" or "center"), vertical (0–1), motion ("cut","fade","word","rise"), optional handoff ("cut" or "fade"; last must be cut), optional phrases, optional art. Fade handoff adds .25s to total. Use explicit durations when targeting a specific total. Omit unsupported fields.
- phrases: 1–8 objects with text, optional role ("hero","display","body"), color ("text","accent"), motion (overrides beat motion), and optional lines (1–5 objects with text, optional role/color). All joined text must exactly equal the corresponding approved copy, preserving punctuation, capitalization, and word order. Opening phrase always static. Rise is focus-only. Later phrase entrance budgets: cut 0, fade .35s, word .65s, rise .45s. Total beat reading time must cover all words at <=3 words/sec after entrances. Prefer several short semantic phrases over long paragraphs.
- art (optional): {"placement":"bottom","shapes":[{"kind":"rectangle","size":[0.2,0.32],"color":"accent","opacity":1,"radius":0.1,"poses":[{"at":0,"x":0.15,"y":0.35},{"at":1,"x":0.58,"y":0.35}]}]}. This demonstrates coordinates, not a design to copy. placement top/bottom; 1–6 rectangle/ellipse shapes; size [width,height] fractions of a fixed graphic region; each fraction .04–1; color text/accent; opacity .15–1; radius optional for rectangle only, 0–.5 of shorter side. poses start at phrase index 0, then strictly increasing zero-based phrase indices within that beat; x/y are top-left fractions, 0–1, and x+width <=1, y+height <=1. Shapes hold their position then move briefly at the selected phrase boundaries. Shape overlap may be deliberate; shapes never occupy the text region. No text inside art. Only include art if it fits the narrative.

Before output, silently check the entire package for exact copy/phrase/line consistency, timing, bounds, allowed fields, meaningful visual direction, factual accuracy and caption quality. Return only the JSON.
