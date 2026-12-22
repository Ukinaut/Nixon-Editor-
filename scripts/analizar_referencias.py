r"""Analiza en paralelo los reels en la carpeta REFERENCIAS usando ffprobe y ffmpeg optimizado.

Uso:
  .venv\Scripts\python.exe scripts\analizar_referencias.py
"""

from concurrent.futures import ThreadPoolExecutor
import json
from motor import tool, size, ff
import numpy as np
import re
import subprocess
from pathlib import Path

EXTENSIONES_VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def ejecutar_ffprobe(ruta: Path) -> dict:
    cmd = [
        tool("ffprobe"),
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(ruta),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    return json.loads(res.stdout)


def detectar_cortes(ruta: Path, umbral: float = 0.13) -> list[float]:
    # Downscale a 320px de ancho acelera 5-10x la detección de escenas sin perder precisión de corte.
    cmd = [
        tool("ffmpeg"),
        "-i", str(ruta),
        "-vf", f"scale=320:-1,select='gt(scene,{umbral})',showinfo",
        "-an",
        "-f", "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    res.check_returncode()
    tiempos = []
    for linea in res.stderr.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", linea)
        if m:
            t=round(float(m.group(1)),2)
            if not tiempos or t-tiempos[-1]>.25:tiempos.append(t)
    return tiempos


def analizar_video(video: Path) -> dict:
    info = ejecutar_ffprobe(video)
    stream_v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    stream_a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    duracion = round(float(info.get("format", {}).get("duration", 0)), 2)
    cortes = detectar_cortes(video)
    frames=np.frombuffer(ff('-i',video,'-vf','fps=5,scale=36:64,format=rgb24','-an','-f','rawvideo','-'),np.uint8).reshape(-1,64,36,3)
    motion=np.abs(np.diff(frames.astype(float),axis=0)).mean(axis=(1,2,3))
    colors,counts=np.unique((frames.reshape(-1,3)//32)*32+16,axis=0,return_counts=True)
    lufs=None
    if stream_a:
        report=subprocess.run([tool('ffmpeg'),'-hide_banner','-i',video,'-vn','-af','ebur128','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace')
        match=re.search(r'I:\s+([-\d.]+)',report.split('Summary:')[-1])
        if match:lufs=float(match[1])
    promedio_corte = round(duracion / max(1, len(cortes) + 1), 2)
    w, h, angle = size(stream_v)

    return {
        "archivo": video.name,
        "lufs": lufs,
        "cambio_medio_rgb": round(float(motion.mean()),2) if motion.size else 0,
        "paleta_aproximada": ["#%02x%02x%02x"%tuple(colors[i]) for i in counts.argsort()[::-1][:5]],
        "primer_cambio_seg": cortes[0] if cortes else None,
        "duracion_seg": duracion,
        "rotacion": angle,
        "resolucion": f"{w}x{h}",
        "orientacion": "vertical" if h > w else ("cuadrado" if h == w else "horizontal"),
        "fps": stream_v.get("r_frame_rate"),
        "tiene_audio": stream_a is not None,
        "cortes_detectados_seg": cortes,
        "total_cortes": len(cortes),
        "duracion_media_plano_seg": promedio_corte,
    }


def main() -> None:
    raiz = Path(__file__).resolve().parent.parent
    carpeta_ref = raiz / "REFERENCIAS"
    videos = sorted(p for p in carpeta_ref.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONES_VIDEO)

    if not videos:
        print("No hay videos en REFERENCIAS/. Agrega 2 o 3 reels (.mp4/.mov) y vuelve a ejecutar.")
        return

    with ThreadPoolExecutor(max_workers=min(4, len(videos))) as pool:
        reporte = list(pool.map(analizar_video, videos))

    salida = carpeta_ref / "REFERENCIAS_ANALISIS.json"
    salida.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Análisis paralelo completado ({len(reporte)} videos) -> {salida}")


if __name__ == "__main__":
    main()
