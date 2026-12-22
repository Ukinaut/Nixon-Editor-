r"""Genera plantillas HyperFrames (A: Grid Amarillo, B: Trailer Carmesí, C: Cinético)
con subtítulos karaoke palabra por palabra a partir de cualquier PROYECTOS/<nombre>/reel.json.

Uso:
  .venv\Scripts\python.exe -X utf8 scripts\hf_builder.py mi-reel --estilo A --render
"""

from pathlib import Path
import argparse
import json
import shutil
import subprocess as sp
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor import ROOT, ff, read
from planos import source
from sonido import mix


def cortar_vertical(destino: Path, src_key: str, inicio: float, dur: float) -> None:
    if destino.exists():
        return
    src = source(src_key)
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
    if src.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        ff("-loop", 1, "-t", dur, "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", destino)
    else:
        ff("-ss", inicio, "-t", dur, "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", destino)


def agrupar_palabras(words: list[dict], max_palabras: int = 4) -> list[list[dict]]:
    grupos = []
    actual = []
    for w in words:
        texto = w["word"].strip()
        if not texto:
            continue
        actual.append({"w": texto, "s": round(w["start"], 2), "e": round(w["end"], 2)})
        termina_frase = texto.endswith((".", "!", "?", ","))
        if len(actual) >= max_palabras or termina_frase:
            grupos.append(actual)
            actual = []
    if actual:
        grupos.append(actual)
    return grupos


def escribir_timeline_js(dest: Path, total_dur: float, groups: list[list[dict]]) -> None:
    groups_json = json.dumps(groups, ensure_ascii=False)
    js = f"""/* Timeline GSAP + Karaoke generado automáticamente por hf_builder.py */
(function () {{
  const TOTAL = {total_dur:.2f};
  const tl = gsap.timeline({{ paused: true }});
  const timed = document.querySelectorAll("[data-start][data-duration]");

  timed.forEach((el, idx) => {{
    if (!el.id) el.id = "el-" + idx;
    if (el.tagName === "AUDIO") return;
    const start = parseFloat(el.getAttribute("data-start")) || 0;
    const dur = parseFloat(el.getAttribute("data-duration")) || 1;
    const end = start + dur;

    if (start > 0) {{
      gsap.set(el, {{ autoAlpha: 0 }});
      tl.set(el, {{ autoAlpha: 1 }}, start);
    }} else {{
      gsap.set(el, {{ autoAlpha: 1 }});
    }}
    if (end < TOTAL) tl.set(el, {{ autoAlpha: 0 }}, end);

    if (el.classList.contains("punch") || el.classList.contains("ken")) {{
      tl.fromTo(el, {{ scale: 1.08 }}, {{ scale: 1.0, duration: dur, ease: "power2.out" }}, start);
    }} else if (el.classList.contains("zoom")) {{
      tl.fromTo(el, {{ scale: 1.0 }}, {{ scale: 1.08, duration: dur, ease: "power1.out" }}, start);
    }} else if (el.classList.contains("flash")) {{
      tl.fromTo(el, {{ opacity: 0.85 }}, {{ opacity: 0, duration: dur, ease: "power2.out" }}, start);
    }}
  }});

  const stage = document.getElementById("karaoke-stage");
  if (stage) {{
    const accent = stage.getAttribute("data-accent") || "#F0D010";
    const groups = {groups_json};
    groups.forEach((grp, gi) => {{
      const box = document.createElement("div");
      box.className = "k-group";
      box.id = "k-grp-" + gi;
      const gStart = grp[0].s;
      const gEnd = grp[grp.length - 1].e + 0.12;
      gsap.set(box, {{ autoAlpha: 0, y: 16 }});
      tl.to(box, {{ autoAlpha: 1, y: 0, duration: 0.12, ease: "power2.out" }}, gStart);
      tl.to(box, {{ autoAlpha: 0, duration: 0.1, ease: "power1.in" }}, gEnd);
      grp.forEach((item, wi) => {{
        const span = document.createElement("span");
        span.className = "kw";
        span.id = `kw-${{gi}}-${{wi}}`;
        span.textContent = item.w;
        box.appendChild(span);
        gsap.set(span, {{ color: "rgba(255,255,255,0.68)", scale: 1 }});
        tl.to(span, {{ color: accent, scale: 1.12, duration: 0.06, ease: "power2.out" }}, item.s);
        tl.to(span, {{ color: "#FFFFFF", scale: 1, duration: 0.08, ease: "power1.out" }}, item.e);
      }});
      stage.appendChild(box);
    }});
  }}

  tl.set({{}}, {{}}, TOTAL);
  window.__timelines = window.__timelines || {{}};
  window.__timelines["root"] = tl;
}})();
"""
    dest.write_text(js, encoding="utf-8")


def construir_html(estilo: str, cfg: dict, clips: list[tuple[str, float, float]]) -> str:
    total = round(sum(c[2] for c in clips), 2)
    hook_txt = next(iter(cfg.get("variantes", {}).values()), cfg.get("nombre", "AITUE")).replace("\n", "<br>")
    marca = cfg.get("marca", "AITUE")
    producto = cfg.get("producto", "PRO MAGNÉTICO")
    tel = cfg.get("telefono", "+34 638 09 37 64")
    web = cfg.get("web", "shop.es.aitue.net")
    first_dur = clips[0][2]
    last_start = clips[-1][1]
    last_dur = clips[-1][2]

    if estilo == "A":
        c0 = clips[0][0]
        c1 = clips[min(1, len(clips) - 1)][0]
        c2 = clips[min(2, len(clips) - 1)][0]
        c3 = clips[min(3, len(clips) - 1)][0]
        v_tags = [
            f'<video id="g-1" class="g1" src="./clips/{c0}" data-start="0" data-duration="{first_dur}" muted></video>',
            f'<video id="g-2" class="g2" src="./clips/{c1}" data-start="0" data-duration="{first_dur}" muted></video>',
            f'<video id="g-3" class="g3" src="./clips/{c2}" data-start="0" data-duration="{first_dur}" muted></video>',
            f'<video id="g-4" class="g4" src="./clips/{c3}" data-start="0" data-duration="{first_dur}" muted></video>',
            f'<div id="hook-badge" class="hook-badge" data-start="0" data-duration="{first_dur}"><span class="hook-sub">{marca} {producto}</span>{hook_txt}</div>',
        ]
        for i, (fn, st, du) in enumerate(clips[1:], start=2):
            cls = "clip" if i == len(clips) else "clip punch"
            v_tags.append(f'<video id="v-{i:02d}" class="{cls}" src="./clips/{fn}" data-start="{st}" data-duration="{du}" muted></video>')
        css_extra = """
    .g1 { position: absolute; left: 14px; top: 14px; width: 519px; height: 939px; object-fit: cover; border-radius: 18px; border: 4px solid #F0D010; }
    .g2 { position: absolute; left: 547px; top: 14px; width: 519px; height: 939px; object-fit: cover; border-radius: 18px; border: 4px solid #303030; }
    .g3 { position: absolute; left: 14px; top: 967px; width: 519px; height: 939px; object-fit: cover; border-radius: 18px; border: 4px solid #303030; }
    .g4 { position: absolute; left: 547px; top: 967px; width: 519px; height: 939px; object-fit: cover; border-radius: 18px; border: 4px solid #F0D010; }
    .hook-badge { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); background: #F0D010; color: #101010; padding: 28px 46px; border-radius: 20px; font-size: 62px; font-weight: 900; text-align: center; line-height: 1.06; box-shadow: 0 24px 60px rgba(0,0,0,0.65); z-index: 20; max-width: 920px; }
    .hook-sub { display: block; font-size: 26px; font-weight: 800; letter-spacing: 3px; margin-bottom: 10px; opacity: 0.85; }
    .karaoke-stage { position: absolute; left: 56px; right: 56px; bottom: 280px; height: 140px; display: flex; align-items: center; justify-content: center; z-index: 30; pointer-events: none; }
    .k-group { position: absolute; display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 14px; background: rgba(16,16,16,0.84); padding: 16px 30px; border-radius: 18px; border-left: 8px solid #F0D010; box-shadow: 0 12px 32px rgba(0,0,0,0.55); }
    .kw { display: inline-block; font-size: 54px; font-weight: 900; line-height: 1.15; }
    .outro { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(16,16,16,0.15) 0%, rgba(16,16,16,0.75) 55%, #101010 100%); display: flex; flex-direction: column; justify-content: flex-end; padding: 90px 76px 210px; z-index: 30; }
    .outro-tag { display: inline-block; align-self: flex-start; background: #F0D010; color: #101010; font-size: 28px; font-weight: 900; letter-spacing: 3px; padding: 10px 22px; border-radius: 10px; margin-bottom: 24px; }
    .outro-title { color: #FFFFFF; font-size: 74px; font-weight: 900; line-height: 1.05; margin-bottom: 26px; }
    .outro-cta { color: #F0D010; font-size: 40px; font-weight: 800; margin-bottom: 14px; }
    .outro-meta { color: #D4D4D8; font-size: 30px; font-weight: 600; }"""
        accent = "#F0D010"
        outro_html = f'<div id="outro" class="outro" data-start="{last_start}" data-duration="{last_dur}"><div class="outro-tag">{marca} · {producto}</div><div class="outro-title">¿Encaja en tu vehículo?</div><div class="outro-cta">WhatsApp · {tel}</div><div class="outro-meta">{web}</div></div>'
    elif estilo == "B":
        v_tags = [
            f'<video id="v-01" class="clip zoom" src="./clips/{clips[0][0]}" data-start="0" data-duration="{first_dur}" muted></video>',
            f'<div id="beams" class="crimson-beams" data-start="0" data-duration="{first_dur}"></div>',
            f'<div id="hook" class="trailer-hook" data-start="0" data-duration="{first_dur}"><div class="trailer-kicker">{marca} · {producto}</div><div class="trailer-title">{hook_txt}</div></div>',
        ]
        for i, (fn, st, du) in enumerate(clips[1:], start=2):
            cls = "clip" if i == len(clips) else "clip zoom"
            v_tags.append(f'<video id="v-{i:02d}" class="{cls}" src="./clips/{fn}" data-start="{st}" data-duration="{du}" muted></video>')
            if i < len(clips):
                v_tags.append(f'<div id="fl-{i}" class="flash" data-start="{st}" data-duration="0.16"></div>')
        v_tags.append(f'<div id="vignette" class="vignette" data-start="0" data-duration="{total}"></div>')
        css_extra = """
    .clip { filter: contrast(1.08) saturate(1.06); }
    .vignette { position: absolute; inset: 0; background: radial-gradient(circle at center, transparent 45%, rgba(16,16,16,0.78) 100%); pointer-events: none; z-index: 10; }
    .crimson-beams { position: absolute; inset: -120px; background: repeating-conic-gradient(from 0deg at 50% 50%, rgba(225,29,72,0.28) 0deg 6deg, transparent 6deg 18deg); mix-blend-mode: screen; z-index: 15; }
    .flash { position: absolute; inset: 0; background: radial-gradient(circle, rgba(255,255,255,0.9), rgba(225,29,72,0.5)); z-index: 25; pointer-events: none; }
    .trailer-hook { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; z-index: 22; padding: 80px; background: rgba(16,16,16,0.35); }
    .trailer-kicker { color: #F43F5E; font-size: 32px; font-weight: 900; letter-spacing: 6px; margin-bottom: 18px; }
    .trailer-title { color: #FFFFFF; font-size: 80px; font-weight: 900; line-height: 1.04; text-transform: uppercase; text-shadow: 0 10px 40px rgba(225,29,72,0.65); }
    .karaoke-stage { position: absolute; left: 56px; right: 56px; bottom: 290px; height: 140px; display: flex; align-items: center; justify-content: center; z-index: 30; pointer-events: none; }
    .k-group { position: absolute; display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 14px; padding: 10px 22px; }
    .kw { display: inline-block; font-size: 56px; font-weight: 900; line-height: 1.15; text-transform: uppercase; text-shadow: 0 6px 24px rgba(0,0,0,0.95), 0 0 18px rgba(225,29,72,0.55); }
    .outro { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(16,16,16,0.2) 0%, rgba(80,16,16,0.72) 60%, #101010 100%); display: flex; flex-direction: column; justify-content: flex-end; padding: 90px 76px 210px; z-index: 30; }
    .outro-badge { color: #FB7185; font-size: 30px; font-weight: 900; letter-spacing: 5px; margin-bottom: 18px; }
    .outro-h { color: #FFFFFF; font-size: 74px; font-weight: 900; line-height: 1.05; margin-bottom: 24px; }
    .outro-cta { color: #FFFFFF; background: #E11D48; align-self: flex-start; padding: 18px 34px; border-radius: 14px; font-size: 36px; font-weight: 900; margin-bottom: 16px; }
    .outro-sub { color: #E4E4E7; font-size: 28px; font-weight: 600; }"""
        accent = "#FB7185"
        outro_html = f'<div id="outro" class="outro" data-start="{last_start}" data-duration="{last_dur}"><div class="outro-badge">{marca} · {producto}</div><div class="outro-h">¿Encaja en tu vehículo?</div><div class="outro-cta">WhatsApp · {tel}</div><div class="outro-sub">{web}</div></div>'
    else:
        v_tags = [
            f'<video id="v-01" class="clip ken" src="./clips/{clips[0][0]}" data-start="0" data-duration="{first_dur}" muted></video>',
            f'<div id="top-pill" class="top-pill" data-start="0" data-duration="{last_start}">{marca} · {producto}</div>',
            f'<div id="hook-center" class="hook-center" data-start="0" data-duration="{first_dur}"><h1>{hook_txt}</h1></div>',
        ]
        for i, (fn, st, du) in enumerate(clips[1:], start=2):
            cls = "clip" if i == len(clips) else "clip ken"
            v_tags.append(f'<video id="v-{i:02d}" class="{cls}" src="./clips/{fn}" data-start="{st}" data-duration="{du}" muted></video>')
        css_extra = """
    .top-pill { position: absolute; top: 120px; left: 72px; background: #101010; color: #F0D010; border: 3px solid #F0D010; padding: 12px 26px; border-radius: 999px; font-size: 26px; font-weight: 900; letter-spacing: 3px; z-index: 30; }
    .hook-center { position: absolute; left: 72px; right: 72px; bottom: 330px; z-index: 30; }
    .hook-center h1 { font-size: 74px; font-weight: 900; line-height: 1.06; color: #FFFFFF; text-shadow: 0 10px 30px rgba(0,0,0,0.9); }
    .karaoke-stage { position: absolute; left: 56px; right: 56px; bottom: 280px; height: 140px; display: flex; align-items: center; justify-content: center; z-index: 30; pointer-events: none; }
    .k-group { position: absolute; display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 14px; background: rgba(16,16,16,0.68); padding: 14px 28px; border-radius: 18px; }
    .kw { display: inline-block; font-size: 58px; font-weight: 900; line-height: 1.15; text-shadow: 0 6px 22px rgba(0,0,0,0.95); }
    .outro-glass { position: absolute; left: 64px; right: 64px; bottom: 220px; background: rgba(16,16,16,0.88); border: 3px solid rgba(240,208,16,0.75); border-radius: 28px; padding: 48px; z-index: 30; }
    .outro-glass h2 { color: #FFFFFF; font-size: 62px; font-weight: 900; line-height: 1.08; margin-bottom: 20px; }
    .outro-glass p { color: #F0D010; font-size: 36px; font-weight: 800; margin-bottom: 10px; }
    .outro-glass small { color: #D4D4D8; font-size: 26px; font-weight: 600; }"""
        accent = "#F0D010"
        outro_html = f'<div id="outro-glass" class="outro-glass" data-start="{last_start}" data-duration="{last_dur}"><h2>¿Encaja en tu vehículo?</h2><p>WhatsApp · {tel}</p><small>{web} · {marca}</small></div>'

    body_media = "\n    ".join(v_tags)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #101010; font-family: 'Segoe UI', Arial, sans-serif; }}
    .comp {{ position: relative; width: 1080px; height: 1920px; background: #101010; overflow: hidden; }}
    .clip {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; display: block; }}
{css_extra}
  </style>
</head>
<body>
  <div class="comp" data-composition-id="root" data-width="1080" data-height="1920" data-fps="30" data-start="0" data-duration="{total}">
    <audio id="main-audio" src="./audio.mp3" data-start="0" data-duration="{total}"></audio>
    {body_media}
    <div id="karaoke-stage" class="karaoke-stage" data-accent="{accent}"></div>
    {outro_html}
  </div>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
  <script src="./timeline.js"></script>
</body>
</html>
"""


def build_project(nombre: str, estilos: list[str], render: bool) -> None:
    proj = ROOT / "PROYECTOS" / nombre
    cfg = read(proj / "reel.json")
    clips_dir = proj / "clips"
    clips_dir.mkdir(exist_ok=True)

    clips = []
    t = 0.0
    for idx, (src_key, inicio, dur, _zoom) in enumerate(cfg["planos"], start=1):
        fn = f"c{idx:02d}.mp4"
        cortar_vertical(clips_dir / fn, src_key, inicio, dur)
        clips.append((fn, round(t, 2), round(dur, 2)))
        t += dur

    wav_out = proj / "audio.wav"
    mp3_out = proj / "audio.mp3"
    mix(cfg, wav_out)
    ff("-i", wav_out, "-c:a", "libmp3lame", "-b:a", "192k", mp3_out)

    sp.run([sys.executable, str(ROOT / "scripts" / "transcribir.py"), str(mp3_out), "--idioma", "es", "--modelo", "small"], check=True)
    words = read(proj / "audio.whisper.json").get("words", [])
    groups = agrupar_palabras(words)
    total = round(sum(c[2] for c in clips), 2)
    escribir_timeline_js(proj / "timeline.js", total, groups)

    for est in estilos:
        (proj / f"{est}.html").write_text(construir_html(est, cfg, clips), encoding="utf-8")

    if render:
        hf_cmd = ROOT / "node_modules" / ".bin" / "hyperframes.cmd"
        out_dir = ROOT / "EXPORTACION" / nombre
        out_dir.mkdir(parents=True, exist_ok=True)
        for est in estilos:
            out_mp4 = out_dir / f"{nombre} - {est}.mp4"
            sp.run([str(hf_cmd), "render", str(proj), "-c", f"{est}.html", "--low-memory-mode", "-o", str(out_mp4)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Construye plantillas HyperFrames con karaoke desde reel.json")
    parser.add_argument("proyecto", help="Nombre de la carpeta en PROYECTOS/")
    parser.add_argument("--estilo", default="A,B,C", help="Estilos a generar: A, B, C o A,B,C")
    parser.add_argument("--render", action="store_true", help="Renderiza los MP4 con HyperFrames")
    args = parser.parse_args()
    estilos = [e.strip().upper() for e in args.estilo.split(",") if e.strip().upper() in {"A", "B", "C"}]
    build_project(args.proyecto, estilos, args.render)


if __name__ == "__main__":
    main()
