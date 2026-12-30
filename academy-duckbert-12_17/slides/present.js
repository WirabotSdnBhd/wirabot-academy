/* WIRABOT presenter layer — no build, no CDN.
   Keys:  → ↓ Space PageDown   next (shows the next build step first, then the next slide)
          ← ↑ PageUp           back (hides the last step first, then the previous slide)
          Home / End           first / last slide
          R   reveal everything on this slide (build steps + blurred spoilers)
          T   30-second countdown with music; again = end it early (gong); once more = hide
          N   speaker notes   ·   F fullscreen
   The slide is scaled to fit the window, so a projector at any resolution shows the whole slide.
   Slides stay scrollable with a mouse or trackpad. */

(function () {
  const slides = Array.from(document.querySelectorAll("section.slide"));
  if (!slides.length) return;
  const root = document.documentElement;

  // ---- scale the 1280x720 slide to the window ---------------------------
  function fit() {
    const s = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    const gap = Math.max(8, window.innerHeight / s - 720);
    root.style.setProperty("--fit", s.toFixed(4));
    root.style.setProperty("--gap", gap.toFixed(1) + "px");
  }
  fit();
  window.addEventListener("resize", () => { fit(); update(); });

  // ---- progress counter (fades out when idle) ----------------------------
  const counter = document.createElement("div");
  counter.className = "wb-counter";
  document.body.appendChild(counter);
  let hideTimer = null;
  function showCounter() {
    counter.classList.add("show");
    clearTimeout(hideTimer);
    hideTimer = setTimeout(() => {
      if (!document.body.classList.contains("notes-open")) counter.classList.remove("show");
    }, 2500);
  }

  function current() {
    const mid = window.innerHeight / 2;
    let best = 0, bestDist = Infinity;
    slides.forEach((s, i) => {
      const r = s.getBoundingClientRect();
      const d = Math.abs(r.top + r.height / 2 - mid);
      if (d < bestDist) { bestDist = d; best = i; }
    });
    return best;
  }

  // ---- lazy pictures: a GIF starts from frame 0 when its slide (or step) appears
  function loadPics(el) {
    el.querySelectorAll("img[data-src]").forEach((img) => {
      if (!img.getAttribute("src")) img.setAttribute("src", img.dataset.src);
    });
  }
  function unloadPics(el) {
    el.querySelectorAll("img[data-src]").forEach((img) => {
      if (img.closest(".step:not(.on)") || img.getAttribute("src")) img.removeAttribute("src");
    });
  }

  let shown = -1;
  function update() {
    const idx = current();
    slides.forEach((s, i) => s.classList.toggle("current", i === idx));
    counter.textContent = (idx + 1) + " / " + slides.length;
    if (idx !== shown) {
      // slide changed: restart this slide's GIFs, release the ones we left
      if (shown >= 0 && slides[shown]) unloadPics(slides[shown]);
      const here = slides[idx];
      here.querySelectorAll("img[data-src]").forEach((img) => {
        // pictures in a step that is already built (a slide we are coming back to) load too
        if (!img.closest(".step") || img.closest(".step.on")) img.setAttribute("src", img.dataset.src);
      });
      shown = idx;
      stopTimer();
    }
    showCounter();
  }
  window.addEventListener("scroll", update, { passive: true });

  function go(i, arriveFromAhead) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (arriveFromAhead) {
      // coming back: show the finished slide, no need to click through it again
      slides[i].querySelectorAll(".step").forEach((s) => { s.classList.add("on"); loadPics(s); });
    }
    slides[i].scrollIntoView({ behavior: "smooth", block: "center" });
  }

  // ---- build steps -------------------------------------------------------
  function steps(slide) { return Array.from(slide.querySelectorAll(".step")); }
  function next() {
    const i = current();
    const pending = steps(slides[i]).find((s) => !s.classList.contains("on"));
    if (pending) { pending.classList.add("on"); loadPics(pending); return; }
    go(i + 1, false);
  }
  function prev() {
    const i = current();
    const shownSteps = steps(slides[i]).filter((s) => s.classList.contains("on"));
    if (shownSteps.length) {
      const last = shownSteps[shownSteps.length - 1];
      last.classList.remove("on");
      unloadPics(last);
      return;
    }
    go(i - 1, true);
  }

  // ---- reveal: click a blurred spoiler to unblur it ----------------------
  document.querySelectorAll(".reveal").forEach((el) => {
    el.addEventListener("click", (e) => { e.currentTarget.classList.toggle("reveal-on"); });
  });

  // ---- speaker notes overlay (the class sees the same screen: spoilers stay blurred) --
  const style = document.createElement("style");
  style.textContent =
    "body.notes-open section.slide aside.notes{display:none!important}" +
    "body.notes-open section.slide.current aside.notes{display:block!important;position:fixed;left:0;right:0;bottom:0;" +
    "z-index:60;max-height:38vh;overflow:auto;background:#07182A;color:#fff;font:17px/1.55 Helvetica,Arial,sans-serif;" +
    "padding:18px 28px;border-top:4px solid #F05A28;white-space:pre-line;zoom:1}" +
    "body.notes-open section.slide.current aside.notes::before{content:'SPEAKER NOTES · N to hide';display:block;font-weight:700;" +
    "letter-spacing:.14em;font-size:12px;color:#F05A28;margin-bottom:10px}";
  document.head.appendChild(style);

  // ---- countdown timer ---------------------------------------------------
  // Music under the countdown, a gong when it ends (on its own, or early with T).
  // To change a sound, replace assets/gameshow.mp3 or assets/gong.mp3.
  // A missing or blocked file never stops the clock: play() failures are ignored.
  const timerEl = document.createElement("div");
  timerEl.className = "wb-timer";
  document.body.appendChild(timerEl);
  let timerId = null, timerLeft = 0;
  const music = new Audio("assets/gameshow.mp3");
  const gong = new Audio("assets/gong.mp3");
  music.preload = gong.preload = "auto";
  // read the length once: Chrome reports a longer one after a loop, which would move the ending
  let musicLength = 0;
  music.addEventListener("loadedmetadata", () => { musicLength = music.duration; }, { once: true });
  function play(sound, from) {
    sound.currentTime = from;
    return sound.play();
  }
  function paintTimer() {
    const m = Math.floor(timerLeft / 60), s = timerLeft % 60;
    timerEl.textContent = timerLeft > 0 ? m + ":" + String(s).padStart(2, "0") : "TIME";
    timerEl.classList.toggle("low", timerLeft <= 10);
  }
  function haltCountdown() {
    clearInterval(timerId); timerId = null;
    music.pause();
  }
  function startTimer() {
    const secs = parseInt(slides[current()].dataset.timer || "30", 10);
    timerLeft = secs;
    timerEl.classList.add("on");
    paintTimer();
    gong.pause();
    const tick = () => {
      timerLeft -= 1;
      if (timerLeft > 0) paintTimer(); else finishTimer();
    };
    const mine = timerId = setInterval(tick, 1000);
    // start part-way into the track, so its last bar lands on zero (longer countdowns loop)
    const len = musicLength || secs;
    music.loop = secs > len;
    play(music, (len - (secs % len)) % len).then(() => {
      // sound takes a moment to start: count from now, so both reach zero together
      if (timerId !== mine) return;   // already ended or hidden
      clearInterval(mine);
      timerId = setInterval(tick, 1000);
    }, () => {});
  }
  function finishTimer() {   // time is up, whether the clock ran out or T cut it short
    haltCountdown();
    timerLeft = 0;
    paintTimer();
    play(gong, 0).catch(() => {});
  }
  function stopTimer() {     // hide without a sound; a gong already ringing rings out
    haltCountdown();
    timerEl.classList.remove("on", "low");
  }
  function toggleTimer() {
    if (!timerEl.classList.contains("on")) startTimer();
    else if (timerId !== null) finishTimer();
    else stopTimer();
  }

  // ---- print: everything visible, every picture loaded --------------------
  window.addEventListener("beforeprint", () => {
    document.querySelectorAll("img[data-src]").forEach((img) => img.setAttribute("src", img.dataset.src));
  });

  // ---- keys --------------------------------------------------------------
  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.target && (e.target.isContentEditable || /input|textarea|select/i.test(e.target.tagName))) return;
    const k = e.key;
    if (k === "ArrowDown" || k === "ArrowRight" || k === "PageDown" || k === " ") {
      e.preventDefault(); next();
    } else if (k === "ArrowUp" || k === "ArrowLeft" || k === "PageUp") {
      e.preventDefault(); prev();
    } else if (k === "Home") { e.preventDefault(); go(0, false); }
    else if (k === "End") { e.preventDefault(); go(slides.length - 1, true); }
    else if (k === "f" || k === "F") {
      e.preventDefault();
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else root.requestFullscreen().catch(() => {});
    } else if (k === "r" || k === "R") {
      e.preventDefault();
      const s = slides[current()];
      s.classList.toggle("reveal-on");
      steps(s).forEach((st) => { st.classList.add("on"); loadPics(st); });
    } else if (k === "t" || k === "T") {
      e.preventDefault(); if (!e.repeat) toggleTimer();   // a held key must not machine-gun it
    } else if (k === "n" || k === "N") {
      e.preventDefault();
      document.body.classList.toggle("notes-open");
      update();
    }
    showCounter();
  });
  document.addEventListener("mousemove", showCounter, { passive: true });

  update();
  console.log("WIRABOT presenter ready: " + slides.length + " slides · → next · R reveal · T timer · N notes · F fullscreen");
})();
