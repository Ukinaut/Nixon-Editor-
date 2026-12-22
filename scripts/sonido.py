from planos import source
from motor import *
import numpy as np
SR=48000
def wave(p,start,d,filters):
    data=ff('-ss',start,'-t',d,'-i',p,'-vn','-ar',SR,'-ac',1,'-af',filters,'-f','f32le','-')
    x=np.frombuffer(data,dtype='<f4').copy()
    if len(x)<SR*d-SR*.08:raise ValueError(f'Audio demasiado corto: {p}')
    return x

def put(buf,t,x,vol=1):
    i=round(t*SR)
    n=min(len(x),len(buf)-i)
    if n>0:buf[i:i+n]+=x[:n]*vol

def music(length):
    # Partitura propia: pulso de 120 BPM, arpegio, colchón y bajo.
    y=np.zeros(round(length*SR))
    rng=np.random.default_rng(202612)
    for k in range(int(length*4)):
        t=k*.25
        chord=[[50,57,62,65,69],[46,53,60,62,65],[53,60,64,69,72],[48,55,62,64,67]][k//8%4]
        if k%8==0:
            s=np.arange(3*SR)/SR
            for key in chord:
                a=s*2*np.pi*440*2**((key-69)/12)
                put(y,t,(np.sin(a)+np.sin(a*1.003))*np.minimum(1,s*5)*np.minimum(1,3-s)*.055)
        if k%2==0:
            s=np.arange(SR//3)/SR
            put(y,t,np.sin(2*np.pi*(56*s+1.6*(1-np.exp(-58*s))))*np.exp(-15*s)*.56)
        if k%2:
            s=np.arange(SR//10)/SR
            put(y,t,np.diff(rng.normal(size=len(s)+1))*np.exp(-65*s)*.032)
        if k%8 in (0,3,5,6):
            s=np.arange(SR)/SR
            a=2*np.pi*440*2**((chord[[2,3,4,3][(0,3,5,6).index(k%8)]]+12-69)/12)*s
            put(y,t,(np.sin(a)+.11*np.sin(2*a))*np.exp(-6*s)*np.minimum(1,s*210)*.23)
    return y

def mix(cfg,out):
    d=sum(r[2] for r in cfg['planos'])
    voice=np.zeros(round(SR*d))
    end=0
    for t,key,a,b,phrase in cfg['voz']:
        if t<end-.005 or t+b-a>d+.001:raise ValueError(phrase)
        end=t+b-a
        x=wave(source(key),a,b-a,'highpass=f=105,highpass=f=80,afftdn=nr=12:nf=-33:tn=1,acompressor=threshold=0.1:ratio=2.5:attack=6:release=100,lowpass=f=15000')
        # Nivel sobre ventanas de habla, sin elevar el silencio de la toma.
        rms=np.sqrt((x[:len(x)//2400*2400].reshape(-1,2400)**2).mean(axis=1))
        x*=.153/max(.016,np.percentile(rms,80))
        x[:960]*=np.linspace(0,1,960);x[-2400:]*=np.linspace(1,0,2400)
        put(voice,t,x)
    bed=music(d)
    if cfg.get('musica'):
        bed=wave(ROOT/cfg['musica'],0,d,'anull')[:len(voice)]
        bed=np.pad(bed,(0,len(voice)-len(bed)))*.16/max(.01,np.std(bed))
    # Control de música con envolvente suavizada de voz cada 10 ms.
    levels=np.abs(voice[:len(voice)//480*480].reshape(-1,480)).max(axis=1)
    env=np.convolve(np.minimum(1,levels/.04),np.ones(38)/38,'same')
    gain=.17-.092*np.minimum(1,env*1.45)
    bed*=np.interp(np.arange(len(bed))/480,np.arange(len(gain)),gain)
    bed[-SR:]*=np.linspace(1,0,SR)
    bed[:1200]*=np.linspace(0,1,1200)
    if 'apoyo' in cfg:
        t,key,a,b=cfg['apoyo']
        hit=wave(source(key),a,b-a,'highpass=f=55,lowpass=f=2400')
        put(bed,t,hit*np.hanning(len(hit)),.36/max(.01,np.max(abs(hit))))
    raw=out.with_suffix('.f32')
    (bed+voice).astype('<f4').tofile(raw)
    ff('-f','f32le','-ar',SR,'-ac',1,'-i',raw,'-af','loudnorm=I=-15:TP=-1.8:LRA=7,aresample=48000','-c:a','pcm_s24le',out)

