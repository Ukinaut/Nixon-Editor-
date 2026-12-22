r"""Prepara clips 1080x1920 ligeros y audio mezclado para el proyecto HyperFrames 'estilo-referencias'."""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from motor import ROOT, G, ff, read, tool, size
from planos import source
from sonido import mix
import json
import subprocess as sp

PROJ = ROOT / "PROYECTOS" / "estilo-referencias"
CLIPS_DIR = PROJ / "clips"
CLIPS_DIR.mkdir(parents=True, exist_ok=True)

# Cortes rápidos (0.8s a 2.8s) alineados con la guía de estilo (media ~1.5s) y el guion de 30s
PLANOS = [
    ("c01_techo_rojo.mp4", "113331_", 8.12, 2.0),
    ("c02_alejandro.mp4", "133356_", 5.60, 1.0),
    ("c03_embalse_1.mp4", "133356_", 8.40, 2.2),
    ("c04_embalse_2.mp4", "133356_", 10.60, 2.0),
    ("c05_embalse_3.mp4", "133356_", 12.60, 1.8),
    ("c06_imanes_1.mp4", "122826_", 36.77, 1.5),
    ("c07_imanes_2.mp4", "122826_", 38.27, 1.5),
    ("c08_contacto_1.mp4", "113331_", 9.20, 1.5),
    ("c09_contacto_2.mp4", "114232.mp4", 1.58, 1.5),
    ("c10_cable_1.mp4", "113855_", 6.80, 2.0),
    ("c11_cable_2.mp4", "113855_", 8.80, 2.0),
    ("c12_cable_3.mp4", "113855_", 10.80, 2.0),
    ("c13_listo_1.mp4", "113331_", 10.10, 1.5),
    ("c14_listo_2.mp4", "113331_", 11.60, 1.5),
    ("c15_cierre.mp4", "123926.jpg", 0.0, 6.0),
]


def cortar_vertical(nombre: str, src_key: str, inicio: float, dur: float) -> None:
    destino = CLIPS_DIR / nombre
    if destino.exists():
        return
    src = source(src_key)
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
    if src.suffix.lower() in {".jpg", ".jpeg", ".png"}:
        ff("-loop", 1, "-t", dur, "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", destino)
    else:
        ff("-ss", inicio, "-t", dur, "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", destino)


def main() -> None:
    for nombre, src_key, inicio, dur in PLANOS:
        cortar_vertical(nombre, src_key, inicio, dur)
    cfg = read(ROOT / "PROYECTOS" / "solo-un-soporte" / "reel.json")
    audio_out = PROJ / "audio.wav"
    mix(cfg, audio_out)
    # Convertir a MP3 ligero para reproducción fluida en HyperFrames
    mp3_out = PROJ / "audio.mp3"
    ff("-i", audio_out, "-c:a", "libmp3lame", "-b:a", "192k", mp3_out)
    print("Clips y audio listos en:", PROJ)


if __name__ == "__main__":
    main()
