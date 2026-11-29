"""Native per-word typography: sparse direction, measured independent motion slots."""
DURATIONS={'cut':0.,'fade':.32,'pop':.42,'rise':.38,'sweep':.40,
           'pulse':0.,'drift':.25,'draw':.65}
PEAK=1.12
SHIFT=24
DRIFT=48
LEGACY={'word':'fade','scale':'pop'}
CONNECTORS={'a','an','the','of','to','and','or','in','on','for','with','at','by'}



def prepare(phrase, default, opening, roles, d, editorial=False):
    """Expand EVERY whitespace-delimited word; override by zero-based index."""
    tokens=[]
    for part in phrase.get('lines',[phrase]):
        row=[]
        for run in part.get('runs',[part]):
            for text in run['text'].split():
                row.append({'text':text,'role':part['role'],'color':run.get('color',part['color']),
                            'highlight':run.get('highlight',part.get('highlight','none'))})
        if editorial:
            for a in row:
                a['editorial']=True
                a['align']=part.get('align')
                if a['role']=='hero' and a['text'].lower().strip('.,!?;:') in CONNECTORS:
                    a.update(role='display',color='text',highlight='none')
        tokens.append(row)
    flat=[a for row in tokens for a in row]
    d.require(' '.join(a['text'] for a in flat)==phrase['text'],'Word token copy mismatch')
    mode=phrase.get('word_motion','cut' if opening else LEGACY.get(default,default))
    d.require(mode in DURATIONS,'Unknown word_motion')
    n=len(flat)
    for i,a in enumerate(flat):
        a.update(at=i,motion=mode,delay=(.25*i/max(1,n-1) if mode in ('fade','pop','rise','sweep','draw') else 0.))
    overrides=phrase.get('words',[])
    d.require(isinstance(overrides,list) and len(overrides)<=n,'Invalid word overrides')
    seen=set()
    for spec in overrides:
        d.require_known_fields(spec,'word override',{'at','role','color','highlight','motion','delay'})
        at=spec['at']
        d.require(type(at) is int and 0<=at<n and at not in seen,'Word index must be unique and in range')
        seen.add(at)
        a=flat[at]
        for key,allowed in [('role',roles),('color',('text','accent')),('highlight',('none','marker','gradient','underline') if editorial else ('none','marker','gradient')),('motion',DURATIONS)]:
            if key in spec:
                d.require(spec[key] in allowed,f'Unknown word {key}')
                a[key]=spec[key]
        if 'delay' in spec:
            a['delay']=d.number(spec['delay'],0,.6)
    prior_start=prior_ready=0.
    for a in flat:
        if editorial:
            duration=DURATIONS[a['motion']]
            a['delay']=max(a['delay'],prior_start,prior_ready-duration)
            prior_start=a['delay']
            prior_ready=a['delay']+duration
            if a['highlight']=='underline':
                d.require(a['motion'] not in ('pulse','drift'),'Underline needs a settled word: use cut/fade/pop/rise/sweep/draw')
        d.require(a['motion']!='draw' or a['highlight']!='marker','Draw requires unbacked word')
    phrase['_word_rows']=tokens
    phrase['_entrance']=max(a['delay']+DURATIONS[a['motion']] for a in flat)


def underline_metrics(layer):
    size=layer['fontSize']
    return max(4,round(size*.035)),max(3,round(size*.035))


def slot(layer, token):
    w,h=layer['size']
    mode=token['motion']
    peak=1. if token.get('editorial') and mode=='pop' else PEAK
    sw,sh=(w*peak,h*peak) if mode in ('pop','pulse') else (
        w+(SHIFT if mode=='sweep' else 0),h+(SHIFT if mode=='rise' else DRIFT if mode=='drift' else 0))
    if token['highlight']=='underline':
        sh+=sum(underline_metrics(layer))
    return sw,sh


def fit_rows(phrase,fonts,palette,width,engine,starts,floors,type_scale,shrink,layer_for,decorate,break_penalty):
    result=[]
    for part in phrase['_word_rows']:
        measured=[]
        for token in part:
            role=token['role']
            size=max(floors[role],round(starts[role]*type_scale)-2*shrink)
            font=fonts['display' if role=='hero' else role]
            metrics=engine.METRICS['fonts'][font]['w']
            if any(c not in metrics for c in token['text']):
                raise ValueError(f'Unknown glyph metric for {font}; no silent substitution')
            a=decorate(layer_for(token['text'],font,size,palette[token['color']],engine),
                       'none' if token['highlight']=='underline' else token['highlight'],palette,engine)
            a['name']=f"Word {token['at']+1:02d} · {token['text']}"
            a['_word']=token
            sw,sh=slot(a,token)
            gap=max(4,metrics.get(' ',25)*size/engine.METRICS['size']-4)
            if token.get('editorial'):
                gap=max(3,min(gap, size*.16))
            measured.append((a,sw,sh,gap))
        # Dynamic programming with actual motion envelopes, not paragraph widths.
        count=len(measured)
        states={0:(0.,[])}
        for start in range(count):
            if start not in states:
                continue
            cost,prior=states[start]
            used=0.
            for end in range(start,count):
                a,sw,sh,gap=measured[end]
                used+=sw+((min(measured[end-1][3],gap) if a['_word'].get('editorial') else measured[end-1][3]) if end>start else 0)
                if used>width+1e-6:
                    break
                penalty=(2.0 if a['_word'].get('editorial') else .7)+((width-used)/width)**2+break_penalty([t['text'] for t in part],end+1)
                if end==start and count>1:
                    penalty+=2
                candidate=(cost+penalty,prior+[(start,end+1,used)])
                if end+1 not in states or candidate[0]<states[end+1][0]:
                    states[end+1]=candidate
        if count not in states:
            return None
        for start,end,total in states[count][1]:
            row=measured[start:end]
            # Align the estimated bottom of the unpadded glyph box.
            baseline=max(a['size'][1]-a.get('textPadY',0) for a,_,_,_ in row)
            offsets=[baseline-(a['size'][1]-a.get('textPadY',0)) for a,_,_,_ in row]
            height=max(y+sh for y,(_,_,sh,_) in zip(offsets,row))
            x=0.
            for i,((a,sw,sh,gap),y) in enumerate(zip(row,offsets)):
                a['_inline']=(x,y,total,height,i==len(row)-1)
                result.append(a)
                x+=sw+(min(gap,row[i+1][3]) if a['_word'].get('editorial') and i+1<len(row) else gap)
    return result


def animate(layer,token,x,y,start,end,span_end):
    mode=token['motion']
    at=start+token['delay']
    duration=DURATIONS[mode]
    finish=at+duration
    layer['transform']={'x':x,'y':y}
    effects=[]
    if duration:
        effects=[{'kind':'drawOn' if mode=='draw' else 'fadeIn','duration':duration,'stagger':.6,'granularity':'whole'}]
    layer['spans']=[{'start':at,'end':span_end,'effects':effects}]
    def track(prop,points):
        return [{'property':prop,'time':t,'value':{'number':{'_0':value}},'easing':{'easeInOut':{}}} for t,value in points]
    keys=[]
    if mode in ('rise','sweep','drift'):
        axis='x' if mode=='sweep' else 'y'
        origin=x if axis=='x' else y
        keys=track(axis,[(at,origin+(DRIFT if mode=='drift' else SHIFT)),(end if mode=='drift' else finish,origin)])
    elif mode in ('pop','pulse'):
        layer['transform'].update(anchorX=0,anchorY=0)
        if mode=='pop':
            points=[(at,.72),(finish,1.)] if token.get('editorial') else [(at,.72),(at+duration*.65,PEAK),(finish,1.)]
        else:
            # A readable word remains visible; emphasize it independently
            # during its own phrase window, then restore the resting scale.
            span=end-at
            points=[(at,1.),(at+span*.35,1.),(at+span*.5,PEAK),(at+span*.7,1.)]
        keys=[k for axis in ('scaleX','scaleY') for k in track(axis,points)]
    if keys:
        layer['keyframes']=keys


def envelope(layer):
    """Conservative swept AABB, including scale peaks. Motion stays in its slot."""
    x,y=layer['transform']['x'],layer['transform']['y']
    w,h=layer['size']
    xs,ys,sx,sy=[x],[y],[1.],[1.]
    for key in layer.get('keyframes',[]):
        target={'x':xs,'y':ys,'scaleX':sx,'scaleY':sy}[key['property']]
        target.append(key['value']['number']['_0'])
    return min(xs),min(ys),max(xs)+w*max(sx),max(ys)+h*max(sy)


def underline(layer, token, accent, end):
    """Independent native bar; grow from the left after the word settles."""
    x,y=layer['transform']['x'],layer['transform']['y']
    width,height=layer['size']
    gap,thickness=underline_metrics(layer)
    ready=layer['spans'][0]['start']+DURATIONS[token['motion']]
    finish=min(ready+.28,end)
    return {'name':'Underline · '+layer['name'],'kind':'rectangle',
            'transform':{'x':x,'y':y+slot(layer,{**token,'highlight':'none'})[1]+gap,'anchorX':0,'anchorY':0},
            'size':[width,thickness],'fill':accent,'strokeWidth':0,'opacity':1,
            'spans':[{'start':ready,'end':end,'effects':[]}],
            'keyframes':[{'property':'scaleX','time':t,'value':{'number':{'_0':v}},'easing':{'easeOut':{}}}
                         for t,v in ((ready,0.),(finish,1.))]}
