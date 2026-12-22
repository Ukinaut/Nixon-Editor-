/* Timeline GSAP + Karaoke generado automáticamente por hf_builder.py */
(function () {
  const TOTAL = 16.60;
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
    const groups = [[{"w": "Pasele", "s": 3.06, "e": 3.72}, {"w": "instalar", "s": 3.72, "e": 4.0}, {"w": "totalmente", "s": 4.0, "e": 4.84}, {"w": "al", "s": 4.84, "e": 5.46}], [{"w": "Starling,", "s": 5.46, "e": 6.08}], [{"w": "porque", "s": 6.22, "e": 6.78}, {"w": "su", "s": 6.78, "e": 6.96}, {"w": "peso", "s": 6.96, "e": 7.14}, {"w": "total", "s": 7.14, "e": 7.48}], [{"w": "no", "s": 7.48, "e": 8.04}, {"w": "supera", "s": 8.04, "e": 8.52}, {"w": "los", "s": 8.52, "e": 8.66}, {"w": "tres", "s": 8.66, "e": 8.82}], [{"w": "kilos", "s": 8.82, "e": 9.12}, {"w": "con", "s": 9.12, "e": 9.46}, {"w": "equipo.", "s": 9.46, "e": 9.66}], [{"w": "¡Listo!", "s": 9.94, "e": 10.28}], [{"w": "A", "s": 10.9, "e": 11.02}, {"w": "navegar.", "s": 11.02, "e": 11.36}]];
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
