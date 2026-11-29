"""Small, provider-independent compiler for planned portrait typography videos."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile
from timing import beat_seconds, runtime_status
import production_v2 as v2

ROOT = Path(__file__).resolve().parent
TRACKED_ENGINE = ROOT / 'references/movematic'
LOCAL_ENGINE = ROOT / '.local/movematic'
ENGINE = TRACKED_ENGINE if TRACKED_ENGINE.exists() else LOCAL_ENGINE
PINS = {
    'SKILL.md': '17f1af9451936bd55ac398efd52b45bf63d2878c63241cf60ccd0982582e7819',
    'reference/movematic.md': 'c3bf0d4673e85b337fde308d9593053e09fd345589db822128e23c45b78e2a82',
    'scripts/mvm.py': '45c146959de6c089819bafe962c1861f0b79dedad430c214d09ec5adcc300461',
    'scripts/fonts.json': '97df4f1f262998e93fff8cc68d02e50f414550ef8b92545cca6121110397d090',
    'scripts/schema.json': '4788d3dc9d7facd887a11c4fc22956643f2399a505647dc4aec0b48601222290',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def require_known_fields(data, location, allowed):
    require(isinstance(data, dict), f'{location} must be an object')
    unknown = data.keys() - allowed
    if unknown:
        fields = ', '.join(f'{location}.{key}' for key in sorted(unknown, key=str))
        raise ValueError(f'Unsupported plan fields: {fields}')


def check_bytes(data, name):
    require(hashlib.sha256(data).hexdigest() == PINS[name], f'Unexpected upstream version: {name}')


def install(bundle):
    require(not TRACKED_ENGINE.exists(), 'Tracked bundle is already present; use preflight instead of install')
    with zipfile.ZipFile(bundle) as z:
        files = {name: z.read('movematic/' + name) for name in PINS}
    for name, data in files.items():
        check_bytes(data, name)
    ENGINE.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        path = ENGINE / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as f:
            f.write(data)


def upstream():
    for name in PINS:
        check_bytes((ENGINE / name).read_bytes(), name)
    spec = importlib.util.spec_from_file_location('official_mvm', ENGINE / 'scripts/mvm.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def call(*args):
    p = subprocess.run([sys.executable, str(ENGINE / 'scripts/mvm.py'), *map(str, args)],
                       capture_output=True, encoding='utf-8', timeout=120,
                       env={**os.environ,'PYTHONIOENCODING':'utf-8'})
    require(p.returncode == 0, p.stdout + p.stderr)
    return p.stdout


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def number(v, lo, hi):
    require(type(v) in (int, float) and math.isfinite(v) and lo <= v <= hi, f'Expected number in {lo}..{hi}: {v!r}')
    return v


def color(s):
    require(isinstance(s, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', s), f'Invalid opaque RGB color: {s!r}')
    return {**dict(zip('rgb', (int(s[i:i+2], 16) / 255 for i in (1, 3, 5)))), 'a': 1}


def contrast(a, b):
    def luminance(c):
        return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
                   for w, v in zip((.2126, .7152, .0722), (c[k] for k in 'rgb')))
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def profile(plan):
    name = plan['platform']
    require(name in ('tiktok_vertical', 'crosspost_vertical'), 'MVP supports TikTok or crosspost vertical only')
    return load_json(ROOT / 'knowledge/social/platforms.json')['profiles'][name]


def compile_plan(plan, engine):
    require_known_fields(plan, 'plan', {'platform', 'style', 'palette', 'beats', 'avatar'})
    p = profile(plan)
    w, h = p['width'], p['height']
    left, top, right, bottom = p['margins_px']
    width, height = w-left-right, h-top-bottom
    fonts = load_json(ROOT / 'knowledge/design/typography.json')[plan['style']]
    palette_roles = ('background', 'text', 'accent')
    require_known_fields(plan['palette'], 'plan.palette', set(palette_roles))
    palette = {role: color(plan['palette'][role]) for role in palette_roles}
    bg = palette['background']
    require(all(contrast(bg, palette[k]) >= 4.5 for k in ('text', 'accent')), 'Text contrast below 4.5:1')
    beats = plan['beats']
    require(isinstance(beats, list) and len(beats) == 7, 'Exactly seven internal beats for this MVP')
    scenes = []
    for i, beat in enumerate(beats):
        beat_path = f'plan.beats[{i}]'
        require_known_fields(beat, beat_path, {'seconds', 'align', 'vertical', 'lines', 'handoff'})
        seconds = beat_seconds(beat)
        align = beat.get('align', 'left')
        require(align in ('left', 'center'), 'Unsupported alignment')
        vertical = number(beat.get('vertical', .4), 0, 1)
        lines = beat['lines']
        require(1 <= len(lines) <= 5, 'Use one to five lines per beat')
        children, y, last_end = [], 0, 0
        words = 0
        for j, line in enumerate(lines):
            line_path = f'{beat_path}.lines[{j}]'
            require_known_fields(line, line_path, {'role', 'reveal', 'effect', 'runs', 'underline'})
            role = line['role']
            require(role in ('display', 'body'), 'Unknown text role')
            font = fonts[role]
            metrics = engine.METRICS['fonts'][font]
            reveal = number(line.get('reveal', 0), 0, seconds)
            require(j != 0 or reveal == 0, 'First line must be visible at handoff')
            require(reveal >= last_end or reveal == 0, 'Reveal order must not go backwards')
            effect = line.get('effect', 'fade' if reveal else 'none')
            require(effect in ('none', 'fade', 'word'), 'Unsupported effect')
            require(reveal != 0 or effect == 'none', 'Keep opening frame visible')
            fade = .35 if effect != 'none' else 0
            require(reveal+fade < seconds, 'Effect exceeds beat duration')
            runs = line['runs']
            require(1 <= len(runs) <= 8, 'Use one to eight runs per line')
            for k, run in enumerate(runs):
                require_known_fields(run, f'{line_path}.runs[{k}]', {'text', 'color'})
                text = run['text']
                require(isinstance(text, str) and text.strip() == text and text and '\n' not in text, 'Runs must be nonempty trimmed single lines')
                require(run.get('color', 'text') in ('text', 'accent'), 'Unknown text color role')
                require(all(c in metrics['w'] for c in text), f'Unknown glyph metric for {font}: {text!r}')
            words += sum(len(r['text'].split()) for r in runs)
            last_end = max(last_end, reveal + fade)
            start_size, floor = (104, 72) if role == 'display' else (60, 42)
            for fs in range(start_size, floor-1, -2):
                gap = metrics['w'][' '] * fs / engine.METRICS['size']
                row = []
                for run in runs:
                    layer = {'name':'Copy', 'kind':'text', 'text':run['text'], 'fontName':font,
                             'fontSize':fs, 'textAutoFit':True, 'textAlignment':'left',
                             'fill':{'r':0,'g':0,'b':0,'a':0}, 'textColor':palette[run.get('color','text')],
                             'textVerticalAlignment':'top', 'size':[1,1]}
                    layer['size'], note = engine.text_box(layer)
                    require(not note, note)
                    if reveal or fade:
                        effects = [{'kind':'fadeIn','duration':fade,'granularity':'word' if effect == 'word' else 'whole','stagger':.65}] if fade else []
                        layer['spans'] = [{'start':reveal,'end':seconds,'effects':effects}]
                    row.append(layer)
                rw = sum(l['size'][0] for l in row) + gap*(len(row)-1)
                if rw <= width:
                    break
            else:
                raise ValueError(f'Beat {i+1}, line {j+1}: reflow or shorten copy')
            x = (width-rw)/2 if align == 'center' else 0
            for layer in row:
                layer['transform'] = {'x':x,'y':y}
                children.append(layer)
                x += layer['size'][0] + gap
            row_height = max(l['size'][1] for l in row)
            if line.get('underline', False):
                start = reveal + fade
                require(start + .4 <= seconds, 'Underline exceeds beat duration')
                accented = [l for l in row if l['textColor'] == palette['accent']]
                require(accented, 'Underline needs an accent run')
                a = accented[-1]
                children.append({'name':'Underline','kind':'rectangle','transform':{'x':a['transform']['x'],'y':y+row_height+8,'anchorX':0},
                                 'size':[a['size'][0],4],'fill':palette['accent'],'strokeWidth':0,
                                 'spans':[{'start':start,'end':seconds,'effects':[]}],
                                 'keyframes':[{'property':'scaleX','time':start,'value':{'number':{'_0':0}},'easing':{'easeOut':{}}},
                                              {'property':'scaleX','time':start+.4,'value':{'number':{'_0':1}},'easing':{'easeOut':{}}}]})
                row_height += 12
            y += row_height + 28
        block = y-28
        require(block <= height, f'Beat {i+1}: text stack too tall')
        require(words <= 3*(seconds-last_end), f'Beat {i+1}: too little stable reading time')
        group = {'name':'Narrative', 'kind':'group','groupLayout':'freeform','transform':{'x':left,'y':top+(height-block)*vertical},'size':[width,block],'children':children}
        scene = {'name':f'Beat {i+1}','width':w,'height':h,'fps':60,'duration':seconds,'startPause':0,'endPause':0,'background':bg,'layers':[group]}
        handoff = beat.get('handoff','cut')
        require(handoff in ('cut','fade') and (i < 6 or handoff == 'cut'), 'Invalid handoff')
        if handoff == 'fade':
            scene['transition'] = {'kind':'fade','duration':.25,'overlap':False}
        scenes.append(scene)
    duration = sum(s['duration']+s.get('transition',{}).get('duration',0) for s in scenes)
    runtime_status(duration)
    return scenes


def audit(doc, p, engine):
    """Strict QA for this compiler's translation-only, text/fade subset, not arbitrary MVMs."""
    report = []
    require(len(doc['scenes']) == 7, 'Expected seven scenes')
    for i, scene in enumerate(doc['scenes'], 1):
        l,t,r,b = p['margins_px']
        w,h = p['width'],p['height']
        require((scene['width'],scene['height']) == (w,h), f'Beat {i}: wrong canvas')
        require(len(scene['layers']) == 1 and scene['layers'][0]['kind'] == 'group', 'Unexpected layer structure')
        g = scene['layers'][0]
        require(g.get('groupLayout') == 'freeform' and set(g['transform']) <= {'x','y'}, 'Unsupported group transform')
        rects, words, last = [], 0, 0
        for a in g['children']:
            is_text = a['kind'] == 'text'
            require(a['kind'] in ('text','rectangle') and set(a['transform']) <= ({'x','y'} if is_text else {'x','y','anchorX'}), 'Unsupported layer transform')
            require(not any(a.get(k) for k in ('pulses','motions','behaviors','children')), 'Unsupported animated geometry')
            if is_text:
                require(not a.get('keyframes'), 'Unsupported text keyframes')
            else:
                keys=a['keyframes']
                require(a['transform'].get('anchorX') == 0 and len(keys)==2 and all(k['property']=='scaleX' and 0<=k['time']<=scene['duration'] for k in keys) and [k['value']['number']['_0'] for k in keys]==[0,1] and keys[0]['time']<keys[1]['time'], 'Unsupported underline motion')
            x = g['transform']['x']+a['transform']['x']; y = g['transform']['y']+a['transform']['y']
            aw,ah = a['size']
            if is_text:
                measured,note = engine.text_box(a)
                require(not note and a['size'] == measured, 'Text measurement mismatch')
            require(x >= l and y >= t and x+aw <= w-r+1e-6 and y+ah <= h-b+1e-6, f'Beat {i}: unsafe bounds')
            require(contrast(a['textColor'] if is_text else a['fill'],scene['background']) >= 4.5, f'Beat {i}: low contrast')
            spans = a.get('spans',[])
            require(len(spans) <= 1, 'Unexpected multiple spans')
            for s in spans:
                require(0 <= s['start'] < s['end'] == scene['duration'], 'Invalid span timing')
                for e in s['effects']:
                    require(e['kind'] == 'fadeIn' and 0 <= e['duration'] <= s['end']-s['start'], 'Invalid effect timing')
                if is_text: last=max(last,s['start']+max((e['duration'] for e in s['effects']),default=0))
            for ax,ay,bx,by in rects:
                require(not (x < bx-1e-6 and x+aw > ax+1e-6 and y < by-1e-6 and y+ah > ay+1e-6), f'Beat {i}: text collision')
            rects.append((x,y,x+aw,y+ah)); words += len(a['text'].split()) if is_text else 0
        require(rects and words <= 3*(scene['duration']-last), f'Beat {i}: reading time')
        report.append({'beat':i,'text_layers':sum(a['kind']=='text' for a in g['children']),'accent_shapes':sum(a['kind']=='rectangle' for a in g['children']),'seconds':scene['duration'],'stable_seconds':round(scene['duration']-last,2),'words':words})
    return report


def build(plan, output, approved=None):
    require(isinstance(plan,dict), 'Plan must be a JSON object')
    modern = type(plan.get('version')) is int and plan.get('version') == 2
    if 'version' in plan and not modern:
        raise ValueError('Unsupported plan version')
    if 'avatar' in plan and not modern:
        from avatar_video import build as build_avatar_video
        if approved is not None:
            v2.check_copy(v2.plan_copy(plan), v2.approved_beats(approved))
        return build_avatar_video(plan, output)

    require(not output.exists() and output.suffix == '.mvm', 'Use a new .mvm output path')
    if modern:
        require(approved is not None, 'V2 requires --script APPROVED.json (seven frozen beat texts)')
        v2.check_copy(v2.plan_copy(plan),v2.approved_beats(approved))
    engine = upstream()
    if modern:
        scenes, manifests = v2.compile_plan(plan,engine,sys.modules[__name__])
    else:
        scenes = compile_plan(plan,engine)
    expected = v2.approved_beats(approved) if approved is not None else v2.plan_copy(plan)
    v2.check_copy(v2.plan_copy(plan),expected)
    p = profile(plan)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp); seed=tmp/'seed.mvm'; result=tmp/'result.mvm'; ops=tmp/'ops.json'
        call('new',seed,'--width',p['width'],'--height',p['height'])
        operations = [{'op':'add_scene','scene':s} for s in scenes]+[{'op':'delete_scene','scene_index':0}]
        ops.write_text(json.dumps(operations,ensure_ascii=False),encoding='utf-8')
        call('patch',seed,ops,'-o',result)
        lint=call('validate',result,'--lint')
        require('warning ' not in lint.lower(), lint)
        doc=json.loads(call('read',result,'--all'))
        matched_boundaries=[]
        if modern:
            report=v2.audit(doc,scenes,manifests,expected,p,engine,sys.modules[__name__],editorial=plan.get('word_layout')=='editorial')
            matched_boundaries=v2.verify_match_cuts(doc['scenes'],plan,sys.modules[__name__],v2.authored_matches)
        else:
            report=audit(doc,p,engine)
            actual=[' '.join(a['text'] for a in scene['layers'][0]['children'] if a['kind']=='text') for scene in doc['scenes']]
            v2.check_copy(actual,expected)
        with output.open('xb') as f:
            f.write(result.read_bytes())
    duration = sum(s['duration']+s.get('transition',{}).get('duration',0) for s in scenes)
    return {'runtime_status':runtime_status(duration),'output':str(output),'style':plan['style'],'profile':plan['platform'],'margin_evidence':p['margin_evidence'],'planned_seconds':duration,'official_lint':'valid (no warnings)','beats':report,'matched_art_boundaries':matched_boundaries,'plan_version':2 if modern else 1,'script_integrity':'approved script matched' if approved is not None else 'plan copy matched (no external approved script supplied)','font_installation':'unverified on target Mac','native_preview':'required, not performed'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    i=sub.add_parser('install'); i.add_argument('zip',type=Path)
    sub.add_parser('preflight')
    sub.add_parser('reference', help='Locate and verify the installed official reference')
    b=sub.add_parser('build'); b.add_argument('plan',type=Path); b.add_argument('output',type=Path)
    b.add_argument('--script',type=Path,help='Frozen approved script JSON; required for V2')
    a=parser.parse_args()
    try:
        if a.command == 'install': install(a.zip); print('Installed pinned local official bundle')
        elif a.command == 'preflight': upstream(); print(f'Pinned official bundle verified: {ENGINE}')
        elif a.command == 'reference':
            path=ENGINE/'reference/movematic.md'
            require(path.is_file(), 'Official reference missing from references/movematic or legacy local bundle; see docs/MOVEMATIC_REFERENCE.md')
            check_bytes(path.read_bytes(),'reference/movematic.md')
            print(path)
        else: print(json.dumps(build(load_json(a.plan),a.output,load_json(a.script) if a.script else None),indent=2))
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile,subprocess.TimeoutExpired) as e:
        parser.exit(1,f'Error: {e}\n')


if __name__ == '__main__':
    main()
