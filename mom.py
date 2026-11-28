import argparse
import json
import re
from pathlib import Path

MAGIC = b'MVM\x00'
STRINGS = re.compile(r'"(?:[^"\\]|\\.)*"')

def read_project(path):
    raw = Path(path).read_bytes()
    if not raw.startswith(MAGIC):
        raise ValueError('Unsupported MVM header')
    body = raw[len(MAGIC):].decode('utf-8')
    data = json.loads(body)
    if data.get('version') != 2 or not isinstance(data.get('scenes'), list):
        raise ValueError('Unsupported project structure')
    return body, data

def replace_text(source, output, scene, layer, value):
    body, data = read_project(source)
    if scene < 1 or layer < 1:
        raise ValueError('Indices are one-based')
    target = data['scenes'][scene-1]['layers'][layer-1]
    old = target.get('text')
    if not isinstance(old, str):
        raise ValueError('Selected layer has no text')
    if old == value:
        raise ValueError('No change requested')
    matches = [m for m in STRINGS.finditer(body) if json.loads(m.group()) == old]
    if len(matches) != 1:
        raise ValueError('Text is not unique; refusing ambiguous edit')
    m = matches[0]
    edited = body[:m.start()] + json.dumps(value, ensure_ascii=False) + body[m.end():]
    target['text'] = value
    if json.loads(edited) != data:
        raise ValueError('Unexpected structural change')
    with Path(output).open('xb') as f:
        f.write(MAGIC + edited.encode('utf-8'))

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='command', required=True)
    i = sub.add_parser('inspect'); i.add_argument('source')
    t = sub.add_parser('text'); t.add_argument('source'); t.add_argument('output')
    t.add_argument('--scene', type=int, required=True); t.add_argument('--layer', type=int, required=True); t.add_argument('--value', required=True)
    a = p.parse_args()
    try:
        if a.command == 'inspect':
            _, d = read_project(a.source)
            for n, s in enumerate(d['scenes'], 1):
                print(f"Scene {n}: {s.get('width')}x{s.get('height')}, duration={s.get('duration')}, fps={s.get('fps')}")
                for j, l in enumerate(s['layers'], 1):
                    if isinstance(l.get('text'), str): print(f'  Layer {j}: {l["text"]!r}')
        else:
            replace_text(a.source, a.output, a.scene, a.layer, a.value)
            print(a.output)
    except (ValueError, OSError, IndexError, KeyError, TypeError) as e:
        p.exit(1, f'Error: {e}\n')

if __name__ == '__main__': main()
