"""Bounded native graphic choreography with synchronized pose tracks."""
import math

ART_HEIGHT=320
GAP=48
PROPS=('x','y','scaleX','scaleY','opacity')


def art_height(spec, available, d):
    d.require_known_fields(spec,'art',{'placement','shapes','height','match_next'})
    return ART_HEIGHT if 'height' not in spec else available*d.number(spec['height'],.20,.50)


def compile_art(spec, windows, palette, width, d, height=ART_HEIGHT):
    d.require_known_fields(spec,'art',{'placement','shapes','height','match_next'})
    d.require(type(spec.get('match_next',False)) is bool,'match_next must be boolean')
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
        aw,ah=sw*width,sh*height
        role=shape.get('color','accent')
        d.require(role in ('text','accent'),'Unknown artwork color')
        opacity=d.number(shape.get('opacity',1),.15,1)
        poses=shape['poses']
        d.require(isinstance(poses,list) and 1<=len(poses)<=len(windows),'Invalid artwork poses')
        points=[]
        for p in poses:
            d.require_known_fields(p,'art pose',{'at','x','y','scale','opacity'})
            at=p['at']
            d.require(type(at) is int and 0<=at<len(windows),'Pose at must be a zero-based phrase index')
            d.require((not points and at==0) or (points and at>points[-1][0]),'Poses must start at 0 and increase')
            x,y=d.number(p['x'],0,1),d.number(p['y'],0,1)
            scale=p.get('scale',[1,1])
            d.require(isinstance(scale,list) and len(scale)==2,'Art scale requires two factors')
            sx,sy=(d.number(f,.25,2) for f in scale)
            alpha=d.number(p.get('opacity',opacity),0,1)
            d.require(x+sw*sx<=1+1e-9 and y+sh*sy<=1+1e-9,'Artwork leaves reserved region')
            points.append((at,(x*width,y*height,sx,sy,alpha)))
        d.require(any(p[1][4]>0 for p in points),'Artwork is invisible at every pose')
        initial=points[0][1]
        layer={'name':f'Graphic {i+1}','kind':kind,'size':[aw,ah],
               'transform':{'x':initial[0],'y':initial[1],'anchorX':0,'anchorY':0,
                            'scaleX':initial[2],'scaleY':initial[3]},
               'fill':palette[role],'strokeWidth':0,'opacity':initial[4]}
        if 'radius' in shape:
            d.require(kind=='rectangle','Only rectangles have radius')
            layer['cornerRadius']=d.number(shape['radius'],0,.5)*min(aw,ah)
        track=[(0.,initial)]
        prev=initial
        for at,target in points[1:]:
            if target==prev:
                continue
            start,end,_=windows[at]
            if start>track[-1][0]:
                track.append((start,prev))
            track.append((start+min(.45,(end-start)*.4),target))
            prev=target
        if len(track)>1:
            # Identical clocks/easing for every changing dimension. Because
            # top-left anchors are zero, x + width*scaleX is a convex blend
            # of the two endpoint edges throughout each segment.
            layer['keyframes']=[
                {'property':prop,'time':time,'value':{'number':{'_0':values[j]}},'easing':{'easeInOut':{}}}
                for j,prop in enumerate(PROPS) if any(v[j]!=initial[j] for _,v in track)
                for time,values in track]
        layers.append(layer)
    return placement,layers


def audit_art(group, expected, d, matches):
    d.require(matches(expected,group),'Authored artwork changed')
    d.require(group['kind']=='group' and group.get('groupLayout')=='freeform'
              and group.get('groupSizeMode')=='fixed','Unexpected artwork group')
    d.require(not group.get('isHidden') and group.get('opacity',1)==1
              and not any(group.get(k) for k in ('spans','keyframes','motions','behaviors','pulses','groupIs3D','fillGradient','z','rotationX','rotationY','blur','strokeWidth'))
              and set(group['transform'])<={'x','y'}
              and group.get('fill',{}).get('a',0)==0,'Altered artwork group')
    width,height=group['size']
    for layer,src in zip(group['children'],expected['children']):
        tr=layer['transform']
        d.require(layer['kind'] in ('rectangle','ellipse') and not layer.get('isHidden')
                  and not any(layer.get(k) for k in ('spans','motions','behaviors','pulses','children','fillGradient','z','rotationX','rotationY','blur','strokeOutside'))
                  and set(tr)<={'x','y','scaleX','scaleY','anchorX','anchorY'}
                  and tr.get('anchorX')==tr.get('anchorY')==0
                  and layer['fill'].get('a')==1 and not layer.get('strokeWidth'),'Altered artwork shape')
        initial={p:layer.get('opacity',1) if p=='opacity' else tr.get(p,1 if p.startswith('scale') else 0) for p in PROPS}
        tracks={p:[] for p in PROPS}
        keys=layer.get('keyframes',[])
        d.require(len(keys)==len(src.get('keyframes',[])),'Unexpected artwork keyframes')
        for key in keys:
            d.require(key['property'] in PROPS and key['easing']=={'easeInOut':{}} and not key.get('wait',0),'Unexpected artwork motion')
            tracks[key['property']].append((key['time'],key['value']['number']['_0']))
        clocks=[tuple(t for t,_ in track) for track in tracks.values() if track]
        clock=clocks[0] if clocks else (0.,)
        d.require(clock[0]==0 and all(a<b for a,b in zip(clock,clock[1:]))
                  and all(c==clock for c in clocks),'Artwork pose clocks differ')
        d.require(all(not tracks[p] or tracks[p][0][1]==initial[p] for p in PROPS),'Artwork initial pose mismatch')
        aw,ah=layer['size']
        for i,_ in enumerate(clock):
            x,y,sx,sy,alpha=(tracks[p][i][1] if tracks[p] else initial[p] for p in PROPS)
            d.require(all(math.isfinite(v) for v in (x,y,sx,sy,alpha)) and .25<=sx<=2 and .25<=sy<=2 and 0<=alpha<=1
                      and x>=-1e-6 and y>=-1e-6 and x+aw*sx<=width+1e-6 and y+ah*sy<=height+1e-6,'Artwork swept bounds')
    return {'shapes':len(group['children']),'moving_shapes':sum(bool(a.get('keyframes')) for a in group['children'])}


def boundary_signature(group, end):
    """Visual state of an editable art group at one scene boundary."""
    gx,gy=group['transform']['x'],group['transform']['y']
    result=[]
    for layer in group['children']:
        tr=layer['transform']
        values={p:layer.get('opacity',1) if p=='opacity' else tr[p] for p in PROPS}
        if end:
            for key in sorted(layer.get('keyframes',[]),key=lambda k:k['time']):
                values[key['property']]=key['value']['number']['_0']
        result.append({
            'kind':layer['kind'],'size':layer['size'],'cornerRadius':layer.get('cornerRadius',0),
            'fill':layer['fill'],'x':gx+values['x'],'y':gy+values['y'],
            'scaleX':values['scaleX'],'scaleY':values['scaleY'],'opacity':values['opacity']
        })
    return result


def verify_match_cuts(scenes, plan, d, matches):
    """Validate selected cut boundaries, not native shared-layer playback."""
    verified=[]
    for i,beat in enumerate(plan['beats']):
        if not beat.get('art',{}).get('match_next',False):
            continue
        location=f'Beat {i+1}: match_next'
        d.require(i+1<len(scenes),location+' cannot be used on final beat')
        a,b=scenes[i:i+2]
        aa=[x for x in a['layers'] if x.get('name')=='Artwork']
        bb=[x for x in b['layers'] if x.get('name')=='Artwork']
        d.require(len(aa)==len(bb)==1,location+' requires art in both scenes')
        d.require(not a.get('transition'),location+' requires a cut, not a fade')
        before,after=boundary_signature(aa[0],True),boundary_signature(bb[0],False)
        d.require(any(x['opacity']>0 for x in before),location+' requires a visible motif')
        d.require(matches(before,after),location+' requires identical end/start artwork poses, colors, sizes and order')
        verified.append([i+1,i+2])
    return verified
