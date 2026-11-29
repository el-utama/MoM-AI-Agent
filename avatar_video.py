"""Optional character track for the seven-beat production compiler."""
import argparse
import json
from pathlib import Path
import tempfile
import avatar as a
import cast as c
import director as d
from production_v2 import check_copy, plan_copy


def compose(plan, engine):
    spec = plan['avatar']
    d.require(isinstance(spec, dict), 'Avatar must be an object with character and cues')
    name = spec['character']
    cues = spec['cues']
    d.require(name in ['orbit',*c.CAST] and len(cues)==7,'Choose a character and seven cue tracks')
    scenes=d.compile_plan(plan,engine);p=d.profile(plan)
    l,t,r,b=p['margins_px'];w,h=p['width'],p['height'];art_top=h-b-390
    prior=None
    for scene,beat,track in zip(scenes,plan['beats'],cues):
        n=scene['layers'][0];height=n['size'][1];available=art_top-t-28
        d.require(height<=available,'Copy does not fit above avatar; reflow or use no avatar')
        n['transform']['y']=t+(available-height)*beat.get('vertical',.4)
        seconds=scene['duration']
        frames=[(item['time'],item['mood']) for item in track]
        allowed={0,*[line.get('reveal',0) for line in beat['lines']]}
        d.require(frames and frames[0][0]==0 and all(x in allowed for x,m in frames),'Avatar cues must match line reveal times')
        # At a scene cut keep the previous face, then react to the new text.
        if prior is not None and prior!=frames[0][1]:
            response=min(.28,frames[1][0]/2 if len(frames)>1 else .28)
            frames=[(0,prior),(response,frames[0][1]),*frames[1:]]
        prior=frames[-1][1]
        root=c.apply(c.rig(name,'production'),frames,seconds)
        root['transform'].update(x=(l+w-r)/2-680*.46/2,y=art_top+35,scaleX=.46,scaleY=.46,anchorX=0,anchorY=0)
        scene['layers']=[root,n]
    return scenes


def audit(scenes,plan,engine):
    p=d.profile(plan);l,t,r,b=p['margins_px'];w,h=p['width'],p['height'];art_top=h-b-390
    d.require(len(scenes)==7,'Scene count');base=[];prior=None;checks=0
    for s in scenes:
        root,n=s['layers'];c.audit(root)
        d.require(n['transform']['y']+n['size'][1]<=art_top-28+1e-6,'Text enters avatar area')
        layers=list(a.flatten(root))
        def state(layer,time):
            v=a.values(layer,time);keys=[k for k in layer.get('keyframes',[]) if k['property']=='opacity']
            opacity=keys[-1 if time else 0]['value']['number']['_0'] if keys else layer.get('opacity',1)
            return (layer['id'],v,opacity)
        start=[state(x,0) for x in layers]
        if prior is not None: d.require(prior==start,'Avatar pose discontinuity')
        prior=[state(x,s['duration']) for x in layers]
        for i in range(int(s['duration']*30)+1):
            for _,(x0,y0,x1,y1) in a.boxes(root,min(i/30,s['duration'])):
                d.require(l<=x0 and x1<=w-r and art_top<=y0 and y1<=h-b,'Avatar outside reserved region')
            checks+=1
        base.append(dict(s,layers=[n]))
    actual=[' '.join(layer['text'] for layer in s['layers'][0]['children'] if layer['kind']=='text') for s in base]
    check_copy(actual,plan_copy(plan))
    return {'text_qa':d.audit({'scenes':base},p,engine),'sampled_avatar_frames':checks,'native_preview':'required'}


def build(plan,output):
    d.require(output.suffix=='.mvm' and not output.exists(),'Use a new MVM path')
    engine=d.upstream();scenes=compose(plan,engine);audit(scenes,plan,engine)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);seed=tmp/'seed.mvm';ops=tmp/'ops.json';result=tmp/'result.mvm'
        d.call('new',seed,'--width',1080,'--height',1920)
        ops.write_text(json.dumps([dict(op='add_scene',scene=s) for s in scenes]+[dict(op='delete_scene',scene_index=0)]))
        d.call('patch',seed,ops,'-o',result)
        lint=d.call('validate',result,'--lint');d.require('warning ' not in lint.lower(),lint)
        report=audit(json.loads(d.call('read',result,'--all'))['scenes'],plan,engine)
        with output.open('xb') as f:f.write(result.read_bytes())
    return dict(report,character=plan['avatar']['character'],output=str(output),official_lint='passed')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    try: print(json.dumps(build(d.load_json(args.plan),args.output),indent=2))
    except (KeyError,ValueError,OSError,TypeError) as e:p.exit(1,str(e)+'\n')
