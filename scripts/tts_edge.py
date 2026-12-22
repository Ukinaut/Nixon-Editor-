r"""Genera locución (voz en off) gratuita usando Microsoft Edge TTS (edge-tts).

Uso:
  .venv\Scripts\python.exe scripts\tts_edge.py --texto "Hola mundo" --salida audio.mp3
  .venv\Scripts\python.exe scripts\tts_edge.py --archivo guion.txt --salida audio.mp3 --voz es-ES-AlvaroNeural
  .venv\Scripts\python.exe scripts\tts_edge.py --listar-voces es
"""

import argparse
import asyncio
import json
from pathlib import Path
import edge_tts


async def listar_voces(idioma: str) -> None:
    voces = await edge_tts.list_voices()
    filtradas = [v for v in voces if v["Locale"].lower().startswith(idioma.lower())]
    for v in filtradas:
        print(f"{v['ShortName']:28} | {v['Gender']:6} | {v['Locale']}")


async def generar_tts(
    texto: str,
    salida: Path,
    voz: str,
    rate: str,
    pitch: str,
    subs_json: Path | None,
) -> None:
    salida.parent.mkdir(parents=True, exist_ok=True)
    comunicador = edge_tts.Communicate(texto, voice=voz, rate=rate, pitch=pitch)
    eventos = []

    with open(salida, "wb") as f:
        async for chunk in comunicador.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                eventos.append({
                    "type": chunk["type"],
                    "offset_ms": round(chunk["offset"] / 10_000, 2),
                    "duration_ms": round(chunk["duration"] / 10_000, 2),
                    "text": chunk["text"],
                })

    if subs_json:
        subs_json.parent.mkdir(parents=True, exist_ok=True)
        subs_json.write_text(json.dumps(eventos, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generador de voz con Microsoft Edge TTS")
    parser.add_argument("--texto", type=str, help="Texto a locutar")
    parser.add_argument("--archivo", type=Path, help="Archivo .txt con el guion")
    parser.add_argument("--salida", type=Path, default=Path("voz.mp3"), help="Archivo de audio de salida")
    parser.add_argument("--voz", type=str, default="es-ES-AlvaroNeural", help="Nombre corto de la voz Edge")
    parser.add_argument("--rate", type=str, default="+0%", help="Velocidad, ej: +10% o -5%")
    parser.add_argument("--pitch", type=str, default="+0Hz", help="Tono, ej: +2Hz o -2Hz")
    parser.add_argument("--marcas-json", type=Path, default=None, help="Guardar marcas de tiempo en JSON")
    parser.add_argument("--listar-voces", type=str, metavar="IDIOMA", help="Lista voces disponibles (ej: es, en)")

    args = parser.parse_args()

    if args.listar_voces:
        asyncio.run(listar_voces(args.listar_voces))
        return

    if args.archivo:
        texto = args.archivo.read_text(encoding="utf-8").strip()
    elif args.texto:
        texto = args.texto.strip()
    else:
        parser.error("Debes pasar --texto, --archivo o --listar-voces.")

    asyncio.run(generar_tts(texto, args.salida, args.voz, args.rate, args.pitch, args.marcas_json))
    print(f"Audio generado en: {args.salida}")


if __name__ == "__main__":
    main()
