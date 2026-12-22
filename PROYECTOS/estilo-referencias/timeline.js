/* Registra window.__timelines["root"] con GSAP para clips, animaciones y subtítulos karaoke palabra por palabra. */
(function () {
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

    if (end < 30) {
      tl.set(el, { autoAlpha: 0 }, end);
    }

    if (el.classList.contains("punch") || el.classList.contains("ken")) {
      tl.fromTo(el, { scale: 1.08 }, { scale: 1.0, duration: dur, ease: "power2.out" }, start);
    } else if (el.classList.contains("zoom")) {
      tl.fromTo(el, { scale: 1.0 }, { scale: 1.08, duration: dur, ease: "power1.out" }, start);
    } else if (el.classList.contains("flash")) {
      tl.fromTo(el, { opacity: 0.85 }, { opacity: 0, duration: dur, ease: "power2.out" }, start);
    }
  });

  // Subtítulos karaoke palabra por palabra (timestamps de faster-whisper sobre audio.mp3)
  const stage = document.getElementById("karaoke-stage");
  if (stage) {
    const accent = stage.getAttribute("data-accent") || "#F0D010";
    const groups = [
      [
        { w: "Creo", s: 2.0, e: 2.5 },
        { w: "que", s: 2.5, e: 2.62 },
        { w: "no.", s: 2.62, e: 2.85 }
      ],
      [
        { w: "AITUE", s: 3.28, e: 3.58 },
        { w: "es", s: 3.58, e: 3.72 },
        { w: "una", s: 3.72, e: 3.86 },
        { w: "solución", s: 3.86, e: 4.56 }
      ],
      [
        { w: "industrial", s: 4.56, e: 5.4 },
        { w: "integrada", s: 5.4, e: 6.22 }
      ],
      [
        { w: "para", s: 6.22, e: 6.82 },
        { w: "la", s: 6.82, e: 6.96 },
        { w: "conectividad", s: 6.96, e: 7.58 }
      ],
      [
        { w: "en", s: 7.58, e: 8.14 },
        { w: "movimiento.", s: 8.14, e: 8.75 }
      ],
      [
        { w: "Cuatro", s: 9.16, e: 9.5 },
        { w: "imanes", s: 9.5, e: 9.8 },
        { w: "de", s: 9.8, e: 9.96 },
        { w: "neodimio.", s: 9.96, e: 10.75 }
      ],
      [
        { w: "Alimentación", s: 15.18, e: 15.82 },
        { w: "fácil,", s: 15.82, e: 16.32 }
      ],
      [
        { w: "plug", s: 16.32, e: 16.78 },
        { w: "&", s: 16.78, e: 16.94 },
        { w: "play,", s: 16.94, e: 17.14 }
      ],
      [
        { w: "directo", s: 17.14, e: 18.08 },
        { w: "a", s: 18.08, e: 18.28 },
        { w: "12", s: 18.28, e: 18.5 },
        { w: "voltios", s: 18.5, e: 18.96 }
      ],
      [
        { w: "de", s: 18.96, e: 19.12 },
        { w: "tu", s: 19.12, e: 19.24 },
        { w: "vehículo.", s: 19.24, e: 19.7 }
      ],
      [
        { w: "Listo.", s: 21.45, e: 22.15 },
        { w: "¡A", s: 22.63, e: 22.81 },
        { w: "navegar!", s: 22.81, e: 23.4 }
      ]
    ];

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

  tl.set({}, {}, 30);
  window.__timelines = window.__timelines || {};
  window.__timelines["root"] = tl;
})();
