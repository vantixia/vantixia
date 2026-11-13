/* ============================================================
   VANTIXIA - interaction engine
   Canvas data-stream flow field · scroll reveals · terminal typing ·
   counters · nav · scroll progress · contact form (EmailJS)
   No dependencies.
   ============================================================ */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- ambient data-stream flow field ----------
     Particles ride a slowly-shifting flow field (drawn as red->cyan
     streaks). The cursor parts and swirls the stream; clicks send a
     ripple that pushes particles outward. Grid stays visible (no trails). */
  var canvas = document.getElementById("net-bg");
  if (canvas) {
    window.__bgMode = "flowfield";
    var ctx = canvas.getContext("2d");
    var particles = [];
    var ripples = [];
    var mouse = { x: -9999, y: -9999 };
    var W = 0, H = 0, DPR = Math.min(window.devicePixelRatio || 1, 2);
    var TAU = Math.PI * 2;
    var RAD = 155, RAD2 = RAD * RAD;
    var time = 0;
    var running = false;

    var makeParticle = function () {
      return {
        x: Math.random() * W,
        y: Math.random() * H,
        speed: Math.random() * 1.1 + 0.5,
        packet: Math.random() < 0.09
      };
    };

    var sizeCanvas = function () {
      W = window.innerWidth;
      H = window.innerHeight;
      canvas.width = W * DPR;
      canvas.height = H * DPR;
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
      var target = Math.min(W > 820 ? 460 : 210, Math.floor((W * H) / 4200));
      while (particles.length < target) particles.push(makeParticle());
      particles.length = target;
    };

    // cheap layered-sine "noise" -> a smoothly varying flow angle
    var flowAngle = function (x, y, t) {
      return (Math.sin(x * 0.0016 + t * 0.0003) +
              Math.cos(y * 0.0019 - t * 0.00025) +
              Math.sin((x + y) * 0.0011 + t * 0.0004)) * 1.5;
    };

    var tint = function (x) {
      var t = x < 0 ? 0 : x > W ? 1 : x / W;
      return [
        Math.round(255 - t * (255 - 57)),
        Math.round(59 + t * (208 - 59)),
        Math.round(87 + t * (255 - 87))
      ];
    };

    var draw = function () {
      ctx.clearRect(0, 0, W, H);
      time += 16;
      var i, p, ang, vx, vy, dx, dy, d2, d, f, c;

      // advance ripples
      for (i = ripples.length - 1; i >= 0; i--) {
        var rp = ripples[i];
        rp.r += 7;
        rp.alpha = 0.5 * (1 - rp.r / rp.max);
        if (rp.r >= rp.max || rp.alpha <= 0.02) { ripples.splice(i, 1); continue; }
        ctx.strokeStyle = "rgba(57,208,255," + rp.alpha + ")";
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(rp.x, rp.y, rp.r, 0, TAU);
        ctx.stroke();
      }

      for (i = 0; i < particles.length; i++) {
        p = particles[i];
        ang = flowAngle(p.x, p.y, time);
        vx = Math.cos(ang) * p.speed;
        vy = Math.sin(ang) * p.speed;

        // cursor: part + swirl
        dx = p.x - mouse.x; dy = p.y - mouse.y; d2 = dx * dx + dy * dy;
        if (d2 < RAD2) {
          d = Math.sqrt(d2) || 1; f = 1 - d / RAD;
          vx += (dx / d) * f * 3.4 + (-dy / d) * f * 1.7;
          vy += (dy / d) * f * 3.4 + (dx / d) * f * 1.7;
        }

        // ripple push
        for (var k = 0; k < ripples.length; k++) {
          var r2 = ripples[k];
          dx = p.x - r2.x; dy = p.y - r2.y; d = Math.sqrt(dx * dx + dy * dy) || 1;
          if (Math.abs(d - r2.r) < 26) {
            f = r2.alpha * 5;
            vx += (dx / d) * f; vy += (dy / d) * f;
          }
        }

        c = tint(p.x);
        if (p.packet) {
          ctx.strokeStyle = "rgba(" + c[0] + "," + c[1] + "," + c[2] + ",0.85)";
          ctx.lineWidth = 1.6;
        } else {
          ctx.strokeStyle = "rgba(" + c[0] + "," + c[1] + "," + c[2] + ",0.4)";
          ctx.lineWidth = 1;
        }
        ctx.beginPath();
        ctx.moveTo(p.x - vx * 4, p.y - vy * 4);
        ctx.lineTo(p.x, p.y);
        ctx.stroke();

        if (p.packet) {
          ctx.fillStyle = "rgba(" + c[0] + "," + c[1] + "," + c[2] + ",0.95)";
          ctx.beginPath();
          ctx.arc(p.x, p.y, 1.7, 0, TAU);
          ctx.fill();
        }

        p.x += vx; p.y += vy;
        if (p.x < -12) p.x = W + 12; else if (p.x > W + 12) p.x = -12;
        if (p.y < -12) p.y = H + 12; else if (p.y > H + 12) p.y = -12;
      }
    };

    var loop = function () { if (!running) return; draw(); requestAnimationFrame(loop); };

    var staticFrame = function () {
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < particles.length; i++) {
        var p = particles[i], c = tint(p.x);
        ctx.fillStyle = "rgba(" + c[0] + "," + c[1] + "," + c[2] + ",0.4)";
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.packet ? 1.7 : 1, 0, TAU);
        ctx.fill();
      }
    };

    sizeCanvas();
    window.addEventListener("resize", sizeCanvas);
    window.addEventListener("pointermove", function (e) { mouse.x = e.clientX; mouse.y = e.clientY; });
    window.addEventListener("pointerleave", function () { mouse.x = -9999; mouse.y = -9999; });
    window.addEventListener("click", function (e) {
      if (reduceMotion) return;
      ripples.push({ x: e.clientX, y: e.clientY, r: 0, max: Math.min(W, H) * 0.55, alpha: 0.5 });
      if (ripples.length > 4) ripples.shift();
    });
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) { running = false; }
      else if (!reduceMotion && !running) { running = true; loop(); }
    });

    if (reduceMotion) {
      staticFrame();
    } else {
      running = true;
      loop();
    }
  }

  /* ---------- scroll progress + header + back-to-top + parallax ---------- */
  var progress = document.querySelector(".scan-progress span");
  var head = document.getElementById("siteHead");
  var backTop = document.querySelector(".back-top");
  var parallaxEls = Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  var ticking = false;

  var applyParallax = function () {
    if (reduceMotion) return;
    for (var i = 0; i < parallaxEls.length; i++) {
      var el = parallaxEls[i];
      var speed = parseFloat(el.getAttribute("data-parallax")) || 0.1;
      var rect = el.parentElement.getBoundingClientRect();
      var mid = rect.top + rect.height / 2 - window.innerHeight / 2;
      el.style.transform = "translate3d(0," + (-mid * speed).toFixed(1) + "px,0)";
    }
  };

  var onScroll = function () {
    var st = window.scrollY || document.documentElement.scrollTop;
    var max = document.documentElement.scrollHeight - window.innerHeight;
    if (progress) progress.style.width = (max > 0 ? (st / max) * 100 : 0) + "%";
    if (head) head.classList.toggle("scrolled", st > 30);
    if (backTop) backTop.classList.toggle("show", st > 500);
    if (parallaxEls.length && !ticking) {
      ticking = true;
      requestAnimationFrame(function () { applyParallax(); ticking = false; });
    }
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  onScroll();

  /* ---------- card spotlight (mouse-follow glow) ---------- */
  document.addEventListener("pointermove", function (e) {
    var card = e.target && e.target.closest ? e.target.closest(".hud-card") : null;
    if (card) {
      var r = card.getBoundingClientRect();
      card.style.setProperty("--mx", (e.clientX - r.left) + "px");
      card.style.setProperty("--my", (e.clientY - r.top) + "px");
    }
  }, { passive: true });

  /* ---------- FAQ accordion (exclusive open) ---------- */
  var faqGroups = document.querySelectorAll(".faq");
  faqGroups.forEach(function (group) {
    group.addEventListener("toggle", function (e) {
      var item = e.target;
      if (item.tagName === "DETAILS" && item.open) {
        group.querySelectorAll("details[open]").forEach(function (other) {
          if (other !== item) other.open = false;
        });
      }
    }, true);
  });

  if (backTop) {
    backTop.addEventListener("click", function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

  /* ---------- mobile nav ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var body = document.body;
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = body.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.querySelectorAll(".site-nav a").forEach(function (a) {
      a.addEventListener("click", function () {
        body.classList.remove("nav-open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && body.classList.contains("nav-open")) {
        body.classList.remove("nav-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  /* ---------- active nav link ---------- */
  var path = location.pathname.replace(/\/index\.html$/, "/");
  document.querySelectorAll(".site-nav a.nav-link").forEach(function (a) {
    var href = a.getAttribute("href");
    if (!href) return;
    var norm = href.replace(/\/index\.html$/, "/");
    var isHome = norm === "/";
    if ((isHome && (path === "/" || path === "/index.html")) ||
        (!isHome && path.indexOf(norm.replace(/\/$/, "")) === 0)) {
      a.classList.add("active");
    }
  });

  /* ---------- reveal on scroll ---------- */
  var revealEls = document.querySelectorAll("[data-reveal]");
  if (revealEls.length) {
    if (reduceMotion || !("IntersectionObserver" in window)) {
      revealEls.forEach(function (el) { el.classList.add("revealed"); });
    } else {
      // threshold 0 so very tall blocks (e.g. long articles) still trigger
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("revealed");
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0, rootMargin: "0px 0px -60px 0px" });
      revealEls.forEach(function (el) { io.observe(el); });
    }
  }

  /* ---------- animated counters ----------
     The real value is hard-coded in the HTML, so it is correct with JS off,
     with the CDN blocked, or if this observer never fires. The animation
     only ever counts up to that same value. */
  var counters = document.querySelectorAll("[data-count]");
  if (counters.length) {
    var runCounter = function (el) {
      var target = parseInt(el.getAttribute("data-count"), 10);
      if (isNaN(target)) return;                 // leave the static text alone
      if (reduceMotion) { el.textContent = target; return; }
      var start = null;
      var dur = 1400;
      var tick = function (ts) {
        if (!start) start = ts;
        var p = Math.min(1, (ts - start) / dur);
        el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };
    if ("IntersectionObserver" in window) {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            runCounter(entry.target);
            cio.unobserve(entry.target);
          }
        });
      }, { threshold: 0, rootMargin: "0px 0px -8% 0px" });
      counters.forEach(function (el) { cio.observe(el); });
    } else {
      counters.forEach(runCounter);
    }
  }

  /* ---------- terminal typing ---------- */
  var termBody = document.getElementById("term-body");
  if (termBody) {
    var LINES = [
      ["", "$ ./vantixia --engage --target=your-perimeter"],
      ["ln-cyan", "[*] initializing VANTIXIA protocol v3.1 ..."],
      ["ln-ok", "[+] recon        : attack surface mapped"],
      ["ln-ok", "[+] scan         : automated sweep complete"],
      ["ln-warn", "[!] exploit      : 3 vectors validated manually"],
      ["ln-red", "[!] critical     : privilege escalation confirmed"],
      ["ln-ok", "[+] report       : every finding manually validated"],
      ["ln-ok", "[+] retest       : all findings remediated"],
      ["ln-cyan", "[✓] STATUS - PERIMETER HARDENED. SHIELD UP."]
    ];
    // phones: drop the column padding so each line fits on one row
    if (termBody.clientWidth < 420) {
      LINES = LINES.map(function (l) { return [l[0], l[1].replace(/ {2,}: /, ": ")]; });
    }
    var renderAll = function () {
      termBody.innerHTML = LINES.map(function (l) {
        return '<span class="' + l[0] + '">' + l[1] + "</span>";
      }).join("\n") + ' <span class="term-caret"></span>';
    };
    if (reduceMotion) {
      renderAll();
    } else {
      var li = 0, ci = 0, out = "";
      var typeStep = function () {
        if (li >= LINES.length) {
          termBody.innerHTML = out + ' <span class="term-caret"></span>';
          return;
        }
        var line = LINES[li];
        if (ci === 0) out += '<span class="' + line[0] + '">';
        if (ci < line[1].length) {
          out += line[1]
            .charAt(ci)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;");
          ci++;
          termBody.innerHTML = out + '</span><span class="term-caret"></span>';
          setTimeout(typeStep, 14 + Math.random() * 24);
        } else {
          out += "</span>\n";
          li++; ci = 0;
          termBody.innerHTML = out + '<span class="term-caret"></span>';
          setTimeout(typeStep, li === 1 ? 420 : 190);
        }
      };
      var startTyping = function () { setTimeout(typeStep, 600); };
      if ("IntersectionObserver" in window) {
        var tio = new IntersectionObserver(function (entries) {
          if (entries[0].isIntersecting) {
            startTyping();
            tio.disconnect();
          }
        }, { threshold: 0.3 });
        tio.observe(termBody);
      } else {
        startTyping();
      }
    }
  }

  /* ---------- blog category filter + 3x3 pages ----------
     Filtering picks the matching cards; paging then shows nine of those at
     a time. Every card stays in the HTML, so crawlers still see all posts.
     The hash keeps the category (#cve) and page (#cve/2) shareable. */
  var filterBar = document.querySelector(".blog-filter");
  if (filterBar) {
    var PER_PAGE = 9;
    var chips = Array.prototype.slice.call(filterBar.querySelectorAll(".chip"));
    var grid = document.querySelector("[data-blog-grid]");
    var cards = Array.prototype.slice.call((grid || document).querySelectorAll(".post-flip, .post-card:not(.flip-face)"));
    var countEl = document.getElementById("blog-count");
    var pager = document.querySelector("[data-blog-pager]");
    var state = { cat: "all", page: 1 };
    var render = function (scroll) {
      var matches = cards.filter(function (card) {
        return state.cat === "all" || card.getAttribute("data-cat") === state.cat;
      });
      var pages = Math.max(1, Math.ceil(matches.length / PER_PAGE));
      if (state.page > pages) state.page = pages;
      var first = (state.page - 1) * PER_PAGE;
      cards.forEach(function (card) { card.classList.add("is-hidden"); card.classList.remove("is-flipped"); });
      matches.slice(first, first + PER_PAGE).forEach(function (card) { card.classList.remove("is-hidden"); });
      chips.forEach(function (c) {
        c.setAttribute("aria-pressed", c.getAttribute("data-cat") === state.cat ? "true" : "false");
      });
      if (countEl) {
        var last = Math.min(first + PER_PAGE, matches.length);
        countEl.innerHTML = matches.length > PER_PAGE
          ? "Showing <b>" + (first + 1) + "&ndash;" + last + "</b> of <b>" + matches.length + "</b> dispatches"
          : "Showing <b>" + matches.length + "</b> dispatch" + (matches.length === 1 ? "" : "es");
      }
      if (pager) {
        pager.innerHTML = "";
        pager.hidden = pages < 2;
        var addBtn = function (label, page, opts) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "pg" + (opts && opts.cls ? " " + opts.cls : "");
          b.innerHTML = label;
          if (opts && opts.aria) b.setAttribute("aria-label", opts.aria);
          if (page === state.page && !(opts && opts.nav)) b.setAttribute("aria-current", "page");
          if (opts && opts.off) b.setAttribute("aria-disabled", "true");
          b.addEventListener("click", function () {
            if (b.getAttribute("aria-disabled") === "true" || page === state.page) return;
            state.page = page; render(true);
          });
          pager.appendChild(b);
        };
        addBtn("&lsaquo; Prev", state.page - 1, { nav: true, cls: "pg-nav", aria: "Previous page", off: state.page === 1 });
        for (var i = 1; i <= pages; i++) addBtn(String(i), i, { aria: "Page " + i });
        addBtn("Next &rsaquo;", state.page + 1, { nav: true, cls: "pg-nav", aria: "Next page", off: state.page === pages });
      }
      try {
        var h = state.cat === "all" && state.page === 1 ? "" : "#" + state.cat + (state.page > 1 ? "/" + state.page : "");
        history.replaceState(null, "", location.pathname + h);
      } catch (e) { /* ignore */ }
      if (scroll) {
        var top = filterBar.getBoundingClientRect().top + window.pageYOffset - 100;
        window.scrollTo({ top: top, behavior: reduceMotion ? "auto" : "smooth" });
      }
    };
    chips.forEach(function (c) {
      c.addEventListener("click", function () { state.cat = c.getAttribute("data-cat"); state.page = 1; render(false); });
    });
    var parts = (location.hash || "").replace("#", "").split("/");
    if (chips.some(function (c) { return c.getAttribute("data-cat") === parts[0]; })) state.cat = parts[0];
    state.page = Math.max(1, parseInt(parts[1], 10) || 1);
    render(false);
  }

  /* ---------- footer year ---------- */
  var yr = document.getElementById("year");
  if (yr) yr.textContent = new Date().getFullYear();

  /* ---------- EmailJS (shared) ----------
     The public key is meant to be public. blockHeadless drops headless-browser
     bots and limitRate allows one send every 10 s per browser. Domain locking
     is a paid EmailJS feature, so the hidden "website" field below is the
     other line of defence: people never see it, bots that fill it in get a
     fake success and nothing is sent. */
  var EMAILJS_SERVICE = "service_l9i8ffz";
  var EMAILJS_TEMPLATE_CONTACT = "template_plsjo1t";
  var EMAILJS_TEMPLATE_SUBSCRIBE = "template_8pgkbkc";
  if (window.emailjs) {
    emailjs.init({
      publicKey: "Abmv_rFKaV1wgG-zJ",
      blockHeadless: true,
      limitRate: { throttle: 10000 }
    });
  }
  var filledTrap = function (f) {
    var trap = f.querySelector("input[name=website]");
    return !!(trap && trap.value);
  };

  /* ---------- email capture (EmailJS) ----------
     Signups use their own template and identify the page they came from in
     the message body. Each signup lands as an email. */
  var captures = document.querySelectorAll("[data-mailcapture]");
  if (captures.length && window.emailjs) {
    Array.prototype.forEach.call(captures, function (cap) {
      var input = cap.querySelector("input[type=email]");
      var btn = cap.querySelector("button[type=submit]");
      var out = cap.querySelector(".mc-status");
      var kind = cap.getAttribute("data-mailcapture") || "subscribe";
      var say = function (txt, bad) {
        if (!out) return;
        out.classList.toggle("err", !!bad);
        out.textContent = txt;
      };
      cap.addEventListener("submit", function (e) {
        e.preventDefault();
        if (!cap.checkValidity()) { cap.reportValidity(); return; }
        if (filledTrap(cap)) {
          say("> subscribed. new research lands in your inbox.");
          cap.reset();
          return;
        }
        say("> transmitting ...");
        if (btn) btn.disabled = true;
        // The subscribe template has no name row; a name, when the form asks
        // for one, travels in the details block instead.
        var nameEl = cap.querySelector("input[name=name]");
        var nameVal = nameEl && nameEl.value ? nameEl.value.trim() : "";
        emailjs
          .send(EMAILJS_SERVICE, EMAILJS_TEMPLATE_SUBSCRIBE, {
            email: input.value,
            message:
              "--- " + kind.toUpperCase() + " ---\n" +
              (nameVal ? "Name: " + nameVal + "\n" : "") +
              "Source page: " + location.pathname
          })
          .then(
            function () {
              say("> subscribed. new research lands in your inbox.");
              cap.reset();
              if (btn) btn.disabled = false;
            },
            function (err) {
              console.error(err);
              say("> failed. email us directly: info@vantixia.in", true);
              if (btn) btn.disabled = false;
            }
          );
      });
    });
  }

  /* ---------- contact form (EmailJS) ---------- */
  var form = document.getElementById("contact-form");
  if (form && window.emailjs) {
    var statusEl = document.getElementById("form-status");
    var submitBtn = form.querySelector("button[type=submit]");

    /* The sample-report page links here as /contact/?request=sample-report. Say so in the
       free-text box rather than silently dropping the intent. */
    if (/[?&]request=sample-report(&|$)/.test(location.search)) {
      var msgBox = document.getElementById("message");
      if (msgBox && !msgBox.value) {
        msgBox.value = "I would like to see a sample report.";
      }
    }

    /* The EmailJS template only has {{name}}, {{email}} and {{message}}, so the
       scoping answers are folded into the message body. If the template ever
       gains its own fields, send them separately and drop this. */
    var SCOPE_FIELDS = [
      ["company", "Company"],
      ["role", "Role"],
      ["target", "Wants tested"],
      ["aitype", "AI type"],
      ["tools", "Tools the AI can invoke"],
      ["deadline", "Deadline driver"],
      ["eu", "Serves EU users"],
      ["budget", "Budget range"]
    ];

    var buildMessage = function (freeText) {
      var lines = [];
      SCOPE_FIELDS.forEach(function (f) {
        var el = document.getElementById(f[0]);
        var val = el && el.value ? el.value.trim() : "";
        if (val) lines.push(f[1] + ": " + val);
      });
      var parts = [];
      if (lines.length) parts.push("--- SCOPING ---\n" + lines.join("\n"));
      if (freeText) parts.push("--- NOTES ---\n" + freeText);
      return parts.join("\n\n") || "(no details supplied)";
    };

    /* A successful send swaps the form for a thank-you panel with a quick card
       flip; "Submit another query" flips back to a fresh form. Reduced motion
       gets a plain swap. */
    var doneEl = document.getElementById("form-done");
    var againBtn = document.getElementById("form-again");
    var bringIntoView = function (el) {
      if (window.__lenis) window.__lenis.scrollTo(el, { offset: -140 });
      else el.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
    };
    var swap = function (from, to, onShown) {
      var show = function () {
        from.hidden = true;
        to.hidden = false;
        if (onShown) onShown();
        if (!reduceMotion && to.animate) {
          to.animate(
            [{ transform: "perspective(1400px) rotateY(-90deg)", opacity: 0 },
             { transform: "none", opacity: 1 }],
            { duration: 320, easing: "ease-out" }
          );
        }
      };
      if (reduceMotion || !from.animate) { show(); return; }
      from.animate(
        [{ transform: "none", opacity: 1 },
         { transform: "perspective(1400px) rotateY(90deg)", opacity: 0 }],
        { duration: 260, easing: "ease-in" }
      ).onfinish = show;
    };
    var showDone = function () {
      form.reset();
      if (statusEl) statusEl.textContent = "";
      if (!doneEl) {
        if (statusEl) statusEl.textContent = "> message delivered. we reply within one business day.";
        return;
      }
      swap(form, doneEl, function () {
        bringIntoView(doneEl);
        doneEl.focus({ preventScroll: true });
      });
    };
    if (doneEl && againBtn) {
      againBtn.addEventListener("click", function () {
        swap(doneEl, form, function () {
          bringIntoView(form);
          var first = document.getElementById("name");
          if (first) first.focus({ preventScroll: true });
        });
      });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var name = document.getElementById("name");
      var email = document.getElementById("email");
      var message = document.getElementById("message");
      if (!form.checkValidity()) {
        form.reportValidity();
        return;
      }
      if (filledTrap(form)) {
        showDone();
        return;
      }
      if (statusEl) {
        statusEl.classList.remove("err");
        statusEl.textContent = "> transmitting encrypted payload ...";
      }
      if (submitBtn) submitBtn.disabled = true;
      emailjs
        .send(EMAILJS_SERVICE, EMAILJS_TEMPLATE_CONTACT, {
          name: name.value,
          email: email.value,
          message: buildMessage(message ? message.value.trim() : "")
        })
        .then(
          function () {
            if (submitBtn) submitBtn.disabled = false;
            showDone();
          },
          function (err) {
            console.error(err);
            if (statusEl) {
              statusEl.classList.add("err");
              statusEl.textContent = "> transmission failed. email us directly: info@vantixia.in";
            }
            if (submitBtn) submitBtn.disabled = false;
          }
        );
    });
  }

  /* ---------- shared copy: retest policy ----------
     Every [data-retest] slot carries this wording in its HTML (so crawlers and
     no-JS visitors see it) and this constant re-applies it at runtime. To change
     the policy, update the constant, the slot text in the HTML and the FAQ
     JSON-LD on the GenAI page together. */
  var RETEST_POLICY = "three free retests";
  if (RETEST_POLICY) {
    document.querySelectorAll("[data-retest]").forEach(function (el) { el.textContent = RETEST_POLICY; });
  }

  /* ---------- hall of fame ----------
     data/hall-of-fame.json is the only copy of the list. Entries render only
     when confirmed is true; a url renders as a link once it is a real address. */
  var hof = document.querySelector("[data-hof]");
  if (hof && window.fetch) {
    fetch("/data/hall-of-fame.json?v=r39")
      .then(function (res) { if (!res.ok) throw new Error(res.status); return res.json(); })
      .then(function (data) {
        var list = document.createElement("ul");
        list.className = "hof-list";
        (data.entries || []).filter(function (e) { return e.confirmed === true; }).forEach(function (e) {
          var li = document.createElement("li");
          var label = e.url && /^https:\/\//.test(e.url) ? document.createElement("a") : document.createElement("span");
          if (label.tagName === "A") { label.href = e.url; label.target = "_blank"; label.rel = "noopener"; }
          label.textContent = e.name;
          li.appendChild(label);
          if (e.note) {
            var note = document.createElement("small");
            note.textContent = e.note;
            li.appendChild(note);
          }
          list.appendChild(li);
        });
        if (list.children.length) hof.replaceChildren(list);
      })
      .catch(function (err) { console.warn("hall of fame list did not load", err); });
  }
  /* ---------- CVE flip rail ----------
     Hover and keyboard focus flip the cards in CSS. Touch screens have no
     hover, so a tap toggles .is-flipped (one card open at a time). The
     arrow buttons only appear once the row is wider than its box. */
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
  document.querySelectorAll("[data-cve-rail]").forEach(function (rail) {
    var cards = rail.querySelectorAll(".cve-flip");
    cards.forEach(function (card) {
      card.addEventListener("click", function (ev) {
        if (finePointer.matches || ev.target.closest("a")) return;
        var open = !card.classList.contains("is-flipped");
        cards.forEach(function (c) { c.classList.remove("is-flipped"); });
        if (open) card.classList.add("is-flipped");
      });
      /* screen readers on touch move focus rather than tapping: flip to match */
      card.addEventListener("focusin", function () {
        cards.forEach(function (c) { if (c !== card) c.classList.remove("is-flipped"); });
        card.classList.add("is-flipped");
      });
      card.addEventListener("focusout", function (ev) {
        if (!card.contains(ev.relatedTarget)) card.classList.remove("is-flipped");
      });
    });
    rail.addEventListener("keydown", function (ev) {
      if (ev.key !== "Escape") return;
      cards.forEach(function (c) { c.classList.remove("is-flipped"); });
      if (rail.contains(document.activeElement)) document.activeElement.blur();
    });
    var block = rail.closest(".cve-rail-block");
    var navs = block ? block.querySelectorAll("[data-cve-nav]") : [];
    function syncNav() {
      var overflow = rail.scrollWidth > rail.clientWidth + 2;
      navs.forEach(function (b) {
        b.hidden = !overflow;
        var dir = Number(b.getAttribute("data-cve-nav"));
        /* aria-disabled, not disabled: a disabled button drops keyboard focus */
        var atEnd = dir < 0 ? rail.scrollLeft <= 2 : rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 2;
        b.setAttribute("aria-disabled", atEnd ? "true" : "false");
      });
    }
    navs.forEach(function (b) {
      b.addEventListener("click", function () {
        if (b.getAttribute("aria-disabled") === "true") return;
        var step = cards[0] ? cards[0].getBoundingClientRect().width + 22 : rail.clientWidth;
        rail.scrollBy({ left: Number(b.getAttribute("data-cve-nav")) * step, behavior: reduceMotion ? "auto" : "smooth" });
      });
    });
    rail.addEventListener("scroll", syncNav, { passive: true });
    window.addEventListener("resize", syncNav);
    syncNav();
  });
  /* ---------- flip cards (guarantees, services, about, research, blog) ----------
     Hover and keyboard focus flip them in CSS; on touch a tap toggles
     .is-flipped, one card open at a time. Esc closes. */
  var flips = document.querySelectorAll("[data-flip]");
  flips.forEach(function (card) {
    card.addEventListener("click", function (ev) {
      if (finePointer.matches || ev.target.closest("a")) return;
      var open = !card.classList.contains("is-flipped");
      flips.forEach(function (c) { c.classList.remove("is-flipped"); });
      if (open) card.classList.add("is-flipped");
    });
    card.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") { card.classList.remove("is-flipped"); card.blur(); }
    });
  });
})();
