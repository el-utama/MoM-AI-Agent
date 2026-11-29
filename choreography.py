"""Bounded native typography choreography: two words exchange through separate lanes.

Translation only; monotone easeInOut, no overshoot. This is a short motion
study builder, not the full-length director compiler or a native renderer.
"""
import argparse
import json
from pathlib import Path
import tempfile
import director as d

DURATION = 12
PHASES = (0, 2.8, 3.35, 4.25, 4.8, DURATION)
FONT = 'HelveticaNeue-Bold'
BODY = 'HelveticaNeue'
# Coordinates in portrait canvas. Safe-zone center, not canvas center.
CENTER = 485
LANES = (245, 725)
ROWS = (480, 740, 1000)


def text_layer(engine, name, text, color, size=126, font=FONT):
    d.require(isinstance(text, str) and text.strip() == text and text and '\n' not in text, 'Expected trimmed single-line copy')
    d.require(all(c in engine.METRICS['fonts'][font]['w'] for c in text), 'Unknown glyph metric')
    layer = {'name': name, 'kind': 'text', 'text': text, 'fontName': font,
             'fontSize': size, 'textAutoFit': True, 'textAlignment': 'left',
             'textVerticalAlignment': 'top', 'textColor': color,
             'fill': {'r': 0, 'g': 0, 'b': 0, 'a': 0}}
    layer['size'], note = engine.text_box(layer)
    d.require(not note, note)
    return layer


def position(layer, cx, y):
    return (cx - layer['size'][0] / 2, y)


def track(layer, poses):
    """Each pose is a top-left point at PHASES; duplicate values create rest.
    Use easeInOut on BOTH ends, not hold (which snaps at the next key).
    """
    d.require(len(poses) == len(PHASES), 'Wrong number of poses')
    layer['transform'] = dict(zip(('x', 'y'), poses[0]))
    layer['keyframes'] = [
        {'property': prop, 'time': t, 'value': {'number': {'_0': xy[j]}},
         'easing': {'easeInOut': {}}}
        for j, prop in enumerate(('x', 'y')) for t, xy in zip(PHASES, poses)
    ]
    return layer


def window(layer, start, end, fade=0):
    layer['spans'] = [{'start': start, 'end': end, 'effects':
        [{'kind': 'fadeIn', 'duration': fade, 'granularity': 'whole'}] if fade else []}]
    return layer


def build_scene(engine, plan):
    bg, ink, accent = [d.color(plan['palette'][k]) for k in ('background', 'text', 'accent')]
    a, b = [text_layer(engine, k, plan[k], c) for k, c in (('subject', ink), ('object', accent))]
    before = text_layer(engine, 'Verb before', plan['verb_before'], ink, 88)
    after = text_layer(engine, 'Verb after', plan['verb_after'], ink, 88)
    question = text_layer(engine, 'Question', '?', ink)
    closing = text_layer(engine, 'Resolution', plan['closing'], ink, 44, BODY)
    # Align the final subject + punctuation as a single centered line.
    final_a_x = CENTER - (a['size'][0] + question['size'][0]) / 2
    a_end = (final_a_x, ROWS[2]); b_end = position(b, CENTER, ROWS[0])
    a0 = position(a, CENTER, ROWS[0]); b0 = position(b, CENTER, ROWS[2])
    track(a, [a0, a0, position(a, LANES[0], ROWS[0]), position(a, LANES[0], ROWS[2]), a_end, a_end])
    track(b, [b0, b0, position(b, LANES[1], ROWS[2]), position(b, LANES[1], ROWS[0]), b_end, b_end])
    # Verb is stationary; switch while the nouns are in transit. No crossfade overlap.
    for layer, start, end in [(before, 0, PHASES[1]), (after, PHASES[4], DURATION)]:
        layer['transform'] = dict(zip(('x', 'y'), position(layer, CENTER, ROWS[1]+24)))
        window(layer, start, end)
    question['transform'] = {'x': final_a_x+a['size'][0], 'y': ROWS[2]}
    window(question, PHASES[4], DURATION)
    closing['transform'] = dict(zip(('x', 'y'), position(closing, CENTER, 1280)))
    window(closing, 7.7, DURATION, .3)
    group = {'name': 'Semantic exchange', 'kind': 'group', 'groupLayout': 'freeform',
             'size': [1080, 1920], 'transform': {'x': 0, 'y': 0},
             'children': [a, b, before, after, question, closing]}
    return {'name': 'Semantic exchange study', 'width': 1080, 'height': 1920,
            'fps': 60, 'duration': DURATION, 'startPause': 0, 'endPause': 0,
            'background': bg, 'layers': [group]}


def audit(scene, engine):
    """Conservative swept-box checks for this translation-only subset.
    Between successive track keys each coordinate is bounded by its endpoints.
    Excludes actual glyph rasterization and native playback/easing verification.
    """
    d.require(scene['duration'] == DURATION and len(scene['layers']) == 1, 'Unexpected scene structure')
    g = scene['layers'][0]
    d.require(g['kind'] == 'group' and g['transform'] == {'x': 0, 'y': 0}, 'Unsupported group transform')
    layers = g['children']; cuts = {0, DURATION}
    tracks = []
    for l in layers:
        d.require(l['kind'] == 'text' and set(l['transform']) == {'x', 'y'}, 'Unsupported transform')
        d.require(not any(l.get(k) for k in ('motions', 'behaviors', 'pulses', 'children')), 'Unsupported effects')
        d.require(l.get('opacity', 1) == 1 and l['textColor']['a'] == 1 and l['fill']['a'] == 0, 'Unexpected opacity or backing')
        d.require(l['size'] == engine.text_box(l)[0], 'Text size mismatch')
        d.require(d.contrast(l['textColor'], scene['background']) >= 4.5, 'Insufficient contrast')
        keys = l.get('keyframes', [])
        d.require(all(k['property'] in ('x', 'y') and k['easing'] == {'easeInOut': {}} and 0 <= k['time'] <= DURATION and not k.get('wait', 0) for k in keys), 'Unsafe keyframe')
        by = {p: sorted((k['time'], k['value']['number']['_0']) for k in keys if k['property'] == p) for p in ('x', 'y')}
        for p, points in by.items():
            d.require(not points or ([t for t, v in points] == list(PHASES) and points[0][1] == l['transform'][p]), 'Track must cover exact phase boundaries')
        spans = l.get('spans', [])
        d.require(len(spans) <= 1, 'Unexpected spans')
        span = spans[0] if spans else {'start': 0, 'end': DURATION, 'effects': []}
        start, end = span['start'], span['end']
        d.require(0 <= start < end <= DURATION, 'Invalid span')
        for e in span['effects']:
            d.require(e['kind'] == 'fadeIn' and e.get('granularity', 'whole') == 'whole' and 0 <= e['duration'] < end-start, 'Unexpected span effect')
        cuts.update([start, end]); tracks.append((l, by, start, end))
    cuts.update(PHASES); cuts = sorted(cuts)
    checks = 0
    for t0, t1 in zip(cuts, cuts[1:]):
        rects = []
        for l, by, start, end in tracks:
            if not (start < t1 and end > t0):
                continue
            def extrema(p):
                if not by[p]: return [l['transform'][p]] * 2
                # Full segment endpoints bound any interior subinterval as well.
                for (u, x), (v, y) in zip(by[p], by[p][1:]):
                    if u <= t0 and t1 <= v: return sorted((x, y))
                raise ValueError('Unbounded track')
            x0, x1 = extrema('x'); y0, y1 = extrema('y'); w, h = l['size']
            r = (x0, y0, x1+w, y1+h)
            d.require(r[0] >= 90 and r[1] >= 270 and r[2] <= 880 and r[3] <= 1440, f'Unsafe swept bounds: {l["name"]}')
            for other, q in rects:
                d.require(not (r[0] < q[2]-1e-6 and r[2] > q[0]+1e-6 and r[1] < q[3]-1e-6 and r[3] > q[1]+1e-6), f'Swept collision: {l["name"]} / {other}')
                checks += 1
            rects.append((l['name'], r))
    # This bounded study has two fully stable reading holds and a closing hold.
    names = {l['name']: l for l in layers}
    d.require(len(layers) == 6 and set(names) == {'subject', 'object', 'Verb before', 'Verb after', 'Question', 'Resolution'}, 'Unexpected layer names')
    first = sum(len(names[k]['text'].split()) for k in ('subject', 'object', 'Verb before'))
    last = sum(len(names[k]['text'].split()) for k in ('subject', 'object', 'Verb after'))
    d.require(first <= 2.5*PHASES[1] and last <= 2.5*(7.7-PHASES[4]), 'Phrase reading time too short')
    d.require(len(names['Resolution']['text'].split()) <= 2.5*(DURATION-8), 'Closing reading time too short')
    return {'duration': DURATION, 'swept_pair_checks': checks, 'keyframes': sum(len(l.get('keyframes', [])) for l in layers), 'native_preview': 'not performed'}


def build(plan, output):
    d.require(output.suffix == '.mvm' and not output.exists(), 'Use a new .mvm output path')
    engine = d.upstream(); scene = build_scene(engine, plan); audit(scene, engine)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); seed = tmp/'seed.mvm'; result = tmp/'result.mvm'; ops = tmp/'ops.json'
        d.call('new', seed, '--width', 1080, '--height', 1920)
        ops.write_text(json.dumps([{'op':'add_scene','scene':scene}, {'op':'delete_scene','scene_index':0}]), encoding='utf-8')
        d.call('patch', seed, ops, '-o', result)
        lint = d.call('validate', result, '--lint'); d.require('warning ' not in lint.lower(), lint)
        actual = json.loads(d.call('read', result, '--all'))['scenes'][0]
        report = audit(actual, engine)
        with output.open('xb') as f: f.write(result.read_bytes())
    return dict(report, output=str(output), official_lint='valid (no warnings)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path); parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(build(d.load_json(args.plan), args.output), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f'Error: {exc}\n')
