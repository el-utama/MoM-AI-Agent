---
name: movematic
description: Create and edit MoveMatic (.mvm) motion-graphics documents — animated title cards, product-UI demos with a moving cursor, promo scenes, lower thirds, confetti and particle effects. Use whenever the user mentions MoveMatic, attaches a .mvm file, or asks for an animation or scene to open in MoveMatic.
---

# MoveMatic

MoveMatic is a macOS motion-graphics editor for product-UI animation. A
`.mvm` document is the four bytes `MVM\0` followed by JSON: scenes, each
holding layers (shapes, text, images, cursors, groups, particles…) that are
animated with keyframes, visibility spans with in/out effects, pulses,
behaviors and motions.

This skill does what MoveMatic's built-in assistant does, on a file instead
of an open window: read a document, change it, or build one from scratch,
then hand the user a `.mvm` to open in MoveMatic.

## Before you write anything

Read `reference/movematic.md` in full. It's the in-app assistant's own
reference: the document schema, the enum values the app accepts, how
effects and motions behave, recipes, and the layout and typography rules
your scenes should follow. It's long, and it pays for itself: MoveMatic
skips anything it can't decode **without an error**, so a guessed field shape
doesn't fail. It quietly disappears.

## The script

All reading and writing goes through `scripts/mvm.py` (Python 3, standard
library only), run from this skill's folder. Never write a `.mvm` by hand:
the script adds the header, checks the result against MoveMatic's
decoder, and sizes text the way the app does.

```bash
python3 scripts/mvm.py new OUT.mvm --width 1920 --height 1080 --fps 60 --duration 6 --background "#101114"
python3 scripts/mvm.py info FILE.mvm                  # scenes + layer tree with ids
python3 scripts/mvm.py read FILE.mvm [--scene N] [--layer ID]   # JSON, media elided
python3 scripts/mvm.py patch FILE.mvm ops.json [--scene N] [-o OUT.mvm]
python3 scripts/mvm.py validate FILE.mvm [--lint]
```

## Workflow

1. **Get the document.** For an attached `.mvm`, work on a copy in your
   working directory. For a new one, use `new`. Most work is one scene; set
   `--duration` to the length the piece needs.
2. **Look before editing.** `info` gives the layer tree, front to back, with
   every id; `read` gives the full JSON of a scene or a single layer. Copy ids
   from that output. Never type one from memory.
3. **Write one ops file per change and `patch` it.** Prefer one patch with
   several operations over many small ones. The op shapes are in the
   reference ("Patch op shapes"). These extras apply to files only:
   - `add_layer` also takes `"parent_id"` (add inside a group, in its
     coordinates) and `"index"` (0 = backmost; default is frontmost).
   - A new image layer can carry `"imagePath": "/path/to/file.png"`
     (PNG, JPEG or SVG). The script embeds it and sets the height from
     the image's aspect ratio. An SVG stays vector, so Draw On / Erase
     Off can trace it — write one yourself for icons, marks and simple
     illustrations you want drawn on. `{"op": "set_image", "layer_id", "path",
     "width"?}` replaces the picture in an existing layer.
   - `{"op": "center_layer", "layer_id", "axis": "x" | "y" | "both"}`
     centers a layer in the scene, or in its group.
   - `{"op": "add_scene", "scene": Scene, "index"?}`,
     `{"op": "delete_scene", "scene_index"}`,
     `{"op": "set_active_scene", "scene_index"}`. Other ops act on the
     active scene, or on the one named by `--scene N`.
   - A top-level layer with `"sharedAcrossScenes": true` is kept in
     every scene, as in the editor: after each patch, the patched
     scene's shared layers are copied (same id) over every other
     scene's, missing ones are added, and one you deleted or switched
     off is removed from the others. Edit a shared layer in one scene
     only; `patch` reports which scenes it mirrored into.
   Records you add without an `id` get one. `patch` prints the ids of every
   layer it created. Use those ids for follow-up edits.
4. **Read what `patch` prints.** If a change would make MoveMatic drop data
   (for example, one malformed keyframe makes the app throw away **every**
   keyframe on that layer), `patch` writes nothing and says why. Fix the ops
   and run it again. Don't pass `--force` to get past it. Warnings are worth
   acting on too: an unknown enum value falls back to a default, a layer box
   runs off the canvas, a motion points at a layer that doesn't exist.
5. **Deliver the file** where the user can download it (on claude.ai, save
   it in `/mnt/user-data/outputs/`). Then describe the result in a few
   lines, as a timeline: what appears when, and how it moves. You can't
   preview it, so don't say it "looks" any way. Say what you built.

## Things that differ from the in-app assistant

- **No playhead.** The reference says to start animations at
  `playhead_seconds`. A file has no playhead, so time things from the
  scene's start, or from wherever the user says.
- **No selection.** "This layer" can't be resolved from a click. Match the
  layer by name or kind, and ask when two or more could fit.
- **Several scenes are fine.** The in-app assistant edits one scene at a
  time. Here you can add scenes and set each one's `transition` for the
  handoff to the next.
- **Text boxes are sized for you.** For a text layer with
  `"textAutoFit": true`, `patch` sets `size` from macOS font measurements,
  the same way the editor does. The editor only does this after an edit, so
  a box guessed at would otherwise stay wrong. Send any `size`, then run
  `center_layer` (or compute `x` from the size `info` reports) to place the
  layer. The measurements cover the system font (`"fontName": ""`),
  HelveticaNeue (-Light, -Medium, -Bold), Helvetica, AvenirNext (-Regular,
  -Medium, -DemiBold, -Bold), Futura (-Medium, -Bold), GillSans,
  Arial (`ArialMT`, `Arial-BoldMT`), Georgia, Palatino, Times New Roman
  and Menlo. Use these unless the user names a font they have. Any other
  font is sized with system-font measurements and refit by MoveMatic on the
  first edit.
- **Media.** PNG, JPEG and SVG images are embedded in the file, so they
  travel with it. Video and audio layers point at a file on the user's Mac, so
  don't create them. Leave existing ones alone.

## Editing a file on the user's Mac

If you're editing the user's file in place (in Claude Code, say), ask them
to close it in MoveMatic first, or write to a new file name. Otherwise the
copy open in the app can overwrite your changes the next time it saves.

## Checking your work

`validate --lint` runs every check `patch` runs, on every layer: data the
app would drop, values it would ignore, timing outside the scene, and boxes
off the canvas. Run it before you hand over a document you built.
