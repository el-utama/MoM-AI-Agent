"""Native 3D field preservation and a bounded spatial study, not a renderer."""
import argparse
import json
from pathlib import Path
import tempfile
import director as d
from choreography import text_layer

DURATION = 12
TIMES = (0, 2.8, 5.0, 6.4, 8.7, 12)
# Schema supports 3D fields; projection, depth order and focal units require native review.
PROPS = ('x', 'y', 'z', 'rotationY')


def scene(engine):
    bg, ink, accent = map(d.color, ('#EAE7DF', '#222A30', '#A04836'))
    headline = text_layer(engine, 'Opening', 'Agreement is not', ink, 80, 'HelveticaNeue-Bold')
    emphasis = text_layer(engine, 'Thesis', 'understanding.', accent, 80, 'HelveticaNeue-Bold')
    ending = text_layer(engine, 'Resolution', 'Keep room for doubt.', ink, 48, 'HelveticaNeue')
    for layer, y in ((headline, 325), (emphasis, 425), (ending, 1270)):
        layer['transform'] = {'x': (970-layer['size'][0])/2, 'y': y}
    ending['spans'] = [{'start': 8.7, 'end': DURATION, 'effects': []}]
    planes = []
    # Repetition -> reveal depth -> one plane deliberately diverges.
    for i in range(5):
        x, y = 200+i*7, 84+i*9
        initial = (x, y, (i-2)*22, -8)
        fan = (80+i*61, 92+i*8, (i-2)*30, -23+i*8)
        final = (100+i*14, 95+i*8, (i-2)*22, -12) if i < 4 else (404, 72, 70, 18)
        poses = (initial, initial, fan, fan, final, final)
        fill = d.color(('#BAC3C6', '#A6B4B8', '#84999F', '#627B83', '#A04836')[i])
        plane = {'name': f'Plane {i+1}', 'kind': 'rectangle', 'size': [225, 320],
                 'transform': {'x': x, 'y': y}, 'z': initial[2], 'rotationY': initial[3],
                 'fill': fill, 'stroke': d.color('#F3EFE6'), 'strokeWidth': 1.5,
                 'keyframes': [{'property': prop, 'time': t, 'value': {'number': {'_0': pose[j]}},
                                'easing': {'easeInOut': {}}}
                               for j, prop in enumerate(PROPS) for t, pose in zip(TIMES, poses)]}
        planes.append(plane)
    space = {'name': 'Spatial field', 'kind': 'group', 'groupLayout': 'freeform',
             'groupSizeMode': 'fixed', 'groupIs3D': True, 'groupFocalLength': 1000,
             'groupDepthOfField': False, 'size': [680, 540], 'transform': {'x': 145, 'y': 650},
             'children': planes}
    group = {'name': 'Stationary typography', 'kind': 'group', 'groupLayout': 'freeform',
             'groupSizeMode': 'fixed', 'size': [1080, 1920], 'transform': {'x': 0, 'y': 0},
             'children': [headline, emphasis, ending]}
    return {'name': 'Spatial choreography study', 'width': 1080, 'height': 1920,
            'fps': 60, 'duration': DURATION, 'startPause': 0, 'endPause': 0,
            'background': bg, 'layers': [space, group]}


def audit(actual, engine):
    """Verify authored field preservation, stationary text, and unprojected bounds.
    Intentionally overlapping planes are not treated as collisions. No projection model.
    """
    expected = scene(engine)
    def without_ids(obj):
        if isinstance(obj, dict): return {k: without_ids(v) for k, v in obj.items() if k != 'id'}
        if isinstance(obj, list): return [without_ids(v) for v in obj]
        return obj
    # The CLI may supply extra defaults; require every authored field unchanged.
    def retained(want, got):
        if isinstance(want, dict):
            return isinstance(got, dict) and all(k in got and retained(v, got[k]) for k, v in want.items())
        if isinstance(want, list):
            return isinstance(got, list) and len(want) == len(got) and all(retained(a,b) for a,b in zip(want,got))
        return want == got
    d.require(retained(without_ids(expected), without_ids(actual)), 'Authored spatial fields changed')
    space, typography = actual['layers']
    for l in typography['children']:
        d.require(not any(l.get(k) for k in ('keyframes','motions','behaviors','pulses')), 'Typography must be stationary')
        x,y = l['transform']['x'],l['transform']['y']; w,h = l['size']
        d.require(90 <= x and x+w <= 880 and 270 <= y and y+h <= 1440, 'Text outside safe area')
        d.require(d.contrast(l['textColor'],actual['background']) >= 4.5, 'Text contrast')
        d.require(y+h <= 650 or y >= 1190, 'Text intersects nominal artwork region')
    for p in space['children']:
        w,h = p['size']
        for k in p['keyframes']:
            v=k['value']['number']['_0']; prop=k['property']
            d.require(k['easing']=={'easeInOut': {}}, 'Unexpected easing')
            d.require({'x':0<=v<=680-w,'y':0<=v<=540-h,'z':abs(v)<=70,'rotationY':abs(v)<=25}[prop], 'Outside study envelope')
    return {'duration':DURATION, 'planes':len(space['children']), 'keyframes':sum(len(p['keyframes']) for p in space['children']),
            'authored_fields_preserved':True, 'stationary_text':True, 'unprojected_bounds':'pass',
            'native_projection_depth_order_easing':'unverified', 'native_preview':'required'}


def build(output):
    d.require(output.suffix == '.mvm' and not output.exists(), 'Use a new .mvm output path')
    engine = d.upstream(); authored = scene(engine); audit(authored,engine)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp); seed=tmp/'seed.mvm'; result=tmp/'result.mvm'; ops=tmp/'ops.json'
        d.call('new',seed,'--width',1080,'--height',1920)
        ops.write_text(json.dumps([{'op':'add_scene','scene':authored},{'op':'delete_scene','scene_index':0}]),encoding='utf-8')
        d.call('patch',seed,ops,'-o',result)
        lint=d.call('validate',result,'--lint'); d.require('warning ' not in lint.lower(),lint)
        actual=json.loads(d.call('read',result,'--all'))['scenes'][0]; report=audit(actual,engine)
        with output.open('xb') as f: f.write(result.read_bytes())
    return dict(report,output=str(output),official_lint='valid (no warnings)')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('output',type=Path); args=parser.parse_args()
    try: print(json.dumps(build(args.output),indent=2))
    except (ValueError,OSError,KeyError,TypeError) as exc: parser.exit(1,f'Error: {exc}\n')
