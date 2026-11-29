"""Native avatar catalog and cue-driven expression sampler (not lip sync)."""
import argparse
import json
from pathlib import Path
import tempfile
import director as d
import avatar as a
from choreography import text_layer

# name: silhouette, skin/fur, hair/outline, clothing, accessory, intended tone
CAST = {
    'mika': ('twintails', '#F4C4A6', '#513B49', '#C75F78', 'bow', 'warm, playful'),
    'leo': ('swept', '#D8A078', '#46372F', '#557DA7', 'scarf', 'energetic, curious'),
    'nia': ('bob', '#A96E50', '#30272D', '#E6B65F', 'earrings', 'empathetic, reflective'),
    'kai': ('hood', '#F2C6A0', '#354F63', '#487C78', 'glasses', 'analytical, calm'),
    'sora': ('curls', '#C98C66', '#49312B', '#9A83BD', 'star', 'creative, thoughtful'),
    'momo': ('cat', '#F3D9B5', '#B77551', '#BC777F', 'collar', 'gentle, humorous'),
    'pip': ('rabbit', '#EEE3E9', '#B88CA9', '#719DAF', 'bowtie', 'optimistic, shy'),
    'fenn': ('fox', '#E7A05D', '#794B3A', '#4F8079', 'collar', 'skeptical, witty'),
    'boo': ('ghost', '#DFE9EA', '#638D9A', '#638D9A', 'star', 'surreal, quiet'),
}
# Expressions: eye openness, brow tilt, mouth shape, gaze, head tilt, arm rotation.
MOODS = {
    'neutral': (1, 0, 'flat', 0, 0, 0),
    'happy': (.72, -8, 'smile', 0, -4, 22),
    'surprised': (1.18, -16, 'open', 0, 3, 28),
    'skeptical': (.72, 16, 'flat', 7, -7, 0),
    'sad': (.8, -20, 'frown', -6, 6, -5),
    'determined': (.86, 18, 'flat', 0, -2, 15),
}


def rig(name, instance='01'):
    if name == 'orbit':
        return a.rig(name + '/' + instance)
    kind, skin, hair, cloth, accessory, _ = CAST[name]
    def s(n, x, y, w, h, color, r=0, **kw):
        return a.shape(n, x, y, w, h, color, r, **kw)
    def e(n, x, y, w, h, color):
        return s(n, x, y, w, h, color, kind='ellipse')
    def g(n, x, y, w, h, children, ax=.5, ay=.5):
        return a.group(n,x,y,w,h,children,ax,ay)
    def rot(l, deg):
        l['transform']['rotation'] = deg
        return l
    ink='#302B38'; white='#FFF8EC'; blush='#D77883'
    back=[]; front=[]; detail=[]
    # Face center is (210, 210) in head space; distinct silhouettes are geometry, not recolors.
    if kind=='twintails':
        back=[e('Tail L',10,125,115,225,hair),e('Tail R',295,125,115,225,hair),e('Hair cap',47,42,326,295,hair)]
        front=[rot(s('Fringe L',74,65,155,100,hair,45),-19),rot(s('Fringe R',207,65,135,84,hair,39),17)]
    elif kind=='swept':
        back=[e('Hair cap',51,39,318,245,hair)]
        front=[rot(s('Quiff',90,38,224,100,hair,38),-18),rot(s('Side sweep',64,89,92,102,hair,36),22)]
    elif kind=='bob':
        back=[s('Bob silhouette',38,47,344,300,hair,115)]
        front=[s('Blunt fringe',69,69,282,93,hair,40),s('Bob side L',45,145,55,165,hair,26),s('Bob side R',320,145,55,165,hair,26)]
    elif kind=='hood':
        back=[s('Hood silhouette',35,25,350,341,hair,150)]
        front=[rot(s('Hood edge L',50,90,45,220,hair,22),-7),rot(s('Hood edge R',325,90,45,220,hair,22),7)]
    elif kind=='curls':
        back=[e('Curl base',45,40,330,280,hair)]
        front=[e('Curl '+str(i),x,y,88,88,hair) for i,(x,y) in enumerate([(49,83),(83,43),(150,25),(218,28),(281,49),(300,101)])]
    elif kind=='cat':
        back=[rot(s('Ear L',58,25,100,148,hair,24),-23),rot(s('Ear R',262,25,100,148,hair,24),23),rot(s('Inner L',78,48,57,85,'#E6A2A5',15),-23),rot(s('Inner R',285,48,57,85,'#E6A2A5',15),23)]
    elif kind=='rabbit':
        back=[rot(s('Ear L',106,-21,76,205,skin,38,stroke=hair,width=3),-13),rot(s('Ear R',237,-21,76,205,skin,38,stroke=hair,width=3),13),rot(s('Inner L',124,2,38,134,hair,19),-13),rot(s('Inner R',255,2,38,134,hair,19),13)]
    elif kind=='fox':
        back=[rot(s('Ear L',48,15,116,161,hair,18),-25),rot(s('Ear R',256,15,116,161,hair,18),25)]
        detail=[e('Muzzle L',78,219,160,100,white),e('Muzzle R',182,219,160,100,white),e('Nose',194,229,32,22,ink)]
    else:
        back=[s('Ghost veil',48,44,324,310,skin,146)]
        detail=[e('Glow L',83,115,30,70,'#F4FAFA')]
    face=[e('Face',66,82,288,252,skin)]
    if kind in ('twintails','swept','bob','curls'):
        face=[e('Ear skin L',48,183,45,67,skin),e('Ear skin R',327,183,45,67,skin)]+face
    eyes=[]; brows=[]
    for side,x in [('L',113),('R',239)]:
        eyes.append(g('Eye '+side,x,173,68,70,[e('White '+side,0,0,68,70,white),g('Pupil '+side,17,9,36,50,[e('Iris '+side,0,0,36,50,ink),e('Glint '+side,7,6,12,14,white)])]))
        brows.append(s('Brow '+side,x+4,153,60,9,hair,5))
    mouths=[s('Mouth flat',18,18,46,9,ink,5),e('Mouth open',17,2,48,43,ink),s('Mouth smile',7,3,68,37,ink,18),s('Smile teeth',15,5,52,10,white,5),s('Mouth frown',17,13,48,25,ink,13),s('Frown mask',17,22,48,18,skin,8)]
    for l in mouths[1:]: l['opacity']=0
    if accessory=='glasses':
        for side,x in [('L',104),('R',230)]:
            rim=s('Frame '+side,x,166,86,84,ink,22,stroke=ink,width=5);rim['fill']['a']=0;detail.append(rim)
        detail.append(s('Bridge',190,195,40,7,ink,3))
    if accessory=='earrings': detail += [e('Earring L',54,237,18,25,'#EBC66E'),e('Earring R',348,237,18,25,'#EBC66E')]
    if accessory in ('bow','star'):
        front += [rot(s('Clip A',276,80,47,25,cloth,8),-32),rot(s('Clip B',309,80,47,25,cloth,8),32),e('Clip center',307,82,17,17,white)]
    head=g('Head',130,23,420,365,back+face+detail+front+eyes+brows+[e('Blush L',91,247,43,19,blush),e('Blush R',286,247,43,19,blush),g('Mouth',169,kind=='fox' and 269 or 264,82,46,mouths)],.5,.85)
    def arm(side,x):
        return g('Arm '+side,x,368,86,165,[s('Sleeve '+side,4,0,78,111,cloth,34),e('Hand '+side,12,99,62,63,skin)],.5,.12)
    if kind=='boo':
        body=[s('Ghost body',188,325,304,288,skin,110),e('Ghost hem L',188,536,110,88,skin),e('Ghost hem R',382,536,110,88,skin)]
    else:
        body=[s('Leg L',232,510,93,123,hair,36),s('Leg R',355,510,93,123,hair,36),s('Shoe L',220,595,114,38,ink,18),s('Shoe R',346,595,114,38,ink,18),s('Torso',193,340,294,225,cloth,83),s('Neck',305,325,70,65,skin,28),s('Collar',292,388,96,28,white,14),e('Button',328,449,24,24,white)]
    if accessory in ('scarf','collar','bowtie'): body += [s('Scarf',252,371,176,35,hair,16),rot(s('Scarf tail',364,391,49,80,hair,12),-19)]
    root=g(name.upper()+' / avatar rig',145,520,680,680,[arm('L',116),arm('R',478)]+body+[head])
    for l in a.flatten(root): l['id']=a.uid(name+'/'+instance,l['name'])
    return root


def apply(root, cues, duration):
    """Cues are (scene seconds, mood); exact cue times match text reveals.
    Neutral geometry is unchanged. Rebuild a fresh rig before each call.
    """
    d.require(cues and cues[0][0]==0 and all(0<=t<duration and m in MOODS for t,m in cues) and all(x[0]<y[0] for x,y in zip(cues,cues[1:])), 'Invalid expression cues')
    if root['name'].startswith('ORBIT'):
        def p(m):
            eye,brow,mouth,gaze,tilt,arm=MOODS[m]
            return a.pose(blink=eye,mouth={'flat':.45,'smile':.75,'open':1.35,'frown':.3}[mouth],look=gaze,tilt=tilt,right=-8-arm,core=.8+eye*.2)
        frames=[(0,p(cues[0][1]))]
        for t,m in cues[1:]:
            start=max(frames[-1][0],t-.28)
            if start>frames[-1][0]: frames.append((start,frames[-1][1]))
            frames.append((t,p(m)))
        frames.append((duration,frames[-1][1]))
        return a.animate(root,frames,duration)
    parts={l['name']:l for l in a.flatten(root)}
    def controls(m):
        eye,brow,mouth,gaze,tilt,arm=MOODS[m]
        out={('Head','rotation'):tilt,('Arm L','rotation'):arm,('Arm R','rotation'):-arm}
        for side,sign in [('L',1),('R',-1)]:
            out.update({('Eye '+side,'scaleY'):eye,('Pupil '+side,'x'):17+gaze,('Brow '+side,'rotation'):brow*sign})
        for part,kind in [('Mouth flat','flat'),('Mouth open','open'),('Mouth smile','smile'),('Smile teeth','smile'),('Mouth frown','frown'),('Frown mask','frown')]: out[(part,'opacity')]=int(mouth==kind)
        return out
    for key,initial in controls(cues[0][1]).items():
        part,prop=key;l=parts[part]; target=l if prop=='opacity' else l['transform'];target[prop]=initial
        points=[(0,initial)]; prev=initial
        for t,m in cues[1:]:
            v=controls(m)[key]
            if v==prev: continue
            # Preserve pose while reading, then reach expression at cue.
            start=max(points[-1][0],t-.28)
            if start>points[-1][0]: points.append((start,prev))
            points.append((t,v));prev=v
        if len(points)>1:
            points.append((duration,prev))
            l.setdefault('keyframes',[]).extend({'property':prop,'time':t,'value':{'number':{'_0':v}},'easing':{'easeInOut':{}}} for t,v in points)
    return root


def audit(root):
    layers=list(a.flatten(root));ids=[l['id'] for l in layers]
    d.require(len(ids)==len(set(ids)),'Duplicate identity IDs')
    d.require(all(l['kind'] in ('group','rectangle','ellipse') for l in layers),'External media or unsupported shape')
    return len(layers)


def showcase(engine):
    scenes=[]
    for name in ['orbit',*CAST]:
        root=apply(rig(name),[(0,'neutral'),(2.5,'surprised'),(5,'skeptical'),(7.5,'happy')],10)
        audit(root)
        labels=[]
        for i,(t,copy) in enumerate([(0,'I have an answer.'),(2.5,'Wait. Really?'),(5,'Does it hold up?'),(7.5,'Now I understand.')]):
            l=text_layer(engine,'Cue '+str(i),copy,d.color('#F2EDE0'),62,'HelveticaNeue-Bold')
            l['transform']={'x':485-l['size'][0]/2,'y':350};l['spans']=[{'start':t,'end':t+2.5,'effects':[]}];labels.append(l)
        title=text_layer(engine,'Character name',name.upper(),d.color('#9CE5D9'),43,'HelveticaNeue')
        title['transform']={'x':485-title['size'][0]/2,'y':1300}
        scenes.append(dict(name=name,width=1080,height=1920,fps=60,duration=10,startPause=0,endPause=0,background=d.color('#14232D'),layers=[root,*labels,title]))
    return scenes


def write(scenes, output):
    d.require(output.suffix=='.mvm' and not output.exists(),'Use new MVM path')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);seed=tmp/'seed.mvm';ops=tmp/'ops.json';result=tmp/'result.mvm'
        d.call('new',seed,'--width',1080,'--height',1920)
        ops.write_text(json.dumps([dict(op='add_scene',scene=s) for s in scenes]+[dict(op='delete_scene',scene_index=0)]))
        d.call('patch',seed,ops,'-o',result)
        lint=d.call('validate',result,'--lint');d.require('warning ' not in lint.lower(),lint)
        actual=json.loads(d.call('read',result,'--all'))['scenes']
        d.require(len(actual)==len(scenes),'Scene count changed')
        for s,got in zip(scenes,actual):
            d.require(audit(s['layers'][0])==audit(got['layers'][0]),'Rig topology changed')
            for before,after in zip(a.flatten(s['layers'][0]),a.flatten(got['layers'][0])):
                d.require(before['id']==after['id'] and before['kind']==after['kind'],'Rig identity changed')
                def keys(l): return [(k['property'],k['time'],k['value'],k['easing']) for k in l.get('keyframes',[])]
                d.require(keys(before)==keys(after),'Expression keyframes changed')
        with output.open('xb') as f:f.write(result.read_bytes())
    return {'scenes':len(scenes),'native_preview':'required','official_lint':'passed'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('--character',choices=['orbit',*CAST]);args=p.parse_args()
    engine=d.upstream();ss=showcase(engine)
    if args.character:
        ss=[s for s in ss if s['name']==args.character];ss[0]['layers']=[rig(args.character)]
    print(json.dumps(write(ss,args.output)))
