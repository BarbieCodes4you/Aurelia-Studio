/* Event website behaviour: live countdown, show/hide attending details, focus the thank-you. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  // Countdown
  document.querySelectorAll("[data-countdown]").forEach(function (box) {
    var target = Date.parse(box.getAttribute("data-countdown"));
    if (isNaN(target)) return;
    var cells = {};
    box.querySelectorAll("[data-u]").forEach(function (b) { cells[b.getAttribute("data-u")] = b; });
    var done = box.parentElement.querySelector(".ev-count__done");
    function pad(n) { return (n < 10 ? "0" : "") + n; }
    var tickFx = document.body.classList.contains("ev-sig") && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function set(cell, v) {
      if (cell.textContent === v) return;
      cell.setAttribute("data-was", cell.textContent);   // the number that rolls away (suite.css)
      cell.textContent = v;
      if (tickFx) { cell.classList.remove("is-tick"); void cell.offsetWidth; cell.classList.add("is-tick"); }
    }
    function tick() {
      var ms = target - Date.now();
      if (ms <= 0) {
        box.hidden = true;
        if (done) done.hidden = false;
        return false;
      }
      var s = Math.floor(ms / 1000);
      set(cells.d, String(Math.floor(s / 86400)));
      set(cells.h, pad(Math.floor(s % 86400 / 3600)));
      set(cells.m, pad(Math.floor(s % 3600 / 60)));
      set(cells.s, pad(s % 60));
      return true;
    }
    if (tick()) { var t = setInterval(function () { if (!tick()) clearInterval(t); }, 1000); }
  });

  // RSVP: hide attending-only fields when declining
  document.querySelectorAll(".ev-rsvp").forEach(function (form) {
    var block = form.querySelector("[data-attending]");
    if (!block) return;
    function sync() {
      var picked = form.querySelector('input[name="status"]:checked');
      block.hidden = !!picked && picked.value === "declined";
    }
    form.addEventListener("change", function (e) { if (e.target.name === "status") sync(); });
    sync();
  });

  // Sections drift in as they scroll into view, only for visitors happy to see motion.
  // Without JavaScript or with reduced motion, everything is simply shown.
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var reveal = document.querySelectorAll(".rv");
  if (!calm && reveal.length && "IntersectionObserver" in window) {
    document.documentElement.classList.add("ev-motion");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });
    reveal.forEach(function (el) { io.observe(el); });
  }

  // Signature finish (invitation designs): reading progress, where-you-are in the section menu, the RSVP
  // shortcut, names with a foil glint, and an invitation that tilts towards the pointer and catches the light.
  if (document.body.classList.contains("ev-sig")) {
    var bar = document.querySelector(".sig-progress"), pill = document.querySelector("[data-sig-rsvp]");
    var hero = document.querySelector("#ev-main > header"), rsvp = document.getElementById("rsvp"), ticking = false;
    var onScroll = function () {
      ticking = false;
      var de = document.documentElement, max = de.scrollHeight - window.innerHeight, y = window.scrollY;
      if (bar) bar.style.setProperty("--sig-p", max > 0 ? Math.min(1, y / max).toFixed(4) : 0);
      if (pill) {
        var past = hero ? hero.getBoundingClientRect().bottom < 0 : y > 600;
        var r = rsvp ? rsvp.getBoundingClientRect() : null, atRsvp = r && r.top < window.innerHeight && r.bottom > 0;
        pill.hidden = !past || atRsvp || y > max - 160;
      }
    };
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    window.addEventListener("resize", onScroll);
    onScroll();

    var links = {}, dots = {};
    document.querySelectorAll('.ev-nav a[href^="#"]').forEach(function (a) { links[a.getAttribute("href").slice(1)] = a; });
    if (Object.keys(links).length > 2) {          // wide screens: a dot for each section down the right edge
      var rail = document.createElement("nav");
      rail.className = "sig-dots"; rail.setAttribute("aria-hidden", "true");
      Object.keys(links).forEach(function (k) {
        var a = document.createElement("a"), label = document.createElement("span");
        a.href = "#" + k; a.tabIndex = -1; label.textContent = links[k].textContent;
        a.appendChild(label); rail.appendChild(a); dots[k] = a;
      });
      document.body.appendChild(rail);
    }
    if ("IntersectionObserver" in window && Object.keys(links).length) {
      var seen = {};
      var spy = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { seen[e.target.id] = e.isIntersecting; });
        var current = null;
        document.querySelectorAll(".ev-sec[id]").forEach(function (sec) { if (!current && seen[sec.id] && links[sec.id]) current = sec.id; });
        Object.keys(links).forEach(function (k) {
          [links[k], dots[k]].forEach(function (a) { if (!a) return; if (k === current) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
        });
      }, { rootMargin: "-35% 0px -55% 0px" });
      document.querySelectorAll(".ev-sec[id]").forEach(function (sec) { spy.observe(sec); });
    }

    // names: the glint takes the names' own colour, with a lighter streak (or the accent, on a dark design)
    var lum = function (rgb) {
      var m = (rgb || "").match(/[\d.]+/g); if (!m) return 0;
      var c = m.slice(0, 3).map(function (v) { v = v / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
      return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    };
    document.querySelectorAll("#ev-main > header h1, .ev-foot__sign").forEach(function (h) {
      var cs = getComputedStyle(h), name = h.querySelector(".ev-name"), ink = name ? getComputedStyle(name).color : cs.color;
      if (h.classList.contains("cs-names") || cs.backgroundImage !== "none" || cs.textShadow !== "none") return;   // already foiled or glowing
      h.style.setProperty("--sig-ink", ink);
      h.style.setProperty("--sig-hi", lum(ink) < 0.35 ? "color-mix(in srgb, " + ink + " 30%, #fff)" : "color-mix(in srgb, var(--ev-accent) 75%, #fff)");
      h.classList.add("sig-foil");
    });

    var fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
    var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (fine && !still) {
      document.querySelectorAll("[data-tilt]").forEach(function (card) {
        var paper = card.querySelector(".env-card, .cu-card") || card, glare = document.createElement("span");
        glare.className = "sig-glare"; glare.setAttribute("aria-hidden", "true");
        if (getComputedStyle(paper).position === "static") paper.style.position = "relative";
        paper.appendChild(glare);
        var stage = card.closest("header") || card, raf = 0, px = 0, py = 0;
        stage.addEventListener("pointermove", function (e) {
          px = e.clientX; py = e.clientY;
          if (raf) return;
          raf = requestAnimationFrame(function () {
            raf = 0;
            var r = card.getBoundingClientRect(), x = (px - r.left) / r.width, y = (py - r.top) / r.height;
            var cx = Math.max(-1, Math.min(1, x * 2 - 1)), cy = Math.max(-1, Math.min(1, y * 2 - 1));
            card.classList.add("is-tilting");
            card.style.setProperty("--ry", (cx * 5).toFixed(2) + "deg");
            card.style.setProperty("--rx", (-cy * 4).toFixed(2) + "deg");
            var pr = paper.getBoundingClientRect();
            glare.style.setProperty("--gx", ((px - pr.left) / pr.width * 100).toFixed(1) + "%");
            glare.style.setProperty("--gy", ((py - pr.top) / pr.height * 100).toFixed(1) + "%");
          });
        });
        stage.addEventListener("pointerleave", function () {
          if (raf) { cancelAnimationFrame(raf); raf = 0; }        // a frame still queued would tilt it again
          card.classList.remove("is-tilting"); card.style.setProperty("--rx", "0deg"); card.style.setProperty("--ry", "0deg");
        });
      });
      // the light on each card follows the pointer
      document.addEventListener("pointermove", function (e) {
        var c = e.target.closest && e.target.closest(".iv-sec .ev-sec__in"); if (!c) return;
        var r = c.getBoundingClientRect();
        c.style.setProperty("--mx", (e.clientX - r.left).toFixed(0) + "px");
        c.style.setProperty("--my", (e.clientY - r.top).toFixed(0) + "px");
      }, { passive: true });
    }
  }

  var thanks = document.querySelector("[data-focus-me]");
  if (thanks) { thanks.focus({ preventScroll: false }); }
  var err = document.querySelector(".ev-errors");
  if (err) { err.setAttribute("tabindex", "-1"); err.focus(); }
})();
