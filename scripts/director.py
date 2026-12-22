from motor import *
import argparse, sys, re, unicodedata, textwrap
import numpy as np
from collections import defaultdict

def clean(s):
    return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()))
def sec(s):
    m,t=s.split(':')
    return 60*int(m)+float(t)
def index(folder,transcribe):
    cat={x['archivo'].lower():x for x in read(G/'CATALOGO.json') if x.get('tiene_audio')}
    rows=defaultdict(list)
    known=set()
    fn=''
    for line in (folder/'voces.txt').read_text(encoding='utf-8-sig').splitlines():
        if line.strip().lower() in cat:
            fn=line.strip().lower();known.add(fn)
        elif ' ' not in line and re.fullmatch(r'.+\.(mp4|mov|mkv)',line.strip(),re.I):fn=''
        m=re.match(r'\[(\d+:[\d.]+) . (\d+:[\d.]+)\] (.+)',line)
        if fn and m: rows[fn].append((sec(m[1]),sec(m[2]),m[3]))
    cache=C/'transcripts'
    cache.mkdir(exist_ok=True)
    for k,item in cat.items():
        p=G/item['archivo']
        j=cache/(p.stem+'.whisper.json')
        if k not in known and transcribe and not j.exists():
            sp.run([sys.executable,ROOT/'scripts/transcribir.py',p,'--salida-dir',cache],check=True)
        if j.exists():rows[k]=[(x['start'],x['end'],x['text'].strip()) for x in read(j)['segments']]
    return cat,rows

def choose(topic,cat,rows):
    q=clean(topic);terms=set(q.split())
    if not terms:raise ValueError(topic)
    options=[]
    for fn,lines in rows.items():
        for i,(start,_,_) in enumerate(lines):
            end=start;phrase=''
            for a,b,word in lines[i:i+3]:
                if a-end>.48 or b-start>8:break
                end=b;phrase=(phrase+' '+word).strip();s=clean(phrase)
                if re.search(r'\b(tres dos uno|otra vez|de nuevo|cort[ae]|me equivoque|perdon|eh|mmm|repetimos)\b|\b(\w+)(?: \1)+\b',s):break
                if b-start<.6 or not terms.issubset(s.split()):continue
                score=5*(q in s)+3*(s==q)+2*phrase.endswith(('.','!','?'))+(cat[fn]['orientacion']=='vertical')-.12*len(s.split())
                options.append((round(score,2),fn,start,b,phrase))
    out=[];seen=set()
    for rank,fn,a,b,phrase in sorted(options,reverse=True):
        if (fn,a) in seen or clean(phrase) in seen:continue
        original=a; p=G/cat[fn]['archivo']
        a=max(0,a-.09);b=min(b+.10,cat[fn]['duracion_seg']-.05)
        if b-a<.6:continue
        data=np.frombuffer(ff('-ss',a,'-t',b-a,'-i',p,'-vn','-ar',8000,'-ac',1,'-af','highpass=f=105','-f','f32le','-'),np.float32)
        rms=np.sqrt(np.mean(data[:len(data)//160*160].reshape(-1,160)**2,axis=1))
        if not len(rms) or np.max(rms)<.004:continue
        speech=np.flatnonzero(rms>max(.002,np.percentile(rms,85)*.09))
        if not len(speech) or np.diff(speech).max(initial=0)>40:continue
        b=min(b,a+(speech[-1]+6)*.02)
        a+=max(0,speech[0]-5)*.02
        if b-a<.5:continue
        out.append(dict(archivo=p.name,inicio=round(a,3),fin=round(b,3),texto=phrase,puntos=rank))
        seen.update([(fn,original),clean(phrase)])
        if len(out)==4:break
    return out

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('temas',nargs='*')
    parser.add_argument('--base',default='cuatro-imanes')
    parser.add_argument('--crear')
    parser.add_argument('--render',action='store_true')
    parser.add_argument('--hyperframes',action='store_true')
    parser.add_argument('--estilo',default='A,B,C')
    parser.add_argument('--transcribir',action='store_true')
    args=parser.parse_args()
    base=ROOT/'PROYECTOS'/args.base
    cfg=read(base/'reel.json')
    cat,rows=index(base,args.transcribir)
    topics=args.temas or [v[-1] for v in cfg['voz']]
    results={t:choose(t,cat,rows) for t in topics}
    save(base/'seleccion.json',results)
    print(len(rows),'archivos con segmentos')
    for t,opts in results.items():print(t,opts[0] if opts else 'sin coincidencia')
    if not args.crear:
        if args.render:parser.error('Indicá --crear para renderizar un montaje nuevo')
        return
    if not re.fullmatch('[a-z0-9-]+',args.crear):parser.error('Usá letras minúsculas, números o guiones')
    target=ROOT/'PROYECTOS'/args.crear
    if not all(results.values()):parser.error('Faltan tomas para el borrador')
    cfg['nombre']=args.crear
    first,*_,last=cfg['planos']
    cfg.update(planos=[first],voz=[],titulos=[])
    t=3
    for topic in topics:
        r=results[topic][0]
        p,a,b,s=r['archivo'],r['inicio'],r['fin'],r['texto']
        d=int((b-a)*10+1e-6)/10
        cfg['planos'].append([p,a,d,1])
        cfg['voz'].append([t,p,a,a+d,s])
        groups=textwrap.wrap(s,24)
        cards=['\n'.join(groups[i:i+2]) for i in range(0,len(groups),2)]
        for i,card in enumerate(cards):cfg['titulos'].append([t+i*d/len(cards),t+(i+1)*d/len(cards),1380,card])
        t=round(t+d,2)
    cfg['planos'].append(last)
    target.mkdir(exist_ok=False)
    for f in ('logo.png','voces.txt'):shutil.copy2(base/f,target/f)
    save(target/'reel.json',cfg)
    save(target/'seleccion.json',results)
    if args.hyperframes:
        cmd=[sys.executable,str(ROOT/'scripts/hf_builder.py'),args.crear,'--estilo',args.estilo]
        if args.render:cmd.append('--render')
        sp.run(cmd,check=True)
    elif args.render:
        sp.run([sys.executable,ROOT/'scripts/reel.py',args.crear],check=True)
if __name__=='__main__':main()
