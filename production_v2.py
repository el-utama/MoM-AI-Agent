"""V2 native editorial production: measured typography, graphic motion and copy audit."""
import math
import re
import word_choreography as wc
from timing import runtime_status
from native_art import ART_HEIGHT, GAP, art_height, compile_art, audit_art, verify_match_cuts

FLOORS = {'hero': 88, 'display': 72, 'body': 42}
STARTS = {'hero': 144, 'display': 104, 'body': 60}
MOTION_SECONDS = {'cut': 0, 'fade': .35, 'word': .65, 'rise': .45, 'sweep': .5, 'scale': .45, 'drift': .25, 'draw': .85}
RISE = 24
SWEEP = 36
KINETIC = ('rise','sweep','scale','drift')
DRIFT=48


def break_penalty(words, end):
    if end >= len(words):
        return 0
    before = words[end-1].lower().strip(',.;:!?')
    after = words[end].lower().strip(',.;:!?')
    weak_end = {'a','an','the','to','of','in','on','for','with','and','or','but','when','if','your','my','its','is','are','was','were','means'}
    return (2 if before in weak_end else 0) + (.4 if after in {'it','them','him','her'} else 0)


def normalize(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Copy must be a nonempty string')
    return ' '.join(text.split())


def approved_beats(doc):
    if isinstance(doc, dict):
        doc = doc.get('beats')
    if not isinstance(doc, list) or len(doc) != 7:
        raise ValueError('Approved script requires exactly seven beats')
    return [normalize(b.get('copy') if isinstance(b, dict) else b) for b in doc]


def plan_copy(plan):
    if plan.get('version') == 2:
        return approved_beats(plan['beats'])
    return [normalize(' '.join(r['text'] for line in b['lines'] for r in line['runs']))
            for b in plan['beats']]


def check_copy(actual, expected):
    if len(actual) != len(expected):
        raise ValueError('Script integrity: beat count mismatch')
    for i, (a, e) in enumerate(zip(actual, expected), 1):
        if normalize(a) != normalize(e):
            raise ValueError(f'Beat {i}: script integrity mismatch; preserve every word and punctuation mark')


def split_phrases(copy):
    """Fallback segmentation; explicit author-selected clauses are preferred."""
    result, chunk = [], []
    for word in normalize(copy).split():
        chunk.append(word)
        if len(chunk) >= 9 or (len(chunk) >= 4 and re.search(r'[.!?;:][”"\']?$', word)):
            result.append(' '.join(chunk))
            chunk = []
    if chunk:
        if result and len(chunk) <= 2:
            result[-1] += ' ' + ' '.join(chunk)
        else:
            result.append(' '.join(chunk))
    return result


def phrases_for(beat, d):
    copy = normalize(beat['copy'])
    raw = beat.get('phrases')
    if raw is None:
        raw = [{'text': t} for t in split_phrases(copy)]
    d.require(isinstance(raw, list) and 1 <= len(raw) <= 8, 'Use one to eight phrases')
    phrases = []
    for i, item in enumerate(raw):
        d.require_known_fields(item, f'phrase[{i}]', {'text', 'role', 'color', 'lines', 'motion', 'align', 'vertical', 'measure', 'highlight', 'word_motion', 'words'})
        role = item.get('role', 'display' if i == 0 else 'body')
        color = item.get('color', 'text')
        d.require(role in FLOORS and color in ('text', 'accent'), 'Unknown phrase role/color')
        phrase=dict(text=normalize(item['text']), role=role, color=color)
        for key in ('word_motion','words'):
            if key in item:
                phrase[key]=item[key]
        if 'highlight' in item:
            d.require(item['highlight'] in ('none','marker','gradient'),'Unknown highlight')
            phrase['highlight']=item['highlight']
        if 'align' in item:
            d.require(item['align'] in ('left','center','right'),'Unknown phrase alignment')
            phrase['align']=item['align']
        for field,low in [('vertical',0),('measure',.55)]:
            if field in item:
                phrase[field]=d.number(item[field],low,1)
        if 'motion' in item:
            d.require(item['motion'] in MOTION_SECONDS, 'Unknown phrase motion')
            phrase['motion']=item['motion']
        if 'lines' in item:
            d.require(not item.get('highlight'), 'Use highlight on semantic lines or runs instead of the containing phrase')
            lines=item['lines']
            d.require(isinstance(lines,list) and 1<=len(lines)<=5,'Use one to five semantic lines')
            normalized=[]
            for line in lines:
                d.require_known_fields(line,'semantic line',{'text','role','color','highlight','runs','align'})
                lr,lc=line.get('role',role),line.get('color',color)
                d.require(lr in FLOORS and lc in ('text','accent'),'Unknown semantic line role/color')
                part=dict(text=normalize(line['text']),role=lr,color=lc)
                if 'align' in line:
                    d.require(line['align'] in ('left','center','right'),'Unknown semantic line alignment')
                    part['align']=line['align']
                if 'highlight' in line:
                    d.require(line['highlight'] in ('none','marker','gradient'),'Unknown highlight')
                    part['highlight']=line['highlight']
                if 'runs' in line:
                    d.require(not line.get('highlight') and isinstance(line['runs'],list) and 2<=len(line['runs'])<=5,'Inline runs require two to five parts; use highlight on individual runs')
                    runs=[]
                    for run in line['runs']:
                        d.require_known_fields(run,'inline run',{'text','color','highlight'})
                        rc,rh=run.get('color',lc),run.get('highlight','none')
                        d.require(rc in ('text','accent') and rh in ('none','marker','gradient'),'Unknown run color/highlight')
                        runs.append(dict(text=normalize(run['text']),color=rc,highlight=rh))
                    check_copy([' '.join(x['text'] for x in runs)],[part['text']])
                    part['runs']=runs
                normalized.append(part)
            check_copy([' '.join(x['text'] for x in normalized)],[phrase['text']])
            phrase['lines']=normalized
        phrases.append(phrase)
    check_copy([' '.join(p['text'] for p in phrases)], [copy])
    return phrases


def schedule(phrases, requested='auto', motion='cut'):
    """Allocate a complete reading window to each successive phrase."""
    if not phrases or motion not in MOTION_SECONDS:
        raise ValueError('Expected phrases and supported motion')
    counts = [len(normalize(p['text']).split()) for p in phrases]
    modes=[p.get('motion',motion) for p in phrases]
    if any(m not in MOTION_SECONDS for m in modes):
        raise ValueError('Unknown phrase motion')
    fades = [p.get('_entrance',0 if i==0 else MOTION_SECONDS[m]) for i,(p,m) in enumerate(zip(phrases,modes))]
    preferred = sum(counts)/2.5 + sum(fades)
    seconds = max(3, math.ceil(preferred*4)/4) if requested == 'auto' else requested
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 3 <= seconds <= 15:
        raise ValueError('Beat duration outside 3–15s; extend/split with approval, never remove copy')
    budget = seconds-sum(fades)
    if budget + 1e-8 < sum(counts)/3:
        raise ValueError('Too little phrase reading time; extend duration without shortening copy')
    windows, start = [], 0.
    for i, (count, fade) in enumerate(zip(counts, fades)):
        end = seconds if i == len(counts)-1 else start+fade+budget*count/sum(counts)
        windows.append((start, end, fade))
        start = end
    return seconds, windows


def layer_for(text, font, size, ink, engine):
    layer = {'name': 'Copy', 'kind': 'text', 'text': text, 'fontName': font,
             'fontSize': size, 'textAutoFit': True, 'textAlignment': 'left',
             'fill': {'r': 0, 'g': 0, 'b': 0, 'a': 0}, 'textColor': ink,
             'textVerticalAlignment': 'top', 'size': [1, 1]}
    layer['size'], note = engine.text_box(layer)
    if note:
        raise ValueError(note)
    return layer


def decorate(layer, mode, palette, engine):
    """Native marker backing or a two-color glyph gradient; no hidden copy."""
    if mode=='marker':
        size=layer['fontSize']
        layer.update(fill=palette['accent'],textColor=palette['background'],
                     textPadX=round(size*.12),textPadY=round(size*.06),
                     cornerRadius=round(size*.045))
    elif mode=='gradient':
        layer['textColorGradient']={'start':palette['text'],'end':palette['accent'],'angle':0}
    layer['size'],note=engine.text_box(layer)
    if note:
        raise ValueError(note)
    return layer


def rich_row(part,font,size,palette,width,engine):
    """One inline line, same face/size. Native padding is included in every box."""
    layers=[decorate(layer_for(run['text'],font,size,palette[run['color']],engine),
                     run['highlight'],palette,engine) for run in part['runs']]
    # The official Trim metric includes a small safety allowance. Preserve
    # measured box separation rather than overlapping glyph boxes to kern.
    space=max(4,engine.METRICS['fonts'][font]['w'].get(' ',25)*size/engine.METRICS['size']-4)
    total=sum(a['size'][0] for a in layers)+space*(len(layers)-1)
    if total>width:
        return None
    height=max(a['size'][1] for a in layers)
    pad=max(a.get('textPadY',0) for a in layers)
    x=0
    for i,a in enumerate(layers):
        a['_inline']=(x,pad-a.get('textPadY',0),total,height,i==len(layers)-1)
        x+=a['size'][0]+space
    return layers


def row_gap(layer):
    return 10 if layer.get('_word',{}).get('editorial') else 16


def row_height(layer):
    inline=layer.get('_inline')
    gap=row_gap(layer)
    return (inline[3]+gap if inline[4] else 0) if inline else layer['size'][1]+gap


def wrap(text, font, size, ink, width, engine, max_lines=4, highlight='none', palette=None):
    """Prefer fewer balanced rows with no isolated last word where possible."""
    words = text.split()
    cache = {}
    def row(a, b):
        key = (a,b)
        if key not in cache:
            layer=layer_for(' '.join(words[a:b]), font, size, ink, engine)
            cache[key]=decorate(layer,highlight,palette,engine) if highlight!='none' else layer
        return cache[key]
    states = {(0,0): (0, [])}
    for count in range(max_lines):
        for start in range(len(words)):
            if (start,count) not in states:
                continue
            cost, prior = states[start,count]
            for end in range(start+1,len(words)+1):
                item = row(start,end)
                measured = item['size'][0]
                if measured > width:
                    break
                extra = ((width-measured)/width)**2
                if end-start == 1 and len(words)>1:
                    extra += 3
                extra += break_penalty(words,end)
                candidate = (cost+extra, prior+[item])
                key = (end,count+1)
                if key not in states or candidate[0] < states[key][0]:
                    states[key] = candidate
    options = [(n, v) for (end,n),v in states.items() if end == len(words)]
    return min(options,key=lambda t:(t[0]+t[1][0]*.7,t[0]))[1][1] if options else None


def fit(phrases, fonts, palette, width, height, layout, engine, type_scale=1):
    if layout == 'focus' and len(phrases)>1:
        fitted=[fit([p],fonts,palette,width,height,'focus',engine,type_scale) for p in phrases]
        rows=[x[0][0] for x in fitted]
        heights=[x[1][0] for x in fitted]
        return rows,heights,max(heights)
    for shrink in range(max(29,math.ceil((max(STARTS.values())*type_scale-min(FLOORS.values()))/2)+1)):
        rows = []
        for phrase in phrases:
            group=[]
            if '_word_rows' in phrase:
                group=wc.fit_rows(phrase,fonts,palette,width,engine,STARTS,FLOORS,type_scale,shrink,layer_for,decorate,break_penalty)
                if not group:
                    break
                rows.append(group)
                continue
            for part in phrase.get('lines',[phrase]):
                role=part['role']
                size=max(FLOORS[role],round(STARTS[role]*type_scale)-2*shrink)
                font=fonts['display' if role=='hero' else role]
                metrics=engine.METRICS['fonts'][font]['w']
                if any(c not in metrics for c in part['text']):
                    raise ValueError(f'Unknown glyph metric for {font}; no silent substitution')
                if 'runs' in part:
                    fitted=rich_row(part,font,size,palette,width,engine)
                else:
                    fitted=wrap(part['text'],font,size,palette[part['color']],width,engine,highlight=part.get('highlight','none'),palette=palette)
                if not fitted:
                    group=[]
                    break
                group.extend(fitted)
            if not group:
                break
            rows.append(group)
        if len(rows) != len(phrases):
            continue
        heights = [sum(row_height(r) for r in g)-row_gap(g[-1]) for g in rows]
        block = sum(heights)+30*(len(rows)-1) if layout == 'stack' else max(heights)
        if block <= height:
            return rows, heights, block
    raise ValueError('Copy does not fit at readable font floors; use focus layout or split with approval')


def color_envelope(colors):
    # Conservative bound for any interpolation whose channels stay between
    # the opaque endpoint channels; intentionally rejects ambiguous colors.
    return [{**{k:f(c[k] for c in colors) for k in 'rgb'},'a':1} for f in (min,max)]


def contrast_floor(inks, backing, d):
    fglo,fghi=color_envelope(inks)
    bglo,bghi=color_envelope(backing)
    def luminance(c):
        return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
                   for w,v in zip((.2126,.7152,.0722),(c[k] for k in 'rgb')))
    if luminance(fglo)>luminance(bghi):
        return d.contrast(fglo,bghi)
    if luminance(bglo)>luminance(fghi):
        return d.contrast(fghi,bglo)
    return 1.


def scene_gradient(spec,palette,d):
    if spec is None:
        return None
    d.require_known_fields(spec,'gradient',{'end','angle'})
    return {'start':palette['background'],'end':d.color(spec['end']),
            'angle':d.number(spec.get('angle',90),0,360)}


def text_contrast(layer,scene,d):
    bg=scene.get('backgroundGradient')
    ink=layer.get('textColorGradient')
    backing=([layer['fill']] if layer['fill']['a']==1 else
             [bg['start'],bg['end']] if bg else [scene['background']])
    inks=[ink['start'],ink['end']] if ink else [layer['textColor']]
    return contrast_floor(inks,backing,d)


def atmosphere(gradient, w, h, seconds):
    """Full-canvas native gradient with changing angle, fixed opaque stops."""
    return {'name':'Atmosphere','kind':'rectangle','transform':{'x':0,'y':0},
            'size':[w,h],'fill':gradient['start'],'fillGradient':gradient,
            'strokeWidth':0,'opacity':1,'keyframes':[
                {'property':'fillGradient','time':time,
                 'value':{'gradient':{'_0':{**gradient,'angle':angle}}},
                 'easing':{'linear':{}}}
                for time,angle in ((0,gradient['angle']),(seconds,gradient['angle']+85))]}


def foreground(scene):
    return scene['layers'][1:] if scene['layers'] and scene['layers'][0].get('name')=='Atmosphere' else scene['layers']


def compile_plan(plan, engine, d, study=False):
    d.require_known_fields(plan,'plan',{'version','platform','style','palette','beats','gradient','living_background','type_scale','word_layers','word_layout'})
    d.require(type(plan['version']) is int and plan['version']==2,'Unsupported plan version')
    word_layers=plan.get('word_layers',False)
    d.require(type(word_layers) is bool,'word_layers must be boolean')
    editorial=plan.get('word_layout','legacy')=='editorial'
    d.require(plan.get('word_layout','legacy') in ('legacy','editorial') and (not editorial or word_layers),'Editorial layout requires word_layers:true')
    p = d.profile(plan)
    w,h = p['width'],p['height']
    l,t,r,b = p['margins_px']
    width,height = w-l-r,h-t-b
    fonts = d.load_json(d.ROOT/'knowledge/design/typography.json')[plan['style']]
    d.require_known_fields(plan['palette'],'plan.palette',{'background','text','accent'})
    palette = {k:d.color(plan['palette'][k]) for k in ('background','text','accent')}
    d.require(all(d.contrast(palette['background'],palette[k])>=4.5 for k in ('text','accent')), 'Text contrast below 4.5:1')
    beats = plan['beats']
    d.require(isinstance(beats,list) and len(beats)==(2 if study else 7),'Exactly two study beats or seven production beats')
    scenes, manifests = [], []
    for i,beat in enumerate(beats):
        try:
            d.require_known_fields(beat,f'plan.beats[{i}]',{'copy','phrases','seconds','layout','align','vertical','motion','handoff','art','gradient','living_background','type_scale'})
            d.require('word_layers' not in beat and 'word_layout' not in beat,'Word layout settings are plan-wide')
            gradient=scene_gradient(beat.get('gradient',plan.get('gradient')),palette,d)
            living=beat.get('living_background',plan.get('living_background',False))
            d.require(type(living) is bool and (not living or gradient is not None),'Living background requires a gradient')
            type_scale=d.number(beat.get('type_scale',plan.get('type_scale',1)),1,1.65)
            layout = beat.get('layout','focus')
            align = beat.get('align','left')
            motion = beat.get('motion','cut' if layout=='focus' else 'fade')
            vertical = d.number(beat.get('vertical',.42),0,1)
            d.require(layout in ('focus','stack') and align in ('left','center','right'),'Unsupported layout/alignment')
            d.require(motion in MOTION_SECONDS,'Unknown beat motion')
            handoff = beat.get('handoff','cut')
            d.require(handoff in ('cut','fade') and (i<6 or handoff=='cut'),'Invalid handoff')
            phrases = phrases_for(beat,d)
            modes=[p.get('motion',motion) for p in phrases]
            d.require(word_layers or layout!='stack' or not any(m in KINETIC for m in modes),'Rise requires focus layout; sweep and scale also require focus')
            for j,ph in enumerate(phrases):
                if word_layers:
                    wc.prepare(ph,modes[j],j==0,FLOORS,d,editorial=editorial)
                else:
                    d.require(not any(k in ph for k in ('word_motion','words')),'Word overrides require word_layers:true')
            d.require(editorial or not any('align' in line for ph in phrases for line in ph.get('lines',[])),'Semantic line alignment requires editorial word layout')
            custom=any(any(k in p for k in ('align','vertical','measure')) for p in phrases)
            d.require(layout=='focus' or not custom,'Phrase composition overrides require focus layout')
            seconds,windows = schedule(phrases,beat.get('seconds','auto'),motion)
            reserve=0 if word_layers else max(RISE if 'rise' in modes[1:] else 0,DRIFT if 'drift' in modes else 0)
            text_top,text_height=t,height
            artwork=None
            if 'art' in beat:
                ah=art_height(beat['art'],height,d)
                placement,shapes=compile_art(beat['art'],windows,palette,width,d,height=ah)
                art_y=t if placement=='top' else t+height-ah
                text_height-=ah+GAP
                if placement=='top':
                    text_top+=ah+GAP
                artwork={'name':'Artwork','kind':'group','groupLayout':'freeform','groupSizeMode':'fixed',
                         'transform':{'x':l,'y':art_y},'size':[width,ah],'children':shapes}
            horizontal=SWEEP if not word_layers and 'sweep' in modes[1:] else 0
            usable_width=width-2*horizontal
            if custom:
                fitted=[fit([p],fonts,palette,usable_width*p.get('measure',1),text_height-reserve,'focus',engine,type_scale) for p in phrases]
                rows=[a[0][0] for a in fitted]
                heights=[a[1][0] for a in fitted]
                block=text_height-reserve
            else:
                rows,heights,block=fit(phrases,fonts,palette,usable_width,text_height-reserve,layout,engine,type_scale)
            children, manifest, y = [], [], 0
            underlines=[]
            for j,(group,ph,(start,end,fade),group_height) in enumerate(zip(rows,phrases,windows,heights)):
                if layout=='focus':
                    y=(block-group_height)*ph.get('vertical',vertical) if custom else (block-group_height)/2
                first=len(children)
                mode=modes[j]
                # Animate rows in reading order within the same .65s phrase budget.
                # Overlap entrances slightly; all rows settle before the stable read window.
                total_words=sum(len(a['text'].split()) for a in group)
                preceding=0
                for layer in group:
                    row_words=len(layer['text'].split())
                    offset=fade*.45*preceding/total_words if mode=='word' and fade else 0
                    row_start=start+offset
                    row_fade=fade-offset
                    preceding+=row_words
                    alignment=layer.get('_word',{}).get('align') or ph.get('align',align)
                    advance=row_height(layer)
                    inline=layer.pop('_inline',None)
                    offset_x,offset_y,row_width=(inline[0],inline[1],inline[2]) if inline else (0,0,layer['size'][0])
                    free=usable_width-row_width
                    x=horizontal+({'left':0,'center':.5,'right':1}[alignment])*free+offset_x
                    ly=y+offset_y
                    layer['transform']={'x':x,'y':ly}
                    span_end=end if layout=='focus' else seconds
                    if word_layers:
                        token=layer.pop('_word')
                        layer['name']=f"Word {j+1:02d}.{token['at']+1:02d} · {token['text']}"
                        wc.animate(layer,token,x,ly,start,end,span_end)
                        if token['highlight']=='underline':
                            underlines.append(wc.underline(layer,token,palette['accent'],span_end))
                        children.append(layer)
                        y+=advance
                        continue
                    layer['spans']=[{'start':row_start,'end':span_end,'effects':[{'kind':'fadeIn','duration':row_fade,'granularity':'word' if mode=='word' else 'whole','stagger':.65}] if fade else []}]
                    if mode=='draw' and fade:
                        d.require(layer['fill']['a']==0 and not inline,'Draw requires unbacked non-inline text')
                        layer['spans'][0]['effects']=[{'kind':'drawOn','duration':row_fade,'stagger':.6}]
                    if mode=='drift':
                        layer['keyframes']=[{'property':'y','time':when,'value':{'number':{'_0':value}},'easing':{'linear':{}}} for when,value in ((start,ly+DRIFT),(end,ly))]
                    if mode=='rise' and fade:
                        layer['keyframes']=[
                            {'property':'y','time':start,'value':{'number':{'_0':ly+RISE}},'easing':{'easeOut':{}}},
                            {'property':'y','time':start+fade,'value':{'number':{'_0':ly}},'easing':{'easeOut':{}}}
                        ]
                    if mode=='sweep' and fade:
                        delta=SWEEP if alignment=='right' else -SWEEP
                        layer['keyframes']=[
                            {'property':'x','time':start,'value':{'number':{'_0':x+delta}},'easing':{'easeOut':{}}},
                            {'property':'x','time':start+fade,'value':{'number':{'_0':x}},'easing':{'easeOut':{}}}]
                    if mode=='scale' and fade:
                        layer['transform'].update(anchorX=0,anchorY=0)
                        layer['keyframes']=[
                            {'property':axis,'time':when,'value':{'number':{'_0':value}},'easing':{'easeOut':{}}}
                            for axis in ('scaleX','scaleY') for when,value in ((start,.86),(start+fade,1))]
                    children.append(layer)
                    y+=advance
                manifest.append({'first':first,'count':len(group),'copy':ph['text'],'start':start,'end':end,'fade':fade})
                y+=14
            narrative={'name':'Narrative','kind':'group','groupLayout':'freeform','groupSizeMode':'fixed','transform':{'x':l,'y':text_top if custom else text_top+(text_height-block-reserve)*vertical},'size':[width,block+reserve],'children':children}
            scene={'name':f'Beat {i+1}','width':w,'height':h,'fps':60,'duration':seconds,'startPause':0,'endPause':0,'background':palette['background'],'layers':[narrative]+([artwork] if artwork else [])}
            if underlines:
                scene['layers'].append({'name':'Emphasis','kind':'group','groupLayout':'freeform','groupSizeMode':'fixed','transform':dict(narrative['transform']),'size':list(narrative['size']),'children':underlines})
            if gradient:
                scene['backgroundGradient']=gradient
            if living:
                scene['layers'].insert(0,atmosphere(gradient,w,h,seconds))
            d.require(all(text_contrast(a,scene,d)>=4.5 for a in children),'Text or gradient contrast below 4.5:1; choose a quieter gradient or opaque marker')
            if handoff=='fade':
                scene['transition']={'kind':'fade','duration':.25,'overlap':False}
            scenes.append(scene)
            manifests.append(manifest)
        except (ValueError,KeyError,TypeError) as exc:
            raise ValueError(f'Beat {i+1}: {exc}') from exc
    if not study:
        runtime_status(sum(s['duration']+s.get('transition',{}).get('duration',0) for s in scenes))
    verify_match_cuts(scenes,plan,d,authored_matches)
    return scenes,manifests


def authored_matches(want, got):
    """Check all authored fields, ignoring generated IDs and harmless CLI defaults."""
    if isinstance(want,dict):
        return isinstance(got,dict) and all(k in got and authored_matches(v,got[k]) for k,v in want.items() if k!='id')
    if isinstance(want,list):
        return isinstance(got,list) and len(want)==len(got) and all(authored_matches(a,b) for a,b in zip(want,got))
    if type(want) in (int,float):
        return type(got) in (int,float) and math.isfinite(got) and abs(want-got)<=1e-6
    return want==got


def visible_layer(layer, group=False, source=None):
    if layer.get('isHidden',False) or layer.get('opacity',1)!=1:
        return False
    if any(layer.get(k) for k in ('motions','behaviors','pulses','groupIs3D','z','rotationX','rotationY','blur')):
        return False
    if group:
        return not any(layer.get(k) for k in ('keyframes','spans','fillGradient','strokeWidth')) and layer.get('fill',{}).get('a',0)==0
    if source is None:
        return False
    styles=('fill','textColor','textColorGradient','textPadX','textPadY','cornerRadius')
    return (layer['textColor'].get('a')==1 and layer['fill'].get('a') in (0,1)
            and all(layer.get(k)==source.get(k) for k in styles)
            and not any(layer.get(k) for k in ('textAllCaps','fillGradient','letterSpacing','strokeWidth','shadow','textShadow') if layer.get(k)!='none')
            and layer.get('lineHeight',1)==1)


def audit(doc, planned, manifests, expected, profile, engine, d, study=False, editorial=False):
    """Check actual read-back layer text, geometry, visibility and reading windows."""
    scenes=doc['scenes']
    d.require(len(scenes)==len(planned)==len(manifests)==(2 if study else 7),'Unexpected scene count')
    l,t,r,b=profile['margins_px']
    w,h=profile['width'],profile['height']
    report, actual = [], []
    def close(a,b):
        return abs(a-b)<=1e-5
    for i,(scene,original,manifest) in enumerate(zip(scenes,planned,manifests),1):
        seconds=scene['duration']
        d.require((scene['width'],scene['height'])==(w,h) and close(seconds,original['duration']),f'Beat {i}: canvas or duration changed')
        d.require(len(scene['layers'])==len(original['layers']),f'Beat {i}: unexpected layer count')
        live=original['layers'][0].get('name')=='Atmosphere'
        if live:
            bg=scene['layers'][0]
            d.require(authored_matches(original['layers'][0],bg) and not bg.get('isHidden') and not any(bg.get(k) for k in ('spans','motions','behaviors','pulses','children','blur','strokeOutside','sharedAcrossScenes')) and set(bg['transform'])<={'x','y'},'Changed animated background')
        fg,expected_fg=foreground(scene),foreground(original)
        d.require(len(fg)==len(expected_fg) and len(fg) in (1,2,3) and fg[0]['kind']=='group' and [a['name'] for a in fg]==[a['name'] for a in expected_fg],f'Beat {i}: unexpected group')
        d.require(scene.get('autoLayout','freeform')=='freeform' and not scene.get('layoutOverrides') and scene.get('backgroundGradient')==original.get('backgroundGradient') and not scene.get('sharedLayerIDs'),f'Beat {i}: unsupported scene layout')
        d.require(scene.get('transition')==original.get('transition'),f'Beat {i}: transition changed')
        group=fg[0]
        d.require(group.get('groupLayout')=='freeform' and set(group['transform'])<={'x','y'} and group.get('groupSizeMode')=='fixed','Unsupported group transform')
        d.require(visible_layer(group,group=True),f'Beat {i}: hidden or altered group')
        art_report={'shapes':0,'moving_shapes':0}
        art_index=next((j for j,a in enumerate(fg) if a.get('name')=='Artwork'),None)
        if art_index is not None:
            art=fg[art_index]
            art_report=audit_art(art,expected_fg[art_index],d,authored_matches)
            ax,ay=art['transform']['x'],art['transform']['y']
            aw,ah=art['size']
            gx,gy=group['transform']['x'],group['transform']['y']
            gw,gh=group['size']
            d.require(l<=ax and ax+aw<=w-r+1e-6 and t<=ay and ay+ah<=h-b+1e-6,'Artwork unsafe bounds')
            d.require(gy+gh<=ay+1e-6 or ay+ah<=gy+1e-6,'Artwork overlaps narrative zone')
        layers=group['children']
        prior=expected_fg[0]['children']
        d.require(len(layers)==len(prior),f'Beat {i}: text layer count changed')
        word_mode=all(a.get('name','').startswith('Word ') for a in prior)
        if word_mode:
            d.require(all(len(a['text'].split())==1 for a in layers),'Expected exactly one word in every text layer')
        rects=[]
        for layer,src in zip(layers,prior):
            d.require(layer['kind']=='text' and set(layer['transform'])<={'x','y','anchorX','anchorY'} and all(layer['transform'].get(k,0)==0 for k in ('anchorX','anchorY')),'Unsupported text transform')
            d.require(visible_layer(layer,source=src),f'Beat {i}: hidden or altered text')
            d.require(not any(layer.get(k) for k in ('pulses','motions','behaviors','children')),'Unexpected animated geometry')
            d.require(layer['text']==src['text'] and layer['fontName']==src['fontName'] and close(layer['fontSize'],src['fontSize']),f'Beat {i}: text or font changed')
            measured,note=engine.text_box(layer)
            d.require(not note and layer['size']==measured,'Text measurement mismatch')
            x=group['transform']['x']+layer['transform']['x']
            y=group['transform']['y']+layer['transform']['y']
            aw,ah=layer['size']
            d.require(x>=l-1e-6 and y>=t-1e-6 and x+aw<=w-r+1e-6 and y+ah<=h-b+1e-6,f'Beat {i}: unsafe bounds')
            d.require(text_contrast(layer,scene,d)>=4.5,f'Beat {i}: low contrast')
            keys=layer.get('keyframes',[])
            refkeys=src.get('keyframes',[])
            d.require(len(keys)==len(refkeys),'Unexpected keyframes')
            for key,refkey in zip(keys,refkeys):
                d.require(key['property']==refkey['property'] and key['property'] in ('x','y','scaleX','scaleY') and not key.get('wait',0) and close(key['time'],refkey['time']) and key['easing']==refkey['easing'] and close(key['value']['number']['_0'],refkey['value']['number']['_0']),'Unexpected rise keyframe or kinetic keyframe')
                value=key['value']['number']['_0']
                if key['property']=='y':
                    ky=group['transform']['y']+value
                    d.require(t-1e-6<=ky and ky+ah<=h-b+1e-6,'Rise exceeds safe bounds')
                elif key['property']=='x':
                    kx=group['transform']['x']+value
                    d.require(l-1e-6<=kx and kx+aw<=w-r+1e-6,'Sweep exceeds safe bounds')
                else:
                    d.require((.72 if word_mode else .86)-1e-6<=value<=(wc.PEAK if word_mode else 1)+1e-6 and layer['transform'].get('anchorX')==layer['transform'].get('anchorY')==0,'Scale exceeds bounded envelope')
            spans=layer.get('spans',[])
            d.require(len(spans)==1,'Expected one text visibility span')
            s,ref=spans[0],src['spans'][0]
            d.require(not s.get('cursorBlinks'), 'Unexpected cursor animation')
            start,end=s['start'],s['end']
            d.require(0<=start<end<=seconds+1e-6 and close(start,ref['start']) and close(end,ref['end']),f'Beat {i}: changed visibility timing')
            effects=s.get('effects',[])
            wanted=ref.get('effects',[])
            d.require(len(effects)==len(wanted) and all(e['kind']==f['kind'] and e['kind'] in ('fadeIn','drawOn') and not e.get('reversed') and e.get('granularity')==f.get('granularity') and close(e['duration'],f['duration']) and close(e.get('stagger',0),f.get('stagger',0)) for e,f in zip(effects,wanted)),f'Beat {i}: changed entrance effect')
            if word_mode:
                ex,ey,er,eb=wc.envelope(layer)
                x,y=group['transform']['x']+ex,group['transform']['y']+ey
                aw,ah=er-ex,eb-ey
                d.require(x>=l-1e-6 and y>=t-1e-6 and x+aw<=w-r+1e-6 and y+ah<=h-b+1e-6,'Word motion exceeds safe bounds')
            for ax,ay,bx,by,ast,aend in rects:
                overlap=min(end,aend)-max(start,ast)>1e-6
                d.require(not (overlap and x<bx-1e-6 and x+aw>ax+1e-6 and y<by-1e-6 and y+ah>ay+1e-6),f'Beat {i}: simultaneous text collision')
            rects.append((x,y,x+aw,y+ah,start,end))
        emphasis=next((a for a in fg if a.get('name')=='Emphasis'),None)
        if emphasis:
            d.require(visible_layer(emphasis,group=True) and emphasis['transform']==group['transform'] and emphasis['size']==group['size'],'Changed emphasis group')
            for line in emphasis['children']:
                d.require(line['kind']=='rectangle' and not line.get('isHidden') and line.get('opacity',1)==1 and not any(line.get(k) for k in ('motions','behaviors','pulses','children','blur','fillGradient','sharedAcrossScenes','strokeWidth')) and set(line['transform'])<={'x','y','anchorX','anchorY'},'Changed underline')
                x=group['transform']['x']+line['transform']['x']
                y=group['transform']['y']+line['transform']['y']
                aw,ah=line['size']
                span=line['spans'][0]
                d.require(l-1e-6<=x and t-1e-6<=y and x+aw<=w-r+1e-6 and y+ah<=h-b+1e-6,'Underline unsafe bounds')
                for ax,ay,bx,by,ast,aend in rects:
                    overlap=min(span['end'],aend)-max(span['start'],ast)>1e-6
                    d.require(not (overlap and x<bx-1e-6 and x+aw>ax+1e-6 and y<by-1e-6 and y+ah>ay+1e-6),'Underline overlaps text motion')
                rects.append((x,y,x+aw,y+ah,span['start'],span['end']))
        d.require(authored_matches(original,scene),f'Beat {i}: authored scene fields changed')
        copy=' '.join(a['text'] for a in layers)
        actual.append(copy)
        windows=[]
        for ph in manifest:
            group_rows=layers[ph['first']:ph['first']+ph['count']]
            check_copy([' '.join(a['text'] for a in group_rows)],[ph['copy']])
            starts=[a['spans'][0]['start'] for a in group_rows]
            settled=[a['spans'][0]['start']+max((e['duration'] for e in a['spans'][0].get('effects',[])),default=0) for a in group_rows]
            if editorial:
                d.require(all(x<=y+1e-6 for x,y in zip(starts,starts[1:])) and all(x<=y+1e-6 for x,y in zip(settled,settled[1:])),'Word reveal order changed')
            ready=max(settled)
            available=ph['end']-ready
            words=len(ph['copy'].split())
            d.require(available+1e-6>=words/3 and all(a['spans'][0]['end']+1e-6>=ph['end'] for a in group_rows),f'Beat {i}: insufficient phrase reading window')
            windows.append({'start':round(ph['start'],3),'readable_from':round(ready,3),'read_until':round(ph['end'],3),'words':words,'words_per_second':round(words/available,3)})
        report.append({'beat':i,'seconds':seconds,'words':len(copy.split()),'text_layers':len(layers),'independent_word_layers':len(layers) if word_mode else 0,'ordered_word_reveal':editorial,'animated_underlines':len(emphasis['children']) if emphasis else 0,'visual_design':{'background':'animated_gradient' if live else 'gradient' if scene.get('backgroundGradient') else 'solid','marker_layers':sum(a['fill']['a']==1 for a in layers),'gradient_text_layers':sum(bool(a.get('textColorGradient')) for a in layers),'minimum_contrast':round(min(text_contrast(a,scene,d) for a in layers),2)},'artwork':art_report,'animated_text_layers':sum(bool(a.get('keyframes') or a['spans'][0].get('effects')) for a in layers),'phrases':windows,'last_reveal':round(manifest[-1]['start'],3),'final_hold_seconds':round(seconds-manifest[-1]['start'],3)})
    check_copy(actual,expected)
    return report
