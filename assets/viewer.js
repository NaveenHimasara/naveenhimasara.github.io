/* View-only drawing viewer.
   Each sheet file is stored with its blocks shuffled; this script puts them back together on a canvas.
   Saving, printing and right-click are turned off, and the sheet blurs when the window loses focus.
   (A browser page cannot fully stop screenshots; these steps make copying harder.) */
(() => {
  const D = window.DRAW;
  if (!D) return;
  const viewer = document.getElementById("viewer");
  const stage = viewer.querySelector(".vstage");
  const cv = stage.querySelector("canvas");
  const ctx = cv.getContext("2d");
  const label = viewer.querySelector(".vlabel");
  const loading = stage.querySelector(".vload");
  const shield = stage.querySelector(".vshield");
  const strip = viewer.querySelector(".vthumbs");
  const thumbs = [...strip.querySelectorAll("button")];
  const N = D.sheets.length;
  const cache = {};
  let cur = 0, img = null, z = 1, fit = 1, ox = 0, oy = 0;

  function unscramble(s, im) {
    const c = document.createElement("canvas");
    c.width = s.w; c.height = s.h;
    const g = c.getContext("2d");
    g.fillStyle = "#fff"; g.fillRect(0, 0, s.w, s.h);
    s.perm.forEach((src, j) => {
      g.drawImage(im, (j % s.gx) * s.bw, Math.floor(j / s.gx) * s.bh, s.bw, s.bh,
                  (src % s.gx) * s.bw, Math.floor(src / s.gx) * s.bh, s.bw, s.bh);
    });
    return c;
  }
  function get(i) {
    if (!cache[i]) {
      const s = D.sheets[i];
      cache[i] = new Promise((res, rej) => {
        const im = new Image();
        im.onload = () => res(unscramble(s, im));
        im.onerror = () => { delete cache[i]; rej(new Error("load")); };
        im.src = D.base + s.f;
      });
    }
    return cache[i];
  }
  function size() {
    const r = stage.getBoundingClientRect(), d = window.devicePixelRatio || 1;
    cv.width = Math.max(1, Math.round(r.width * d));
    cv.height = Math.max(1, Math.round(r.height * d));
  }
  function clamp() {
    const w = img.width * z, h = img.height * z;
    ox = w <= cv.width ? (cv.width - w) / 2 : Math.min(0, Math.max(cv.width - w, ox));
    oy = h <= cv.height ? (cv.height - h) / 2 : Math.min(0, Math.max(cv.height - h, oy));
  }
  function draw() {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = "#e9edf5";
    ctx.fillRect(0, 0, cv.width, cv.height);
    if (!img) return;
    clamp();
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(img, ox, oy, img.width * z, img.height * z);
  }
  function fitView() {
    if (!img) return;
    fit = Math.min(cv.width / img.width, cv.height / img.height) * 0.98;
    z = fit; ox = oy = 0; draw();
  }
  function zoomAt(f, px, py) {
    if (!img) return;
    const nz = Math.min(fit * 10, Math.max(fit, z * f)), k = nz / z;
    ox = px - (px - ox) * k; oy = py - (py - oy) * k; z = nz; draw();
  }
  const centre = () => [cv.width / 2, cv.height / 2];
  function pt(e) {
    const r = cv.getBoundingClientRect(), d = cv.width / r.width;
    return [(e.clientX - r.left) * d, (e.clientY - r.top) * d];
  }

  async function show(i) {
    cur = (i + N) % N;
    label.textContent = `Sheet ${cur + 1} / ${N}`;
    thumbs.forEach((t, k) => t.classList.toggle("on", k === cur));
    const t = thumbs[cur];
    if (t) strip.scrollTo({ left: t.offsetLeft - strip.clientWidth / 2 + t.clientWidth / 2, behavior: "smooth" });
    loading.hidden = false;
    const want = cur;
    try {
      const c = await get(cur);
      if (want !== cur) return;
      img = c; loading.hidden = true; fitView();
      get((cur + 1) % N).catch(() => {});
    } catch (_) {
      if (want === cur) loading.textContent = "Could not load this sheet. Check the connection and try again.";
    }
  }

  // controls
  viewer.querySelector(".vtools").addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    const a = b.dataset.a;
    if (a === "prev") show(cur - 1);
    else if (a === "next") show(cur + 1);
    else if (a === "in") zoomAt(1.4, ...centre());
    else if (a === "out") zoomAt(1 / 1.4, ...centre());
    else if (a === "fit") fitView();
    else if (a === "full") {
      if (document.fullscreenElement) document.exitFullscreen();
      else if (viewer.requestFullscreen) viewer.requestFullscreen();
      else viewer.classList.toggle("vfull");
    }
  });
  thumbs.forEach((t, k) => t.addEventListener("click", () => show(k)));

  // drag, pinch, wheel
  const ptrs = new Map();
  let pinch = 0;
  cv.addEventListener("pointerdown", (e) => { cv.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, pt(e)); pinch = 0; });
  cv.addEventListener("pointermove", (e) => {
    if (!ptrs.has(e.pointerId) || !img) return;
    const p = pt(e), old = ptrs.get(e.pointerId);
    ptrs.set(e.pointerId, p);
    if (ptrs.size === 1) { ox += p[0] - old[0]; oy += p[1] - old[1]; draw(); }
    else if (ptrs.size === 2) {
      const [a, b] = [...ptrs.values()];
      const dist = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (pinch) zoomAt(dist / pinch, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      pinch = dist;
    }
  });
  const up = (e) => { ptrs.delete(e.pointerId); pinch = 0; };
  cv.addEventListener("pointerup", up);
  cv.addEventListener("pointercancel", up);
  cv.addEventListener("wheel", (e) => { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.18 : 1 / 1.18, ...pt(e)); }, { passive: false });
  cv.addEventListener("dblclick", (e) => { if (z > fit * 1.05) fitView(); else zoomAt(3, ...pt(e)); });

  new ResizeObserver(() => { size(); fitView(); }).observe(stage);
  document.addEventListener("fullscreenchange", () => { size(); fitView(); });

  // view-only protection
  const guard = () => stage.classList.add("guard");
  const unguard = () => stage.classList.remove("guard");
  shield.addEventListener("click", unguard);
  window.addEventListener("blur", guard);
  document.addEventListener("visibilitychange", () => { if (document.hidden) guard(); });
  document.addEventListener("contextmenu", (e) => e.preventDefault());
  document.addEventListener("dragstart", (e) => e.preventDefault());
  document.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase(), mod = e.ctrlKey || e.metaKey;
    if ((mod && ["s", "p", "u"].includes(k)) || e.key === "F12" || (mod && e.shiftKey && ["i", "j", "c", "s"].includes(k))) {
      e.preventDefault(); return;
    }
    if (e.target.closest("input, textarea")) return;
    if (e.key === "ArrowRight" || e.key === "PageDown") show(cur + 1);
    else if (e.key === "ArrowLeft" || e.key === "PageUp") show(cur - 1);
    else if (e.key === "+" || e.key === "=") zoomAt(1.4, ...centre());
    else if (e.key === "-") zoomAt(1 / 1.4, ...centre());
    else if (e.key === "0") fitView();
  });
  document.addEventListener("keyup", (e) => {
    if (e.key === "PrintScreen") {
      guard();
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText("").catch(() => {});
    }
  });
  window.addEventListener("beforeprint", guard);

  size();
  show(0);
})();
