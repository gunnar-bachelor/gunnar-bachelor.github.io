// Parallax — small progressive enhancements; the site works without JS.
(() => {
  // ---- filter by type
  const chips = document.querySelectorAll("[data-filter]");
  chips.forEach(c => c.addEventListener("click", () => {
    chips.forEach(x => x.setAttribute("aria-pressed", x === c));
    document.querySelectorAll("main > .grid .tile").forEach(t => {
      t.hidden = c.dataset.filter !== "all" && t.dataset.kind !== c.dataset.filter;
    });
  }));

  // ---- tiles: play a muted preview on hover when the post has a cover video
  document.querySelectorAll(".tile").forEach(t => {
    const v = t.querySelector(".tile-preview");
    if (!v) return;
    t.addEventListener("mouseenter", () => {
      if (!v.src) v.src = v.dataset.src;
      v.play().then(() => t.classList.add("playing")).catch(() => {});
    });
    t.addEventListener("mouseleave", () => { v.pause(); t.classList.remove("playing"); });
  });

  // ---- pause autoplaying loops when off-screen
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) e.target.play().catch(() => {}); else e.target.pause();
    }), { threshold: 0.1 });
    document.querySelectorAll("video[autoplay]").forEach(v => io.observe(v));
  }

  // ---- before/after slider
  document.querySelectorAll(".compare").forEach(c => {
    const input = c.querySelector("input");
    input.addEventListener("input", () => c.style.setProperty("--pos", input.value + "%"));
  });

  // ---- lightbox
  const dlg = document.querySelector("dialog.lightbox");
  const imgs = [...document.querySelectorAll(".post-cover img[data-zoom], .prose img[data-zoom]")];
  if (!dlg || !imgs.length) return;
  const big = dlg.querySelector("img"), cap = dlg.querySelector("figcaption");
  let idx = 0;
  const show = i => {
    idx = (i + imgs.length) % imgs.length;
    const src = imgs[idx];
    big.src = src.currentSrc || src.src;
    big.alt = src.alt;
    cap.textContent = `${idx + 1} / ${imgs.length}  ${src.closest("figure")?.querySelector("figcaption")?.textContent || src.alt || ""}`;
  };
  imgs.forEach((im, i) => im.addEventListener("click", () => { show(i); dlg.showModal(); }));
  dlg.querySelector(".lb-close").onclick = () => dlg.close();
  dlg.querySelector(".lb-prev").onclick = e => { e.stopPropagation(); show(idx - 1); };
  dlg.querySelector(".lb-next").onclick = e => { e.stopPropagation(); show(idx + 1); };
  dlg.addEventListener("click", e => { if (e.target === dlg || e.target.tagName === "FIGURE") dlg.close(); });
  dlg.addEventListener("keydown", e => {
    if (e.key === "ArrowLeft") show(idx - 1);
    if (e.key === "ArrowRight") show(idx + 1);
  });
})();
