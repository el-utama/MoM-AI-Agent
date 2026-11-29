#!/usr/bin/env python3
"""Read, create, edit and validate MoveMatic (.mvm) documents.

A .mvm file is the four bytes "MVM\\0" followed by the document as
JSON. MoveMatic's decoder is lenient in a way that hides mistakes: a
bad keyframe, span, pulse, behavior or motion makes the app drop that
layer's WHOLE array of them, and a bad scene makes the whole document
open as one blank scene, all without an error. `validate` (run after
every `patch` and `pack`) reports exactly those cases, so a file this
script writes opens the way it was written.

Commands (run with -h for options):
  new FILE        create an empty document
  info FILE       scenes and the layer tree, with ids
  read FILE       a scene (or one layer) as JSON, media blobs elided
  patch FILE OPS  apply operations from a JSON file ("-" = stdin)
  validate FILE   report what MoveMatic would drop or ignore
  unpack FILE OUT.json / pack IN.json FILE   raw JSON round trip
"""

import argparse
import base64
import copy
import json
import math
import re
import struct
import sys
import uuid
from pathlib import Path

MAGIC = b"MVM\x00"
# Generated from MoveMatic's Swift decoders by scripts/build-skill.py.
SCHEMA = json.loads((Path(__file__).with_name("schema.json")).read_text())
ENUMS = SCHEMA["enums"]
# Glyph widths and line metrics from macOS, measured at METRICS["size"] pt.
METRICS = json.loads((Path(__file__).with_name("fonts.json")).read_text())
UUID_RE = re.compile(r"^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$")
# Keys holding large base64 payloads, elided by `read` and `info`.
BLOB_KEYS = {"imageData", "videoBookmark", "embedSceneData", "quickLookPoster"}
RECORD_ARRAYS = ("keyframes", "spans", "pulses", "behaviors", "motions")
# The in-app assistant's apply_patch ops, applied here with the same
# shapes. scripts/build-skill.py fails if this and the app disagree.
APP_OPS = ("set_scene_property", "set_property", "set_nested", "add_keyframe",
           "delete_keyframe", "add_pulse", "delete_pulse", "add_layer", "delete_layer")
# Every argument those ops take (PatchOperation.CodingKeys in the app).
APP_OP_KEYS = ("op", "layer_id", "property", "value", "keyframe", "keyframe_id",
               "pulse", "pulse_id", "layer", "path")
# Ops that only make sense on a file.
FILE_OPS = ("set_image", "center_layer", "add_scene", "delete_scene", "set_active_scene")


class PatchError(Exception):
    pass


# MARK: - File I/O

def load(path):
    data = Path(path).read_bytes()
    if data.startswith(MAGIC):
        data = data[len(MAGIC):]
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        sys.exit(f"{path}: not a MoveMatic document ({e})")


def save(doc, path):
    doc = dict(doc)
    # The Quick Look poster is a snapshot MoveMatic writes on save. After
    # an edit it would show the old picture, so drop it; the app writes
    # a fresh one the next time the document is saved.
    doc.pop("quickLookPoster", None)
    body = json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
    Path(path).write_bytes(MAGIC + body.encode("utf-8"))


def new_id():
    return str(uuid.uuid4()).upper()


def hex_color(s):
    m = re.fullmatch(r"#?([0-9A-Fa-f]{6})([0-9A-Fa-f]{2})?", s)
    if not m:
        sys.exit(f"bad color {s!r}: use #RRGGBB or #RRGGBBAA")
    v = m.group(1) + (m.group(2) or "FF")
    r, g, b, a = (int(v[i:i + 2], 16) / 255 for i in range(0, 8, 2))
    return {"r": round(r, 4), "g": round(g, 4), "b": round(b, 4), "a": round(a, 4)}


def elide(obj):
    if isinstance(obj, dict):
        return {k: (f"<{len(v)} chars omitted>" if k in BLOB_KEYS and isinstance(v, str) and v
                    else elide(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [elide(v) for v in obj]
    return obj


# MARK: - Tree helpers

def walk_layers(layers, depth=0, parent=None):
    for layer in layers if isinstance(layers, list) else []:
        if isinstance(layer, dict):
            yield layer, depth, parent
            yield from walk_layers(layer.get("children"), depth + 1, layer)


def same_id(a, b):
    return isinstance(a, str) and isinstance(b, str) and a.upper() == b.upper()


def find_layer(doc, scene_index, layer_id):
    """Search the target scene first, then the rest — like the app."""
    scenes = doc["scenes"]
    order = [scene_index] + [i for i in range(len(scenes)) if i != scene_index]
    for i in order:
        for layer, _, parent in walk_layers(scenes[i].get("layers")):
            if same_id(layer.get("id"), layer_id):
                return layer, parent, i
    raise PatchError(f"layer {layer_id} not found")


def layer_label(layer):
    return f'"{layer.get("name", "?")}" ({layer.get("id", "no id")})'


def fill_ids(record, kind):
    """Give new records the ids MoveMatic would otherwise invent on open
    (and change on every open until saved), uppercasing ones given."""
    if not isinstance(record, dict):
        return
    if not isinstance(record.get("id"), str) or not UUID_RE.match(record["id"]):
        record["id"] = new_id()
    else:
        record["id"] = record["id"].upper()
    if kind == "layer":
        for key in RECORD_ARRAYS:
            for item in record.get(key) or []:
                fill_ids(item, key)
        for child in record.get("children") or []:
            fill_ids(child, "layer")
    elif kind == "spans":
        for effect in record.get("effects") or []:
            fill_ids(effect, "effect")
    elif kind == "behaviors":
        # The editor gives new behaviors a tween end, and oscillate /
        # wiggle a tween start; a missing key decodes as "snap"
        # (documents that predate them), so write them.
        params = record.setdefault("params", {})
        if isinstance(params, dict):
            params.setdefault("endState", "tween")
            if record.get("kind") in ("oscillate", "wiggle"):
                params.setdefault("startState", "tween")
    elif kind == "scene":
        for layer in record.get("layers") or []:
            fill_ids(layer, "layer")


# MARK: - Images

def svg_size(data):
    """An SVG's aspect from its root viewBox, else width/height."""
    head = data[:4096].decode("utf-8", "replace")
    tag = re.search(r"<svg\b[^>]*>", head, re.S)
    if not tag:
        return None
    vb = re.search(r'viewBox\s*=\s*["\']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', tag.group(0))
    if vb:
        return float(vb.group(1)), float(vb.group(2))
    w = re.search(r'\bwidth\s*=\s*["\']([\d.]+)', tag.group(0))
    h = re.search(r'\bheight\s*=\s*["\']([\d.]+)', tag.group(0))
    return (float(w.group(1)), float(h.group(1))) if w and h else (100.0, 100.0)


def image_size(data):
    if b"<svg" in data[:4096]:
        size = svg_size(data)
        if size and size[0] > 0 and size[1] > 0:
            return size
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + seg
    raise PatchError("image must be a PNG, JPEG or SVG")


def embed_image(layer, path, width=None, height=None):
    try:
        data = Path(path).read_bytes()
    except OSError as e:
        raise PatchError(f"can't read image {path}: {e}")
    w, h = image_size(data)
    layer["imageData"] = base64.b64encode(data).decode("ascii")
    layer.setdefault("kind", "image")
    # Images stretch to fill `size`, so keep the source's aspect ratio.
    size = layer.get("size") if isinstance(layer.get("size"), list) else None
    if width:
        size = [width, round(width * h / w, 2)]
    elif height:
        size = [round(height * w / h, 2), height]
    elif size:
        size = [size[0], round(size[0] * h / w, 2)]
    else:
        size = [w, h]
    layer["size"] = size
    return w, h


# MARK: - Text sizing

def text_box(layer):
    """The size MoveMatic's editor gives a trimmed text layer
    (EditorView.textBoundingSize + padding), from the font table.
    Returns (size, note) where note flags an approximation."""
    name = layer.get("fontName") or ""
    note = None
    font = METRICS["fonts"].get(name)
    if font is None:
        font = METRICS["fonts"][""]
        note = (f"font {name!r} isn't in the width table, so it was sized with the system "
                f"font; MoveMatic refits it the next time the document is edited")
    fs = layer.get("fontSize") if is_num(layer.get("fontSize")) else 24
    scale = fs / METRICS["size"]
    spacing = layer.get("letterSpacing") if is_num(layer.get("letterSpacing")) else 0
    mult = layer.get("lineHeight") if is_num(layer.get("lineHeight")) else 1
    text = str(layer.get("text", ""))
    if layer.get("textAllCaps"):
        text = text.upper()
    if any(isinstance(s, dict) and s.get("cursorBlinks") for s in layer.get("spans") or []):
        text += "|"  # the editor reserves room for the blinking caret
    widths, kern = font["w"], font["kern"]
    fallback = widths.get("n", 55)
    lines = text.split("\n")
    width = 0.0
    for line in lines:
        w = 0.0
        for i, ch in enumerate(line):
            if ch in widths:
                w += widths[ch]
            else:  # emoji run about 1.25 em; other symbols ~0.75 em
                w += METRICS["size"] * (1.25 if ord(ch) >= 0x1F000 else 0.75 if ord(ch) > 0x2000 else 0) or fallback
            if i + 1 < len(line):
                w += kern.get(ch + line[i + 1], 0) + spacing / scale
        # 0.3% over: a box a hair too wide is invisible, one too narrow wraps.
        width = max(width, w * scale * 1.003)

    height = (font["first"] + (len(lines) - 1) * font["perLine"]) * scale * mult
    height = max(math.ceil(height), math.ceil(font["natural"] * scale))
    pad_x = layer.get("textPadX") if is_num(layer.get("textPadX")) else 0
    pad_y = layer.get("textPadY") if is_num(layer.get("textPadY")) else 0
    return [max(8, math.ceil(width) + 4) + 2 * pad_x, max(8, height + 4) + 2 * pad_y], note


def fit_text(layer, notes):
    if layer.get("kind") != "text" or not layer.get("textAutoFit"):
        return
    size, note = text_box(layer)
    if layer.get("size") != size:
        layer["size"] = size
    if note and note not in notes:
        notes.append(note)


def center_layer(doc, si, layer_id, axis):
    layer, parent, found = find_layer(doc, si, layer_id)
    scene = doc["scenes"][found]
    box = parent.get("size") if parent else [scene.get("width"), scene.get("height")]
    size = layer.get("size")
    if not (is_pair(box) and is_pair(size)):
        raise PatchError("layer or its parent has no [width, height] size")
    t = layer.setdefault("transform", {})
    if axis in ("x", "both"):
        t["x"] = round((box[0] - size[0]) / 2, 2)
    if axis in ("y", "both"):
        t["y"] = round((box[1] - size[1]) / 2, 2)
    return layer


# MARK: - Patch

def apply_ops(doc, ops, scene_index):
    created, notes = [], []
    touched = set()
    for n, op in enumerate(ops):
        if not isinstance(op, dict) or "op" not in op:
            raise PatchError(f"op {n}: expected an object with an \"op\" key")
        try:
            apply_op(doc, op, scene_index, created, notes)
            if isinstance(op.get("layer_id"), str):
                touched.add(op["layer_id"].upper())
            touched.update(i.upper() for _, i in created)
            # Like the editor after every mutation: re-trim the text
            # this patch touched, so a later center_layer sees real sizes.
            for scene in doc["scenes"]:
                for layer, _, _ in walk_layers(scene.get("layers")):
                    if isinstance(layer.get("id"), str) and layer["id"].upper() in touched:
                        fit_text(layer, notes)
        except PatchError as e:
            raise PatchError(f"op {n} ({op['op']}): {e}")
        except KeyError as e:
            raise PatchError(f"op {n} ({op['op']}): missing {e}")
        scene_index = min(scene_index, len(doc["scenes"]) - 1)
    return created, notes, touched


# MARK: - Shared layers

def shared_ids(scene):
    return [l["id"].upper() for l in scene.get("layers") or []
            if l.get("sharedAcrossScenes") and isinstance(l.get("id"), str)]


def ids_behind(scene, ids):
    """TweenScene.layerIDsBehindOthers: the run of `ids` at the bottom."""
    out = set()
    for l in scene.get("layers") or []:
        if str(l.get("id", "")).upper() not in ids:
            break
        out.add(l["id"].upper())
    return out


def place_shared(shared, behind, layers, replacing):
    """TweenDocument.place: over a same-id top-level layer (when
    replacing), else at the bottom (ids in `behind`) or on top."""
    bottom = 0
    for layer in shared:
        lid = layer["id"].upper()
        j = next((i for i, l in enumerate(layers) if str(l.get("id", "")).upper() == lid), None)
        if j is not None:
            if replacing:
                layers[j] = copy.deepcopy(layer)
            if lid in behind:
                bottom = max(bottom, j + 1)
        elif lid in behind:
            layers.insert(min(bottom, len(layers)), copy.deepcopy(layer))
            bottom += 1
        else:
            layers.append(copy.deepcopy(layer))


def sync_shared_layers(doc, si, previously):
    """What the editor does after an edit: mirror scene si's shared
    layers (sharedAcrossScenes) onto every other scene and drop the ones
    it stopped sharing (TweenDocument.syncSharedLayers), then give each
    scene the shared layers it lacks (conformActiveSceneToSharedLayers,
    which the editor runs on switching to a scene)."""
    scenes = doc["scenes"]
    if len(scenes) < 2:
        return []
    src = scenes[si]
    shared = [l for l in src.get("layers") or [] if l.get("sharedAcrossScenes") and isinstance(l.get("id"), str)]
    now = {l["id"].upper() for l in shared}
    gone = previously - now
    behind = ids_behind(src, now)
    changed = set()
    for i, scene in enumerate(scenes):
        if i == si:
            continue
        layers = scene.setdefault("layers", [])
        before = json.dumps(layers, sort_keys=True)
        layers[:] = [l for l in layers
                     if not (l.get("sharedAcrossScenes") and str(l.get("id", "")).upper() in gone)]
        place_shared(shared, behind, layers, replacing=True)
        if json.dumps(layers, sort_keys=True) != before:
            changed.add(i)
    for i, scene in enumerate(scenes):
        seen, extra, extra_behind = set(shared_ids(scene)), [], set()
        for j, other in enumerate(scenes):
            if j == i:
                continue
            ids = set(shared_ids(other))
            fresh = [l for l in other.get("layers") or []
                     if str(l.get("id", "")).upper() in ids - seen]
            extra_behind |= ids_behind(other, ids) & {l["id"].upper() for l in fresh}
            extra += fresh
            seen |= {l["id"].upper() for l in fresh}
        if extra:
            place_shared(extra, extra_behind, scene.setdefault("layers", []), replacing=False)
            changed.add(i)
    return [f"mirrored shared layers into scene {i}" for i in sorted(changed)]


def apply_op(doc, op, si, created, notes):
    kind = op["op"]
    scenes = doc["scenes"]
    scene = scenes[si]

    if kind == "set_scene_property":
        scene[op["property"]] = op["value"]
    elif kind == "set_property":
        layer, _, _ = find_layer(doc, si, op["layer_id"])
        layer[op["property"]] = op["value"]
    elif kind == "set_nested":
        layer, _, _ = find_layer(doc, si, op["layer_id"])
        set_at_path(layer, op["path"], op["value"])
    elif kind in ("add_keyframe", "add_pulse"):
        key = "keyframes" if kind == "add_keyframe" else "pulses"
        record = copy.deepcopy(op["keyframe" if kind == "add_keyframe" else "pulse"])
        fill_ids(record, key)
        layer, _, _ = find_layer(doc, si, op["layer_id"])
        layer.setdefault(key, []).append(record)
    elif kind in ("delete_keyframe", "delete_pulse"):
        key = "keyframes" if kind == "delete_keyframe" else "pulses"
        target = op["keyframe_id" if kind == "delete_keyframe" else "pulse_id"]
        layer, _, _ = find_layer(doc, si, op["layer_id"])
        before = layer.get(key) or []
        layer[key] = [r for r in before if not (isinstance(r, dict) and same_id(r.get("id"), target))]
        if len(layer[key]) == len(before):
            raise PatchError(f"{target} not found in {layer_label(layer)}.{key}")
    elif kind == "add_layer":
        layer = copy.deepcopy(op["layer"])
        if "imagePath" in layer:
            embed_image(layer, layer.pop("imagePath"))
        fill_ids(layer, "layer")
        if op.get("parent_id"):
            parent, _, _ = find_layer(doc, si, op["parent_id"])
            if parent.get("kind") != "group":
                raise PatchError(f"parent {layer_label(parent)} is not a group")
            siblings = parent.setdefault("children", [])
        else:
            siblings = scene.setdefault("layers", [])
        index = op.get("index")
        siblings.insert(len(siblings) if index is None else index, layer)
        for l, _, _ in walk_layers([layer]):
            created.append((l.get("name", ""), l["id"]))
    elif kind == "delete_layer":
        # Duplicated scenes keep their layers' ids, so the same id can
        # live in several scenes; delete it only where it's found first.
        _, _, found = find_layer(doc, si, op["layer_id"])
        remove_layer(scenes[found].get("layers") or [], op["layer_id"])
    elif kind == "center_layer":
        axis = op.get("axis", "both")
        if axis not in ("x", "y", "both"):
            raise PatchError('axis must be "x", "y" or "both"')
        for scene in scenes:
            for layer, _, _ in walk_layers(scene.get("layers")):
                if same_id(layer.get("id"), op["layer_id"]):
                    fit_text(layer, notes)
        center_layer(doc, si, op["layer_id"], axis)
    elif kind == "set_image":
        layer, _, _ = find_layer(doc, si, op["layer_id"])
        w, h = embed_image(layer, op["path"], op.get("width"), op.get("height"))
        notes.append(f"embedded a {w}×{h} image in {layer_label(layer)}, size {layer['size']}")
    elif kind == "add_scene":
        new = copy.deepcopy(op["scene"])
        fill_ids(new, "scene")
        index = op.get("index", len(scenes))
        scenes.insert(index, new)
        created.append((new.get("name", f"scene {index}"), new["id"]))
        for l, _, _ in walk_layers(new.get("layers")):
            created.append((l.get("name", ""), l["id"]))
        notes.append(f"added scene at index {index}")
    elif kind == "delete_scene":
        index = op["scene_index"]
        if not 0 <= index < len(scenes) or len(scenes) == 1:
            raise PatchError("scene_index out of range (a document keeps at least one scene)")
        del scenes[index]
        doc["activeSceneIndex"] = min(doc.get("activeSceneIndex", 0), len(scenes) - 1)
    elif kind == "set_active_scene":
        index = op["scene_index"]
        if not 0 <= index < len(scenes):
            raise PatchError("scene_index out of range")
        doc["activeSceneIndex"] = index
    else:
        raise PatchError(f"unknown op {kind!r}")


def set_at_path(node, path, value):
    """Follow string keys, {"id": UUID} array selectors and int indices,
    creating missing dict keys, then set the leaf. Unlike the app's
    best-effort version, an unresolvable step is an error."""
    if not path:
        raise PatchError("empty path")
    for step in path[:-1] + [None]:
        last = step is None
        step = path[-1] if last else step
        if isinstance(step, str):
            if not isinstance(node, dict):
                raise PatchError(f"path step {step!r}: not an object")
            if last:
                node[step] = value
                return
            node = node.setdefault(step, {})
        elif isinstance(step, int) and not isinstance(step, bool):
            if not isinstance(node, list) or not 0 <= step < len(node):
                raise PatchError(f"path index {step} out of range")
            if last:
                node[step] = value
                return
            node = node[step]
        elif isinstance(step, dict) and "id" in step:
            if not isinstance(node, list):
                raise PatchError(f"path step {step}: not an array")
            match = next((i for i, r in enumerate(node)
                          if isinstance(r, dict) and same_id(r.get("id"), step["id"])), None)
            if match is None:
                raise PatchError(f"no element with id {step['id']}")
            if last:
                node[match] = value
                return
            node = node[match]
        else:
            raise PatchError(f"bad path step {step!r}")


def remove_layer(layers, target):
    hit = False
    for i in range(len(layers) - 1, -1, -1):
        layer = layers[i]
        if not isinstance(layer, dict):
            continue
        if same_id(layer.get("id"), target):
            del layers[i]
            hit = True
        elif isinstance(layer.get("children"), list):
            hit |= remove_layer(layer["children"], target)
    return hit


def operations_from(raw):
    if isinstance(raw, dict) and isinstance(raw.get("operations"), list):
        return raw["operations"]
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict) and "op" in raw:
        return [raw]
    sys.exit('ops must be {"operations": [...]}, a list of ops, or one op')


# MARK: - Validation
#
# Driven by schema.json, which scripts/build-skill.py extracts from the
# app's Swift decoders: for each record type, the keys its init(from:)
# decodes strictly (a bad one fails the whole record), leniently (a bad
# one falls back to a default), and the arrays it decodes all-or-nothing
# — one bad element and MoveMatic drops the entire array. So:
#   ERROR   = data MoveMatic loses when it opens the file
#   warning = a value it ignores in favor of a default, or a likely mistake
# The semantic checks at the end (a value tag that doesn't suit its
# property, dangling references, boxes off the canvas…) are hand-written.

RECORDS = SCHEMA["records"]
TAGGED = SCHEMA["tagged"]
# Lenient fields whose fallback loses more than a detail.
LENIENT_IS_ERROR = {("Layer", "kind"): "opens as a rectangle",
                    ("Layer", "imageData"): "the image is lost",
                    ("TweenDocument", "layouts"): "every alternate layout is lost"}
# Layers the off-canvas check leaves alone.
UNPLACED_KINDS = {"cursor", "touch", "hotspot", "zoom", "particle", "gradientField"}


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def is_pair(v):
    return isinstance(v, list) and len(v) == 2 and all(is_num(x) for x in v)


def enum_problem(value, enum):
    return None if value in ENUMS[enum] else f"{value!r} is not one of {ENUMS[enum]}"


def tagged_problem(name, v):
    """A synthesized enum with payloads: {"<case>": {"<label or _0>": …}}.
    Returns (case, problem)."""
    cases = TAGGED[name]
    example = next(iter(cases))
    if not isinstance(v, dict) or len(v) != 1:
        return None, f'must be one tagged object like {{"{example}": {{…}}}}'
    case, payload = next(iter(v.items()))
    if case not in cases:
        return case, f"unknown {name} case {case!r}; use one of {list(cases)}"
    fields = cases[case]
    shape = "{" + ", ".join(f'"{k}": …' for k in fields) + "}"
    if not isinstance(payload, dict):
        return case, f"{case}: payload must be {shape}"
    for k, tok in fields.items():
        if k not in payload:
            return case, f"{case}: payload must be {shape}"
        p = type_problem(tok, payload[k])
        if p:
            return case, f"{case}.{k} {p}"
    return case, None


def value_problem(v):
    return tagged_problem("KeyValue", v)


def record_decode_problems(name, r):
    """Why a record of type `name` fails to decode, or [] if it doesn't.
    Layers never fail as a whole (every field is lenient)."""
    if not isinstance(r, dict):
        return ["not an object"]
    rules = RECORDS[name]
    out = []
    for k, tok in rules.get("required", {}).items():
        if k not in r or r[k] is None:
            out.append(f"{k} is missing")
        else:
            p = type_problem(tok, r[k])
            if p:
                out.append(f"{k} {p}")
    for k, tok in rules.get("present", {}).items():
        if r.get(k) is not None and type_problem(tok, r[k]):
            out.append(f"{k} {type_problem(tok, r[k])}")
    return out


def type_problem(tok, v):
    """Why `v` doesn't decode as the Swift type `tok` stands for."""
    if tok == "number":
        return None if is_num(v) else "is not a number"
    if tok == "int":
        return None if isinstance(v, int) and not isinstance(v, bool) else "must be a whole number"
    if tok == "bool":
        return None if isinstance(v, bool) else "must be true or false"
    if tok == "string":
        return None if isinstance(v, str) else "is not a string"
    if tok == "uuid":
        return None if isinstance(v, str) and UUID_RE.match(v) else "is not a UUID"
    if tok == "pair":
        return None if is_pair(v) else "must be a [number, number] pair"
    if tok == "rect":
        ok = isinstance(v, list) and len(v) == 2 and all(is_pair(x) for x in v)
        return None if ok else "must be [[x, y], [width, height]]"
    if tok == "data":
        if not isinstance(v, str):
            return "must be a base64 string"
        try:
            base64.b64decode(v, validate=True)
        except ValueError:
            return "is not valid base64"
        return None
    if tok == "color":
        p = record_decode_problems("ColorRGBA", v)
        return f"is not a color ({'; '.join(p)})" if p else None
    if tok == "gradient":
        p = record_decode_problems("GradientFill", v)
        return f"is not a gradient ({'; '.join(p)})" if p else None
    if tok.startswith("tagged:"):
        return tagged_problem(tok[7:], v)[1]
    if tok.startswith("enum:"):
        return enum_problem(v, tok[5:])
    if tok.startswith("record:"):
        p = record_decode_problems(tok[7:], v)
        return "; ".join(p) if p else None
    if tok.startswith("list:"):
        if not isinstance(v, list):
            return "is not a list"
        bad = [(i, type_problem(tok[5:], e)) for i, e in enumerate(v)]
        bad = [(i, p) for i, p in bad if p]
        return f"[{bad[0][0]}] {bad[0][1]}" if bad else None
    raise ValueError(f"schema.json has a type mvm.py doesn't know: {tok}")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def check_record(name, r, where, rep, skip=()):
    """Report what MoveMatic drops or ignores inside one record of type
    `name` (assumed to decode itself — callers handle that), recursing
    into nested records and arrays."""
    rules = RECORDS[name]
    for k, tok in rules.get("lenient", {}).items():
        if k not in r or r[k] is None or k in skip:
            continue
        v = r[k]
        if tok.startswith("list:"):
            elem = tok[5:]
            if not isinstance(v, list):
                rep.error(where, f"{k} is not a list → MoveMatic drops it")
                continue
            if elem == "record:Layer":
                if not all(isinstance(c, dict) for c in v):
                    rep.error(where, f"{k} holds something that isn't a layer → all {len(v)} dropped")
                continue  # validate() walks child layers itself
            for i, e in enumerate(v):
                sub = f"{where}.{k}[{i}]"
                p = (record_decode_problems(elem[7:], e) if elem.startswith("record:")
                     else [type_problem(elem, e)] if type_problem(elem, e) else [])
                if p:
                    rep.error(sub, f"{'; '.join(p)} → MoveMatic drops ALL {len(v)} {k} here")
                elif elem.startswith("record:"):
                    check_record(elem[7:], e, sub, rep)
            continue
        p = type_problem(tok, v)
        if p:
            if (name, k) in LENIENT_IS_ERROR:
                rep.error(where, f"{k} {p} → {LENIENT_IS_ERROR[(name, k)]}")
            else:
                rep.warn(where, f"{k} {p} (ignored; falls back to the default)")
        elif tok.startswith("record:"):
            check_record(tok[7:], v, f"{where}.{k}", rep)
        if tok == "color" and not p and any(is_num(v.get(c)) and v[c] > 1.0001 for c in "rgba"):
            rep.warn(where, f"{k} channels are 0..1, not 0..255")
    for k, enum in rules.get("strlists", {}).items():
        vals = r.get(k)
        if isinstance(vals, list) and all(isinstance(x, str) for x in vals):
            bad = [x for x in vals if x not in ENUMS[enum]]
            if bad:
                rep.warn(where, f"{k}: {bad} ignored; use {ENUMS[enum]}")
    extra = EXTRA_CHECKS.get(name)
    if extra:
        extra(r, where, rep)


def keyframe_extra(r, where, rep):
    tag, _ = value_problem(r.get("value"))
    want = SCHEMA["valueTags"].get(r.get("property"))
    if tag and want and tag != want:
        rep.warn(where, f"property {r.get('property')} takes a {want!r} value, got {tag!r}")


def span_extra(r, where, rep):
    if is_num(r.get("start")) and is_num(r.get("end")) and r["end"] <= r["start"]:
        rep.warn(where, "end is not after start")


def motion_extra(r, where, rep):
    params = r.get("params") if isinstance(r.get("params"), dict) else {}
    if r.get("kind") == "followPath" and not params.get("targetLayerID"):
        rep.warn(where, "followPath needs params.targetLayerID (a line layer)")


def behavior_extra(r, where, rep):
    # The app drives oscillate / wiggle on a color or gradient by
    # `amplitude` (a hue rotation) and ignores minValue / maxValue.
    params = r.get("params") if isinstance(r.get("params"), dict) else {}
    if (r.get("property") in SCHEMA["amplitudeDriven"] and r.get("kind") in ("oscillate", "wiggle")
            and not params.get("amplitude")):
        rep.warn(where, f"{r['kind']} on {r['property']} is driven by params.amplitude "
                        f"(a fraction of a hue rotation); without it the behavior does nothing")


EXTRA_CHECKS = {"Keyframe": keyframe_extra, "TimeSpan": span_extra,
                "LayerMotion": motion_extra, "Behavior": behavior_extra}


def check_layer(where, layer, scene, ids, rep, lint):
    check_record("Layer", layer, where, rep)
    kind = layer.get("kind", "rectangle")
    if "id" not in layer:
        rep.warn(where, "id missing; MoveMatic invents one, and anything referring to it breaks")
    if kind == "image" and not layer.get("imageData"):
        rep.warn(where, "image layer has no imageData (draws as an empty box)")
    # Draw On / Erase Off trace a line's stroke, or the outline of text
    # or an SVG image (OutlineDraw.swift); anything else ignores them.
    traceable = kind in ("line", "text") or (kind == "image" and holds_svg(layer))
    for i, span in enumerate(layer.get("spans") or []):
        for effect in (span.get("effects") or []) if isinstance(span, dict) else []:
            if isinstance(effect, dict) and effect.get("kind") in ("drawOn", "eraseOff") and not traceable:
                what = "a bitmap image has no outline" if kind == "image" else f"a {kind} layer has no outline"
                rep.warn(f"{where}.spans[{i}]", f"{effect['kind']} does nothing here — {what} to trace "
                                               f"(lines, text and SVG images only)")

    refs = []
    for i, m in enumerate(layer.get("motions") or []):
        if isinstance(m, dict) and isinstance(m.get("params"), dict):
            refs.append((f"motions[{i}].params.targetLayerID", m["params"].get("targetLayerID")))
    refs += [("particleSourceLayerIDs", r) for r in layer.get("particleSourceLayerIDs") or []]
    refs += [(k, layer.get(k)) for k in ("particleBurstTargetLayerID", "particleEmitterLayerID")]
    for k, ref in refs:
        if ref and not (isinstance(ref, str) and ref.upper() in ids):
            rep.warn(where, f"{k} {ref!r} is not a layer in this scene")

    if lint and is_num(scene.get("duration")):
        dur = scene["duration"]
        for key in RECORD_ARRAYS:
            for i, r in enumerate(layer.get(key) or []):
                t = r.get("time", r.get("start")) if isinstance(r, dict) else None
                if is_num(t) and (t < 0 or t > dur):
                    rep.warn(f"{where}.{key}[{i}]", f"time {t} is outside the scene (0–{dur} s)")


def holds_svg(layer):
    """Whether an image layer's data is an SVG (SVGColorRemap.looksLikeSVG)."""
    data = layer.get("imageData")
    if not isinstance(data, str) or not data:
        return False
    head = data[:8192]
    try:
        raw = base64.b64decode(head + "=" * (-len(head) % 4))
    except ValueError:
        return False
    return b"<svg" in raw[:512] or b"<?xml" in raw[:512]


def check_off_canvas(where, layer, scene, rep):
    """Top-level layers whose resting box leaves the canvas — the
    composition failure the reference warns about most."""
    if layer.get("kind") in UNPLACED_KINDS or layer.get("isHidden"):
        return
    animated = {k.get("property") for k in layer.get("keyframes") or [] if isinstance(k, dict)}
    if animated & {"x", "y", "width", "height", "scaleX", "scaleY"} or layer.get("motions"):
        return
    t, size = layer.get("transform") or {}, layer.get("size")
    if not (isinstance(t, dict) and is_pair(size) and is_num(scene.get("width")) and is_num(scene.get("height"))):
        return
    x, y = t.get("x", 0), t.get("y", 0)
    if not (is_num(x) and is_num(y)):
        return
    w, h = text_box(layer)[0] if layer.get("kind") == "text" and layer.get("textAutoFit") else size
    W, H = scene["width"], scene["height"]
    if x < -0.5 or y < -0.5 or x + w > W + 0.5 or y + h > H + 0.5:
        rep.warn(where, f"box ({round(x)}, {round(y)}, {round(w)}×{round(h)}) runs off the {W:g}×{H:g} canvas")


def check_clipped_particle(where, layer, scene, rep):
    """A particle layer with Clip on draws only inside its own box
    (particleRendersUnclipped in CanvasView.swift), so a clipped emitter
    off the canvas shows nothing, and a thin clipped strip hides the
    particles the moment they leave it."""
    if layer.get("kind") != "particle" or layer.get("isHidden"):
        return
    if (layer.get("particleClipToFrame", True) is False or layer.get("particleEmitterLayerID")
            or layer.get("particleEmissionMode") == "burstToShape"):
        return
    t, size = layer.get("transform") or {}, layer.get("size")
    if not (isinstance(t, dict) and is_pair(size) and is_num(scene.get("width")) and is_num(scene.get("height"))):
        return
    x, y = t.get("x", 0), t.get("y", 0)
    if not (is_num(x) and is_num(y)):
        return
    w, h = size
    W, H = scene["width"], scene["height"]
    vis_w = max(0, min(x + w, W) - max(x, 0))
    vis_h = max(0, min(y + h, H) - max(y, 0))
    if vis_w * vis_h < 0.1 * w * h:
        rep.warn(where, "particleClipToFrame is on, so particles are clipped to this layer's own box, "
                        "and that box is (almost) entirely off the canvas: nothing will show. "
                        "Set particleClipToFrame false, or move the box onto the canvas")
    elif min(w, h) < 60:
        rep.warn(where, f"particleClipToFrame is on and the box is only {round(min(w, h))} pt thick, "
                        "so particles vanish as soon as they leave it. For rain / confetti from an edge, "
                        "set particleClipToFrame false")


def validate(doc, lint_ids=None):
    """lint_ids: layer ids to also check for timing outside the scene and
    boxes off the canvas ("*" = every layer). Those are design checks,
    noisy on finished documents, so `patch` runs them on what it touched."""
    rep = Report()
    if not isinstance(doc, dict):
        rep.error("document", "not a JSON object")
        return rep
    scenes = doc.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        rep.error("document", "no scenes list → opens as one blank scene")
        return rep
    if doc.get("version") != 2:
        rep.warn("document", f"version is {doc.get('version')!r}; current documents use 2")
    check_record("TweenDocument", doc, "document", rep, skip={"scenes", "scene"})
    active = doc.get("activeSceneIndex", 0)
    if not (isinstance(active, int) and 0 <= active < len(scenes)):
        rep.error("document", f"activeSceneIndex {active!r} is not a scene index")

    for si, scene in enumerate(scenes):
        sw = f"scenes[{si}]"
        fatal = record_decode_problems("TweenScene", scene)
        for f in fatal:
            rep.error(sw, f"{f} → the WHOLE document opens as one blank scene")
        if fatal:
            continue
        for k in ("width", "height", "fps", "duration"):
            if scene[k] <= 0:
                rep.warn(sw, f"{k} must be above 0")
        check_record("TweenScene", scene, sw, rep)

        layers = list(walk_layers(scene.get("layers")))
        ids = {l["id"].upper() for l, _, _ in layers if isinstance(l.get("id"), str)}
        seen = {}
        for layer, depth, _ in layers:
            lid = layer.get("id")
            where = f"{sw} layer {layer_label(layer)}"
            if isinstance(lid, str):
                # Repeats ACROSS scenes are normal (duplicating a scene
                # keeps its layers' ids); within one scene they aren't.
                if lid.upper() in seen:
                    rep.error(where, f"duplicate layer id in this scene (also {seen[lid.upper()]}); "
                                     "references, motions and edits will hit the wrong layer")
                seen[lid.upper()] = layer_label(layer)
            lint = lint_ids == "*" or (lint_ids is not None and isinstance(lid, str) and lid.upper() in lint_ids)
            check_layer(where, layer, scene, ids, rep, lint)
            if depth == 0 and lint:
                check_off_canvas(where, layer, scene, rep)
                check_clipped_particle(where, layer, scene, rep)
    return rep


def print_report(rep, path):
    for e in rep.errors:
        print(f"ERROR   {e}")
    for w in rep.warnings:
        print(f"warning {w}")
    if not rep.errors and not rep.warnings:
        print(f"{path}: valid")
    else:
        print(f"{path}: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")


# MARK: - Commands

def cmd_new(a):
    if Path(a.file).exists() and not a.overwrite:
        sys.exit(f"{a.file} exists (pass --overwrite to replace it)")
    scene = {"id": new_id(), "name": a.name, "width": a.width, "height": a.height,
             "fps": a.fps, "duration": a.duration, "startPause": 0, "endPause": 0,
             "background": hex_color(a.background), "layers": []}
    save({"version": 2, "activeSceneIndex": 0, "scenes": [scene]}, a.file)
    print(f"wrote {a.file}: {a.width}×{a.height} @ {a.fps} fps, {a.duration} s, scene id {scene['id']}")


def cmd_info(a):
    doc = load(a.file)
    scenes = doc.get("scenes", [])
    active = doc.get("activeSceneIndex", 0)
    print(f"{a.file}: {len(scenes)} scene(s), active {active}")
    for si, s in enumerate(scenes):
        if a.scene is not None and si != a.scene:
            continue
        tr = s.get("transition")
        print(f"\nscene {si}{' (active)' if si == active else ''}: {s.get('name') or 'untitled'}"
              f"  {s.get('width')}×{s.get('height')} @ {s.get('fps')} fps, {s.get('duration')} s"
              f"  (+{s.get('startPause', 0)} start / +{s.get('endPause', 0)} end pause)"
              f"{'  → ' + tr.get('kind', 'fade') + ' ' + str(tr.get('duration', 0.5)) + ' s' if isinstance(tr, dict) else ''}"
              f"  id {s.get('id')}")
        print("  layers, front to back:")
        for layer, depth, _ in reversed_tree(s.get("layers") or []):
            t = layer.get("transform") or {}
            size = layer.get("size") or ["?", "?"]
            counts = ", ".join(f"{len(layer[k])} {k}" for k in RECORD_ARRAYS if layer.get(k))
            text = layer.get("text")
            label = f' "{text[:40]}{"…" if len(text) > 40 else ""}"' if isinstance(text, str) and text else ""
            flags = " hidden" if layer.get("isHidden") else ""
            print(f"  {'  ' * depth}- {layer.get('kind', 'rectangle')} {layer.get('name', '')!r}{label}"
                  f"  at ({fmt(t.get('x', 0))}, {fmt(t.get('y', 0))}) {fmt(size[0])}×{fmt(size[1])}"
                  f"{'  [' + counts + ']' if counts else ''}{flags}  id {layer.get('id')}")


def reversed_tree(layers, depth=0):
    """The layers panel's order: front (last) first, children nested."""
    for layer in reversed(layers):
        if isinstance(layer, dict):
            yield layer, depth, None
            yield from reversed_tree(layer.get("children") or [], depth + 1)


def fmt(v):
    return f"{v:g}" if is_num(v) else str(v)


def cmd_read(a):
    doc = load(a.file)
    if a.all:
        out = doc
    elif a.layer:
        si = a.scene if a.scene is not None else doc.get("activeSceneIndex", 0)
        try:
            out = find_layer(doc, si, a.layer)[0]
        except PatchError as e:
            sys.exit(str(e))
    else:
        si = a.scene if a.scene is not None else doc.get("activeSceneIndex", 0)
        out = {"scene_index": si, "total_scenes": len(doc["scenes"]), "scene": doc["scenes"][si]}
    print(json.dumps(out if a.blobs else elide(out), indent=2, ensure_ascii=False))


def cmd_patch(a):
    doc = load(a.file)
    raw = sys.stdin.read() if a.ops == "-" else Path(a.ops).read_text()
    try:
        ops = operations_from(json.loads(raw))
    except json.JSONDecodeError as e:
        sys.exit(f"ops are not valid JSON: {e}")
    si = a.scene if a.scene is not None else doc.get("activeSceneIndex", 0)
    if not 0 <= si < len(doc.get("scenes", [])):
        sys.exit(f"scene {si} out of range")
    previously = set(shared_ids(doc["scenes"][si]))
    try:
        created, notes, touched = apply_ops(doc, ops, si)
    except PatchError as e:
        sys.exit(f"nothing written — {e}")
    notes += sync_shared_layers(doc, min(si, len(doc["scenes"]) - 1), previously)
    rep = validate(doc, lint_ids=touched)
    out = a.output or a.file
    if rep.errors and not a.force:
        print_report(rep, out)
        sys.exit("nothing written — fix the errors above (or pass --force)")
    save(doc, out)
    print(f"applied {len(ops)} operation(s) → {out}")
    for n in notes:
        print(f"  {n}")
    if created:
        print("created ids — use these exact ids for follow-up edits:")
        for name, i in created:
            print(f"  {name or '(unnamed)'}: {i}")
    if rep.errors or rep.warnings:
        print_report(rep, out)


def cmd_validate(a):
    rep = validate(load(a.file), lint_ids="*" if a.lint else None)
    print_report(rep, a.file)
    sys.exit(1 if rep.errors else 0)


def cmd_unpack(a):
    Path(a.out).write_text(json.dumps(load(a.file), indent=2, ensure_ascii=False))
    print(f"wrote {a.out}")


def cmd_pack(a):
    try:
        doc = json.loads(Path(a.json).read_text())
    except json.JSONDecodeError as e:
        sys.exit(f"{a.json}: {e}")
    rep = validate(doc)
    if rep.errors and not a.force:
        print_report(rep, a.file)
        sys.exit("nothing written — fix the errors above (or pass --force)")
    save(doc, a.file)
    print(f"wrote {a.file}")
    if rep.errors or rep.warnings:
        print_report(rep, a.file)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="create an empty document")
    s.add_argument("file")
    s.add_argument("--width", type=int, default=1920)
    s.add_argument("--height", type=int, default=1080)
    s.add_argument("--fps", type=int, default=60)
    s.add_argument("--duration", type=float, default=6)
    s.add_argument("--background", default="#101114", help="#RRGGBB or #RRGGBBAA")
    s.add_argument("--name", default="Scene 1")
    s.add_argument("--overwrite", action="store_true")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("info", help="scenes and the layer tree with ids")
    s.add_argument("file")
    s.add_argument("--scene", type=int)
    s.set_defaults(fn=cmd_info)

    s = sub.add_parser("read", help="a scene or layer as JSON (media elided)")
    s.add_argument("file")
    s.add_argument("--scene", type=int, help="default: the document's active scene")
    s.add_argument("--layer", help="print just this layer")
    s.add_argument("--all", action="store_true", help="the whole document")
    s.add_argument("--blobs", action="store_true", help="keep base64 media")
    s.set_defaults(fn=cmd_read)

    s = sub.add_parser("patch", help="apply operations from a JSON file")
    s.add_argument("file")
    s.add_argument("ops", help='JSON file of {"operations": [...]}, or - for stdin')
    s.add_argument("--scene", type=int, help="scene the ops target (default: active)")
    s.add_argument("-o", "--output", help="write here instead of in place")
    s.add_argument("--force", action="store_true", help="write even with errors")
    s.set_defaults(fn=cmd_patch)

    s = sub.add_parser("validate", help="report what MoveMatic would drop or ignore")
    s.add_argument("file")
    s.add_argument("--lint", action="store_true",
                   help="also flag timing outside the scene and boxes off the canvas")
    s.set_defaults(fn=cmd_validate)

    s = sub.add_parser("unpack", help="write the document's JSON")
    s.add_argument("file")
    s.add_argument("out")
    s.set_defaults(fn=cmd_unpack)

    s = sub.add_parser("pack", help="validate JSON and write it as a .mvm")
    s.add_argument("json")
    s.add_argument("file")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_pack)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
