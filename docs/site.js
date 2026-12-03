(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function onReady(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  onReady(function () {
    reveal();
    heroCanvas();
    terminalDemo();
    stickyCta();
    quiz();
  });

  function reveal() {
    var nodes = document.querySelectorAll(".reveal");
    if (!nodes.length) return;
    if (reduce || !("IntersectionObserver" in window)) {
      nodes.forEach(function (n) { n.classList.add("in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add("in");
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
    nodes.forEach(function (n) { io.observe(n); });
  }

  function heroCanvas() {
    var canvas = document.getElementById("hero-canvas");
    if (!canvas || reduce) return;
    var ctx = canvas.getContext("2d");
    if (!ctx) return;
    var dots = [];
    var running = true;
    var raf;

    function resize() {
      var rect = canvas.getBoundingClientRect();
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(1, Math.floor(rect.width * dpr));
      canvas.height = Math.max(1, Math.floor(rect.height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var count = Math.min(48, Math.floor((rect.width * rect.height) / 18000));
      dots = [];
      for (var i = 0; i < count; i++) {
        dots.push({
          x: Math.random() * rect.width,
          y: Math.random() * rect.height,
          r: 0.6 + Math.random() * 1.8,
          vx: (Math.random() - 0.5) * 0.25,
          vy: (Math.random() - 0.5) * 0.25,
          a: 0.12 + Math.random() * 0.28,
          gold: Math.random() < 0.22
        });
      }
    }

    function step() {
      if (!running) return;
      var w = canvas.clientWidth;
      var h = canvas.clientHeight;
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < dots.length; i++) {
        var d = dots[i];
        d.x += d.vx;
        d.y += d.vy;
        if (d.x < 0 || d.x > w) d.vx *= -1;
        if (d.y < 0 || d.y > h) d.vy *= -1;
        ctx.beginPath();
        ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
        ctx.fillStyle = d.gold ? "rgba(240,180,0," + d.a + ")" : "rgba(238,243,251," + d.a + ")";
        ctx.fill();
      }
      raf = window.requestAnimationFrame(step);
    }

    resize();
    step();
    window.addEventListener("resize", resize, { passive: true });

    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        running = entries[0] && entries[0].isIntersecting;
        if (running) step();
        else if (raf) cancelAnimationFrame(raf);
      });
      io.observe(canvas);
    }
  }

  function terminalDemo() {
    var pre = document.getElementById("term-output");
    if (!pre) return;
    var full = pre.getAttribute("data-script") || pre.textContent || "";
    if (reduce) {
      pre.textContent = full;
      return;
    }
    pre.style.height = pre.offsetHeight + "px";
    pre.textContent = "";
    var i = 0;
    var started = false;

    function tick() {
      if (i >= full.length) return;
      var chunk = 1;
      var ch = full.charAt(i);
      if (ch === "\n") chunk = 1;
      else if (i > 0 && Math.random() < 0.35) chunk = Math.min(3, full.length - i);
      pre.textContent = full.slice(0, i + chunk);
      i += chunk;
      var delay = ch === "\n" ? 45 : 8 + Math.floor(Math.random() * 16);
      window.setTimeout(tick, delay);
    }

    function start() {
      if (started) return;
      started = true;
      window.setTimeout(tick, 280);
    }

    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        if (entries[0] && entries[0].isIntersecting) {
          start();
          io.disconnect();
        }
      }, { threshold: 0.35 });
      io.observe(pre);
    } else {
      start();
    }
  }

  function stickyCta() {
    var bar = document.getElementById("sticky-cta");
    var hero = document.querySelector(".hero") || document.querySelector(".article-hero");
    if (!bar) return;
    if (!hero || !("IntersectionObserver" in window)) {
      bar.classList.add("on");
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      var visible = entries[0] && entries[0].isIntersecting;
      bar.classList.toggle("on", !visible);
    }, { threshold: 0.08 });
    io.observe(hero);
  }

  function quiz() {
    var root = document.getElementById("quiz");
    if (!root) return;
    var questions = [
      "Do you start your coding agent in a folder that has a .env file, cloud credentials or production access?",
      "Have you used skip-all-prompts, bypass-permissions or a full-access sandbox on a machine that holds real keys?",
      "Could .claude/settings.local.json, a .env file or another secrets file be committed to git?",
      "Have you added an MCP server without writing down the account or token scope it can reach?",
      "Is the Claude Code or Codex sandbox off, or have you never turned it on?",
      "Could your agent run terminal commands that read files your ignore list is supposed to hide?"
    ];
    var i = 0;
    var yes = 0;
    var qEl = root.querySelector(".quiz-q");
    var meta = root.querySelector(".quiz-meta");
    var bar = root.querySelector(".quiz-bar");
    var actions = root.querySelector(".quiz-actions");
    var result = root.querySelector(".quiz-result");
    var live = root.querySelector("[data-live]");

    function render() {
      qEl.textContent = questions[i];
      meta.textContent = "Question " + (i + 1) + " of " + questions.length + ". About one minute. Yes or no is enough.";
      if (bar) bar.style.width = (i / questions.length * 100) + "%";
      actions.hidden = false;
      result.classList.remove("on");
    }

    function finish() {
      if (bar) bar.style.width = "100%";
      actions.hidden = true;
      if (qEl) qEl.hidden = true;
      if (meta) meta.hidden = true;
      result.classList.add("on");
      var pill = result.querySelector(".score-pill");
      var body = result.querySelector("[data-body]");
      var title, text, level;
      if (yes >= 4) {
        level = "wide";
        title = "Wide blast radius";
        text = "Several common gaps showed up. Start with the inventory and the gitignore block, then set a deny list and a sandbox on a non-production project. The free checklist walks through that in order.";
      } else if (yes >= 2) {
        level = "mid";
        title = "A few gaps to close";
        text = "You have some controls in place, and a couple of holes worth fixing this week. The checklist and starter files cover gitignore, deny rules, sandbox settings and a monthly rerun.";
      } else {
        level = "tight";
        title = "A tighter setup";
        text = "This looks more intentional. Use the checklist as a worksheet to confirm the last edges, especially MCP scopes and a monthly rerun when accounts change.";
      }
      pill.className = "score-pill " + level;
      pill.textContent = yes + " of " + questions.length + " risk flags. " + title;
      body.textContent = text;
      if (live) live.textContent = "Result: " + yes + " of " + questions.length + " risk flags. " + title + " " + text;
      var jump = result.querySelector("h3") || pill;
      if (jump && jump.focus) {
        result.setAttribute("tabindex", "-1");
        result.focus();
      }
    }

    actions.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-val]");
      if (!btn) return;
      if (btn.getAttribute("data-val") === "yes") yes += 1;
      i += 1;
      if (i >= questions.length) finish();
      else render();
    });

    render();
  }
})();
