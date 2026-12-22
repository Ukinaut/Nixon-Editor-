from planos import timeline, source
from motor import *
from grafica import overlays
from sonido import mix
import argparse, re, numpy as np

def inspect(parts,cfg):
    results=[];t=0
    for p,r in zip(parts,cfg['planos']):
        frames=np.frombuffer(ff('-i',p,'-vf','fps=6,scale=54:96,format=gray','-f','rawvideo','-'),np.uint8).reshape(-1,96,54).astype(float)
        dif=np.abs(np.diff(frames,axis=0)).mean(axis=(1,2))
        motion=float(np.mean(dif[:3])) if len(dif) else 0
        change='corte' if not results or motion>5 or results[-1]['salida']>5 else 'fundido'
        results.append(dict(inicio=round(t,3),archivo=source(r[0]).name,entrada=r[1],duracion=r[2],movimiento=round(motion,2),salida=round(float(dif[-3:].mean()),2) if len(dif) else 0,luz=round(float(frames.mean()),2),transicion=change))
        t+=r[2]
    return results

def verify(p,d):
    probe=json.loads(sp.check_output([tool('ffprobe'),'-v','error','-show_streams','-of','json',p]))
    v,a=probe['streams'][:2]
    if (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),a['sample_rate'])!=(1080,1920,'30/1',round(d*30),'48000'):raise ValueError(v)
    report=sp.run([tool('ffmpeg'),'-hide_banner','-xerror','-i',p,'-af','ebur128=peak=true','-vf','blackdetect=d=0.25','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace')
    summary=report.split('Summary:')[-1]
    if 'black_start:' in report:raise ValueError('Cuadros negros')
    return dict(frames=int(v['nb_frames']),segundos=float(v['duration']),lufs=float(re.search(r'I:\s+([-\d.]+)',summary)[1]),pico=float(re.search(r'Peak:\s+([-\d.]+)',summary)[1]))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('proyecto',nargs='?',default='cuatro-imanes')
    parser.add_argument('--variante')
    parser.add_argument('--cpu',action='store_true')
    args=parser.parse_args()
    folder=ROOT/'PROYECTOS'/args.proyecto
    cfg=read(folder/'reel.json')
    seq,parts=timeline(folder)
    rows=inspect(parts,cfg)
    save(folder/'montaje.json',rows)
    d=sum(r[2] for r in cfg['planos'])
    audio=C/(folder.name+'.wav')
    mix(cfg,audio)
    nv=not args.cpu and sp.run([tool('ffmpeg'),'-v','error','-f','lavfi','-i','color=s=1080x1920','-frames:v','1','-c:v','h264_nvenc','-f','null','-'],stderr=sp.DEVNULL).returncode==0
    encoder=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq',19,'-b:v','10M','-maxrate','16M','-bufsize','24M'] if nv else ['-c:v','libx264','-preset','veryfast','-crf',18]
    exports=ROOT/'EXPORTACION'/folder.name
    exports.mkdir(parents=True,exist_ok=True)
    for var in ([args.variante] if args.variante else cfg['variantes']):
        name=cfg['nombre']+' - '+var
        base=C/(folder.name+'-'+var);base.mkdir(exist_ok=True)
        cards,bump=overlays(folder,cfg,var,base,exports/(name+'.srt'))
        # Blend four frames at calm boundaries only. No duration or lip sync drift.
        blends=[f'between(t,{r["inicio"]},{r["inicio"]+.1})' for r in rows if r['transicion']=='fundido']
        trans='split=2[orig][m];[m]tmix=frames=4:weights=1 2 3 4[mix];[orig][mix]blend=all_expr=B:enable='+"'"+'+'.join(blends)+"'," if blends else ''
        filters=f"[0:v]fps=30,{trans}setsar=1[v];[1:v]fps=30,format=rgba[g];[v][g]overlay=y='{bump}':eof_action=repeat,format=yuv420p[out]"
        tmp=base/'render.mp4'
        ff('-f','concat','-safe',0,'-i',seq,'-f','concat','-safe',0,'-i',cards,'-i',audio,'-filter_complex',filters,'-map','[out]','-map','2:a','-t',d,*encoder,'-c:a','aac','-b:a','192k','-movflags','+faststart',tmp)
        data=verify(tmp,d)
        print(name,data,flush=True)
        tmp.replace(exports/(name+'.mp4'))
        save(folder/f'control-{var}.json',data)
if __name__=='__main__':main()



