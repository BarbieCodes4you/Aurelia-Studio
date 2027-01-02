/* Aurelia site + app script: theme, header, drawer, reveal, toasts, copy, repeatable rows,
   colour sync, preview frames, tilt, confirm, autosave. No dependencies. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var csrf = (doc.querySelector('meta[name="csrf"]') || {}).content || "";
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  window.Aurelia = {
    csrf: csrf,
    post: function (url, data) {
      return fetch(url, {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf, "Accept": "application/json", "X-Requested-With": "fetch" },
        body: JSON.stringify(data || {})
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok) { throw new Error(j.error || "Request failed"); } return j; }); });
    },
    toast: function (msg, kind) {
      var box = doc.querySelector(".toasts");
      if (!box) { box = doc.createElement("div"); box.className = "toasts"; doc.body.appendChild(box); }
      var t = doc.createElement("div");
      t.className = "toast toast--" + (kind || "success") + " glass glass--strong";
      t.setAttribute("role", "status");
      t.innerHTML = '<i class="i i--' + (kind === "error" ? "alert" : "check") + '" aria-hidden="true"></i><span></span><button type="button" aria-label="Dismiss" data-dismiss>×</button>';
      t.querySelector("span").textContent = msg;
      box.appendChild(t);
      setTimeout(function () { t.remove(); }, 5200);
    }
  };

  // Show or hide a password (the eye beside every password box)
  doc.addEventListener("click", function (e) {
    var b = e.target.closest("[data-pw-toggle]");
    if (!b) return;
    var input = doc.getElementById(b.getAttribute("aria-controls"));
    if (!input) return;
    var show = input.type === "password";
    input.type = show ? "text" : "password";
    b.setAttribute("aria-pressed", show ? "true" : "false");
    b.setAttribute("aria-label", show ? "Hide password" : "Show password");
    var ic = b.querySelector(".i");
    if (ic) ic.className = "i " + (show ? "i--eye-off" : "i--eye");
    input.focus();
    try { var n = input.value.length; input.setSelectionRange(n, n); } catch (err) {}
  });
  // a typed password is never left showing when the form is sent
  doc.addEventListener("submit", function (e) {
    e.target.querySelectorAll && e.target.querySelectorAll("[data-pw-toggle][aria-pressed=true]").forEach(function (b) {
      var input = doc.getElementById(b.getAttribute("aria-controls"));
      if (input) input.type = "password";
    });
  }, true);

  // Shrink a photo in the browser before it is sent, so big phone photos upload quickly and never
  // hit the size limit. Resolves with the original file when it is already small, isn't a photo the
  // browser can draw (GIF animations are kept), or the browser can't do it.
  Aurelia.shrinkImage = function (file, maxSide, keepPng) {
    return new Promise(function (resolve) {
      if (!file || !/^image\/(jpeg|png|webp)$/.test(file.type) || !window.createImageBitmap || !window.HTMLCanvasElement) { resolve(file); return; }
      createImageBitmap(file).then(function (bmp) {
        var scale = Math.min(1, maxSide / Math.max(bmp.width, bmp.height));
        if (scale === 1 && file.size < 1.5 * 1024 * 1024) { resolve(file); return; }
        var c = doc.createElement("canvas");
        c.width = Math.round(bmp.width * scale); c.height = Math.round(bmp.height * scale);
        c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
        var png = keepPng && file.type === "image/png";
        c.toBlob(function (blob) {
          if (!blob || blob.size >= file.size) { resolve(file); return; }
          var name = file.name.replace(/\.[a-z0-9]+$/i, "") + (png ? ".png" : ".jpg");
          try { resolve(new File([blob], name, { type: blob.type })); } catch (err) { blob.name = name; resolve(blob); }
        }, png ? "image/png" : "image/jpeg", 0.86);
      }).catch(function () { resolve(file); });
    });
  };

  // Profile menu in the header: closes on a click elsewhere, on Escape, or after choosing a link
  doc.addEventListener("click", function (e) {
    doc.querySelectorAll("[data-profile-menu][open]").forEach(function (m) {
      if (!m.contains(e.target) || e.target.closest(".profile-menu__panel a")) m.removeAttribute("open");
    });
  });
  doc.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    doc.querySelectorAll("[data-profile-menu][open]").forEach(function (m) {
      m.removeAttribute("open");
      var s = m.querySelector("summary"); if (s) s.focus();
    });
  });

  // Profile photo: choosing a file shrinks it and saves it straight away
  doc.querySelectorAll("[data-photo-input]").forEach(function (input) {
    input.addEventListener("change", function () {
      var form = input.closest("[data-photo-form]"), file = input.files && input.files[0];
      if (!form || !file) return;
      var label = input.closest("label");
      if (label) label.classList.add("is-busy");
      Aurelia.shrinkImage(file, parseInt(input.getAttribute("data-max-side") || "640", 10)).then(function (small) {
        var fd = new FormData(form);
        fd.delete("remove");
        fd.set("photo", small, small.name || file.name);
        // getAttribute: the form's hidden field named "action" hides the form.action property
        return fetch(form.getAttribute("action") || location.pathname, { method: "POST", body: fd, credentials: "same-origin" });
      }).then(function (r) { location.href = r.url || location.href; })
        .catch(function () { if (label) label.classList.remove("is-busy"); Aurelia.toast("That photo didn't upload. Please try again.", "error"); });
    });
  });

  // Places: venue and address boxes ([data-places]) suggest matching places as you type. Picking one
  // (click, or Enter / Tab on the highlighted one) fills the venue and address and pins the map link.
  // Delegated, so it also works in programme days added on the page.
  (function () {
    var timer = 0, ctrl = null, list = null, owner = null, items = [], active = -1, lastQ = "", quiet = false;
    var session = newSession();
    function newSession() { return Math.random().toString(36).slice(2) + Date.now().toString(36); }
    function scope(el) { return el.form || el.closest("form") || doc; }
    function partner(el, key) {
      var n = el.getAttribute("data-places-" + key);
      return n ? scope(el).querySelector('[name="' + n + '"]') : null;
    }
    function fire(el) { if (el) { quiet = true; el.dispatchEvent(new Event("input", { bubbles: true })); quiet = false; } }
    function close() {
      if (list) { list.remove(); list = null; }
      if (owner) { owner.setAttribute("aria-expanded", "false"); owner.removeAttribute("aria-activedescendant"); }
      items = []; active = -1;
    }
    function open(input) {
      if (list && owner === input) return list;
      close();
      owner = input;
      list = doc.createElement("ul");
      list.className = "places-list";
      list.id = "places-" + (input.id || input.name).replace(/[^\w-]/g, "");
      list.setAttribute("role", "listbox");
      list.setAttribute("aria-label", "Matching places");
      input.parentElement.classList.add("places-anchor");
      list.style.top = (input.offsetTop + input.offsetHeight + 6) + "px";
      input.insertAdjacentElement("afterend", list);
      input.setAttribute("role", "combobox");
      input.setAttribute("aria-autocomplete", "list");
      input.setAttribute("aria-controls", list.id);
      input.setAttribute("aria-expanded", "true");
      return list;
    }
    function render(input, results, note, provider) {
      if (!results.length && !note) { close(); return; }
      var ul = open(input);
      items = results; active = results.length ? 0 : -1;
      ul.innerHTML = "";
      results.forEach(function (r, k) {
        var li = doc.createElement("li");
        li.setAttribute("role", "option"); li.id = ul.id + "-" + k;
        li.innerHTML = '<i class="i i--pin" aria-hidden="true"></i><span><b></b><small></small></span>';
        li.querySelector("b").textContent = r.name || r.address;
        li.querySelector("small").textContent = r.name ? r.address : "";
        li.addEventListener("mousedown", function (e) { e.preventDefault(); pick(input, k); });
        ul.appendChild(li);
      });
      var foot = doc.createElement("li");
      foot.className = "places-list__foot"; foot.setAttribute("role", "presentation");
      foot.innerHTML = note ? "<span></span>" : '<span><kbd>Tab</kbd> or <kbd>Enter</kbd> picks the highlighted place</span><span></span>';
      if (note) foot.firstChild.textContent = note;
      else foot.lastChild.textContent = provider === "google" ? "Google Maps" : "\u00a9 OpenStreetMap";
      ul.appendChild(foot);
      highlight(input);
      // near the bottom of the screen, scroll just enough to show the whole list (never the box off the top)
      var lr = ul.getBoundingClientRect(), ir = input.getBoundingClientRect();
      var delta = Math.min(lr.bottom - (window.innerHeight - 12), ir.top - 84);
      if (delta > 0) window.scrollBy({ top: delta, behavior: reduce ? "auto" : "smooth" });
    }
    function highlight(input) {
      if (!list) return;
      list.querySelectorAll("[role=option]").forEach(function (li, k) {
        li.setAttribute("aria-selected", k === active ? "true" : "false");
        if (k === active && li.scrollIntoView) li.scrollIntoView({ block: "nearest" });
      });
      if (active > -1) input.setAttribute("aria-activedescendant", list.id + "-" + active);
      else input.removeAttribute("aria-activedescendant");
    }
    function search(input) {
      var q = input.value.trim();
      if (q.length < 3) { close(); lastQ = ""; return; }
      if (q === lastQ && list) return;
      lastQ = q;
      if (ctrl) ctrl.abort();
      ctrl = window.AbortController ? new AbortController() : null;
      fetch("/api/places?q=" + encodeURIComponent(q) + "&s=" + session,
            { credentials: "same-origin", headers: { Accept: "application/json" }, signal: ctrl ? ctrl.signal : undefined })
        .then(function (r) { return r.json(); })
        .then(function (j) { if (doc.activeElement === input && input.value.trim() === q) render(input, j.results || [], j.error || "", j.provider); })
        .catch(function () {});
    }
    function pinUrl(r) { return "https://www.google.com/maps/search/?api=1&query=" + (+r.lat).toFixed(6) + "," + (+r.lng).toFixed(6); }
    function pick(input, k) {
      var r = items[k]; if (!r) return;
      var nameEl = partner(input, "name"), addrEl = partner(input, "address");
      if (nameEl && r.name && (input === nameEl || !nameEl.value.trim())) nameEl.value = r.name;
      if (addrEl) addrEl.value = r.address || r.label;
      close();
      lastQ = input.value.trim();
      fire(nameEl); fire(addrEl);
      var sess = session; session = newSession();
      if (r.lat != null) { setPin(input, r, pinUrl(r)); return; }
      fetch("/api/places/" + encodeURIComponent(r.id) + "?s=" + sess, { credentials: "same-origin", headers: { Accept: "application/json" } })
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (d) { if (d) setPin(input, d, d.map_url); })
        .catch(function () {});
    }
    function setPin(input, r, url) {
      var mapEl = partner(input, "map");
      if (mapEl) { mapEl.value = url; fire(mapEl); }
      showPin(input, r.lat, r.lng, r.label || [r.name, r.address].filter(Boolean).join(", "), url);
    }
    function pinBox(input, make) {
      var addrEl = partner(input, "address") || input, key = addrEl.name;
      var box = scope(input).querySelector('[data-pin-for="' + key + '"]');
      if (!box && make) {
        box = doc.createElement("div");
        box.className = "places-pin"; box.setAttribute("data-pin-for", key);
        box.setAttribute("role", "status");
        var anchor = addrEl.closest(".form-row") || addrEl.closest(".field");
        anchor.insertAdjacentElement("afterend", box);
      }
      return box;
    }
    function showPin(input, lat, lng, label, url) {
      var box = pinBox(input, true);
      box.classList.remove("is-stale");
      var hasCoords = lat != null && lng != null && !isNaN(lat) && !isNaN(lng);
      box.innerHTML = (hasCoords ? '<iframe class="places-pin__map" loading="lazy" tabindex="-1" title="Map of the pinned place"></iframe>' : "")
        + '<div class="places-pin__text"><b><i class="i i--pin" aria-hidden="true"></i> Pinned on the map</b><span class="places-pin__label"></span>'
        + '<span class="places-pin__note">Guests\u2019 map and directions open on this exact spot.</span>'
        + '<span class="places-pin__links"><a class="text-link" target="_blank" rel="noopener">Check it on Google Maps</a>'
        + '<button class="text-link" type="button" data-places-unpin>Remove pin</button></span></div>';
      if (hasCoords) {
        var d = 0.004;
        box.querySelector("iframe").src = "https://www.openstreetmap.org/export/embed.html?bbox=" + [lng - d, lat - d * 0.6, +lng + d, +lat + d * 0.6].join(",")
          + "&layer=mapnik&marker=" + lat + "," + lng;
      }
      box.querySelector(".places-pin__label").textContent = label;
      box.querySelector("a").href = url;
    }
    doc.addEventListener("input", function (e) {
      var input = e.target;
      if (quiet || !input.matches || !input.matches("[data-places]")) return;
      var box = pinBox(input, false);
      if (box && !box.classList.contains("is-stale")) {
        box.classList.add("is-stale");
        var note = box.querySelector(".places-pin__note");
        if (note) note.textContent = "You changed the venue or address. Pick a place from the list to move the pin, or keep it where it is.";
      }
      clearTimeout(timer);
      timer = setTimeout(function () { search(input); }, 220);
    });
    doc.addEventListener("keydown", function (e) {
      var input = e.target;
      if (!input.matches || !input.matches("[data-places]")) return;
      var n = items.length, isOpen = list && owner === input;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        if (!isOpen) { lastQ = ""; search(input); return; }
        if (!n) return;
        e.preventDefault();
        active = e.key === "ArrowDown" ? (active + 1) % n : (active - 1 + n) % n;
        highlight(input);
      } else if ((e.key === "Enter" || (e.key === "Tab" && !e.shiftKey)) && isOpen && active > -1) {
        e.preventDefault();
        pick(input, active);
      } else if (e.key === "Escape" && isOpen) {
        e.preventDefault();
        close();
      }
    });
    doc.addEventListener("focusout", function (e) {
      if (e.target === owner) setTimeout(function () { if (doc.activeElement !== owner) close(); }, 150);
    });
    doc.addEventListener("click", function (e) {
      var b = e.target.closest("[data-places-unpin]");
      if (!b) return;
      var box = b.closest(".places-pin"), form = box.closest("form") || doc;
      var addr = form.querySelector('[name="' + box.getAttribute("data-pin-for") + '"]');
      var mapEl = addr && partner(addr, "map");
      if (mapEl) { mapEl.value = ""; fire(mapEl); }
      box.remove();
      if (addr) addr.focus();
    });
    // a pin saved earlier shows when the page opens
    doc.querySelectorAll('[data-places="address"]').forEach(function (addr) {
      var mapEl = partner(addr, "map"), url = mapEl && mapEl.value;
      if (!url) return;
      var m = /[?&]query=(-?\d{1,2}\.\d+),\s*(-?\d{1,3}\.\d+)/.exec(url) || /@(-?\d{1,2}\.\d+),(-?\d{1,3}\.\d+)/.exec(url);
      if (m) showPin(addr, +m[1], +m[2], addr.value, url);
      else if (/query_place_id=/.test(url)) showPin(addr, null, null, addr.value, url);
    });
  })();

  // Photos that upload the moment they're chosen ([data-instant-upload]): shrunk in the browser, stored,
  // shown in place, and the live preview reloads and scrolls to them
  doc.addEventListener("change", function (e) {
    var input = e.target;
    if (!input.matches || !input.matches("[data-instant-upload]") || !input.files || !input.files[0]) return;
    var kind = input.getAttribute("data-instant-upload"), field = input.closest("[data-upload-field]");
    var drop = input.closest(".file-drop"), label = drop && drop.querySelector("[data-drop-label]");
    var form = input.form, file = input.files[0];
    if (drop) drop.classList.add("is-busy");
    if (label) { label.setAttribute("data-was", label.textContent); label.textContent = "Uploading\u2026"; }
    var failed = "That photo didn't upload. Please try again.";
    Aurelia.shrinkImage(file, parseInt(input.getAttribute("data-max-side") || "2400", 10), input.hasAttribute("data-keep-png")).then(function (small) {
      var fd = new FormData();
      fd.append("file", small, small.name || file.name);
      return fetch(input.getAttribute("data-upload-url"), { method: "POST", body: fd, credentials: "same-origin",
        headers: { "X-CSRF-Token": csrf, "Accept": "application/json", "X-Requested-With": "fetch" } });
    }).then(function (r) {
      return r.json().catch(function () { throw new Error(r.status === 413 ? "That photo is too big. Try a smaller one." : failed); });
    }).then(function (j) {
      if (!j.ok) throw new Error(j.error || failed);
      input.value = "";
      var thumb = field && field.querySelector("[data-thumb]");
      if (thumb) thumb.innerHTML = j.html;
      if (label) label.setAttribute("data-was", label.getAttribute("data-was").replace(/^Upload/, "Replace"));
      var sel = form && form.querySelector("select[name=background]");
      if (sel && j.background) sel.value = j.background;
      Aurelia.toast({ hero: "Photo added. Here it is in your preview.", background: "Background photo added behind your welcome.",
                      logo: "Logo added above your names." }[kind] || "Uploaded.");
      Aurelia.refreshPreview(kind === "hero" ? "ev-photo" : "welcome");
    }).catch(function (err) {
      Aurelia.toast(err && err.message && err.message.length < 140 ? err.message : failed, "error");
    }).then(function () {
      if (drop) drop.classList.remove("is-busy");
      if (label && label.getAttribute("data-was")) label.textContent = label.getAttribute("data-was");
      var names = drop && drop.querySelector("[data-files]"); if (names) names.textContent = "";
    });
  });
  // Photo pickers marked [data-shrink]: big phone photos are made smaller in the browser as soon as they're
  // chosen, so they upload quickly and never hit the size limit (the form then sends the small copies)
  doc.addEventListener("change", function (e) {
    var input = e.target;
    if (!input.matches || !input.matches("input[type=file][data-shrink]") || input._shrunk || !window.DataTransfer) return;
    var files = Array.prototype.slice.call(input.files || []);
    if (!files.length) return;
    var form = input.form, btns = form ? form.querySelectorAll("button[type=submit]") : [];
    btns.forEach(function (b) { b.disabled = true; });
    Promise.all(files.map(function (f) { return Aurelia.shrinkImage(f, parseInt(input.getAttribute("data-max-side") || "2000", 10)); }))
      .then(function (small) {
        var dt = new DataTransfer();
        small.forEach(function (f, k) { dt.items.add(f instanceof File ? f : new File([f], files[k].name, { type: f.type })); });
        input._shrunk = true; input.files = dt.files; input._shrunk = false;
      }).catch(function () {}).then(function () { btns.forEach(function (b) { b.disabled = false; }); });
  });

  // Reload the live preview and, once it has loaded, bring a part of the page into view
  Aurelia.refreshPreview = function (targetId) {
    var live = doc.querySelector("[data-live-preview]"); if (!live) return;
    if (targetId) live.addEventListener("load", function once() {
      live.removeEventListener("load", once);
      try { var el = live.contentDocument.getElementById(targetId); if (el) el.scrollIntoView({ block: "center" }); } catch (err) {}
    });
    live.src = live.src;
  };

  // Main photo: tap (or use the arrow keys on) the spot that must always stay in view when it's cropped to fit
  function setFocus(box, x, y) {
    x = Math.round(Math.min(100, Math.max(0, x))); y = Math.round(Math.min(100, Math.max(0, y)));
    var dot = box.querySelector(".focus-pick__dot"), val = x + "% " + y + "%";
    if (dot) { dot.style.left = x + "%"; dot.style.top = y + "%"; }
    box.setAttribute("aria-valuetext", val);
    var form = box.closest("form"), input = form && form.querySelector("[data-photo-focus]");
    if (input) { input.value = val; input.dispatchEvent(new Event("change", { bubbles: true })); }
  }
  doc.addEventListener("click", function (e) {
    var box = e.target.closest("[data-focus-pick]"); if (!box) return;
    var r = box.getBoundingClientRect();
    setFocus(box, (e.clientX - r.left) / r.width * 100, (e.clientY - r.top) / r.height * 100);
  });
  doc.addEventListener("keydown", function (e) {
    var box = e.target.closest && e.target.closest("[data-focus-pick]"); if (!box) return;
    var step = { ArrowLeft: [-5, 0], ArrowRight: [5, 0], ArrowUp: [0, -5], ArrowDown: [0, 5] }[e.key]; if (!step) return;
    e.preventDefault();
    var dot = box.querySelector(".focus-pick__dot");
    setFocus(box, parseFloat(dot.style.left) + step[0], parseFloat(dot.style.top) + step[1]);
  });

  // Suggestions you can take with Tab. A box marked [data-suggest] shows its suggestion as grey text; Tab in
  // the empty box copies it in, and typing the start of it shows the rest in grey for Tab to finish. Shift+Tab
  // never fills, Escape hides the suggestion until you leave the box, and once it's taken Tab moves on as usual.
  // Phones have no Tab key: the "Use suggestion" chip does the same. A box can follow another field:
  // [data-suggest-key="dress_code"] with [data-suggest-map] suggests the words for that field's value.
  var touchOnly = window.matchMedia("(pointer: coarse)").matches && !finePointer, sgLive;
  var GHOST = ["fontFamily", "fontSize", "fontWeight", "fontStyle", "letterSpacing", "wordSpacing", "lineHeight", "textTransform", "textIndent",
    "paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "borderTopWidth", "borderRightWidth", "borderBottomWidth", "borderLeftWidth"];
  function sgSay(t) {
    if (!sgLive) { sgLive = doc.createElement("div"); sgLive.className = "sr-only"; sgLive.setAttribute("aria-live", "polite"); doc.body.appendChild(sgLive); }
    sgLive.textContent = ""; setTimeout(function () { sgLive.textContent = t; }, 40);
  }
  function sgText(el) {
    var key = el.getAttribute("data-suggest-key");
    if (key) {
      var src = el.form && el.form.elements[key], map = {};
      try { map = JSON.parse(el.getAttribute("data-suggest-map") || "{}"); } catch (x) { /* no suggestion */ }
      return (src && map[src.value]) || "";
    }
    return el.getAttribute("data-suggest") || "";
  }
  function sgRest(el) {               // what Tab would add, or null when there's nothing to take
    if (el._sgOff || el.readOnly || el.disabled) return null;
    var s = sgText(el), v = el.value;
    if (!s) return null;
    if (!v.trim()) return s;
    return v.length < s.length && s.slice(0, v.length).toLowerCase() === v.toLowerCase() ? s.slice(v.length) : null;
  }
  function sgPaint(el) {
    var sg = el._sg; if (!sg) return;
    var r = doc.activeElement === el ? sgRest(el) : null, v = el.value, area = el.tagName === "TEXTAREA";
    sg.chip.classList.toggle("is-on", r !== null);
    var ghostOn = r !== null && v.trim() !== "" && (area || el.scrollWidth <= el.clientWidth + 1);   // an empty box shows it as its placeholder
    sg.ghost.hidden = !ghostOn;
    if (!ghostOn) return;
    var cs = getComputedStyle(el), gs = sg.ghost.style;
    GHOST.forEach(function (k) { gs[k] = cs[k]; });
    gs.width = el.offsetWidth + "px"; gs.height = el.offsetHeight + "px";
    if (area) {                       // a scroll bar narrows the text: leave the same room
      var bar = el.offsetWidth - el.clientWidth - parseFloat(cs.borderLeftWidth) - parseFloat(cs.borderRightWidth);
      gs.paddingRight = (parseFloat(cs.paddingRight) + Math.max(0, bar)) + "px";
    }
    sg.ghost.firstChild.textContent = v; sg.ghost.lastChild.textContent = r;
    sg.ghost.scrollTop = el.scrollTop;
  }
  function sgTake(el) {
    var r = sgRest(el); if (r === null) return;
    el.value = el.value.trim() ? el.value + r : sgText(el);
    var end = el.value.length;
    try { el.setSelectionRange(end, end); } catch (x) { /* not a text box */ }
    if (el.tagName === "TEXTAREA") el.scrollTop = el.scrollHeight;
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    sgPaint(el);
    sgSay("Suggestion added. Edit it as you like.");
  }
  function sgSetup(el) {
    if (el._sg) return;
    var field = el.closest(".field") || el.parentNode, wrap = doc.createElement("span");
    wrap.className = "suggest-wrap";
    el.parentNode.insertBefore(wrap, el); wrap.appendChild(el);
    var ghost = doc.createElement("span");
    ghost.className = "suggest-ghost" + (el.tagName === "TEXTAREA" ? " suggest-ghost--area" : "");
    ghost.setAttribute("aria-hidden", "true"); ghost.hidden = true;
    ghost.innerHTML = '<span class="suggest-ghost__typed"></span><span class="suggest-ghost__rest"></span>';
    wrap.appendChild(ghost);
    var chip = doc.createElement("button");
    chip.type = "button"; chip.className = "suggest-chip"; chip.tabIndex = -1;
    chip.id = (el.id || "sg-" + Math.random().toString(36).slice(2, 8)) + "-suggest";
    chip.innerHTML = '<i class="i i--sparkle" aria-hidden="true"></i>' + (touchOnly ? "Use suggestion" : "<kbd>Tab</kbd> to use suggestion");
    field.classList.add("has-suggest");
    field.appendChild(chip);
    el.setAttribute("aria-describedby", ((el.getAttribute("aria-describedby") || "") + " " + chip.id).trim());
    chip.addEventListener("mousedown", function (e) { e.preventDefault(); });   // the box keeps focus (and the phone keyboard)
    chip.addEventListener("click", function () { el._sgOff = false; sgTake(el); el.focus(); });
    el._sg = { ghost: ghost, chip: chip };
  }
  doc.querySelectorAll("[data-suggest]").forEach(sgSetup);
  doc.addEventListener("keydown", function (e) {
    var el = e.target; if (!el._sg) return;
    if (e.key === "Tab" && !e.shiftKey && !e.altKey && !e.ctrlKey && !e.metaKey && !e.isComposing && sgRest(el) !== null) {
      e.preventDefault(); sgTake(el);
    } else if (e.key === "Escape" && sgRest(el) !== null) {
      el._sgOff = true; sgPaint(el);
    }
  });
  doc.addEventListener("focusin", function (e) { var el = e.target; if (el._sg) { el._sgOff = false; sgPaint(el); } });
  doc.addEventListener("focusout", function (e) {
    var el = e.target; if (!el._sg) return;
    setTimeout(function () { if (doc.activeElement !== el) { el._sg.chip.classList.remove("is-on"); el._sg.ghost.hidden = true; } }, 150);
  });
  doc.addEventListener("input", function (e) { if (e.target._sg) sgPaint(e.target); });
  doc.addEventListener("scroll", function (e) { var el = e.target; if (el && el._sg && !el._sg.ghost.hidden) el._sg.ghost.scrollTop = el.scrollTop; }, true);
  doc.addEventListener("change", function (e) {     // a box that follows this field shows the matching suggestion
    var n = e.target.name, form = e.target.form; if (!n || !form) return;
    form.querySelectorAll('[data-suggest-key="' + (window.CSS && CSS.escape ? CSS.escape(n) : n) + '"]').forEach(function (el) {
      el.placeholder = sgText(el) || el.getAttribute("data-suggest-example") || "";
    });
  });

  // Theme
  doc.addEventListener("click", function (e) {
    var b = e.target.closest("[data-theme-toggle]");
    if (!b) return;
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("aurelia-theme-v1", next); } catch (err) {}
  });

  // Header glass after 40px
  var header = doc.querySelector("[data-header]");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 40); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // Drawer
  var drawer = doc.getElementById("drawer"), opener = null;
  doc.addEventListener("click", function (e) {
    if (e.target.closest("[data-drawer-open]") && drawer) { opener = e.target.closest("[data-drawer-open]"); drawer.showModal(); }
    if (e.target.closest("[data-drawer-close]") && drawer) { drawer.close(); }
    if (drawer && e.target === drawer) { drawer.close(); }
  });
  if (drawer) drawer.addEventListener("close", function () { if (opener) opener.focus(); });

  // Toasts
  doc.addEventListener("click", function (e) {
    var d = e.target.closest("[data-dismiss]");
    if (d) d.closest(".toast").remove();
  });
  doc.querySelectorAll(".toast").forEach(function (t) { setTimeout(function () { t.remove(); }, 6500); });

  // Focus the first error summary
  var errs = doc.querySelector("[data-focus]");
  if (errs) errs.focus();

  // Reveal on scroll
  var reveals = doc.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, parent = el.parentElement;
        if (parent && parent.hasAttribute("data-stagger")) {
          var idx = Array.prototype.indexOf.call(parent.children, el);
          el.style.transitionDelay = Math.min(idx, 4) * 60 + "ms";
        }
        el.classList.add("is-visible");
        io.unobserve(el);
      });
    }, { threshold: 0.15, rootMargin: "0px 0px -10% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-visible"); });
  }

  // Copy buttons: data-copy="text" or data-copy-target="#id"
  doc.addEventListener("click", function (e) {
    var b = e.target.closest("[data-copy], [data-copy-target]");
    if (!b) return;
    var text = b.getAttribute("data-copy");
    if (!text) { var t = doc.querySelector(b.getAttribute("data-copy-target")); text = t ? (t.value || t.textContent) : ""; }
    var done = function () { Aurelia.toast(b.getAttribute("data-copied") || "Copied to clipboard"); };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, function () { fallback(text); done(); }); }
    else { fallback(text); done(); }
  });
  function fallback(text) {
    var ta = doc.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
    doc.body.appendChild(ta); ta.select(); try { doc.execCommand("copy"); } catch (err) {} ta.remove();
  }

  // Confirm before destructive submits
  doc.addEventListener("submit", function (e) {
    var f = e.target, msg = f.getAttribute("data-confirm");
    if (msg && !window.confirm(msg)) { e.preventDefault(); return; }
    var btn = f.querySelector('button[type="submit"]:not([formnovalidate])');
    if (btn && !f.hasAttribute("data-no-busy")) { setTimeout(function () { btn.setAttribute("aria-disabled", "true"); }, 0); }
  });
  doc.addEventListener("click", function (e) {
    var a = e.target.closest("[data-confirm-click]");
    if (a && !window.confirm(a.getAttribute("data-confirm-click"))) e.preventDefault();
  });

  // Colour inputs mirror their hex text field
  doc.querySelectorAll("input[type=color][data-sync]").forEach(function (c) {
    var t = c.parentElement.querySelector('input[name="' + c.getAttribute("data-sync") + '"]');
    c.addEventListener("input", function () { t.value = c.value.toUpperCase(); t.dispatchEvent(new Event("change", { bubbles: true })); });
    t.addEventListener("input", function () { if (/^#[0-9a-f]{6}$/i.test(t.value)) c.value = t.value; });
  });

  // Repeatable rows: <div data-repeat="prefix"> with <template> and [data-add-row]
  doc.querySelectorAll("[data-repeat]").forEach(function (wrap) {
    var tpl = wrap.querySelector("template"), list = wrap.querySelector("[data-rows]");
    var add = wrap.querySelector("[data-add-row]");
    var max = parseInt(wrap.getAttribute("data-max") || "200", 10);
    function next() { var n = parseInt(wrap.getAttribute("data-next") || list.children.length, 10); wrap.setAttribute("data-next", n + 1); return n; }
    if (add) add.addEventListener("click", function () {
      if (list.children.length >= max) { Aurelia.toast("Your package allows " + max + " here.", "error"); return; }
      var html = tpl.innerHTML.replace(/__i__/g, next());
      list.insertAdjacentHTML("beforeend", html);
      var first = list.lastElementChild.querySelector("input, select, textarea"); if (first) first.focus();
    });
    wrap.addEventListener("click", function (e) {
      var rm = e.target.closest("[data-remove-row]");
      if (rm) rm.closest(".repeat__row").remove();
    });
  });

  // Preview frame device toggle + refresh
  doc.querySelectorAll("[data-preview]").forEach(function (box) {
    var frame = box.querySelector("iframe");
    box.addEventListener("click", function (e) {
      var b = e.target.closest("[data-device]");
      if (b && b.tagName === "BUTTON") {
        box.setAttribute("data-device", b.getAttribute("data-device"));
        box.querySelectorAll("button[data-device]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      }
      if (e.target.closest("[data-refresh]")) { frame.src = frame.src; }
    });
  });

  // The address of a template's sample website in another colour or culture
  function inLook(src, key) { return src.replace(/&palette=[a-z-]*/, "") + "&palette=" + key; }

  // A template's own page: choosing a colour or a culture changes the preview in place, at the spot the visitor had
  // reached, and carries the choice to "Use this template" (the links still work without JS)
  doc.querySelectorAll(".look-pick").forEach(function (pick) {
    var view = pick.closest("[data-view], main") || doc, picks = [].slice.call(pick.querySelectorAll("[data-look]")), box = view.querySelector("[data-preview]");
    if (!picks.length || !box) return;
    var stage = box.querySelector(".preview-frame__stage"), all = pick.querySelector("[data-look-all]"), note = pick.querySelector("[data-look-note]");
    function put(a, name, key) { if (a.search) { var u = new URL(a.href); u.searchParams.set(name, key); a.href = u.pathname + u.search; } }
    picks.forEach(function (a) {
      a.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        var key = a.getAttribute("data-look"), cult = !!pick.querySelector('.seg [data-look="' + key + '"]:not([data-look-all])');
        picks.forEach(function (o) {
          if (o === all ? !cult : o.getAttribute("data-look") === key) o.setAttribute("aria-current", "true"); else o.removeAttribute("aria-current");
        });
        if (note) note.textContent = a.getAttribute("data-note") || "";
        view.querySelectorAll("[data-look-use]").forEach(function (o) { put(o, "palette", key); });
        view.querySelectorAll("[data-look-keep]").forEach(function (o) { put(o, "style", key); });
        if (history.replaceState) { var u = new URL(location.href); u.searchParams.set("style", key); history.replaceState(null, "", u.pathname + u.search); }
        var old = [].slice.call(stage.querySelectorAll("iframe")), f = old[0].cloneNode(false), y = 0;
        try { y = old[0].contentWindow.scrollY; } catch (x) { /* not ready yet */ }
        old.slice(1).forEach(function (o) { o.remove(); });  // one chosen a moment ago that hasn't opened yet
        f.className = "is-coming"; f.src = inLook(old[0].getAttribute("src"), key);
        f.addEventListener("load", function () {
          if (!f.isConnected) return;
          if (y) f.contentWindow.scrollTo({ top: y, behavior: "instant" });
          f.classList.remove("is-coming"); setTimeout(function () { old[0].remove(); }, 450);
        });
        stage.appendChild(f);
      });
    });
  });

  // Cultural edition chips beside a sample switch that sample in place (the links still work without JS)
  doc.querySelectorAll("[data-culture-frame]").forEach(function (frame) {
    var fig = frame.closest("figure"); if (!fig) return;
    fig.querySelectorAll("[data-culture]").forEach(function (chip) {
      chip.addEventListener("click", function (e) {
        e.preventDefault();
        var key = chip.getAttribute("data-culture");
        frame.src = inLook(frame.getAttribute("src"), key);
        fig.querySelectorAll("[data-culture]").forEach(function (c) {
          if (c === chip) { c.setAttribute("aria-current", "true"); } else { c.removeAttribute("aria-current"); }
        });
      });
    });
  });

  // Scale fixed-size iframes (template thumbnails, showcase devices) to their box
  function fit() {
    doc.querySelectorAll("[data-fit]").forEach(function (box) {
      var f = box.querySelector("iframe"); if (!f) return;
      var w = parseInt(f.getAttribute("width"), 10) || 1280;
      var s = box.clientWidth / w;
      f.style.width = w + "px";
      f.style.height = Math.ceil(box.clientHeight / s) + "px";
      f.style.transform = "scale(" + s + ")";
    });
  }
  fit();
  window.addEventListener("resize", fit);

  // Template cards. Each shows a picture of its opening. Point at one (or, on a phone, bring it to the middle of the
  // screen) and the real website wakes up in the picture's place: it answers to the pointer, and once the pointer rests
  // it glides down the page. Pointing at a colour shows it in that colour. One runs at a time and a few are kept ready.
  // With reduced motion or a data saver on, the pictures stay pictures.
  (function () {
    var net = navigator.connection || {}, cards = [].slice.call(doc.querySelectorAll(".tpl-card")).filter(function (c) { return c.querySelector("[data-live]"); });
    if (!cards.length || reduce || net.saveData || !("IntersectionObserver" in window)) return;
    var keep = finePointer ? 4 : 1, made = [], now = null, raf = 0, last = 0, rest = 0, y = 0, pace = 0;
    function stageOf(c) { return c.querySelector("[data-live]"); }
    function frameOf(c) { var f = stageOf(c).querySelectorAll("iframe"); return f[f.length - 1]; }      // the newest: a colour on its way in
    function site(c) { var f = frameOf(c); try { return f && f.ready && f.contentWindow.sxRun ? f.contentWindow : null; } catch (e) { return null; } }
    function marks(c) { c.querySelectorAll(".is-on").forEach(function (d) { d.classList.remove("is-on"); }); }
    function close(c) { stageOf(c).querySelectorAll("iframe").forEach(function (f) { f.remove(); }); c.classList.remove("is-live"); marks(c); made = made.filter(function (m) { return m !== c; }); }
    function open(c, src) {
      var stage = stageOf(c), f = frameOf(c); src = src || (f ? f.getAttribute("src") : stage.getAttribute("data-live"));
      if (!f || f.getAttribute("src") !== src) {
        stage.querySelectorAll("iframe:not(.is-shown)").forEach(function (o) { o.remove(); });          // one that never got to open
        f = doc.createElement("iframe"); f.width = 1280; f.tabIndex = -1; f.setAttribute("aria-hidden", "true");
        f.addEventListener("load", function () { this.ready = true; if (now === c && frameOf(c) === this) wake(c); next(); });
        f.src = src; stage.appendChild(f); fit();
      }
      made = [c].concat(made.filter(function (m) { return m !== c; }));
      while (made.length > keep) close(made[made.length - 1]);
    }
    function wake(c) {
      var w = site(c), f = frameOf(c); if (!w) return;       // still loading: its load event calls back
      y = 0; pace = 0; rest = 2400; last = 0;
      w.sxRun(true);
      requestAnimationFrame(function () { requestAnimationFrame(function () {
        if (now !== c || frameOf(c) !== f) return;
        f.classList.add("is-shown"); c.classList.add("is-live");
        setTimeout(function () { stageOf(c).querySelectorAll("iframe").forEach(function (o) { if (o !== f && o.classList.contains("is-shown")) o.remove(); }); }, 420);
      }); });
      if (finePointer && !raf) raf = requestAnimationFrame(glide);
    }
    function play(c, src) { if (now && now !== c) stop(now); now = c; open(c, src); wake(c); }
    function stop(c) {
      if (now === c) now = null;
      c.classList.remove("is-live", "is-tilt");
      setTimeout(function () { var w = now !== c && site(c); if (w) { w.sxPoint(); w.sxRun(false); w.scrollTo({ top: 0, behavior: "instant" }); } }, 380);
    }
    function glide(t) {
      raf = 0; var w = now && site(now); if (!w || doc.hidden) return;
      var gone = last ? t - last : 0, dt = Math.min(50, gone), max = w.document.documentElement.scrollHeight - w.innerHeight; last = t;
      if (rest > 0) { rest -= Math.min(400, gone); pace = 0; if (rest <= 0 && y >= max) { y = 0; rest = 2400; w.scrollTo({ top: 0, behavior: "smooth" }); } }
      else { pace = Math.min(.34, pace + dt * .0004); y = Math.min(max, y + dt * pace); w.scrollTo({ top: y, behavior: "instant" }); if (y >= max) rest = 1600; }
      raf = requestAnimationFrame(glide);
    }
    doc.addEventListener("visibilitychange", function () { last = 0; if (!doc.hidden && now && finePointer && !raf) raf = requestAnimationFrame(glide); });
    cards.forEach(function (c) {
      var tag = doc.createElement("span"); tag.className = "tpl-card__live"; tag.setAttribute("aria-hidden", "true"); tag.textContent = "Live preview"; stageOf(c).appendChild(tag);
      if (!finePointer) return;
      var colour = function (e) {
        var d = e.target.closest("[data-palette], [data-culture]"); if (!d) return;
        var key = d.getAttribute("data-palette") || d.getAttribute("data-culture");
        marks(c); d.classList.add("is-on");
        play(c, inLook(stageOf(c).getAttribute("data-live"), key));
      };
      c.addEventListener("pointerenter", function () { play(c); });
      c.addEventListener("pointerleave", function () { stop(c); });
      c.addEventListener("pointerover", colour);
      c.addEventListener("focusin", function (e) { if (now !== c) play(c); colour(e); });
      c.addEventListener("focusout", function (e) { if (!c.contains(e.relatedTarget) && !c.matches(":hover")) stop(c); });
      c.addEventListener("pointermove", function (e) {
        var b = c.getBoundingClientRect(), s = stageOf(c).getBoundingClientRect(), w = now === c && site(c);
        c.classList.add("is-tilt");
        c.style.setProperty("--ry", (((e.clientX - b.left) / b.width - .5) * 5).toFixed(2) + "deg"); c.style.setProperty("--rx", ((.5 - (e.clientY - b.top) / b.height) * 4).toFixed(2) + "deg");
        if (w && y === 0) rest = 2000;
        if (w && e.clientY < s.bottom) w.sxPoint((e.clientX - s.left) / s.width * w.innerWidth, (e.clientY - s.top) / s.height * w.innerHeight); else if (w) w.sxPoint();
      }, { passive: true });
    });
    // ready the cards in view, one after another, so the first touch of the pointer is answered at once
    var seen = [], warm = finePointer && !/2g|3g/.test(net.effectiveType || "");
    function next() {
      if (!warm || made.some(function (m) { var f = frameOf(m); return f && !f.ready; })) return;
      var c = seen.filter(function (s) { return !frameOf(s); })[0];
      if (c && made.length < keep) open(c);
    }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var c = e.target.closest(".tpl-card");
        seen = seen.filter(function (s) { return s !== c; }); if (e.isIntersecting) seen.push(c);
        if (finePointer && !e.isIntersecting && c !== now && frameOf(c)) close(c);
        if (!finePointer) { if (e.isIntersecting) setTimeout(function () { if (seen.indexOf(c) > -1 && now !== c) play(c); }, 300); else if (now === c) { stop(c); } }
      });
      if (finePointer) next();
    }, finePointer ? { rootMargin: "120px 0px" } : { rootMargin: "-46% 0px -46% 0px" });
    var start = function () { setTimeout(function () { cards.forEach(function (c) { io.observe(stageOf(c)); }); }, 500); };
    if (doc.readyState === "complete") start(); else window.addEventListener("load", start);
  })();

  // The review step's phone glides through the whole website, rests at the end, then returns to the top.
  // Only while it's on screen, and not at all for anyone who prefers less motion (they see the opening).
  doc.querySelectorAll("iframe[data-autoscroll]").forEach(function (f) {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var on = !("IntersectionObserver" in window), raf = 0, last = 0, y = 0, rest = 2600;
    function tick(t) {
      raf = 0;
      var w = f.contentWindow, de;
      try { de = w.document.documentElement; } catch (e) { return; }
      if (!on || doc.hidden || !de) { last = 0; return; }
      de.style.scrollBehavior = "auto";                      // the website scrolls smoothly by itself; not here
      var dt = last ? Math.min(50, t - last) : 0, max = de.scrollHeight - w.innerHeight;
      last = t;
      if (rest > 0) { rest -= dt; }
      else if (y >= max) { y = 0; rest = 2600; w.scrollTo({ top: 0, behavior: "smooth" }); }
      else { y = Math.min(max, y + dt * 0.11); w.scrollTo(0, y); if (y >= max) rest = 2200; }
      raf = requestAnimationFrame(tick);
    }
    function go() { if (!raf && on) raf = requestAnimationFrame(tick); }
    if (!on) new IntersectionObserver(function (es) { on = es[0].isIntersecting; go(); }).observe(f);
    f.addEventListener("load", function () { y = 0; rest = 2600; go(); });
    doc.addEventListener("visibilitychange", go);
    go();
  });

  // File drop zones show chosen file names
  doc.querySelectorAll(".file-drop").forEach(function (z) {
    var input = z.querySelector("input[type=file]"), label = z.querySelector("[data-files]");
    if (!input) return;
    ["dragenter", "dragover"].forEach(function (ev) { z.addEventListener(ev, function (e) { e.preventDefault(); z.classList.add("is-over"); }); });
    ["dragleave", "drop"].forEach(function (ev) { z.addEventListener(ev, function () { z.classList.remove("is-over"); }); });
    z.addEventListener("drop", function (e) { e.preventDefault(); input.files = e.dataTransfer.files; input.dispatchEvent(new Event("change")); });
    input.addEventListener("change", function () {
      if (label) label.textContent = Array.prototype.map.call(input.files, function (f) { return f.name; }).join(", ") || "";
    });
  });

  // Auto-submit selects (filters)
  doc.querySelectorAll("[data-autosubmit]").forEach(function (el) {
    el.addEventListener("change", function () { el.form.requestSubmit ? el.form.requestSubmit() : el.form.submit(); });
  });

  // Template gallery filter (client side)
  var filterBar = doc.querySelector("[data-filter-bar]");
  if (filterBar) {
    filterBar.addEventListener("click", function (e) {
      var b = e.target.closest("[data-filter]"); if (!b) return;
      var val = b.getAttribute("data-filter");
      filterBar.querySelectorAll("[data-filter]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      doc.querySelectorAll("[data-groups]").forEach(function (card) {
        card.hidden = !(val === "all" || card.getAttribute("data-groups").split(" ").indexOf(val) > -1);
      });
      fit();
      if (history.replaceState) history.replaceState(null, "", val === "all" ? location.pathname : "?category=" + val);
    });
  }

  // Hero orbit tilt (fine pointers only)
  var orbit = doc.querySelector("[data-tilt]");
  if (orbit && finePointer && !reduce) {
    var phone = orbit.querySelector(".phone"), tiles = orbit.querySelectorAll(".float-tile"), raf = 0, px = 0, py = 0;
    orbit.addEventListener("pointermove", function (e) {
      var r = orbit.getBoundingClientRect();
      px = (e.clientX - r.left) / r.width - .5; py = (e.clientY - r.top) / r.height - .5;
      if (!raf) raf = requestAnimationFrame(apply);
    });
    orbit.addEventListener("pointerleave", function () { px = py = 0; if (!raf) raf = requestAnimationFrame(apply); });
    function apply() {
      raf = 0;
      phone.style.transform = "rotateY(" + (px * 10) + "deg) rotateX(" + (-py * 8) + "deg)";
      tiles.forEach(function (t, k) { var d = (k + 1) * 6; t.style.transform = "translate(" + (px * d) + "px," + (py * d) + "px)"; });
    }
  }

  // Count-up numbers
  var counters = doc.querySelectorAll("[data-count]");
  if (counters.length && "IntersectionObserver" in window && !reduce) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, end = parseFloat(el.getAttribute("data-count")), t0 = performance.now();
        (function step(t) {
          var p = Math.min(1, (t - t0) / 1200), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
          el.textContent = v.toLocaleString("en-ZA");
          if (p < 1) requestAnimationFrame(step);
        })(t0);
        co.unobserve(el);
      });
    }, { threshold: .5 });
    counters.forEach(function (c) { co.observe(c); });
  }

  // Simple show/hide toggles: data-toggle="#id"
  doc.addEventListener("change", function (e) {
    var el = e.target;
    if (el.hasAttribute && el.hasAttribute("data-reveals")) {
      var target = doc.querySelector(el.getAttribute("data-reveals"));
      if (target) target.hidden = el.type === "checkbox" ? !el.checked : !el.value;
    }
  });

  // Door check-in: find a guest as you type, tick them in without reloading, and keep in step with
  // other helpers' phones (every 20 seconds, and whenever the page comes back into view).
  var door = doc.querySelector("[data-door]");
  if (door) {
    var droot = door.getAttribute("data-door-root"), dlist = door.querySelector("[data-door-list]");
    var dq = door.querySelector("[data-door-search]"), dnone = door.querySelector("[data-door-none]"), dfilter = "all";
    var fold = function (s) { return (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); };
    var drows = function () { return dlist ? Array.prototype.slice.call(dlist.querySelectorAll(".door-row")) : []; };
    var dapply = function () {
      var words = fold(dq ? dq.value : "").split(/\s+/).filter(Boolean), shown = 0;
      drows().forEach(function (r) {
        var hay = fold(r.getAttribute("data-search")), here = r.getAttribute("data-here") === "1";
        var ok = words.every(function (w) { return hay.indexOf(w) !== -1; }) &&
          (dfilter === "all" || (dfilter === "in" ? here : (!here && r.getAttribute("data-going") === "1")));
        r.hidden = !ok;
        if (ok) shown++;
      });
      if (dnone) dnone.hidden = shown > 0;
    };
    var dtext = function (sel, v) { door.querySelectorAll(sel).forEach(function (el) { el.textContent = v; }); };
    var dcounts = function (c) {
      dtext("[data-door-here]", c.here); dtext("[data-door-people]", c.people);
      dtext("[data-door-parties-here]", c.parties_here); dtext("[data-door-parties]", c.parties);
      dtext("[data-door-to-arrive]", c.to_arrive);
      var bar = door.querySelector("[data-door-bar]");
      if (bar) bar.style.setProperty("--p", c.people ? (c.here / c.people).toFixed(4) : 0);
    };
    var dmark = function (r, here, time) {
      r.setAttribute("data-here", here ? "1" : "0");
      var t = r.querySelector("[data-door-time]");
      if (t) t.textContent = time || "";
    };
    if (dq) dq.addEventListener("input", dapply);
    door.querySelectorAll("[data-door-filter]").forEach(function (b) {
      b.addEventListener("click", function () {
        dfilter = b.getAttribute("data-door-filter");
        door.querySelectorAll("[data-door-filter]").forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
        dapply();
      });
    });
    if (dlist && window.fetch) dlist.addEventListener("submit", function (e) {
      var form = e.target, r = form.closest(".door-row");
      if (!r) return;
      e.preventDefault();
      r.classList.add("is-busy");
      fetch(form.getAttribute("action"), { method: "POST", credentials: "same-origin", body: new URLSearchParams(new FormData(form)),
                                           headers: { "Accept": "application/json", "X-Requested-With": "fetch" } })
        .then(function (res) { if (!res.ok) { throw new Error(String(res.status)); } return res.json(); })
        .then(function (j) {
          dmark(r, j.here, j.time); dcounts(j.counts); dapply();
          r.classList.remove("is-new");
          if (j.here) { void r.offsetWidth; r.classList.add("is-new"); }
          window.Aurelia.toast(j.message);
        })
        .catch(function () { window.Aurelia.toast("That didn't go through. Check the connection and try again.", "error"); })
        .then(function () { r.classList.remove("is-busy"); });
    });
    var dpoll = function () {
      if (doc.hidden || !window.fetch) return;
      fetch(droot + "/state", { credentials: "same-origin", cache: "no-store", headers: { "Accept": "application/json" } })
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (j) {
          if (!j) return;
          drows().forEach(function (r) {
            if (r.classList.contains("is-busy")) return;
            var t = j.here[r.getAttribute("data-id")];
            dmark(r, t !== undefined, t);
          });
          dcounts(j.counts); dapply();
          var stale = door.querySelector("[data-door-stale]");
          if (stale) stale.hidden = j.total <= drows().length;
        })
        .catch(function () {});
    };
    setInterval(dpoll, 20000);
    doc.addEventListener("visibilitychange", function () { if (!doc.hidden) dpoll(); });
  }
})();
