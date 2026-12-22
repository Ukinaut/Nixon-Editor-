r"""Indexa en paralelo todos los videos y fotos de GRABACION/ usando ffprobe.
Genera GRABACION/CATALOGO.json y GRABACION/RESUMEN.md para seleccionar clips sin re-escanear.

Uso:
  .venv\Scripts\python.exe scripts\indexar_grabacion.py
  .venv\Scripts\python.exe scripts\indexar_grabacion.py --proxies
"""

from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from motor import tool, size
import os
import subprocess
from pathlib import Path

EXT_VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
EXT_FOTO = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def parsear_fps(rate_str: str | None) -> float:
    if not rate_str or "/" not in rate_str:
        return 0.0
    num, den = rate_str.split("/", 1)
    try:
        d = float(den)
        return round(float(num) / d, 2) if d else 0.0
    except ValueError:
        return 0.0


def inspeccionar_archivo(ruta: Path) -> dict:
    tam_mb = round(ruta.stat().st_size / (1024 * 1024), 2)
    ext = ruta.suffix.lower()

    if ext in EXT_FOTO:
        return {
            "archivo": ruta.name,
            "tipo": "foto",
            "tam_mb": tam_mb,
        }

    cmd = [
        tool("ffprobe"),
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(ruta),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        return {"archivo": ruta.name, "tipo": "video", "tam_mb": tam_mb, "error": True}

    info = json.loads(res.stdout)
    sv = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    sa = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    w, h, angle = size(sv)
    dur = round(float(info.get("format", {}).get("duration", 0)), 2)

    return {
        "archivo": ruta.name,
        "tipo": "video",
        "duracion_seg": dur,
        "rotacion": angle,
        "resolucion": f"{w}x{h}",
        "orientacion": "vertical" if h > w else ("cuadrado" if h == w else "horizontal"),
        "fps": parsear_fps(sv.get("r_frame_rate")),
        "codec": sv.get("codec_name"),
        "tiene_audio": sa is not None,
        "tam_mb": tam_mb,
    }


def generar_proxy(args: tuple[Path, Path]) -> str:
    origen, destino = args
    if destino.exists() and destino.stat().st_mtime_ns >= origen.stat().st_mtime_ns and destino.stat().st_size:
        return f"omitido (ya existe): {destino.name}"
    cmd = [
        tool("ffmpeg"), "-y", "-v", "error",
        "-i", str(origen),
        "-vf", "scale=-2:720",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
        "-c:a", "aac", "-b:a", "96k",
        str(destino),
    ]
    subprocess.run(cmd, check=True)
    return f"proxy creado: {destino.name}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Indexador paralelo de GRABACION/")
    parser.add_argument("--proxies", action="store_true", help="Genera proxies ligeros 720p en CACHE/proxies/")
    args = parser.parse_args()

    raiz = Path(__file__).resolve().parent.parent
    carpeta_grab = raiz / "GRABACION"
    archivos = sorted(
        p for p in carpeta_grab.iterdir()
        if p.is_file() and p.suffix.lower() in (EXT_VIDEO | EXT_FOTO)
    )

    if not archivos:
        print("GRABACION/ está vacía.")
        return

    workers = min(8, os.cpu_count() or 4)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        catalogo = list(pool.map(inspeccionar_archivo, archivos))

    videos = [c for c in catalogo if c["tipo"] == "video" and not c.get("error")]
    fotos = [c for c in catalogo if c["tipo"] == "foto"]
    duracion_total = round(sum(v["duracion_seg"] for v in videos), 1)
    tam_total_gb = round(sum(c["tam_mb"] for c in catalogo) / 1024, 2)
    verticales = sum(1 for v in videos if v["orientacion"] == "vertical")
    horizontales = sum(1 for v in videos if v["orientacion"] == "horizontal")

    (carpeta_grab / "CATALOGO.json").write_text(
        json.dumps(catalogo, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    resumen = [
        "# Catálogo de GRABACION/",
        "",
        f"- **Total archivos:** {len(catalogo)} ({len(videos)} videos, {len(fotos)} fotos)",
        f"- **Duración total de video:** {duracion_total}s ({round(duracion_total / 60, 1)} min)",
        f"- **Peso total:** {tam_total_gb} GB",
        f"- **Orientación videos:** {verticales} verticales · {horizontales} horizontales",
        "",
        "## Clips de video",
        "| Archivo | Duración | Resolución | Orientación | FPS | Audio | MB |",
        "|---|---:|---|---|---:|:---:|---:|",
    ]
    for v in videos:
        audio = "Sí" if v["tiene_audio"] else "No"
        resumen.append(
            f"| `{v['archivo']}` | {v['duracion_seg']}s | {v['resolucion']} | {v['orientacion']} | {v['fps']} | {audio} | {v['tam_mb']} |"
        )

    (carpeta_grab / "RESUMEN.md").write_text("\n".join(resumen), encoding="utf-8")
    print(f"Indexados {len(catalogo)} archivos ({duracion_total}s de video, {tam_total_gb} GB) -> GRABACION/CATALOGO.json y RESUMEN.md")

    if args.proxies and videos:
        proxies_dir = raiz / "CACHE" / "proxies"
        proxies_dir.mkdir(parents=True, exist_ok=True)
        tareas = [(carpeta_grab / v["archivo"], proxies_dir / f"{Path(v['archivo']).stem}_proxy.mp4") for v in videos]
        with ThreadPoolExecutor(max_workers=min(3, os.cpu_count() or 2)) as pool:
            list(pool.map(generar_proxy, tareas))
        print(f"Proxies listos en: {proxies_dir}")


if __name__ == "__main__":
    main()
