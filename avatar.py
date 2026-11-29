"""Reusable native-vector avatar rig and five-scene motion stress test.
No raster, SVG import, audio, external assets or renderer. Requires pinned director engine.
"""
import argparse
import copy
import json
import math
from pathlib import Path
import tempfile
import uuid
import director as d
from choreography import text_layer

SIZE = (680, 680)
DURATION = 6
BG = '#14232D'
INK = '#F2EDE0'
TEAL = '#9CE5D9'
NAMESPACE = uuid.UUID('3ff09593-d4ae-4ade-b8c7-8c8ddc595d31')
DEFAULT = dict(x=145, y=520, scaleX=1, scaleY=1, tilt=0, look=0,
               blink=1, mouth=1, left=8, right=-8, le=-8, re=8, core=1)


def uid(instance, name):
    return str(uuid.uuid5(NAMESPACE, instance + '/' + name)).upper()


def shape(name, x, y, w, h, fill, radius=0, stroke=None, width=0, grad=None, kind='rectangle'):
    l = dict(name=name, kind=kind, transform=dict(x=x,y=y), size=[w,h], fill=d.color(fill))
    if radius: l['cornerRadius'] = radius
    if stroke: l.update(stroke=d.color(stroke),strokeWidth=width)
    if grad: l['fillGradient'] = dict(start=d.color(fill),end=d.color(grad),angle=120)
    return l


def group(name,x,y,w,h,children,ax=.5,ay=.5):
    return dict(name=name, kind='group', groupLayout='freeform', groupSizeMode='fixed', size=[w,h],
                transform=dict(x=x,y=y,anchorX=ax,anchorY=ay),children=children)


def arm(side, x):
    # Pivot is the top of the shoulder, and elbow has its own local pivot.
    return group(side+' shoulder',x,360,74,244,[
        shape(side+' upper shell',7,10,60,116,'#B9C9C8',25,grad='#697E86'),
        shape(side+' shoulder cap',0,0,74,54,'#E3E3D5',26,grad='#A8B9B9'),
        shape(side+' upper seam',19,74,36,5,'#536B75',2),
        group(side+' elbow',0,110,74,134,[
            shape(side+' elbow hinge',13,0,48,45,'#344A56',22),
            shape(side+' forearm',9,25,56,78,'#DCDDD1',24,grad='#8DA3A8'),
            shape(side+' wrist',20,93,34,18,'#445C66',7),
            shape(side+' palm',9,105,56,27,'#B8C9C5',13),
            shape(side+' finger 1',13,120,12,23,'#D8DFD3',6),
            shape(side+' finger 2',31,120,12,25,'#D8DFD3',6),
            shape(side+' finger 3',49,120,12,21,'#D8DFD3',6),
        ],.5,0),
    ],.5,0)


def rig(instance='ORBIT-01'):
    left, right = arm('L',111), arm('R',495)
    head = group('Head pivot',136,35,408,326,[
        shape('Ear L',0,96,56,112,'#607983',23,grad='#354E59'),
        shape('Ear R',352,96,56,112,'#607983',23,grad='#354E59'),
        shape('Ear L signal',10,123,7,56,'#9CE5D9',4),
        shape('Ear R signal',391,123,7,56,'#9CE5D9',4),
        shape('Ceramic head',24,12,360,282,'#E8E9DC',106,stroke='#B6C5C1',width=2,grad='#829AA0'),
        shape('Visor rim',45,65,318,178,'#647E88',66,grad='#354A55'),
        shape('Visor glass',52,72,304,164,'#102430',61,grad='#263F49'),
        shape('Visor highlight',80,86,248,5,'#47666E',3),
        group('Eye carriage',91,114,226,55,[
            shape('Eye L',0,6,68,42,'#9CE5D9',21),
            shape('Eye R',158,6,68,42,'#9CE5D9',21),
            shape('Eye glint L',13,12,16,6,'#F1F7E9',3),
            shape('Eye glint R',171,12,16,6,'#F1F7E9',3),
        ]),
        group('Voice aperture',169,188,70,24,[
            shape('Voice 1',0,8,8,8,'#70BDBB',4),
            shape('Voice 2',15,3,8,18,'#9CE5D9',4),
            shape('Voice 3',30,0,10,24,'#9CE5D9',5),
            shape('Voice 4',47,3,8,18,'#9CE5D9',4),
            shape('Voice 5',62,8,8,8,'#70BDBB',4),
        ]),
        shape('Crown insignia',184,34,40,8,'#B46B48',4),
        shape('Chin seam',154,265,100,4,'#8CA0A0',2),
    ],.5,.84)
    body = group('Torso',181,331,318,304,[
        shape('Neck coupling',111,0,96,64,'#536B75',22,grad='#273E4A'),
        shape('Body shell',0,36,318,248,'#DDE1D4',84,stroke='#A4B7B8',width=2,grad='#819A9F'),
        shape('Chest inset',66,90,186,116,'#506A73',36,grad='#253D49'),
        shape('Core bezel',119,108,80,80,'#142C36',40,kind='ellipse'),
        shape('Core ring',127,116,64,64,'#78CCC3',32,kind='ellipse'),
        shape('Core light',140,129,38,38,'#D8F2DD',19,kind='ellipse'),
        shape('Chest vent L',29,140,21,5,'#6B828A',2),
        shape('Chest vent R',268,140,21,5,'#6B828A',2),
        shape('Waist seam',95,244,128,5,'#617B82',3),
        shape('Lower coupling',114,270,90,25,'#4E6973',12),
    ])
    root=group('ORBIT / avatar rig',DEFAULT['x'],DEFAULT['y'],*SIZE,[left,right,body,head])
    def assign(l):
        l['id']=uid(instance,l['name'])
        for c in l.get('children',[]): assign(c)
    assign(root)
    return root


def flatten(l):
    yield l
    for c in l.get('children',[]): yield from flatten(c)


CHANNELS = {'x':('ORBIT / avatar rig','x'), 'y':('ORBIT / avatar rig','y'),
            'scaleX':('ORBIT / avatar rig','scaleX'), 'scaleY':('ORBIT / avatar rig','scaleY'),
            'tilt':('Head pivot','rotation'), 'look':('Eye carriage','x'),
            'blink':('Eye carriage','scaleY'), 'mouth':('Voice aperture','scaleY'),
            'left':('L shoulder','rotation'), 'right':('R shoulder','rotation'),
            'le':('L elbow','rotation'), 're':('R elbow','rotation'), 'core':('Core light','scaleX')}


def pose(**changes):
    d.require(set(changes)<=set(DEFAULT),'Unknown pose channel')
    return dict(DEFAULT,**changes)


def animate(root, timeline, duration):
    """Apply complete pose dictionaries; adjacent scenes can share endpoint poses."""
    d.require(timeline[0][0]==0 and timeline[-1][0]==duration,'Timeline must cover scene')
    d.require(all(a[0]<b[0] for a,b in zip(timeline,timeline[1:])),'Non-increasing times')
    parts={l['name']:l for l in flatten(root)}
    for channel,(part,prop) in CHANNELS.items():
        values=[]
        for time,p in timeline:
            v=p[channel] + (91 if channel=='look' else 0)
            d.require(math.isfinite(v),'Nonfinite pose')
            values.append((time,v))
        l=parts[part]; l['transform'][prop]=values[0][1]
        if len({v for _,v in values})>1:
            l.setdefault('keyframes',[]).extend(dict(property=prop,time=t,value={'number':{'_0':v}},easing={'easeInOut':{}}) for t,v in values)
    return root


def text(engine, name, words, y, size, color=INK, cx=485):
    l=text_layer(engine,name,words,d.color(color),size,'HelveticaNeue-Bold' if size>=65 else 'HelveticaNeue')
    l['transform']={'x':cx-l['size'][0]/2,'y':y}
    return l


def scenes(engine):
    # Every scene starts at the previous scene's exact endpoint. Root copies
    # have matching identity but NOT sharedAcrossScenes (that mirrors edits).
    a=pose(y=540,blink=.07,mouth=.25,core=.35,tilt=-3)
    b=pose(y=520,tilt=0)
    c=pose(x=105,y=520,tilt=5,right=-50,re=-90,look=8,mouth=.45)
    e=pose(x=105,y=520,scaleX=.86,scaleY=.86,tilt=-8,look=12,right=-45,re=-30)
    f=pose(x=185,y=510,scaleX=.9,scaleY=.9,tilt=7,look=-11,left=55,le=30)
    g=pose(y=520,tilt=0,left=8,right=-8,le=-8,re=8)
    sequence=[
        ('Wake', 'Meet ORBIT.', 'An AI character made entirely of shapes.',[(0,a),(.65,a),(1.1,pose(y=534,blink=1,mouth=.3,core=.8)),(2.1,b),(3.2,pose(y=516,tilt=-4,mouth=.55)),(4.3,pose(y=520,blink=.12)),(4.5,b),(6,b)]),
        ('Greet','A familiar face.', 'One identity. Many gestures.',[(0,b),(.65,pose(x=125,y=517,tilt=3,right=-22,re=-25)),(1.5,c),(2.1,dict(c,re=-62)),(2.7,dict(c,re=-106)),(3.3,dict(c,re=-65)),(3.9,c),(4.5,dict(c,blink=.1)),(4.7,c),(6,c)]),
        ('Consider','Answers are easy.', 'Understanding takes another step.',[(0,c),(.7,dict(c,right=-22,re=-12)),(1.7,e),(2.5,dict(e,tilt=-3,look=16,mouth=.45)),(3.3,dict(e,mouth=1.25)),(4.1,dict(e,mouth=.4,blink=.1)),(4.3,e),(6,e)]),
        ('Question','Ask a better question.', 'What might we have overlooked?',[(0,e),(1.0,pose(y=518,tilt=0,mouth=.5)),(2.0,f),(2.8,dict(f,le=62,mouth=1.35)),(3.5,dict(f,le=25,mouth=.4)),(4.2,dict(f,blink=.1)),(4.4,f),(6,f)]),
        ('Resolve','Think with me.', 'Keep the final judgment yours.',[(0,f),(1.2,pose(y=528,tilt=-3,left=20,right=-20,le=18,re=-18)),(2.3,g),(3.2,dict(g,tilt=3,mouth=.55)),(4.0,dict(g,blink=.1)),(4.2,g),(6,g)])]
    result=[]
    for title,headline,caption,frames in sequence:
        root=animate(rig(),frames,DURATION)
        # Purposeful typographic stillness; change only at cuts, not every frame.
        layers=[root,text(engine,'Headline',headline,290,70),text(engine,'Supporting copy',caption,1285,43,TEAL)]
        result.append(dict(name=title,width=1080,height=1920,fps=60,duration=DURATION,startPause=0,endPause=0,background=d.color(BG),layers=layers))
    return result


def values(l,t):
    v=dict(x=0,y=0,scaleX=1,scaleY=1,rotation=0,anchorX=.5,anchorY=.5);v.update(l['transform'])
    for prop in ('x','y','scaleX','scaleY','rotation'):
        ks=sorted((k['time'],k['value']['number']['_0']) for k in l.get('keyframes',[]) if k['property']==prop)
        if not ks: continue
        v[prop]=ks[-1][1]
        for (ta,a),(tb,b) in zip(ks,ks[1:]):
            if ta<=t<=tb:
                u=(t-ta)/(tb-ta);u=u*u*(3-2*u);v[prop]=a+(b-a)*u;break
    return v


def boxes(l,t,parent=lambda x,y:(x,y)):
    v=values(l,t);w,h=l['size'];ax,ay=w*v['anchorX'],h*v['anchorY'];angle=math.radians(v['rotation']);c,s=math.cos(angle),math.sin(angle)
    def transform(x,y):
        x=(x-ax)*v['scaleX'];y=(y-ay)*v['scaleY']
        return parent(v['x']+ax+c*x-s*y,v['y']+ay+s*x+c*y)
    if l.get('children'):
        for child in l['children']: yield from boxes(child,t,transform)
    else:
        points=[transform(x,y) for x,y in ((0,0),(w,0),(w,h),(0,h))]
        yield l['name'],(min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points))


def audit(ss,engine):
    d.require(len(ss)==5,'Expected five scenes'); first=ss[0]['layers'][0]; names=[l['name'] for l in flatten(first)]
    prev=None;checks=0;keys=0;ext=[1080,1920,0,0]
    for scene in ss:
        root,*texts=scene['layers']; layers=list(flatten(root))
        d.require([l['name'] for l in layers]==names,'Identity topology changed')
        d.require([l['id'] for l in layers]==[l['id'] for l in flatten(first)],'Identity IDs changed')
        d.require(all(l['kind'] in ('group','rectangle','ellipse') for l in layers),'Non-native shape')
        d.require(not root.get('sharedAcrossScenes'),'Scene-specific motion must not be mirrored')
        for l,base in zip(layers,flatten(first)):
            for k in ('kind','size','fill','fillGradient','stroke','cornerRadius'):
                d.require(l.get(k)==base.get(k),'Identity geometry/material changed')
            keys+=len(l.get('keyframes',[]))
        start=[values(l,0) for l in layers]; end=[values(l,DURATION) for l in layers]
        if prev is not None:
            d.require(prev==start,'Pose discontinuity');checks+=len(layers)*7
        prev=end
        for l in texts:
            x,y=l['transform']['x'],l['transform']['y'];w,h=l['size']
            d.require(90<=x and x+w<=880 and 270<=y and y+h<=1440,'Text outside safe bounds')
            d.require(d.contrast(l['textColor'],scene['background'])>=4.5,'Contrast')
        # Sample approximate 2D affine model at 60 fps, not native render.
        for i in range(361):
            for name,(x0,y0,x1,y1) in boxes(root,i/60):
                d.require(90<=x0 and x1<=880 and 420<=y0 and y1<=1270,f'{scene["name"]} {name} at {i/60}: outside art region {(x0,y0,x1,y1)}')
                ext=[min(ext[0],x0),min(ext[1],y0),max(ext[2],x1),max(ext[3],y1)]
    return dict(scenes=len(ss),duration=sum(s['duration'] for s in ss),rig_layers=len(names),keyframes=keys,pose_boundary_checks=checks,sampled_frames=361*len(ss),sampled_bounds=ext,external_media=0,native_preview='required')


def write(scenes,output):
    d.require(output.suffix=='.mvm' and not output.exists(),'Use fresh .mvm path')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);seed=tmp/'seed.mvm';ops=tmp/'ops.json';result=tmp/'result.mvm'
        d.call('new',seed,'--width',1080,'--height',1920)
        ops.write_text(json.dumps([dict(op='add_scene',scene=s) for s in scenes]+[dict(op='delete_scene',scene_index=0)]))
        d.call('patch',seed,ops,'-o',result)
        lint=d.call('validate',result,'--lint');d.require('warning ' not in lint.lower(),lint)
        actual=json.loads(d.call('read',result,'--all'))['scenes']
        if len(scenes)==5: report=audit(actual,d.upstream())
        else: report={'scenes':len(actual),'native_preview':'required'}
        with output.open('xb') as f:f.write(result.read_bytes())
        return dict(report,official_lint='valid (no warnings)',output=str(output))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('--rig-only',action='store_true');a=p.parse_args();engine=d.upstream()
    if a.rig_only:
        root=animate(rig(),[(0,pose()),(6,pose())],6)
        ss=[dict(name='ORBIT reusable rig',width=1080,height=1920,fps=60,duration=6,startPause=0,endPause=0,background=d.color(BG),layers=[root])]
    else: ss=scenes(engine);audit(ss,engine)
    print(json.dumps(write(ss,a.output),indent=2))

if __name__=='__main__': main()
