/* Studio: what makes the invitation designs feel alive. Art on a stage ([data-scene]) leans with the pointer, can be
   nudged, caught and thrown, and settles back; light particles drift and react; letters ripple; cards tilt and catch
   the light. Everything here is decoration: without it, or for a visitor who prefers less motion, the page is complete.
   Only scenes on screen are drawn, and nothing runs while the tab is hidden. */
(function () {
  "use strict";
  var mm = function (q) { return window.matchMedia && window.matchMedia(q).matches; };

  /* ---------- pink or blue: the opening leans to the side you point at, and stays with the one you choose ---------- */
  document.querySelectorAll("[data-split]").forEach(function (h) {
    var picked = "", all = [].slice.call(h.querySelectorAll("[data-side]")), lean = function (v) { h.setAttribute("data-lean", v || picked); };
    all.forEach(function (b) {
      var side = b.getAttribute("data-side"); b.setAttribute("aria-pressed", "false");
      b.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") lean(side); });
      b.addEventListener("pointerleave", function () { lean(""); });
      b.addEventListener("click", function () {
        picked = picked === side ? "" : side; lean("");
        all.forEach(function (o) { o.setAttribute("aria-pressed", String(o.getAttribute("data-side") === picked)); });
        if (picked) h.dispatchEvent(new CustomEvent("sx-burst", { detail: { on: b, colour: side === "pink" ? 0 : 1 } }));
      });
    });
  });
  /* ---------- a last check that a long name never leaves its stage (the letters' real widths are only known here) ---------- */
  var fits = [].map.call(document.querySelectorAll(".sx-names"), function (h) {
    var check = function () {
      h.style.fontSize = "";
      var p = h.parentElement, pad = getComputedStyle(p), room = p.clientWidth - parseFloat(pad.paddingLeft) - parseFloat(pad.paddingRight), w = h.querySelectorAll(".sx-w"), wide = w.length ? 0 : h.scrollWidth;
      w.forEach(function (s) { wide = Math.max(wide, s.offsetWidth); });
      if (wide > room + 1 && room > 0) h.style.fontSize = (parseFloat(getComputedStyle(h).fontSize) * room / wide * .985).toFixed(1) + "px";
    };
    window.addEventListener("resize", check);
    return check;
  }), refit = function () { fits.forEach(function (f) { f(); }); };
  refit(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(refit);
  if (mm("(prefers-reduced-motion: reduce)")) return;
  var fine = mm("(hover: hover) and (pointer: fine)"), phone = mm("(max-width: 720px)");
  var saver = !!(navigator.connection && navigator.connection.saveData);
  var CARD = document.body.classList.contains("sx-card"), awake = !CARD;      // the small live picture on the templates page sleeps until it is pointed at
  var DPR = CARD ? .8 : Math.min(window.devicePixelRatio || 1, phone ? 1.6 : 1.75);
  var TAU = Math.PI * 2, rnd = Math.random;
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var num = function (el, p, d) { var v = parseFloat(getComputedStyle(el).getPropertyValue(p)); return isNaN(v) ? d : v; };

  /* ---------- names, letter by letter (the words themselves stay whole for screen readers) ---------- */
  var SCRIPT = /pinyon|great vibes|caveat/i;
  document.querySelectorAll("[data-letters]").forEach(function (h) {
    var joined = SCRIPT.test(getComputedStyle(h).fontFamily.split(",")[0]), n = 0;
    h.querySelectorAll(".ev-name").forEach(function (name) {
      var text = name.textContent, show = document.createElement("span"), say = document.createElement("span");
      say.className = "sr-only"; say.textContent = text; show.setAttribute("aria-hidden", "true");
      text.split(/(\s+|-)/).forEach(function (word) {
        if (!word) return;
        if (/^\s+$/.test(word)) { show.appendChild(document.createTextNode(" ")); return; }
        var w = document.createElement("span"); w.className = "sx-w";
        (joined ? [word] : Array.from(word)).forEach(function (ch) {
          var s = document.createElement("span"); s.className = "sx-ch"; s.textContent = ch; s.style.setProperty("--n", n++); w.appendChild(s);
        });
        show.appendChild(w);
      });
      name.textContent = ""; name.appendChild(say); name.appendChild(show);
    });
  });
  refit();

  /* ---------- particles ---------- */
  function dot(c0, c1) {                                       // a soft round speck, drawn once
    var c = document.createElement("canvas"); c.width = c.height = 48;
    var x = c.getContext("2d"), g = x.createRadialGradient(24, 24, 0, 24, 24, 24);
    g.addColorStop(0, c0); g.addColorStop(.42, c0); g.addColorStop(1, c1);
    x.fillStyle = g; x.fillRect(0, 0, 48, 48); return c;
  }
  function star(c) {
    var s = document.createElement("canvas"); s.width = s.height = 48;
    var x = s.getContext("2d"), g = x.createRadialGradient(24, 24, 0, 24, 24, 24);
    g.addColorStop(0, "#fff"); g.addColorStop(.25, c); g.addColorStop(1, "transparent");
    x.fillStyle = g; x.beginPath(); x.moveTo(24, 0);
    x.quadraticCurveTo(25.5, 22.5, 48, 24); x.quadraticCurveTo(25.5, 25.5, 24, 48); x.quadraticCurveTo(22.5, 25.5, 0, 24); x.quadraticCurveTo(22.5, 22.5, 24, 0); x.fill(); return s;
  }
  var DENSE = { snow: 78, bubbles: 13, confetti: 46, petals: 15, gold: 54, spots: 40, fizz: 40 };
  function Fx(cv, scene) {
    this.cv = cv; this.x = cv.getContext("2d"); this.kind = cv.getAttribute("data-fx"); this.scene = scene; this.p = []; this.extra = [];
    this.cols = (cv.getAttribute("data-c") || "#ffffff").split(","); this.n = parseFloat(cv.getAttribute("data-n")) || 1;
    var k = this.kind, src = cv.getAttribute("data-sprite");
    if (src) { this.im = new Image(); this.im.src = src; }
    this.art = this.cols.map(function (c) { return k === "gold" ? star(c) : k === "spots" ? dot(c, "transparent") : dot("rgba(255,255,255,.95)", "rgba(255,255,255,0)"); });
    this.size();
  }
  Fx.prototype.size = function () {
    var w = this.cv.clientWidth, h = this.cv.clientHeight; if (!w || !h) return;
    if (w === this.w && h === this.h) return;
    this.w = w; this.h = h; this.cv.width = Math.round(w * DPR); this.cv.height = Math.round(h * DPR);
    var want = Math.round(clamp((DENSE[this.kind] || 30) * this.n * w * h / 1e6, 5, 150) * (saver ? .4 : 1));
    while (this.p.length > want) this.p.pop();
    while (this.p.length < want) this.p.push(this.make(true));
  };
  Fx.prototype.make = function (anywhere) {
    var k = this.kind, w = this.w, h = this.h, z = .3 + .7 * rnd(), q = { k: k, z: z, x: rnd() * w, y: rnd() * h, vx: 0, vy: 0, a: rnd() * TAU, t: rnd() * 9, c: rnd() * this.cols.length | 0 };
    if (k === "snow") { q.s = 2 + 7 * z * z; q.fall = 16 + 44 * z; if (!anywhere) q.y = -10; }
    else if (k === "bubbles") { q.s = (w < 720 ? 12 : 16) + 46 * z * z * rnd(); q.fall = -(12 + 26 * rnd()); if (!anywhere) q.y = h + q.s; }
    else if (k === "fizz") { q.s = 1.4 + 4.2 * z * rnd(); q.fall = -(26 + 62 * rnd()); if (!anywhere) q.y = h + 8; }
    else if (k === "confetti") { q.s = 4 + 6 * z; q.fall = 26 + 62 * z; q.sp = 1.5 + 4 * rnd(); if (!anywhere) q.y = -14; }
    else if (k === "petals") { q.s = 12 + 20 * z; q.fall = 14 + 18 * z; q.sp = .5 + .8 * rnd(); if (!anywhere) q.y = -40; }
    else if (k === "gold") { q.s = 3 + 13 * z * z * rnd(); q.fall = -(3 + 9 * rnd()); if (!anywhere) q.y = h + 10; }
    else if (k === "spots") { q.a = rnd() * TAU; q.b = (rnd() - .5) * 2.1; q.s = 6 + 16 * rnd(); }
    return q;
  };
  Fx.prototype.burst = function (x, y, many, colour) {
    var k = this.kind === "spots" ? "gold" : this.kind === "snow" ? "snow" : this.kind === "bubbles" ? "drop" : this.kind;
    for (var i = 0; i < (many || 22); i++) {
      var a = rnd() * TAU, v = 90 + 260 * rnd();
      this.extra.push({ k: k, x: x, y: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 120, s: k === "petals" ? 18 : k === "gold" ? 8 + 12 * rnd() : k === "drop" ? 2 + 3 * rnd() : 4 + 6 * rnd(), a: a, t: 0, z: 1, sp: 2 + 5 * rnd(), c: colour === undefined ? rnd() * this.cols.length | 0 : colour, life: 1.1 + rnd() * .8 });
    }
  };
  Fx.prototype.one = function (q, al) {
    var x = this.x, s = q.s, im = this.im && this.im.complete && this.im.naturalWidth ? this.im : null, c;
    if (q.k === "snow") { x.globalAlpha = al * (.35 + .6 * q.z); x.drawImage(this.art[0], q.x - s, q.y - s, s * 2, s * 2); }
    else if (q.k === "bubbles") { x.globalAlpha = al * .92; if (im) x.drawImage(im, q.x - s, q.y - s, s * 2, s * 2); }
    else if (q.k === "drop") { x.globalAlpha = al; x.fillStyle = this.cols[q.c]; x.beginPath(); x.arc(q.x, q.y, s, 0, TAU); x.fill(); }
    else if (q.k === "fizz") { x.globalAlpha = al * (.35 + .55 * q.z); x.strokeStyle = this.cols[q.c]; x.lineWidth = .9; x.beginPath(); x.arc(q.x, q.y, s, 0, TAU); x.stroke(); x.fillStyle = "#fff"; x.fillRect(q.x - s * .4, q.y - s * .5, s * .35, s * .35); }
    else if (q.k === "confetti") { c = Math.cos(q.t * q.sp); x.globalAlpha = al * (.55 + .45 * q.z); x.save(); x.translate(q.x, q.y); x.rotate(q.a); x.scale(1, c); x.fillStyle = this.cols[q.c]; x.fillRect(-s * .5, -s * .8, s, s * 1.6); if (c > .55) { x.globalAlpha *= .35; x.fillStyle = "#fff"; x.fillRect(-s * .5, -s * .8, s, s * 1.6); } x.restore(); }
    else if (q.k === "petals") { if (!im) return; c = .25 + .75 * Math.abs(Math.cos(q.t * q.sp)); x.globalAlpha = al * (.5 + .5 * q.z); x.save(); x.translate(q.x, q.y); x.rotate(q.a + q.t * .25); x.scale(1, c); x.drawImage(im, -s, -s * im.naturalHeight / im.naturalWidth, s * 2, s * 2 * im.naturalHeight / im.naturalWidth); x.restore(); }
    else if (q.k === "gold") { x.globalAlpha = al * (.2 + .8 * Math.pow(Math.abs(Math.sin(q.t * 1.3 + q.a)), 3)); x.drawImage(this.art[q.c], q.x - s, q.y - s, s * 2, s * 2); }
  };
  Fx.prototype.step = function (dt) {
    this.size(); if (!this.w) return;
    var x = this.x, S = this.scene, w = this.w, h = this.h, i, q, dx, dy, d, near, self = this;
    x.setTransform(DPR, 0, 0, DPR, 0, 0); x.clearRect(0, 0, w, h);
    if (this.kind === "spots") {                               // dots of light thrown round the room by the mirror ball
      x.globalCompositeOperation = "lighter"; this.turn = (this.turn || 0) + dt * (.16 + Math.abs(S.spin || 0) * .5);
      for (i = 0; i < this.p.length; i++) {
        q = this.p[i]; d = ((q.a + this.turn) % TAU) - Math.PI;
        if (Math.abs(d) > 1.45) continue;
        var ex = 1 / Math.max(.34, Math.cos(d)), px = w / 2 + Math.tan(d * .92) * w * .30, py = h * .34 + Math.tan(q.b * .9) * h * .36 * ex * .8;
        if (px < -40 || px > w + 40 || py < -40 || py > h + 40) continue;
        x.globalAlpha = .5 * Math.pow(Math.cos(d), .5); x.drawImage(this.art[q.c], px - q.s * ex, py - q.s, q.s * 2 * ex, q.s * 2);
      }
      x.globalCompositeOperation = "source-over";
    } else {
      for (i = 0; i < this.p.length; i++) {
        q = this.p[i]; q.t += dt;
        dx = q.x - S.mx; dy = q.y - S.my; d = Math.sqrt(dx * dx + dy * dy); near = S.here && d < 130 ? 1 - d / 130 : 0;
        if (near) {
          if (q.k === "bubbles") { if (d < q.s * .95 + 6) { this.burst(q.x, q.y, 7); this.p[i] = this.make(false); continue; } }
          else { q.vx += (dx / (d + 1) * 130 + S.vx * .5) * near * dt * 5; q.vy += (dy / (d + 1) * 130 + S.vy * .5) * near * dt * 5; }
        }
        q.vx *= Math.exp(-dt * 1.8); q.vy *= Math.exp(-dt * 1.8);
        q.x += (q.vx + Math.sin(q.t * .9 + q.a) * (q.k === "petals" ? 22 : q.k === "bubbles" ? 9 : 12) * q.z + (S.wind || 0) * q.z) * dt;
        q.y += (q.vy + q.fall) * dt;
        if (q.y > h + 50 || q.y < -60) { this.p[i] = this.make(false); continue; }
        if (q.x < -50) q.x = w + 40; else if (q.x > w + 50) q.x = -40;
        this.one(q, 1);
      }
    }
    this.extra = this.extra.filter(function (b) {
      b.t += dt; b.life -= dt; b.vy += 420 * dt; b.vx *= Math.exp(-dt * 1.4); b.x += b.vx * dt; b.y += b.vy * dt;
      if (b.life > 0) self.one(b, Math.min(1, b.life * 1.6));
      return b.life > 0;
    });
    x.globalAlpha = 1;
  };

  /* ---------- a mirror ball, tile by tile: it turns on its own, and a flick spins it ---------- */
  function Ball(cv) {
    this.cv = cv; this.x = cv.getContext("2d"); this.a = 0; this.v = .35;
    this.rgb = (cv.getAttribute("data-c") || "236,238,248").split(",").map(Number);
    this.tint = (cv.getAttribute("data-tint") || "255,95,168").split(",").map(Number);
    var rows = 23, r, k, n, th; this.t = [];
    for (r = 0; r < rows; r++) {
      th = Math.PI * (r + .5) / rows; n = Math.max(6, Math.round(2 * rows * Math.sin(th)));
      for (k = 0; k < n; k++) this.t.push({ th: th, ph: TAU * k / n, w: Math.PI / n * .93, h: Math.PI / rows / 2 * .92, a: (rnd() - .5) * .3, b: (rnd() - .5) * .3 });
    }
  }
  Ball.prototype.step = function (dt) {
    var c = this.cv, w = c.clientWidth; if (!w) return;
    if (c.width !== Math.round(w * DPR)) c.width = c.height = Math.round(w * DPR);
    this.v += ((this.v < 0 ? -.35 : .35) - this.v) * dt * .7; this.a += this.v * dt;
    var x = this.x, R = c.width / 2, i, q, self = this, ti = .22, ct = Math.cos(ti), st = Math.sin(ti);
    x.clearRect(0, 0, c.width, c.height);
    var g = x.createRadialGradient(R * .7, R * .6, 0, R, R, R); g.addColorStop(0, "#3c3b4b"); g.addColorStop(1, "#121119");
    x.fillStyle = g; x.beginPath(); x.arc(R, R, R * .985, 0, TAU); x.fill();
    function pt(th, ph) { var s = Math.sin(th), X = s * Math.cos(ph), Z = s * Math.sin(ph), Y = Math.cos(th); return [R + X * R * .985, R - (Y * ct - Z * st) * R * .985, Z * ct + Y * st]; }
    for (i = 0; i < this.t.length; i++) {
      q = this.t[i]; var ph = q.ph + this.a, m = pt(q.th, ph); if (m[2] < .02) continue;
      var nx = Math.sin(q.th) * Math.cos(ph) + q.a, ny = Math.cos(q.th) * ct - Math.sin(q.th) * Math.sin(ph) * st + q.b, nz = m[2];
      var l = Math.sqrt(nx * nx + ny * ny + nz * nz); nx /= l; ny /= l; nz /= l;
      var rx = 2 * nz * nx, ry = 2 * nz * ny, lum = .13 + .42 * clamp(ry * .6 + .42, 0, 1) + .16 * nz;      // the room, mirrored
      var key = Math.max(0, 1 - Math.hypot(rx + .62, ry - .62) * 2.1), kick = Math.max(0, 1 - Math.hypot(rx - .82, ry - .12) * 2.2), low = Math.max(0, 1 - Math.hypot(rx - .1, ry + .75) * 2.4);
      lum += key * 1.5;
      var C = self.rgb, T = self.tint, k2 = kick * 1.1 + low * .8;
      x.fillStyle = "rgb(" + [0, 1, 2].map(function (j) { return Math.round(clamp(C[j] * lum + T[j] * k2, 0, 255)); }).join(",") + ")";
      var A = pt(q.th - q.h, ph - q.w), B = pt(q.th - q.h, ph + q.w), D = pt(q.th + q.h, ph + q.w), E = pt(q.th + q.h, ph - q.w);
      x.beginPath(); x.moveTo(A[0], A[1]); x.lineTo(B[0], B[1]); x.lineTo(D[0], D[1]); x.lineTo(E[0], E[1]); x.fill();
      if (key > .72) { x.globalAlpha = (key - .72) * 2.2; x.drawImage(self.flare || (self.flare = star("#ffffff")), m[0] - R * .2, m[1] - R * .2, R * .4, R * .4); x.globalAlpha = 1; }
    }
  };

  /* ---------- scenes ---------- */
  var scenes = [], live = [], last = 0, raf = 0;
  function Scene(el) {
    var self = this; this.el = el; this.tx = this.ty = this.px = this.py = 0; this.vx = this.vy = 0; this.mx = this.my = -999; this.here = false; this.seen = false; this.t = rnd() * 20;
    this.hero = el.hasAttribute("data-stage");
    this.o = [].map.call(el.querySelectorAll(".sx-o"), function (o, i) {
      return { el: o, p: o.firstElementChild, d: num(o, "--d", .5), act: o.getAttribute("data-act"), x: 0, y: 0, r: 0, s: 1, vx: 0, vy: 0, vr: 0, vs: 0, a: 0, av: i % 2 ? -7 : 7, i: i };
    }).filter(function (o) { return o.el.offsetWidth; });
    this.fx = [].map.call(el.querySelectorAll("canvas[data-fx]"), function (c) { return new Fx(c, self); });
    this.balls = [].map.call(el.querySelectorAll("canvas[data-ball]"), function (c) { c.parentElement.classList.add("is-live"); return new Ball(c); });
    this.parts = [].map.call(el.querySelectorAll("[data-look]"), function (p) { return { el: p, k: parseFloat(p.getAttribute("data-look")) }; });
    el.addEventListener("pointermove", function (e) { self.move(e); }, { passive: true });
    el.addEventListener("pointerleave", function () { self.here = false; self.tx = self.ty = 0; self.mx = self.my = -999; el.classList.remove("is-over"); });
    el.addEventListener("pointerdown", function (e) { self.down(e); });
    el.addEventListener("sx-burst", function (e) {
      var r = el.getBoundingClientRect(), b = e.detail.on.getBoundingClientRect();
      self.fx.forEach(function (f) { f.burst(b.left + b.width / 2 - r.left, b.top - r.top, 90, e.detail.colour); });
    });
  }
  var BUSY = "a,button,input,select,textarea,label,.st-card,.ev-gal__item,.st-rsvp .ev-sec__body";      // things with a life of their own
  Scene.prototype.at = function (e) { var r = this.el.getBoundingClientRect(); return { x: (e.clientX - r.left) * (this.el.offsetWidth / r.width), y: (e.clientY - r.top) * (this.el.offsetHeight / r.height), r: r }; };
  Scene.prototype.move = function (e) {
    var q = this.at(e), now = e.timeStamp || performance.now(), dt = Math.max(8, now - (this.when || now - 16)) / 1000;
    if (this.here) { this.vx = clamp((q.x - this.mx) / dt, -1800, 1800); this.vy = clamp((q.y - this.my) / dt, -1800, 1800); }
    this.when = now; this.mx = q.x; this.my = q.y; this.here = e.pointerType !== "touch" || e.buttons > 0;
    this.tx = clamp(q.x / this.el.offsetWidth * 2 - 1, -1, 1); this.ty = clamp((e.clientY / window.innerHeight) * 2 - 1, -1, 1);
    if (!this.used) { this.used = true; }
    if (this.hold) { this.hold.hx = q.x - this.hold.gx; this.hold.hy = q.y - this.hold.gy; }
    else if (fine && this.o.length) { var o = this.hit(e.clientX, e.clientY); this.el.classList.toggle("is-over", !!o && !(e.target.closest && e.target.closest(BUSY))); }
  };
  Scene.prototype.hit = function (x, y) {
    var best = null, bd = 1;
    this.o.forEach(function (o) {
      var r = o.p.getBoundingClientRect(), d = Math.hypot((x - r.left - r.width / 2) / (r.width * .46), (y - r.top - r.height / 2) / (r.height * .46));
      if (o.act !== "still" && d < bd) { bd = d; best = o; }
    });
    return best;
  };
  Scene.prototype.down = function (e) {
    if (e.target.closest && e.target.closest(BUSY)) return;
    var q = this.at(e), o = this.hit(e.clientX, e.clientY), self = this;
    if (o) {
      o.vs += .9; o.vr += (rnd() - .5) * 90;
      if (e.pointerType === "mouse" && o.act !== "spin") {          // catch it, carry it, let it go
        this.hold = o; o.gx = q.x - o.x; o.gy = q.y - o.y; o.hx = o.x; o.hy = o.y; this.el.classList.add("is-grab"); e.preventDefault();
        window.addEventListener("pointerup", function up() { window.removeEventListener("pointerup", up); self.hold = null; self.el.classList.remove("is-grab"); });
      }
    }
    this.fx.forEach(function (f) { f.burst(q.x, q.y, o ? 12 : 22); });
  };
  Scene.prototype.step = function (dt, vh) {
    var r = this.el.getBoundingClientRect(), S = this, W = this.el.offsetWidth; this.t += dt;
    var auto = !this.here, ax = auto ? Math.sin(this.t * .42) * .42 : this.tx, ay = auto ? Math.cos(this.t * .34) * .36 : this.ty;
    if (tilt.on && auto) { ax = tilt.x; ay = tilt.y; }
    var k = 1 - Math.exp(-dt * 5); this.px += (ax - this.px) * k; this.py += (ay - this.py) * k;
    this.vx *= Math.exp(-dt * 9); this.vy *= Math.exp(-dt * 9);
    var sy = this.hero ? clamp(-r.top / r.height, 0, 1) : clamp((vh / 2 - (r.top + r.height / 2)) / (vh / 2 + r.height / 2), -1, 1);
    var st = this.el.style; st.setProperty("--px", this.px.toFixed(3)); st.setProperty("--py", this.py.toFixed(3)); st.setProperty("--sy", sy.toFixed(3));
    if (this.here) { this.sgx = this.mx; this.sgy = this.my; }
    st.setProperty("--gx", (this.here ? this.mx / W * 100 : 50 + this.px * 30).toFixed(1) + "%"); st.setProperty("--gy", (this.here ? this.my / this.el.offsetHeight * 100 : 40 + this.py * 20).toFixed(1) + "%");
    var M = phone ? 15 : 34, lift = vh * (this.hero ? .34 : .16), speed = Math.hypot(this.vx, this.vy);
    this.o.forEach(function (o) {
      var hang = o.act === "hang" || o.act === "sway";
      if (S.hold === o) { o.vx = (o.hx - o.x) * 16; o.vy = (o.hy - o.y) * 16; o.x += o.vx * dt; o.y += o.vy * dt; if (hang) { o.vr += o.vx * .02 * dt; } }
      else {
        if (S.here && o.act !== "still") {                     // the pointer pushes what it passes
          if (!o.w || S.t - o.at > .5) { var b = o.el.getBoundingClientRect(); o.w = b.width; o.cx = b.left + b.width / 2 - r.left; o.cy = b.top + b.height / 2 - r.top; o.at = S.t; }
          var dx = o.cx + o.x - S.mx, dy = o.cy + o.y - S.my, R = Math.max(70, o.w * .62), d = Math.hypot(dx, dy);
          if (o.act === "spin") {                              // a wheel turns with the hand that brushes it
            if (d < o.w * .5 && speed > 40) o.av += (clamp((dy * S.vx - dx * S.vy) / (d * d + 900) * 57.3, -540, 540) - o.av) * (1 - Math.exp(-dt * 7));
          } else if (d < R) { var f = (1 - d / R); if (hang) o.vr += -S.vx * f * .11 * dt * (o.act === "sway" ? .7 : 1); else { o.vx += (dx / (d + 1) * 900 + S.vx * 1.1) * f * dt; o.vy += (dy / (d + 1) * 900 + S.vy * 1.1) * f * dt; o.vr += S.vx * f * .25 * dt; } o.vs += f * 1.1 * dt * (speed > 40 ? 1.6 : .9); }
        }
        o.vx += (-o.x * 46 - o.vx * 5.2) * dt; o.vy += (-o.y * 46 - o.vy * 5.2) * dt; o.x += o.vx * dt; o.y += o.vy * dt;
      }
      o.vr += (-o.r * (hang ? 15 : 40) - o.vr * (hang ? 1.25 : 4.4)) * dt; o.r = clamp(o.r + o.vr * dt, -38, 38);
      if (o.act === "spin") { o.av += ((o.av < 0 ? -7 : 7) - o.av) * dt * .55; o.a = (o.a + o.av * dt) % 360; }
      o.vs += ((1 - o.s) * 130 - o.vs * 8) * dt; o.s = clamp(o.s + o.vs * dt, .8, 1.3);
      var X = o.x - S.px * o.d * M, Y = o.y - S.py * o.d * M * .7 - sy * o.d * lift;
      o.p.style.transform = "translate3d(" + X.toFixed(2) + "px," + Y.toFixed(2) + "px,0) rotate(" + (o.a + o.r + (hang ? -S.px * o.d * 1.6 : 0)).toFixed(2) + "deg) scale(" + o.s.toFixed(3) + ")";
    });
    this.parts.forEach(function (p) { p.el.style.transform = "translate3d(" + (S.px * p.k).toFixed(3) + "%," + (S.py * p.k * .6).toFixed(3) + "%,0)"; });
    if (this.balls.length && this.here) { var c = this.balls[0].cv.getBoundingClientRect(), e = Math.hypot(this.mx - (c.left - r.left + c.width / 2), this.my - (c.top - r.top + c.height / 2)); if (e < c.width * .7) this.balls[0].v = clamp(this.balls[0].v + this.vx * dt * .035, -9, 9); }
    this.balls.forEach(function (b) { b.step(dt); S.spin = b.v; });
    this.fx.forEach(function (f) { f.step(dt); });
  };

  /* phones that share their tilt without asking move the art as they are turned in the hand */
  var tilt = { on: false, x: 0, y: 0 };
  if (!fine && window.DeviceOrientationEvent && !DeviceOrientationEvent.requestPermission) {
    var base = null;
    window.addEventListener("deviceorientation", function (e) {
      if (e.gamma === null || e.beta === null) return;
      if (base === null) base = e.beta;
      base += (e.beta - base) * .01; tilt.on = true; tilt.x = clamp(e.gamma / 24, -1, 1); tilt.y = clamp((e.beta - base) / 20, -1, 1);
    });
  }

  function frame(now) {
    raf = 0;
    var dt = clamp((now - last) / 1000, .001, .04), vh = window.innerHeight; last = now;
    live.forEach(function (s) { s.step(dt, vh); });
    if (awake && live.length && !document.hidden) raf = requestAnimationFrame(frame);
  }
  function wake() { if (!raf && awake && live.length && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  document.addEventListener("visibilitychange", wake);
  document.querySelectorAll("[data-stage], [data-scene]").forEach(function (el) { scenes.push(new Scene(el)); });
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var s = scenes.filter(function (q) { return q.el === e.target; })[0]; if (!s) return;
        s.el.classList.toggle("sx-off", !e.isIntersecting);
        live = live.filter(function (q) { return q !== s; }); if (e.isIntersecting) live.push(s);
      });
      wake();
    }, { rootMargin: "80px 0px" });
    scenes.forEach(function (s) { io.observe(s.el); });
  } else { live = scenes; wake(); }
  document.documentElement.classList.add("sx-live");
  if (CARD) {                                                  // app.js wakes the card up, and passes on where the pointer is
    var over = null, tell = function (el, type, x, y, up) { el.dispatchEvent(new PointerEvent(type, { bubbles: up, cancelable: true, clientX: x, clientY: y, pointerType: "mouse", pointerId: 1, isPrimary: true })); };
    window.sxRun = function (on) { awake = on; document.body.classList.toggle("is-awake", on); wake(); };
    window.sxPoint = function (x, y) {
      var t = x === undefined ? null : document.elementFromPoint(x, y) || document.body, p;
      for (p = over; p && !(t && p.contains(t)); p = p.parentElement) tell(p, "pointerleave", x || 0, y || 0, false);
      for (p = t; p && !(over && p.contains(over)); p = p.parentElement) tell(p, "pointerenter", x, y, false);
      over = t; if (t) tell(t, "pointermove", x, y, true); else tell(document, "pointerleave", 0, 0, false);
    };
  }

  /* ---------- the letter lights up as it is read, and the programme's thread fills as the day goes by ---------- */
  var reads = [].map.call(document.querySelectorAll("[data-words]"), function (p) {
    var words = [], text = p.textContent; p.textContent = "";
    text.split(/(\s+)/).forEach(function (w) {
      if (!w) return;
      if (/^\s+$/.test(w)) { p.appendChild(document.createTextNode(" ")); return; }
      var s = document.createElement("span"); s.className = "sx-word"; s.textContent = w; p.appendChild(s); words.push(s);
    });
    p.classList.add("is-words"); return { el: p, w: words, n: 0 };
  }), lines = [].map.call(document.querySelectorAll("[data-line]"), function (l) { l.classList.add("is-lined"); return { el: l, i: [].slice.call(l.children) }; }), reading = 0;
  function read() {
    reading = 0; var vh = window.innerHeight;
    reads.forEach(function (r) {
      var b = r.el.getBoundingClientRect(), n = Math.round(clamp((vh * .9 - b.top) / (b.height + vh * .3), 0, 1) * r.w.length);
      for (; r.n < n; r.n++) r.w[r.n].classList.add("is-lit");
    });
    lines.forEach(function (l) {
      var b = l.el.getBoundingClientRect(), at = vh * .66; if (b.bottom < -vh || b.top > vh * 2) return;
      l.el.style.setProperty("--fill", clamp((at - b.top - 40) / (b.height - 90), 0, 1).toFixed(4));
      l.i.forEach(function (i) { var q = i.getBoundingClientRect(); i.classList.toggle("is-on", q.top + q.height / 2 < at + 20); });
    });
  }
  if (reads.length || lines.length) {
    var ask = function () { if (!reading) reading = requestAnimationFrame(read); };
    window.addEventListener("scroll", ask, { passive: true }); window.addEventListener("resize", ask); read();
  }

  /* ---------- letters ripple under the pointer ---------- */
  if (fine) document.querySelectorAll(".sx-names").forEach(function (h) {
    var ch = [].map.call(h.querySelectorAll(".sx-ch"), function (c) { return { el: c, y: 0, v: 0, t: 0 }; }), on = false, run = 0, mx = 0, my = 0;
    if (ch.length < 2) return;
    var host = h.closest("[data-stage]") || h;
    function tick() {
      var busy = false, size = parseFloat(getComputedStyle(h).fontSize) || 100;
      ch.forEach(function (c) {
        var d = on ? Math.hypot(c.cx - mx, (c.cy - my) * 1.2) / (size * 1.15) : 9; c.t = d < 1 ? Math.pow(Math.cos(d * Math.PI / 2), 2) : 0;
        c.v += (c.t - c.y) * .16; c.v *= .78; c.y += c.v;
        if (Math.abs(c.y) > .002 || Math.abs(c.v) > .002) { busy = true; c.el.style.transform = "translate3d(0," + (-c.y * size * .13).toFixed(2) + "px,0) scale(" + (1 + c.y * .1).toFixed(3) + ") rotate(" + (c.y * (c.cx > mx ? 3 : -3)).toFixed(2) + "deg)"; }
        else if (c.el.style.transform) c.el.style.transform = "";
      });
      run = busy || on ? requestAnimationFrame(tick) : 0;
    }
    function place() { ch.forEach(function (c) { var s = c.el.style.transform; c.el.style.transform = ""; var r = c.el.getBoundingClientRect(); c.cx = r.left + r.width / 2; c.cy = r.top + r.height / 2 + window.scrollY; c.el.style.transform = s; }); }
    host.addEventListener("pointermove", function (e) {
      var r = h.getBoundingClientRect(), near = e.clientX > r.left - 60 && e.clientX < r.right + 60 && e.clientY > r.top - 60 && e.clientY < r.bottom + 60;
      if (near && !on) place();
      on = near; mx = e.clientX; my = e.clientY + window.scrollY; if (on && !run) run = requestAnimationFrame(tick);
    }, { passive: true });
    host.addEventListener("pointerleave", function () { on = false; });
  });

  /* ---------- cards tilt and catch the light; buttons lean towards the pointer ---------- */
  if (fine) {
    var card = null, cr = null, TILT = ".tl", MAG = ".ev-sig .ev-btn";
    var rest = function (c) { c.classList.remove("is-tl"); c.style.setProperty("--rx", "0deg"); c.style.setProperty("--ry", "0deg"); };
    document.addEventListener("pointermove", function (e) {
      var t = e.target.closest ? e.target : null, c = t && t.closest(TILT);
      if (c !== card) { if (card) rest(card); card = c; cr = c ? c.getBoundingClientRect() : null; if (c) c.classList.add("is-tl"); }
      if (card) {
        cr = card.getBoundingClientRect();
        var x = clamp((e.clientX - cr.left) / cr.width, 0, 1), y = clamp((e.clientY - cr.top) / cr.height, 0, 1), m = parseFloat(card.getAttribute("data-deg")) || Math.min(9, 2600 / Math.max(cr.width, cr.height));
        card.style.setProperty("--ry", ((x - .5) * 2 * m).toFixed(2) + "deg"); card.style.setProperty("--rx", ((.5 - y) * 2 * m).toFixed(2) + "deg");
        card.style.setProperty("--mx", (x * 100).toFixed(1) + "%"); card.style.setProperty("--my", (y * 100).toFixed(1) + "%");
      }
      var bar = t && t.closest(".sx-bar, .iv-nav");
      if (bar) { var b = bar.getBoundingClientRect(); bar.style.setProperty("--mx", (e.clientX - b.left).toFixed(0) + "px"); bar.style.setProperty("--my", (e.clientY - b.top).toFixed(0) + "px"); }
      var btn = t && t.closest(MAG);
      if (btn) { var q = btn.getBoundingClientRect(); btn.style.transform = "translate3d(" + ((e.clientX - q.left - q.width / 2) * .16).toFixed(1) + "px," + ((e.clientY - q.top - q.height / 2) * .26).toFixed(1) + "px,0)"; if (!btn.mag) { btn.mag = 1; btn.addEventListener("pointerleave", function () { btn.style.transform = ""; }); } }
    }, { passive: true });
    document.addEventListener("pointerleave", function () { if (card) { rest(card); card = null; } });
  }

  /* ---------- the running line hurries as the page is scrolled ---------- */
  var runs = [].slice.call(document.querySelectorAll(".sx-mq__run")), lastY = window.scrollY, rate = 1, want = 1, mq = 0;
  if (runs.length && runs[0].getAnimations) {
    window.addEventListener("scroll", function () { want = 1 + clamp(Math.abs(window.scrollY - lastY) / 9, 0, 7); lastY = window.scrollY; if (!mq) mq = requestAnimationFrame(hurry); }, { passive: true });
    var hurry = function () { want += (1 - want) * .06; rate += (want - rate) * .12; runs.forEach(function (r) { r.getAnimations().forEach(function (a) { a.playbackRate = rate; }); }); mq = Math.abs(rate - 1) > .01 || want > 1.02 ? requestAnimationFrame(hurry) : 0; };
  }
})();
