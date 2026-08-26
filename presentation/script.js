/**
 * Spec-Driven Development with GitHub SpecKit — presentation engine.
 *
 * Responsibilities:
 *  1. Scale the fixed 1280x720 "stage" to fit any viewport (keeps every
 *     slide's PowerPoint-accurate pixel geometry intact at any window size).
 *  2. Slide navigation (buttons, keyboard, mouse wheel, touch swipe, deep link).
 *  3. A single generic "reveal engine" driven by [data-step] attributes that
 *     powers every progressive animation in the deck: flowchart nodes/edges,
 *     table rows, column cards, agenda items, callouts, etc.
 *
 * No external libraries — vanilla DOM APIs, CSS transitions/keyframes, and
 * native SVG path drawing (stroke-dasharray/-dashoffset) do all the work.
 */
(function () {
  "use strict";

  const STAGE_W = 1280;
  const STAGE_H = 720;

  const viewport = document.getElementById("deckViewport");
  const stage = document.getElementById("stage");
  const slides = Array.from(document.querySelectorAll(".slide"));
  const total = slides.length;

  const prevBtn = document.getElementById("prevBtn");
  const nextBtn = document.getElementById("nextBtn");
  const progressFill = document.getElementById("progressFill");
  const curNumEl = document.getElementById("curNum");
  const totalNumEl = document.getElementById("totalNum");
  const kbdHint = document.getElementById("kbdHint");

  totalNumEl.textContent = String(total);

  let current = 0;
  let pendingTimeouts = [];

  /* ==========================================================================
     1. Stage scaling — letterbox the 1280x720 canvas into the real viewport
     ========================================================================== */
  function fitStage() {
    const scale = Math.min(window.innerWidth / STAGE_W, window.innerHeight / STAGE_H) * 0.96;
    stage.style.transform = `translate(-50%, -50%) scale(${scale})`;
  }
  window.addEventListener("resize", fitStage);
  window.addEventListener("orientationchange", fitStage);
  // ResizeObserver is a more reliable backstop than the window "resize" event
  // alone (e.g. devtools device toolbar, some embedded/automation contexts).
  if (typeof ResizeObserver !== "undefined") {
    new ResizeObserver(fitStage).observe(document.documentElement);
  }
  fitStage();

  /* ==========================================================================
     2. Flowchart edge preparation — turns each <path> into a "drawable" line
        by matching stroke-dasharray/-dashoffset to its own real length.
     ========================================================================== */
  function prepareEdges(slide) {
    slide.querySelectorAll(".flow-edge").forEach((path) => {
      const len = Math.ceil(path.getTotalLength());
      path.style.strokeDasharray = String(len);
      path.style.strokeDashoffset = String(len);
    });
  }
  slides.forEach(prepareEdges);

  /* ==========================================================================
     3. Generic reveal engine — groups every [data-step] descendant of a
        slide by step number and reveals each group in order, staggered.
     ========================================================================== */
  function clearReveals(slide) {
    pendingTimeouts.forEach(clearTimeout);
    pendingTimeouts = [];
    slide.querySelectorAll("[data-step]").forEach((el) => {
      el.classList.remove("revealed");
      if (el.classList.contains("flow-edge")) {
        el.style.strokeDashoffset = el.style.strokeDasharray || "0";
      }
    });
  }

  function revealGroup(elements) {
    elements.forEach((el) => {
      el.classList.add("revealed");
      if (el.classList.contains("flow-edge")) el.style.strokeDashoffset = "0";
    });
  }

  function playReveals(slide) {
    const steps = Array.from(slide.querySelectorAll("[data-step]"));
    if (!steps.length) return;

    const groups = new Map();
    steps.forEach((el) => {
      const key = Number(el.dataset.step);
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(el);
    });

    const stagger = Number(slide.dataset.stagger) || 260;
    const orderedKeys = Array.from(groups.keys()).sort((a, b) => a - b);
    orderedKeys.forEach((key, i) => {
      const t = setTimeout(() => revealGroup(groups.get(key)), i * stagger);
      pendingTimeouts.push(t);
    });
  }

  function activateSlide(slide) {
    clearReveals(slide);
    const t = setTimeout(() => playReveals(slide), 350);
    pendingTimeouts.push(t);
  }

  /* ==========================================================================
     4. Navigation
     ========================================================================== */
  function render() {
    const pct = total > 1 ? (current / (total - 1)) * 100 : 0;
    progressFill.style.width = `${pct}%`;
    curNumEl.textContent = String(current + 1);
    prevBtn.disabled = current === 0;
    nextBtn.disabled = current === total - 1;
  }

  function goTo(index) {
    index = Math.max(0, Math.min(total - 1, index));
    if (index === current) return;
    slides[current].classList.remove("is-active");
    current = index;
    const slide = slides[current];
    slide.classList.add("is-active");
    render();
    activateSlide(slide);
    history.replaceState(null, "", `#${current + 1}`);
    hideHint();
  }

  const next = () => goTo(current + 1);
  const prev = () => goTo(current - 1);
  const replayCurrent = () => activateSlide(slides[current]);

  prevBtn.addEventListener("click", prev);
  nextBtn.addEventListener("click", next);
  document.querySelectorAll(".replay-btn").forEach((btn) => btn.addEventListener("click", replayCurrent));

  /* ---- keyboard ---- */
  window.addEventListener("keydown", (e) => {
    switch (e.key) {
      case "ArrowRight":
      case "ArrowDown":
      case "PageDown":
      case " ":
        e.preventDefault();
        next();
        break;
      case "ArrowLeft":
      case "ArrowUp":
      case "PageUp":
        e.preventDefault();
        prev();
        break;
      case "Home":
        e.preventDefault();
        goTo(0);
        break;
      case "End":
        e.preventDefault();
        goTo(total - 1);
        break;
      case "r":
      case "R":
        replayCurrent();
        break;
      default:
        return;
    }
  });

  /* ---- mouse wheel (debounced to one slide per gesture) ---- */
  let wheelLocked = false;
  viewport.addEventListener(
    "wheel",
    (e) => {
      if (wheelLocked || Math.abs(e.deltaY) < 12) return;
      wheelLocked = true;
      e.deltaY > 0 ? next() : prev();
      setTimeout(() => { wheelLocked = false; }, 700);
    },
    { passive: true }
  );

  /* ---- touch swipe ---- */
  let touchStartX = null;
  viewport.addEventListener("touchstart", (e) => { touchStartX = e.touches[0].clientX; }, { passive: true });
  viewport.addEventListener(
    "touchend",
    (e) => {
      if (touchStartX === null) return;
      const dx = e.changedTouches[0].clientX - touchStartX;
      if (Math.abs(dx) > 50) (dx < 0 ? next() : prev());
      touchStartX = null;
    },
    { passive: true }
  );

  /* ---- first-run hint ---- */
  function hideHint() { kbdHint.classList.add("hide"); }
  setTimeout(hideHint, 6000);

  /* ==========================================================================
     5. Boot — honor a #N deep link, otherwise start on slide 1
     ========================================================================== */
  function indexFromHash() {
    const n = parseInt((location.hash || "").replace("#", ""), 10);
    return Number.isFinite(n) && n >= 1 && n <= total ? n - 1 : null;
  }

  window.addEventListener("hashchange", () => {
    const idx = indexFromHash();
    if (idx !== null) goTo(idx);
  });

  current = indexFromHash() ?? 0;
  slides[current].classList.add("is-active");
  render();
  activateSlide(slides[current]);
})();
