r"""Transcribe audio o video con faster-whisper (int8, baja RAM, 4-6x más rápido)
generando timestamps por palabra (JSON) y subtítulos SRT.

Uso:
  .venv\Scripts\python.exe scripts\transcribir.py GRABACION\clip.mp4 --idioma es --modelo small
"""

import argparse
import json
import os
import subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
from motor import tool


def cargar_audio_ffmpeg(ruta: Path, sr: int = 16000) -> np.ndarray:
    cmd = [tool("ffmpeg"), "-nostdin", "-v", "error", "-i", str(ruta), "-vn", "-ar", str(sr), "-ac", "1", "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, np.float32)


def formato_srt_tiempo(segundos: float) -> str:
    ms_totales = max(0, int(round(segundos * 1000)))
    horas, resto = divmod(ms_totales, 3_600_000)
    minutos, resto = divmod(resto, 60_000)
    segs, ms = divmod(resto, 1000)
    return f"{horas:02}:{minutos:02}:{segs:02},{ms:03}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcripción rápida con faster-whisper y timestamps por palabra")
    parser.add_argument("entrada", type=Path, help="Ruta al archivo de audio o video")
    parser.add_argument("--idioma", type=str, default="es", help="Código de idioma (ej: es, en)")
    parser.add_argument("--modelo", type=str, default="small", help="Modelo: tiny, base, small, medium, large-v3")
    parser.add_argument("--device", type=str, default="cpu", help="Dispositivo: cpu o cuda")
    parser.add_argument("--compute-type", type=str, default="int8", help="Precisión: int8 (CPU/baja RAM), float16 (GPU)")
    parser.add_argument("--threads", type=int, default=max(2, (os.cpu_count() or 4) // 2), help="Hilos de CPU")
    parser.add_argument("--salida-dir", type=Path, default=None, help="Carpeta de salida (por defecto junto al archivo)")
    args = parser.parse_args()

    if not args.entrada.exists():
        raise FileNotFoundError(f"No existe el archivo: {args.entrada}")

    salida_dir = args.salida_dir or args.entrada.parent
    salida_dir.mkdir(parents=True, exist_ok=True)
    base = args.entrada.stem

    model = WhisperModel(
        args.modelo,
        device=args.device,
        compute_type=args.compute_type,
        cpu_threads=args.threads,
    )
    audio = cargar_audio_ffmpeg(args.entrada)
    segmentos_iter, info = model.transcribe(
        audio,
        language=args.idioma,
        word_timestamps=True,
        vad_filter=True,
    )

    palabras = []
    segmentos = []
    textos = []

    for seg in segmentos_iter:
        texto_seg = seg.text.strip()
        textos.append(texto_seg)
        segmentos.append({
            "id": seg.id,
            "start": round(float(seg.start), 3),
            "end": round(float(seg.end), 3),
            "text": texto_seg,
        })
        if seg.words:
            for w in seg.words:
                palabras.append({
                    "word": w.word.strip(),
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                })

    json_path = salida_dir / f"{base}.whisper.json"
    json_path.write_text(
        json.dumps(
            {
                "language": info.language,
                "duration": round(float(info.duration), 2),
                "text": " ".join(textos).strip(),
                "words": palabras,
                "segments": segmentos,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    srt_lines = []
    for idx, seg in enumerate(segmentos, start=1):
        inicio = formato_srt_tiempo(seg["start"])
        fin = formato_srt_tiempo(seg["end"])
        srt_lines.append(f"{idx}\n{inicio} --> {fin}\n{seg['text']}\n")

    srt_path = salida_dir / f"{base}.srt"
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"JSON (word timestamps): {json_path}")
    print(f"SRT: {srt_path}")


if __name__ == "__main__":
    main()
