"""Experimental relationship art study for the v0.2 sample, not a general authoring engine."""
import importlib.util
from pathlib import Path
import sys
import tempfile


def study(source, output, official):
    spec = importlib.util.spec_from_file_location('official_mvm', official)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    doc = m.load(source)
    scenes = doc['scenes']
    if len(scenes) != 7 or any((s['width'], s['height'], s['duration']) != (1080,1920,5) for s in scenes):
        raise ValueError('Expected the v0.2 seven-beat sample')
    if any(len(s['layers']) != 1 or s['layers'][0]['name'] != 'Narrative' for s in scenes):
        raise ValueError('Expected original v0.2 narrative groups')
    C = m.hex_color
    ink, accent = C('#F5EEE3'), C('#E4AD85')
    clear = C('#00000000')
    # Revised opening: specific emotional paradox, no invented factual claim.
    def rewrite(scene, lines):
        group = scene['layers'][0]
        children=[]; y=0; last=0; words=0
        for text, tone, fs, reveal in lines:
            font='Georgia' if fs>=72 else 'AvenirNext-Regular'
            layer={'id':m.new_id(),'kind':'text','name':text,'text':text,'fontName':font,'fontSize':fs,'textAutoFit':True,'textAlignment':'left','textVerticalAlignment':'top','fill':clear,'textColor':accent if tone else ink,'transform':{'x':0,'y':y}}
            layer['size'],note=m.text_box(layer)
            if note or layer['size'][0]>790: raise ValueError('Text does not fit')
            if reveal:
                layer['spans']=[{'id':m.new_id(),'start':reveal,'end':5,'effects':[{'id':m.new_id(),'kind':'fadeIn','duration':.35,'granularity':'whole'}]}]
                last=max(last,reveal+.35)
            words+=len(text.split()); children.append(layer); y+=layer['size'][1]+22
        if words>3*(5-last): raise ValueError('Insufficient reading time')
        group['children']=children;group['size']=[790,y-22];group['transform']={'x':90,'y':550}
    rewrite(scenes[0],[('Kamu bisa',False,104,0),('kesepian',True,104,.35),('tanpa ditinggal.',False,60,1.1)])
    rewrite(scenes[1],[('Dia masih ada.',False,98,0),('Tapi rasanya',False,60,.6),('berbeda.',True,98,1.15)])
    # Same color field and motif throughout; matching numeric motion endpoints.
    ids=[m.new_id() for _ in range(4)]
    def key(t,x): return {'id':m.new_id(),'property':'x','time':t,'value':{'number':{'_0':x}},'easing':{'linear':{}}}
    for i,s in enumerate(scenes):
        s['backgroundGradient']={'start':C('#191923'),'end':C('#30202B'),'angle':120}
        g=s['layers'][0]; tx,ty=g['transform']['x'],g['transform']['y']; gw,gh=g['size']
        if not (tx>=90 and ty>=270 and tx+gw<=880 and ty+gh<=1090): raise ValueError('Art study requires clear lower area')
        # Two editable rings drift apart. Soft filled discs underneath create depth.
        art=[]
        for j,(x0,dx,stroke,glow) in enumerate([(300,-30,'#C78C7C','#613C4D'),(420,30,'#DDB98C','#604640')]):
            x=x0+dx*i; end=x+dx
            for k in range(2):
                halo=k==0; size=300 if halo else 260; offset=0 if halo else 20
                y=1100+offset
                art.append({'id':ids[j*2+k],'name':('Soft halo' if halo else 'Connection ring')+f' {j+1}','kind':'ellipse','size':[size,size],'transform':{'x':x+offset,'y':y},'fill':C(glow) if halo else clear,'opacity':.34 if halo else .85,'blur':42 if halo else 0,'stroke':clear if halo else C(stroke),'strokeWidth':0 if halo else 3,'keyframes':[key(0,x+offset),key(5,end+offset)]})
                if not (min(x,end)+offset>=0 and max(x,end)+offset+size<=1080 and y+size<=1920): raise ValueError('Motif leaves canvas')
        s['layers']=art+[g]
    rep=m.validate(doc,lint_ids='*')
    if rep.errors or rep.warnings: raise ValueError(str(rep.errors+rep.warnings))
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'study.mvm';m.save(doc,out)
        with Path(output).open('xb') as f: f.write(out.read_bytes())
    return doc


if __name__=='__main__':
    study(*sys.argv[1:])
