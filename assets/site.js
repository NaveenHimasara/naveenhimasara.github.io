(() => {
  "use strict";
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // reveal on scroll (+ count-up for numbers inside)
  const countUp = (el) => {
    const raw = el.dataset.count || el.textContent;
    const m = raw.match(/^([^\d]*)([\d,.]+)(.*)$/);
    if (!m || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const target = parseFloat(m[2].replace(/,/g, ""));
    if (!isFinite(target)) return;
    const dec = (m[2].split(".")[1] || "").length, comma = m[2].includes(",");
    const t0 = performance.now(), dur = 1300;
    const step = (t) => {
      const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      let v = (target * e).toFixed(dec);
      if (comma) v = Number(v).toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
      el.textContent = m[1] + v + m[3];
      if (k < 1) requestAnimationFrame(step); else el.textContent = raw;
    };
    requestAnimationFrame(step);
  };
  const io = new IntersectionObserver((ents) => {
    ents.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add("in");
      $$("[data-count]", en.target).forEach(countUp);
      io.unobserve(en.target);
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
  $$(".reveal").forEach((el, i) => {
    if (el.classList.contains("card") || el.classList.contains("g-item")) el.style.setProperty("--d", (i % 3) * 0.08 + "s");
    io.observe(el);
  });

  // home showcase slider: one slide per project, images load when needed
  const slides = $$(".showcase .slide");
  if (slides.length > 1) {
    let i = 0, timer;
    const cnt = document.querySelector(".showcase .sc-count b"), bar = document.querySelector(".showcase .sc-progress i");
    const load = (n) => { const im = slides[n] && slides[n].querySelector("img[data-src]"); if (im) { im.src = im.dataset.src; im.removeAttribute("data-src"); } };
    const show = (n) => {
      slides[i].classList.remove("on");
      i = (n + slides.length) % slides.length;
      load(i); load((i + 1) % slides.length);
      slides[i].classList.add("on");
      if (cnt) cnt.textContent = i + 1;
      if (bar) bar.style.width = ((i + 1) / slides.length * 100) + "%";
    };
    const restart = () => { clearInterval(timer); timer = setInterval(() => show(i + 1), 3600); };
    const prev = document.querySelector(".showcase .sc-prev"), next = document.querySelector(".showcase .sc-next");
    prev && prev.addEventListener("click", (ev) => { ev.preventDefault(); show(i - 1); restart(); });
    next && next.addEventListener("click", (ev) => { ev.preventDefault(); show(i + 1); restart(); });
    show(0); restart();
  }

  // project filter + search
  const chips = $$(".chip"), cards = $$(".card"), search = document.querySelector(".search"), empty = document.querySelector(".empty");
  let cat = "all";
  const apply = () => {
    const q = (search && search.value || "").trim().toLowerCase();
    let shown = 0;
    cards.forEach((c) => {
      const ok = (cat === "all" || c.dataset.cat === cat) && (!q || c.dataset.text.includes(q));
      c.classList.toggle("hide", !ok);
      if (ok) { shown++; c.classList.add("in"); }
    });
    if (empty) empty.hidden = shown > 0;
  };
  chips.forEach((ch) => ch.addEventListener("click", () => {
    chips.forEach((x) => x.classList.toggle("on", x === ch));
    cat = ch.dataset.f; apply();
  }));
  search && search.addEventListener("input", apply);
  const pick = (f) => { const ch = chips.find((x) => x.dataset.f === f); if (ch) { ch.click(); const g = document.getElementById("projects"); g && g.scrollIntoView({ behavior: "smooth" }); } };
  const GOTO = chips.map((x) => x.dataset.f).filter((f) => f !== "all");
  document.querySelectorAll("[data-goto]").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); pick(a.dataset.goto); history.replaceState(null, "", "#" + a.dataset.goto); }));
  const fromHash = () => { const h = location.hash.slice(1); if (GOTO.includes(h)) pick(h); };
  if (GOTO.includes(location.hash.slice(1))) setTimeout(fromHash, 60);
  window.addEventListener("hashchange", fromHash);

  // question nav highlight
  const qlinks = $$(".qnav a");
  if (qlinks.length) {
    const map = new Map(qlinks.map((a) => [a.getAttribute("href").slice(1), a]));
    const qio = new IntersectionObserver((ents) => {
      ents.forEach((en) => {
        if (!en.isIntersecting) return;
        qlinks.forEach((a) => a.classList.remove("on"));
        const a = map.get(en.target.id);
        if (a) { a.classList.add("on"); a.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" }); }
      });
    }, { rootMargin: "-35% 0px -55% 0px" });
    $$(".qa").forEach((s) => qio.observe(s));
  }

  // lightbox
  const lb = document.getElementById("lightbox");
  const items = $$(".zoom");
  if (lb && items.length) {
    const img = lb.querySelector("img"), cap = lb.querySelector("figcaption");
    const list = items.filter((el, i, a) => a.findIndex((x) => x.dataset.src === el.dataset.src) === i);
    let k = 0;
    const open = (n) => { k = (n + list.length) % list.length; img.src = list[k].dataset.src; cap.textContent = list[k].dataset.cap || ""; lb.hidden = false; document.body.style.overflow = "hidden"; };
    const close = () => { lb.hidden = true; document.body.style.overflow = ""; };
    items.forEach((el) => el.addEventListener("click", () => open(list.findIndex((x) => x.dataset.src === el.dataset.src))));
    lb.querySelector(".lb-close").onclick = close;
    lb.querySelector(".lb-prev").onclick = (e) => { e.stopPropagation(); open(k - 1); };
    lb.querySelector(".lb-next").onclick = (e) => { e.stopPropagation(); open(k + 1); };
    lb.addEventListener("click", (e) => { if (e.target === lb) close(); });
    document.addEventListener("keydown", (e) => {
      if (lb.hidden) return;
      if (e.key === "Escape") close(); else if (e.key === "ArrowLeft") open(k - 1); else if (e.key === "ArrowRight") open(k + 1);
    });
  }

  // only one video plays at a time
  $$("video").forEach((v) => v.addEventListener("play", () => $$("video").forEach((o) => o !== v && o.pause())));
})();
