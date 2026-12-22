# Guía de Estilo de Reels

> **Generada a partir de:** [`REFERENCIAS/REFERENCIAS_ANALISIS.json`](REFERENCIAS/REFERENCIAS_ANALISIS.json) (`videoplayback.mp4` y `videoplayback (1).mp4`).

---

## 1. Formato y Especificaciones Técnicas
- **Relación de aspecto:** `9:16` (`1080x1920`) para Reels/Shorts/TikTok (basado en la referencia vertical `videoplayback.mp4`).
- **FPS:** `30 fps` (estándar fluido para cortes rápidos y mezcla con `reel.py`).
- **Duración objetivo:**
  - **Formato corto / impacto de producto:** `12s – 18s` (como `videoplayback.mp4`, `12.75s`).
  - **Formato historia / demo completa:** `30s – 40s` (como `videoplayback (1).mp4`, `39.42s`).

## 2. Gancho (Hook — primeros 1.5s a 2.5s)
- **Visual:** Apertura con alto contraste cromático o movimiento inmersivo:
  - *Estilo producto limpio (`videoplayback.mp4`):* composición simétrica o grid 2x2 con fondo sólido de alto contraste, primer cambio de acción/interacción manual a los **~2.1s**.
  - *Estilo cinematográfico (`videoplayback (1).mp4`):* plano dinámico con estelas/movimiento y tono oscuro antes de revelar el producto o mensaje principal.
- **Texto en pantalla:** Breve, en mayúsculas o frase gancho de 3–5 palabras centrada arriba/centro, sin saturar el producto.
- **Audio / SFX inicial:** Entrada limpia con música o impacto rítmico desde el frame 0.

## 3. Ritmo y Cortes
- **Duración media por plano:** **`1.3s – 1.8s`** (`1.36s` en `videoplayback (1).mp4` y `1.82s` en `videoplayback.mp4`).
- **Aceleración progresiva (clímax):**
  - Inicio más respirado (`2s+` en la apertura) y **aceleración de cortes a `0.35s – 0.9s`** hacia el tramo final/clímax (como el bloque `22.5s–32.5s` de `videoplayback (1).mp4`).
- **Movimiento y encuadre:**
  - Alternar plano general limpio del equipo/producto con **punch-in / zoom cercano** en el detalle de uso (como la mano interactuando con el producto en `videoplayback.mp4`).
- **Transiciones:** Cortes secos en momentos de alto movimiento (`corte`) y micro-fundidos de 4 frames solo en uniones suaves (`fundido`, ya soportado en `scripts/reel.py`).

## 4. Subtítulos y Gráfica (Whisper + `scripts/grafica.py` / HyperFrames)
- **Estilo:** Rótulos limpios y de alto contraste sobre fondo oscuro o semitransparente; en referencias de producto puro no se recarga la pantalla con bloques largos.
- **Tipografía:** Sans-serif geométrica/bold (`Inter` / `Montserrat` / `Outfit`), legible en móvil, 2–5 palabras por golpe.
- **Posición segura:** Zona central-baja (por encima de la UI de Reels/Shorts) o tercio superior cuando el producto ocupa el centro.

## 5. Voz (Edge-TTS / Grabación) y Mezcla de Audio
- **Volumen objetivo:** Las referencias oscilan entre **`-8.6 LUFS`** (impacto comercial corto) y **`-12.8 LUFS`** (pieza larga). Para Reels con voz clara + música en `reel.py`, mantener mezcla final alrededor de **`-14` a `-16 LUFS`** con pico bajo `-1.0 dBTP`.
- **Dinámica:** Dejar que la música empuje el ritmo de los cortes y aplicar *ducking* suave cuando entra la locución.

## 6. Identidad Visual y Paleta de Color
- **Paleta base extraída de tus referencias:**
  - **Modo Estudio / Contraste Producto (`videoplayback.mp4`):** Negro mate `#101010` / `#303030` + Acento Amarillo vibrante `#F0D010` (`#D0B010`).
  - **Modo Cinemático / Tech (`videoplayback (1).mp4`):** Negro profundo `#101010` + Rojo carmesí oscuro `#501010` / `#301010` + Grises neutros `#707070`.
- **Regla de oro:** Mantener fondos limpios y alto contraste entre sujeto/producto y fondo para que cada corte se lea al instante en pantalla pequeña.
