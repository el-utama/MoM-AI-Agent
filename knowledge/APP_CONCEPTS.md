# MoveMatic app concepts
Official manual and product page (SOURCES.md); exact schema from pinned upstream reference.
- Documents contain scenes and nested layers, each with a local timeline.
- Text and shapes support typography, styling, spans, keyframes and effects.
- Trim measures single-line text; wrapped text requires explicit box sizing.
- Shared layers can persist across transitions but their animations use scene-local clocks. Do not assume continuous keyframes across scenes.
- Transitions may overlap scene time or freeze boundary frames; keep opening and closing frames intentional.
- Native MP4 export remains in MoveMatic. No alternate renderer.
See official reference and PROJECT_MEMORY.md for documented vs native-verified behavior.
