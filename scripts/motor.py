from pathlib import Path
import shutil, subprocess as sp, json, os, io
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'GRABACION'
C=ROOT/'CACHE'
C.mkdir(exist_ok=True)
def tool(name):
    exe=shutil.which(name)
    if not exe:
        exe=next((Path.home()/'AppData/Local/Microsoft/WinGet/Packages').glob(f'Gyan.FFmpeg*/*/bin/{name}.exe'),None)
    if not exe: raise FileNotFoundError(f'Instalá {name} o añadilo al PATH')
    return str(exe)
def ff(*args):
    return sp.check_output([tool('ffmpeg'),'-nostdin','-v','error','-y',*map(str,args)])
def frame(p,t,width=144):
    p=Path(p)
    dest=C/f'{p.stem}-{p.stat().st_mtime_ns}-{t}-{width}.png'
    if not dest.exists():
        data=ff('-ss',t,'-threads',3,'-i',p,'-frames:v',1,'-vf',f'scale={width}:-2','-f','image2pipe','-c:v','png','-')
        if not data:raise ValueError((p,t))
        dest.write_bytes(data)
    return Image.open(dest).convert('RGB')
def size(s):
    angle=int(next((x['rotation'] for x in s.get('side_data_list',[]) if 'rotation' in x),s.get('tags',{}).get('rotate',0)))
    w,h=s['width'],s['height']
    return (h,w,angle) if angle%180 else (w,h,angle)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')

