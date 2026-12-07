/* Elite Chippy & Maintenance — site behaviour (no dependencies) */
(function () {
  "use strict";
  var ENDPOINT = document.body.getAttribute("data-endpoint") || "/api/send.php";
  var PHONE = "0428 259 463", TEL = "tel:+61428259463";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  $$("[data-year]").forEach(function (e) { e.textContent = new Date().getFullYear(); });

  /* ---------- header, mobile nav, mobile bar ---------- */
  var hdr = $(".site-header"), bar = $(".mobile-bar"), nav = $("#nav"), menuBtn = $(".menu-btn");
  function onScroll() {
    var y = window.scrollY;
    hdr && hdr.classList.toggle("scrolled", y > 10);
    bar && bar.classList.toggle("show", y > 320);
    var dh = document.documentElement.scrollHeight - innerHeight;
    document.documentElement.style.setProperty("--sp", dh > 0 ? Math.min(1, y / dh).toFixed(4) : 0);
    ruler();
  }
  window.addEventListener("scroll", onScroll, { passive: true });

  function setNav(open) {
    nav.classList.toggle("open", open);
    document.body.classList.toggle("nav-open", open);
    menuBtn.setAttribute("aria-expanded", open);
    menuBtn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  }
  menuBtn && menuBtn.addEventListener("click", function () { setNav(!nav.classList.contains("open")); });
  $$(".sub-toggle").forEach(function (b) {
    b.addEventListener("click", function () {
      var li = b.parentNode, open = !li.classList.contains("open");
      li.classList.toggle("open", open); b.setAttribute("aria-expanded", open);
    });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      if (nav && nav.classList.contains("open")) setNav(false);
      $$(".has-sub.open").forEach(function (li) { li.classList.remove("open"); $(".sub-toggle", li).setAttribute("aria-expanded", "false"); });
    }
  });
  document.addEventListener("click", function (e) {
    $$(".has-sub.open").forEach(function (li) {
      if (!li.contains(e.target) && window.innerWidth > 960) { li.classList.remove("open"); $(".sub-toggle", li).setAttribute("aria-expanded", "false"); }
    });
  });

  /* ---------- FAQ accordions ---------- */
  $$(".faq-q").forEach(function (q) {
    q.addEventListener("click", function () {
      var open = q.getAttribute("aria-expanded") !== "true";
      q.setAttribute("aria-expanded", open);
      document.getElementById(q.getAttribute("aria-controls")).hidden = !open;
    });
  });

  /* ---------- before / after ---------- */
  $$(".ba").forEach(function (ba) {
    var r = $(".ba-range", ba);
    function set(v) { ba.style.setProperty("--pos", v + "%"); }
    r.addEventListener("input", function () { set(r.value); });
    // gentle hint on first view
    if (!reduce && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (en) {
        if (!en[0].isIntersecting) return; io.disconnect();
        var t0 = null;
        function step(t) {
          if (!t0) t0 = t; var p = (t - t0) / 1400; if (p > 1) p = 1;
          var v = 50 + Math.sin(p * Math.PI * 2) * 14; set(v); r.value = v;
          if (p < 1) requestAnimationFrame(step); else { set(50); r.value = 50; }
        }
        setTimeout(function () { requestAnimationFrame(step); }, 300);
      }, { threshold: 0.6 });
      io.observe(ba);
    }
  });

  /* ---------- how it works ruler ---------- */
  var hows = $$(".how");
  function ruler() {
    hows.forEach(function (sec) {
      var rc = sec.getBoundingClientRect(), vh = window.innerHeight;
      var p = Math.min(1, Math.max(0, (vh * 0.85 - rc.top) / (rc.height * 0.75)));
      var fill = $(".ruler-fill", sec); if (fill) fill.style.setProperty("--p", (p * 100).toFixed(1) + "%");
      var tape = $(".tape", sec);
      if (tape) {
        var t = reduce ? 1 : p;
        tape.style.setProperty("--t", t.toFixed(4));
        $$(".step", sec).forEach(function (s, i) { s.classList.toggle("on", t >= i / 3 - 0.01); });
        $$(".tape-mark", sec).forEach(function (m, i) { m.classList.toggle("on", t >= i / 3 - 0.01); });
      } else $$(".step", sec).forEach(function (s, i) { s.classList.toggle("on", p >= (i + 0.5) / 4.2 || reduce); });
    });
  }

  /* ---------- modals ---------- */
  var lastFocus = null;
  function openModal(id, job) {
    var d = document.getElementById("modal-" + id);
    if (!d || typeof d.showModal !== "function") return false;
    lastFocus = document.activeElement;
    if (nav && nav.classList.contains("open")) setNav(false);
    var form = $("form", d);
    if (form && form._reset && form.classList.contains("is-done")) form._reset();
    if (id === "quote" && form && form._preset) form._preset(job || "");
    d.showModal(); document.body.classList.add("modal-open");
    var f = $(job ? "[data-step='2'] input, [data-step='2'] textarea" : "input:not([type=hidden]):not([tabindex='-1'])", d);
    setTimeout(function () { (f || d).focus && (f || d).focus(); }, 30);
    return true;
  }
  $$(".modal").forEach(function (d) {
    d.addEventListener("close", function () { document.body.classList.remove("modal-open"); lastFocus && lastFocus.focus && lastFocus.focus(); });
    d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
    $$("[data-close]", d).forEach(function (b) { b.addEventListener("click", function () { d.close(); }); });
  });
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-open]");
    if (!a) return;
    if (openModal(a.getAttribute("data-open"), a.getAttribute("data-job"))) e.preventDefault();
  });

  /* ---------- form helpers ---------- */
  function clearErr(scope) {
    $$(".err-txt", scope).forEach(function (x) { x.remove(); });
    $$(".err", scope).forEach(function (x) { x.classList.remove("err"); });
  }
  function validate(scope) {
    clearErr(scope);
    var first = null, groups = {};
    $$("input,textarea,select", scope).forEach(function (el) {
      if (el.type === "hidden" || el.closest(".hp") || el.type === "file") return;
      if (el.type === "radio") {
        if (el.required && !groups[el.name]) groups[el.name] = $$("input[name='" + el.name + "']", scope);
        return;
      }
      var bad = !el.checkValidity() || (el.required && !el.value.trim());
      if (bad) {
        var wrap = el.closest(".fld") || el.parentNode; wrap.classList.add("err");
        var m = document.createElement("span"); m.className = "err-txt";
        m.textContent = el.type === "tel" ? "Please enter a valid mobile number." : el.type === "email" ? "Please check the email address." : "Please fill this in.";
        wrap.appendChild(m); first = first || el;
      }
    });
    Object.keys(groups).forEach(function (n) {
      var g = groups[n];
      if (!g.some(function (r) { return r.checked; })) {
        var fs = g[0].closest("fieldset"); var m = document.createElement("span"); m.className = "err-txt";
        m.textContent = "Please pick one."; fs.appendChild(m); first = first || g[0];
      }
    });
    if (first) { first.focus({ preventScroll: true }); first.scrollIntoView({ block: "center", behavior: reduce ? "auto" : "smooth" }); }
    return !first;
  }
  function done(form, title, text) {
    var box = document.createElement("div"); box.className = "form-done"; box.setAttribute("tabindex", "-1");
    box.innerHTML = '<div class="tick"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></div>' +
      "<h3>" + title + "</h3><p>" + text + '</p><p>Need Ali sooner? Call <a href="' + TEL + '">' + PHONE + "</a>.</p>";
    form.classList.add("is-done");
    Array.prototype.forEach.call(form.children, function (c) { c.hidden = true; });
    form.appendChild(box); box.focus();
  }
  function send(form, fd, btn, ok) {
    var msg = $(".form-msg", form); msg.className = "form-msg"; msg.textContent = "";
    if ((fd.get("website") || "").length) { ok(); return; } // bot
    var label = btn.innerHTML; btn.disabled = true; btn.textContent = "Sending…";
    fd.append("page", location.pathname);
    fetch(ENDPOINT, { method: "POST", body: fd, headers: { Accept: "application/json" } })
      .then(function (r) { return r.json().catch(function () { return { ok: r.ok }; }).then(function (j) { if (!r.ok || j.ok === false) throw new Error(j.error || "Send failed"); }); })
      .then(ok)
      .catch(function () {
        msg.className = "form-msg bad";
        msg.innerHTML = 'Sorry, that did not send. Please try again, or call Ali on <a href="' + TEL + '">' + PHONE + "</a>.";
      })
      .then(function () { btn.disabled = false; btn.innerHTML = label; });
  }

  /* ---------- quote form ---------- */
  var Q = {
    deck: [["What do you need?", "radio", ["A new deck", "Extend a deck", "Replace boards", "Repairs"]],
           ["How high off the ground?", "radio", ["Low (under 1 m)", "Raised (over 1 m)", "Not sure"]],
           ["Material", "radio", ["Timber", "Composite", "Not sure"]],
           ["Rough size", "text", "e.g. 5 m x 4 m"]],
    pergola: [["Type of pergola", "radio", ["Freestanding", "Attached to the house", "Not sure"]],
              ["Where will it go?", "radio", ["Over a deck", "Over paving", "On the lawn", "Somewhere else"]],
              ["Rough size", "text", "e.g. 4 m x 3 m"],
              ["Need a deck as well?", "radio", ["Yes, quote both", "No"]]],
    doors: [["What do you need?", "check", ["New internal doors", "Front or external door", "Door frames and jambs", "Sliding or cavity sliding", "Fix sticking or damaged doors", "Handles, hinges and hardware"]],
            ["How many doors?", "number", "1"]],
    fitout: [["What is the fit-out?", "check", ["Wall or partition", "New door opening", "Built-in wardrobes or storage", "Shelving or cabinetry", "Skirting, architraves and trims", "Shop or office fit-out"]],
             ["Property type", "radio", ["Home", "Business"]]],
    repairs: [["What needs doing?", "check", ["Skirting or architraves", "Doors or frames", "Deck, steps or handrails", "Window frames or sills", "Install shelves, mirrors or fixtures", "Something else"]]],
    maintenance: [["Property type", "radio", ["Home", "Rental or investment", "Commercial"]],
                  ["One-off or ongoing?", "radio", ["One-off list", "Ongoing upkeep", "Getting ready to sell"]]],
    handyman: [["How many jobs on the list?", "radio", ["1 or 2", "3 to 5", "6 or more"]]],
    commercial: [["Type of property", "radio", ["Shop", "Office", "Other commercial"]],
                 ["What is the work?", "check", ["Fit-out", "Partition walls", "Doors and frames", "Shelving, counters or storage", "Repairs and maintenance"]],
                 ["Needs to be done out of hours?", "radio", ["Yes", "No", "Not sure"]]],
    other: []
  };
  var DESC = { handyman: "Write the list", maintenance: "Write the list", other: "Describe the job" };
  var uid = 0;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  $$("form[data-form=quote]").forEach(function (form) {
    var steps = $$(".qf-step", form), prog = $$(".qf-progress li", form), cur = 1, photos = [];
    var qBox = $("[data-questions]", form), thumbs = $("[data-thumbs]", form), fileIn = $("[data-photos]", form), drop = $(".drop", form);
    var descLabel = $("textarea[name=description]", form).previousElementSibling;

    function go(n) {
      cur = n;
      steps.forEach(function (s) { s.hidden = +s.getAttribute("data-step") !== n; });
      prog.forEach(function (p, i) { p.classList.toggle("on", i < n); });
      var top = form.closest(".modal") ? form.closest(".modal") : form;
      if (!form.closest(".modal")) { var r = form.getBoundingClientRect(); if (r.top < 70) window.scrollTo({ top: window.scrollY + r.top - 100, behavior: reduce ? "auto" : "smooth" }); }
      else top.scrollTop = 0;
      var f = $("[data-step='" + n + "'] input:not([type=file]), [data-step='" + n + "'] textarea", form);
      if (n > 1 && f) setTimeout(function () { f.focus({ preventScroll: true }); }, 20);
    }
    function render(job) {
      var html = "";
      (Q[job] || []).forEach(function (q) {
        var name = "q_" + q[0].replace(/[^a-z0-9]+/gi, "_").replace(/^_+|_+$/g, "").toLowerCase();
        if (q[1] === "radio" || q[1] === "check") {
          html += '<fieldset class="qf-q"><legend>' + esc(q[0]) + (q[1] === "check" ? " <em>(pick any)</em>" : "") + '</legend><div class="chips">';
          q[2].forEach(function (o) {
            html += '<label class="chip"><input type="' + (q[1] === "check" ? "checkbox" : "radio") + '" name="' + name + (q[1] === "check" ? "[]" : "") + '" value="' + esc(o) + '"><span>' + esc(o) + "</span></label>";
          });
          html += "</div></fieldset>";
        } else {
          html += '<label class="fld qf-q"><span>' + esc(q[0]) + ' <em>(optional)</em></span><input name="' + name + '" type="' + (q[1] === "number" ? "number" : "text") + '" ' + (q[1] === "number" ? 'min="1" inputmode="numeric"' : "") + ' placeholder="' + esc(q[2]) + '"></label>';
        }
      });
      qBox.innerHTML = html;
      descLabel.innerHTML = (DESC[job] || "Describe the job") + " <em>(sizes, materials, anything Ali should know)</em>";
    }
    function pick(job) { render(job); go(2); }

    $$("input[name=job]", form).forEach(function (r) {
      r.addEventListener("change", function () { pick(r.value); });
      r.closest("label").addEventListener("click", function () { if (r.checked && cur === 1) setTimeout(function () { pick(r.value); }, 0); });
    });
    $$("[data-back]", form).forEach(function (b) { b.addEventListener("click", function () { clearErr(form); go(cur - 1); }); });
    $$("[data-next]", form).forEach(function (b) {
      b.addEventListener("click", function () { if (validate(steps[cur - 1])) go(cur + 1); });
    });

    // photos
    function compress(file) {
      return new Promise(function (res) {
        if (!/^image\/(jpeg|png|webp)$/.test(file.type) || !window.createImageBitmap) return res(file);
        createImageBitmap(file).then(function (bm) {
          var max = 1800, s = Math.min(1, max / Math.max(bm.width, bm.height));
          if (s === 1 && file.size < 1.5e6) return res(file);
          var c = document.createElement("canvas"); c.width = Math.round(bm.width * s); c.height = Math.round(bm.height * s);
          c.getContext("2d").drawImage(bm, 0, 0, c.width, c.height);
          c.toBlob(function (b) { res(b ? new File([b], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" }) : file); }, "image/jpeg", 0.82);
        }).catch(function () { res(file); });
      });
    }
    function drawThumbs() {
      thumbs.innerHTML = "";
      photos.forEach(function (f, i) {
        var li = document.createElement("li"), im = document.createElement("img");
        im.alt = "Photo " + (i + 1); im.src = URL.createObjectURL(f);
        im.onerror = function () { im.replaceWith(Object.assign(document.createElement("span"), { textContent: f.name, style: "font-size:.7rem;padding:6px;display:block;word-break:break-all" })); };
        var b = document.createElement("button"); b.type = "button"; b.setAttribute("aria-label", "Remove photo " + (i + 1));
        b.innerHTML = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
        b.addEventListener("click", function () { photos.splice(i, 1); drawThumbs(); });
        li.appendChild(im); li.appendChild(b); thumbs.appendChild(li);
      });
      drop.querySelector("strong").textContent = photos.length ? (photos.length >= 5 ? "5 photos added" : "Add more photos") : "Choose photos";
    }
    function addFiles(list) {
      var room = 5 - photos.length, arr = Array.prototype.slice.call(list).filter(function (f) { return /^image\//.test(f.type) || /\.(heic|heif)$/i.test(f.name); });
      var msg = $(".form-msg", form);
      if (arr.length > room) { msg.className = "form-msg bad"; msg.textContent = "Up to 5 photos. The first " + Math.max(room, 0) + " were added."; arr = arr.slice(0, Math.max(room, 0)); }
      else { msg.className = "form-msg"; msg.textContent = ""; }
      Promise.all(arr.map(compress)).then(function (fs) { photos = photos.concat(fs).slice(0, 5); drawThumbs(); });
    }
    fileIn.addEventListener("change", function () { addFiles(fileIn.files); fileIn.value = ""; });
    ["dragenter", "dragover"].forEach(function (ev) { drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add("over"); }); });
    ["dragleave", "drop"].forEach(function (ev) { drop.addEventListener(ev, function () { drop.classList.remove("over"); }); });
    drop.addEventListener("drop", function (e) { e.preventDefault(); if (e.dataTransfer) addFiles(e.dataTransfer.files); });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (cur !== 4) { $("[data-step='" + cur + "'] [data-next]", form) && $("[data-step='" + cur + "'] [data-next]", form).click(); return; }
      if (!validate(steps[3])) return;
      var fd = new FormData(form); fd.delete("photos_input");
      var jobInput = $("input[name=job]:checked", form);
      fd.set("job", jobInput ? jobInput.closest("label").querySelector(".pick-l").textContent : "");
      photos.forEach(function (f, i) { fd.append("photos[]", f, f.name || "photo-" + (i + 1) + ".jpg"); });
      send(form, fd, $("button[type=submit]", form), function () {
        done(form, "Request Sent", "Sent to Ali. He'll look over the job and get back to you with a free quote.");
      });
    });

    form._preset = function (job) {
      var r = job && $("input[name=job][value='" + job + "']", form);
      if (r) { r.checked = true; render(job); go(2); } else { go(1); }
    };
    form._reset = function () {
      var d = $(".form-done", form); d && d.remove();
      Array.prototype.forEach.call(form.children, function (c) { c.hidden = false; });
      form.classList.remove("is-done"); form.reset(); photos = []; drawThumbs(); qBox.innerHTML = ""; go(1);
    };
    form.id = form.id || "qf" + (++uid);
  });

  /* ---------- callback ---------- */
  $$("form[data-form=callback]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault(); if (!validate(form)) return;
      send(form, new FormData(form), $("button[type=submit]", form), function () {
        done(form, "Request Sent", form.getAttribute("data-done") || "Sent to Ali. He'll call you back as soon as he can.");
      });
    });
    form._reset = function () {
      var d = $(".form-done", form); d && d.remove();
      Array.prototype.forEach.call(form.children, function (c) { c.hidden = false; });
      form.classList.remove("is-done"); form.reset();
    };
  });

  /* ---------- booking ---------- */
  $$("form[data-form=booking]").forEach(function (form) {
    var box = $("[data-days]", form), d = new Date(), html = "", n = 0;
    var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    d.setHours(12, 0, 0, 0);
    while (n < 12) {
      d.setDate(d.getDate() + 1);
      if (d.getDay() === 0) continue; // no Sundays
      var label = DAYS[d.getDay()] + " " + d.getDate() + " " + MON[d.getMonth()] + " " + d.getFullYear();
      html += '<label class="day"><input type="radio" name="day" value="' + label + '"' + (n === 0 ? " required" : "") + '><span>' + DAYS[d.getDay()] + "<b>" + d.getDate() + "</b>" + MON[d.getMonth()] + "</span></label>";
      n++;
    }
    box.innerHTML = html;
    form.addEventListener("submit", function (e) {
      e.preventDefault(); if (!validate(form)) return;
      send(form, new FormData(form), $("button[type=submit]", form), function () {
        done(form, "Request Sent", "Sent to Ali. He'll confirm the time with you.");
      });
    });
  });

  /* ---------- v2: quick quote, services preview, BA tabs, gallery strip ---------- */
  $$("form[data-quick]").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      var v = $("select", f).value;
      if (openModal("quote", v)) e.preventDefault();
    });
  });
  var prev = $(".sx-preview img");
  if (prev) {
    $$(".sx-row").forEach(function (r) {
      function show() {
        var src = r.getAttribute("data-img"); if (!src || prev.getAttribute("src") === src) return;
        prev.classList.add("swap");
        setTimeout(function () { prev.src = src; prev.onload = function () { prev.classList.remove("swap"); }; }, 180);
      }
      r.addEventListener("mouseenter", show); r.addEventListener("focus", show);
    });
  }
  var tabs = $$(".ba-tab");
  function selTab(t) {
    tabs.forEach(function (x) {
      var on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { selTab(t); });
    t.addEventListener("keydown", function (e) {
      var k = e.key, n = null;
      if (k === "ArrowDown" || k === "ArrowRight") n = tabs[(i + 1) % tabs.length];
      if (k === "ArrowUp" || k === "ArrowLeft") n = tabs[(i - 1 + tabs.length) % tabs.length];
      if (n) { e.preventDefault(); selTab(n); n.focus(); }
    });
  });
  var wk = $(".wk");
  $$("[data-scroll]").forEach(function (b) {
    b.addEventListener("click", function () {
      if (!wk) return; var item = $(".wk-item", wk), w = item ? item.offsetWidth + 18 : 400;
      wk.scrollBy({ left: w * +b.getAttribute("data-scroll"), behavior: reduce ? "auto" : "smooth" });
    });
  });

  /* ================= wow animations (all skipped for reduced motion) ================= */
  (function () {
    if (reduce) return;
    var fine = window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;

    // 3. banner parallax + scroll progress bar
    var bg = $(".banner-bg img"), bar = document.createElement("div");
    bar.className = "progress"; bar.setAttribute("aria-hidden", "true"); document.body.appendChild(bar);
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () {
        var y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
        bar.style.transform = "scaleX(" + (h > 0 ? y / h : 0) + ")";
        if (bg && y < innerHeight * 1.2) bg.style.transform = "translate3d(0," + (y * 0.28) + "px,0) scale(1.08)";
        ticking = false;
      });
    }, { passive: true });

    if (!fine) return;
    // 4. magnetic gold buttons
    $$(".btn-primary").forEach(function (b) {
      b.addEventListener("mousemove", function (e) {
        var r = b.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
        b.style.transform = "translate(" + (x * 0.18) + "px," + (y * 0.28) + "px)";
      });
      b.addEventListener("mouseleave", function () { b.style.transform = ""; });
    });
    // 5. 3D tilt on cards and gallery photos
    $$(".tile, .sx-preview").forEach(function (c) {
      c.classList.add("tilt");
      c.addEventListener("mousemove", function (e) {
        var r = c.getBoundingClientRect(), px = (e.clientX - r.left) / r.width - .5, py = (e.clientY - r.top) / r.height - .5;
        c.style.transform = "perspective(900px) rotateY(" + (px * 7) + "deg) rotateX(" + (-py * 7) + "deg) translateY(-4px)";
        c.style.setProperty("--mx", (px + .5) * 100 + "%"); c.style.setProperty("--my", (py + .5) * 100 + "%");
      });
      c.addEventListener("mouseleave", function () { c.style.transform = ""; });
    });
    // 6. gold spotlight following the cursor on dark sections
    $$(".sec-dark, .banner, .fx-dark, .stack-sec").forEach(function (s) {
      s.classList.add("spot");
      s.addEventListener("mousemove", function (e) {
        var r = s.getBoundingClientRect();
        s.style.setProperty("--sx", (e.clientX - r.left) + "px"); s.style.setProperty("--sy", (e.clientY - r.top) + "px");
      });
    });
  })();

  /* ---------- stacking service cards: covered cards shrink and dim ---------- */
  (function () {
    var cards = $$(".stk"); if (!cards.length || reduce) return;
    var raf = false;
    function upd() {
      raf = false;
      var mobile = innerWidth <= 640;
      cards.forEach(function (c, i) {
        var next = c.nextElementSibling && c.nextElementSibling.classList.contains("stk") ? c.nextElementSibling : null;
        if (!next || mobile) { c.style.transform = ""; c.style.filter = ""; return; }
        var top = parseFloat(getComputedStyle(c).top) || 0, h = c.offsetHeight;
        var p = (top + h - next.getBoundingClientRect().top) / h; p = Math.max(0, Math.min(1, p));
        c.style.transform = "scale(" + (1 - p * 0.06) + ")";
        c.style.filter = "brightness(" + (1 - p * 0.35) + ")";
      });
    }
    window.addEventListener("scroll", function () { if (!raf) { raf = true; requestAnimationFrame(upd); } }, { passive: true });
    window.addEventListener("resize", upd); upd();
  })();

  /* ---------- back to top: circular progress ---------- */
  (function () {
    var t = $(".totop"); if (!t) return;
    var ring = $(".totop-p", t), L = 2 * Math.PI * 23;
    function upd() {
      var h = document.documentElement.scrollHeight - innerHeight, p = h > 0 ? scrollY / h : 0;
      ring.style.strokeDashoffset = (L * (1 - p)).toFixed(1);
      t.classList.toggle("show", scrollY > 500);
    }
    window.addEventListener("scroll", upd, { passive: true }); upd();
    t.addEventListener("click", function (e) {
      e.preventDefault();
      if (reduce) { window.scrollTo({ top: 0, behavior: "auto" }); return; }
      t.classList.remove("strike"); void t.offsetWidth; t.classList.add("strike");
      setTimeout(function () { window.scrollTo({ top: 0, behavior: "smooth" }); }, 380);
      setTimeout(function () { t.classList.remove("strike"); }, 900);
    });
  })();

  /* ---------- reviews: read more ---------- */
  (function () {
    var m = $(".rv-marquee"); if (!m) return;
    m.classList.add("is-live");
    m.addEventListener("click", function (e) {
      var b = e.target.closest(".rv-more"); if (!b) return;
      var card = b.closest(".rv-card"), open = !card.classList.contains("is-open");
      card.classList.toggle("is-open", open);
      b.setAttribute("aria-expanded", open ? "true" : "false");
      b.textContent = open ? "Show less" : "Read more";
      m.classList.toggle("is-paused", !!m.querySelector(".rv-card.is-open"));
    });
  })();

  /* ---------- section labels: pencil lines draw in ---------- */
  (function () {
    var heads = $$(".fx-head, .bx-head, .stack-head");
    if (reduce || !("IntersectionObserver" in window)) { heads.forEach(function (h) { h.classList.add("drawn"); }); return; }
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("drawn"); io.unobserve(e.target); } });
    }, { threshold: 0.4 });
    heads.forEach(function (h) { io.observe(h); });
  })();

  /* ---------- service areas: list + map ---------- */
  (function () {
    var box = $("[data-areas]"); if (!box) return;
    var map = $("[data-am-map]", box), label = $("[data-am-label]", box), search = $("[data-am-search]", box), none = $("[data-am-none]", box);
    var regions = $$("[data-region]", box);
    function show(q, z, name) {
      map.src = "https://www.google.com/maps?q=" + encodeURIComponent(q + ", Australia") + "&z=" + z + "&output=embed";
      label.textContent = name;
    }
    function open(r, on) {
      r.classList.toggle("is-open", on);
      $(".am-head", r).setAttribute("aria-expanded", on ? "true" : "false");
      $(".am-body", r).hidden = !on;
    }
    function clearSubs() { $$(".am-sub", box).forEach(function (b) { b.setAttribute("aria-pressed", "false"); }); }
    regions.forEach(function (r) {
      var h = $(".am-head", r);
      h.addEventListener("click", function () {
        var on = !r.classList.contains("is-open");
        regions.forEach(function (o) { if (o !== r && !search.value) open(o, false); });
        open(r, on || !!search.value);
        clearSubs();
        show(h.getAttribute("data-q"), h.getAttribute("data-z"), $(".am-name", r).textContent);
      });
      $$(".am-sub", r).forEach(function (b) {
        b.addEventListener("click", function () {
          clearSubs(); b.setAttribute("aria-pressed", "true");
          show(b.getAttribute("data-q"), 14, b.textContent + ", " + $(".am-name", r).textContent);
        });
      });
    });
    search.addEventListener("input", function () {
      var v = search.value.trim().toLowerCase(), any = false, first = null;
      regions.forEach(function (r) {
        var hit = false;
        $$(".am-sub", r).forEach(function (b) {
          var m = !v || b.textContent.toLowerCase().indexOf(v) > -1;
          b.parentNode.hidden = !m; if (m && v) { hit = true; first = first || b; }
        });
        var nameHit = v && $(".am-name", r).textContent.toLowerCase().indexOf(v) > -1;
        r.hidden = !!v && !hit && !nameHit;
        if (v) { open(r, hit || nameHit); if (nameHit) $$(".am-sub", r).forEach(function (b) { b.parentNode.hidden = false; }); }
        if (hit || nameHit) any = true;
      });
      if (!v) regions.forEach(function (r, i) { r.hidden = false; open(r, i === 0); });
      none.hidden = !v || any;
      if (first && v.length > 2) { clearSubs(); first.setAttribute("aria-pressed", "true"); show(first.getAttribute("data-q"), 14, first.textContent); }
    });
  })();

  /* ---------- reviews (mobile): load more ---------- */
  (function () {
    var b = $(".rv-loadmore"), m = $(".rv-marquee"); if (!b || !m) return;
    b.addEventListener("click", function () { m.classList.add("rv-all"); b.setAttribute("aria-expanded", "true"); b.hidden = true; });
  })();

  /* ---------- hide floating buttons once the copyright line is in view ---------- */
  (function () {
    var end = $(".ft-base"); if (!end || !("IntersectionObserver" in window)) return;
    new IntersectionObserver(function (en) { document.body.classList.toggle("at-end", en[0].isIntersecting); }, { threshold: 0.2 }).observe(end);
  })();

  /* ---------- banner (mobile): photo only behind the heading block ---------- */
  (function () {
    var b = $(".banner"), c = b && $(".banner-copy", b); if (!c) return;
    function fit() { b.style.setProperty("--copy-h", Math.round(c.getBoundingClientRect().bottom - b.getBoundingClientRect().top + 56) + "px"); }
    fit(); window.addEventListener("resize", fit); window.addEventListener("load", fit);
  })();

  onScroll();
})();
