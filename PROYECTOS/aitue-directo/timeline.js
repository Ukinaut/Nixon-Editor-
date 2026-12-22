/* Timeline GSAP + Karaoke generado automáticamente por hf_builder.py */
(function () {
  const TOTAL = 24.30;
  const tl = gsap.timeline({ paused: true });
  const timed = document.querySelectorAll("[data-start][data-duration]");

  timed.forEach((el, idx) => {
    if (!el.id) el.id = "el-" + idx;
    if (el.tagName === "AUDIO") return;
    const start = parseFloat(el.getAttribute("data-start")) || 0;
    const dur = parseFloat(el.getAttribute("data-duration")) || 1;
    const end = start + dur;

    if (start > 0) {
      gsap.set(el, { autoAlpha: 0 });
      tl.set(el, { autoAlpha: 1 }, start);
    } else {
      gsap.set(el, { autoAlpha: 1 });
    }
    if (end < TOTAL) tl.set(el, { autoAlpha: 0 }, end);

    if (el.classList.contains("punch") || el.classList.contains("ken")) {
      tl.fromTo(el, { scale: 1.08 }, { scale: 1.0, duration: dur, ease: "power2.out" }, start);
    } else if (el.classList.contains("zoom")) {
      tl.fromTo(el, { scale: 1.0 }, { scale: 1.08, duration: dur, ease: "power1.out" }, start);
    } else if (el.classList.contains("flash")) {
      tl.fromTo(el, { opacity: 0.85 }, { opacity: 0, duration: dur, ease: "power2.out" }, start);
    }
  });

  const stage = document.getElementById("karaoke-stage");
  if (stage) {
    const accent = stage.getAttribute("data-accent") || "#F0D010";
    const groups = [[{"w": "De", "s": 2.7, "e": 3.08}, {"w": "conequividad", "s": 3.08, "e": 3.48}, {"w": "satelital", "s": 3.48, "e": 4.0}, {"w": "móvil,", "s": 4.0, "e": 4.72}], [{"w": "segura", "s": 4.86, "e": 5.3}, {"w": "y", "s": 5.3, "e": 5.38}, {"w": "confiable", "s": 5.38, "e": 5.84}, {"w": "en", "s": 5.84, "e": 6.52}], [{"w": "todo", "s": 6.52, "e": 6.82}, {"w": "España.", "s": 6.82, "e": 7.14}], [{"w": "Porque", "s": 7.48, "e": 7.96}, {"w": "su", "s": 7.96, "e": 8.12}, {"w": "fijación", "s": 8.12, "e": 8.68}, {"w": "es", "s": 8.68, "e": 9.24}], [{"w": "con", "s": 9.24, "e": 9.48}, {"w": "cuatro", "s": 9.48, "e": 9.78}, {"w": "imanes", "s": 9.78, "e": 10.14}, {"w": "de", "s": 10.14, "e": 10.28}], [{"w": "inedimio.", "s": 10.28, "e": 10.74}], [{"w": "Alimentación", "s": 10.84, "e": 11.4}, {"w": "fácil", "s": 11.4, "e": 11.9}, {"w": "plug", "s": 11.9, "e": 12.38}, {"w": "and", "s": 12.38, "e": 12.52}], [{"w": "play", "s": 12.52, "e": 12.72}, {"w": "directo", "s": 12.72, "e": 13.66}, {"w": "a", "s": 13.66, "e": 13.88}, {"w": "12", "s": 13.88, "e": 14.06}], [{"w": "voltios", "s": 14.06, "e": 14.58}, {"w": "de", "s": 14.58, "e": 14.7}, {"w": "tu", "s": 14.7, "e": 14.82}, {"w": "vehículo.", "s": 14.82, "e": 15.14}], [{"w": "Portátil,", "s": 15.26, "e": 15.88}], [{"w": "liviano,", "s": 16.12, "e": 16.46}], [{"w": "seguro,", "s": 16.72, "e": 17.16}], [{"w": "listo", "s": 17.62, "e": 18.42}, {"w": "a", "s": 18.42, "e": 18.7}, {"w": "navegar.", "s": 18.7, "e": 19.04}]];
    groups.forEach((grp, gi) => {
      const box = document.createElement("div");
      box.className = "k-group";
      box.id = "k-grp-" + gi;
      const gStart = grp[0].s;
      const gEnd = grp[grp.length - 1].e + 0.12;
      gsap.set(box, { autoAlpha: 0, y: 16 });
      tl.to(box, { autoAlpha: 1, y: 0, duration: 0.12, ease: "power2.out" }, gStart);
      tl.to(box, { autoAlpha: 0, duration: 0.1, ease: "power1.in" }, gEnd);
      grp.forEach((item, wi) => {
        const span = document.createElement("span");
        span.className = "kw";
        span.id = `kw-${gi}-${wi}`;
        span.textContent = item.w;
        box.appendChild(span);
        gsap.set(span, { color: "rgba(255,255,255,0.68)", scale: 1 });
        tl.to(span, { color: accent, scale: 1.12, duration: 0.06, ease: "power2.out" }, item.s);
        tl.to(span, { color: "#FFFFFF", scale: 1, duration: 0.08, ease: "power1.out" }, item.e);
      });
      stage.appendChild(box);
    });
  }

  tl.set({}, {}, TOTAL);
  window.__timelines = window.__timelines || {};
  window.__timelines["root"] = tl;
})();
