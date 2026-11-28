# Observed MVM format

Observed in the supplied two-scene sample, not an official schema.

- Four-byte header: hex 4d 56 4d 00, followed by UTF-8 JSON.
- Root keys: activeSceneIndex, quickLookPoster, scenes, version (2).
- Scene keys include layers, background, width, height, fps, duration, id, layoutOverrides and autoLayout.
- Confirmed manual edit: scenes[0].layers[1].text and scenes[1].layers[1].text only; parsed JSON otherwise identical. User confirmed the edited project opens and changes are visible.
- Earlier seven-scene layout attempt was rejected by the user. Coordinates, cloning, duration, keyframe semantics and transitions remain unvalidated.
- Embedded assets and preview data should be preserved. The poster may remain stale after edits.
- Do not commit original projects or embedded images. Use synthetic fixtures.
