# Documented MoveMatic capabilities
Source: official manual and product page (see SOURCES.md). UI concepts only; mapping to serialized fields is a separate research task.
- Document / scene / nested layer hierarchy; individual scene stage and timeline.
- Layer categories: text, shapes, media, containers, camera and procedural elements.
- Text: font identity, sizing modes, wrapping, spacing and appearance. Compare Fit, Auto and Fixed in native app before mapping.
- Animation: visibility spans, entrance/exit effects, pulses, keyframes, easing and procedural behaviors. Prefer simple span effects for slide-like videos.
- Timeline: inspect snapping, ripple and retiming interactions; test keyframes and layer spans together.
- Scenes: transitions, alternate layouts, shared settings and soundtrack. Do not assume total runtime equals sum of durations.
- Export: native MP4 workflow, frame rate selection, scene or full-document output, transparency options.
- Official sample projects can provide representative fixtures for each capability.
For precise UI instructions consult the linked official manual. For exact serialization use only inspected fixtures or verified format references.
