"""Bounded native graphic vocabulary for narrative-linked artwork."""
import math

ART_HEIGHT=320
GAP=48


def compile_art(spec, windows, palette, width, d):
    d.require_known_fields(spec,'art',{'placement','shapes'})
    placement=spec.get('placement','bottom')
    d.require(placement in ('top','bottom'),'Art placement must be top or bottom')
    shapes=spec['shapes']
    d.require(isinstance(shapes,list) and 1<=len(shapes)<=6,'Use one to six purposeful art shapes')
    layers=[]
    for i,shape in enumerate(shapes):
        d.require_known_fields(shape,f'art.shapes[{i}]',{'kind','size','color','opacity','radius','poses'})
        kind=shape['kind']
        d.require(kind in ('rectangle','ellipse'),'Unsupported artwork shape')
        size=shape['size']
        d.require(isinstance(size,list) and len(size)==2,'Artwork size needs two fractions')
        sw,sh=d.number(size[0],.04,1),d.number(size[1],.04,1)
        aw,ah=sw*width,sh*ART_HEIGHT
        role=shape.get('color','accent')
        d.require(role in ('text','accent'),'Unknown artwork color')
        opacity=d.number(shape.get('opacity',1),.15,1)
        poses=shape['poses']
        d.require(isinstance(poses,list) and 1<=len(poses)<=len(windows),'Invalid artwork poses')
        points=[]
        for p in poses:
            d.require_known_fields(p,'art pose',{'at','x','y'})
            at=p['at']
            d.require(type(at) is int and 0<=at<len(windows),'Pose at must be a zero-based phrase index')
            d.require((not points and at==0) or (points and at>points[-1][0]),'Poses must start at 0 and increase')
            x,y=d.number(p['x'],0,1),d.number(p['y'],0,1)
            d.require(x+sw<=1+1e-9 and y+sh<=1+1e-9,'Artwork leaves reserved region')
            points.append((at,x*width,y*ART_HEIGHT))
        _,x,y=points[0]
        layer={'name':f'Graphic {i+1}','kind':kind,'size':[aw,ah],
               'transform':{'x':x,'y':y},'fill':palette[role],
               'strokeWidth':0,'opacity':opacity}
        if 'radius' in shape:
            d.require(kind=='rectangle','Only rectangles have radius')
            layer['cornerRadius']=d.number(shape['radius'],0,.5)*min(aw,ah)
        if len(points)>1:
            # All movement is on the phrase boundary, with an explicit hold
            # before it and monotonic easeInOut; reading time is unaffected.
            keys=[]
            for axis,idx in [('x',1),('y',2)]:
                track=[(0.,points[0][idx])]
                prev=points[0][idx]
                for point in points[1:]:
                    at=point[0]
                    start,end,_=windows[at]
                    target=point[idx]
                    if target==prev:
                        continue
                    if start>track[-1][0]:
                        track.append((start,prev))
                    stop=start+min(.45,(end-start)*.4)
                    track.append((stop,target))
                    prev=target
                if len(track)>1:
                    keys.extend({'property':axis,'time':time,'value':{'number':{'_0':value}},'easing':{'easeInOut':{}}} for time,value in track)
            if keys:
                layer['keyframes']=keys
        layers.append(layer)
    return placement,layers


def audit_art(group, expected, d, matches):
    d.require(matches(expected,group),'Authored artwork changed')
    d.require(group['kind']=='group' and group.get('groupLayout')=='freeform'
              and group.get('groupSizeMode')=='fixed','Unexpected artwork group')
    d.require(not group.get('isHidden') and group.get('opacity',1)==1
              and not any(group.get(k) for k in ('spans','keyframes','motions','behaviors','pulses','groupIs3D','fillGradient','z','rotationX','rotationY','blur'))
              and set(group['transform'])<={'x','y'}
              and group.get('fill',{}).get('a',0)==0,'Altered artwork group')
    width,height=group['size']
    for layer in group['children']:
        d.require(layer['kind'] in ('rectangle','ellipse') and not layer.get('isHidden')
                  and not any(layer.get(k) for k in ('spans','motions','behaviors','pulses','children','fillGradient','z','rotationX','rotationY','blur','strokeOutside'))
                  and set(layer['transform'])<={'x','y'} and layer['fill'].get('a')==1,'Altered artwork shape')
        aw,ah=layer['size']
        for axis,limit,size in [('x',width,aw),('y',height,ah)]:
            pos=[layer['transform'][axis]]
            for key in layer.get('keyframes',[]):
                d.require(key['property'] in ('x','y') and key['easing']=={'easeInOut':{}} and not key.get('wait',0),'Unexpected artwork motion')
                if key['property']==axis:
                    pos.append(key['value']['number']['_0'])
            d.require(all(math.isfinite(v) and v>=-1e-6 and v+size<=limit+1e-6 for v in pos),'Artwork swept bounds')
    return {'shapes':len(group['children']),'moving_shapes':sum(bool(a.get('keyframes')) for a in group['children'])}
