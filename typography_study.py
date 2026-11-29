"""E-026: isolated 14-second native study using the real production compiler."""
import argparse
import copy
import json
from pathlib import Path
import tempfile

import director as d
import production_v2 as v


def build(output):
    d.require(not output.exists(),'Use a fresh study directory')
    plan=copy.deepcopy(d.load_json(d.ROOT/'examples/editorial_word_package.json')['plan'])
    original=v.plan_copy(plan)
    indices=(0,5)
    plan['beats']=[plan['beats'][i] for i in indices]
    for beat in plan['beats']:
        d.require(beat.get('handoff','cut')=='cut' and not beat.get('art',{}).get('match_next'),'Study needs independent cut scenes')
    expected=[original[i] for i in indices]
    engine=d.upstream()
    scenes,manifest=v.compile_plan(plan,engine,d,study=True)
    profile=d.profile(plan)
    with tempfile.TemporaryDirectory() as td:
        work=Path(td)
        seed=work/'seed.mvm'
        result=work/'video.mvm'
        ops=work/'ops.json'
        d.call('new',seed,'--width',profile['width'],'--height',profile['height'])
        operations=[{'op':'add_scene','scene':s} for s in scenes]+[{'op':'delete_scene','scene_index':0}]
        ops.write_text(json.dumps(operations,ensure_ascii=False),encoding='utf-8')
        d.call('patch',seed,ops,'-o',result)
        lint=d.call('validate',result,'--lint')
        d.require('warning ' not in lint.lower(),lint)
        doc=json.loads(d.call('read',result,'--all'))
        beats=v.audit(doc,scenes,manifest,expected,profile,engine,d,study=True,editorial=True)
        report={'experiment':'E-026','source_beats':[i+1 for i in indices],
                'planned_seconds':sum(s['duration'] for s in scenes),
                'script_integrity':'approved excerpt matched',
                'official_lint':'valid (no warnings)','beats':beats,
                'native_preview':'required, not performed','visual_acceptance':'pending'}
        output.mkdir(parents=True,exist_ok=False)
        (output/'video.mvm').write_bytes(result.read_bytes())
        (output/'qa.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('new_output_directory',type=Path)
    args=parser.parse_args()
    try:
        print(json.dumps(build(args.new_output_directory),indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(1,f'Error: {exc}\n')
