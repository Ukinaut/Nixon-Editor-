# Reels 2.0

[Guía de uso del motor de montaje](INSTRUCCIONES.md) · [Comparar los dos reels](EXPORTACION/cuatro-imanes/Comparar.html)

## Documentación original

# Motor Automático de Videos y Reels

Workspace configurado con **4 herramientas gratuitas** para producir Reels y videos cortos de forma programática:

1. **HyperFrames** (`npx hyperframes`) — Motor HTML/CSS/JS a video MP4 frame-a-frame.
2. **FFmpeg / FFprobe** (`ffmpeg`) — Procesamiento, cortes, detección de escenas y mezcla de audio/video.
3. **Whisper** (`.venv` -> `openai-whisper`) — Transcripción automática con timestamps por palabra para subtítulos estilo karaoke.
4. **Microsoft Edge TTS** (`.venv` -> `edge-tts`) — Voces neuronales gratuitas en español y otros idiomas.

## Estructura de carpetas

- `GRABACION/` — Pon aquí tus videos o audios en bruto.
- `REFERENCIAS/` — Pon aquí 2 o 3 reels que te encanten para extraer tu guía de estilo.
- `EXPORTACION/` — Aquí se guardarán los Reels finales renderizados (`.mp4`).
- `scripts/` — Utilidades listas para el pipeline:
  - `scripts/tts_edge.py` — Genera voz en off con Edge-TTS + marcas de tiempo.
  - `scripts/transcribir.py` — Transcribe con Whisper a `.whisper.json` (palabra por palabra) y `.srt`.
  - `scripts/analizar_referencias.py` — Extrae métricas y cortes de tus reels en `REFERENCIAS/`.
- `GUIA_DE_ESTILO.md` — Tu guía de estilo (se completará en cuanto metas 2–3 reels en `REFERENCIAS/`).

## Comandos rápidos

```powershell
# 1. Analizar referencias (después de meter 2-3 reels en REFERENCIAS/)
.\.venv\Scripts\python.exe scripts\analizar_referencias.py

# 2. Generar voz en off con Edge-TTS
.\.venv\Scripts\python.exe scripts\tts_edge.py --texto "Tu guion aquí" --salida GRABACION\voz.mp3 --voz es-ES-AlvaroNeural

# 3. Transcribir audio/video con Whisper (word-level timestamps)
.\.venv\Scripts\python.exe scripts\transcribir.py GRABACION\voz.mp3 --idioma es --modelo small

# 4. Crear / previsualizar / renderizar un proyecto HyperFrames
npx hyperframes init mi-reel
npx hyperframes preview
npx hyperframes render -o EXPORTACION\mi-reel.mp4
```

## Aceleración con GPU en Google Colab (`colab-mcp`)

El servidor MCP `colab-mcp` (`googlecolab/colab-mcp`) quedó configurado en `C:\Users\Ukina\.gemini\config\mcp_config.json` usando `uvx`.

- **Para activarlo en Antigravity:** recarga/reinicia la sesión o ve a **Additional Options (`...`) > MCP Servers** para verificar que `colab-mcp` aparezca conectado.
- **Autenticación:** la primera vez que se use, te pedirá iniciar sesión con Google (usa la cuenta de `authuser=3` donde tienes tu plan/GPUs de Colab).
- **Para qué usarlo en este motor:** transcripciones ultrarrápidas con `whisper large-v3` en GPU (T4/L4/A100), limpieza de audio/video con modelos pesados o codificación acelerada.

