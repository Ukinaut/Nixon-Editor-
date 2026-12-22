from motor import *
from PIL import ImageOps
import hashlib, numpy as np
from concurrent.futures import ThreadPoolExecutor

def source(key):
    found=[p for p in G.iterdir() if key.lower() in p.name.lower()]
    if len(found)!=1:raise ValueError(f'Toma ambigua o ausente: {key}')
    return found[0]

def prepare(row):
    key,start,duration,zoom=row
    p=source(key)
    ident=hashlib.sha256(str((p.name,p.stat().st_mtime_ns,row,'r5' if p.suffix.lower()=='.jpg' else 'r4')).encode()).hexdigest()[:14]
    target=C/(ident+'.mp4')
    if target.exists():return target
    tmp=target.with_suffix('.part.mp4')
    n=round(duration*30)
    if p.suffix.lower() in ['.jpg','.jpeg','.png','.webp']:
        still=C/(ident+'.png')
        im=Image.open(p)
        im.draft('RGB',(2304,4096))
        ImageOps.fit(ImageOps.exif_transpose(im),(2160,3840)).save(still)
        args=['-i',still]
        vf=f"zoompan=z='{zoom}-0.055*on/{n}':x='iw/2-iw/zoom/2':y='ih-ih/zoom':d={n}:s=1080x1920:fps=30"
    else:
        args=['-ss',start,'-threads',4,'-i',p]
        vf=f"fps=30,crop='trunc(min(iw,ih*9/16)/{zoom}/2)*2':'trunc(min(ih,iw*16/9)/{zoom}/2)*2',scale=1080:1920:flags=lanczos"
    ff(*args,'-an','-vf',vf+',setsar=1,format=yuv420p','-frames:v',n,'-c:v','libx264','-preset','veryfast','-crf',15,'-threads',4,'-video_track_timescale',30000,tmp)
    info=json.loads(sp.check_output([tool('ffprobe'),'-v','error','-show_streams','-of','json',tmp]))['streams'][0]
    if int(info['nb_frames'])!=n:raise ValueError(f'{p.name}: faltan fotogramas para {duration} s')
    tmp.replace(target)
    return target

def timeline(proj):
    cfg=read(proj/'reel.json')
    with ThreadPoolExecutor(2) as pool:
        parts=list(pool.map(prepare,cfg['planos']))
    seq=C/(proj.name+'.ffconcat')
    seq.write_text(''.join(f"file '{x.name}'\nduration {row[2]}\n" for x,row in zip(parts,cfg['planos'])),encoding='utf8')
    return seq,parts

if __name__=='__main__':print(timeline(ROOT/'PROYECTOS/cuatro-imanes')[0])
