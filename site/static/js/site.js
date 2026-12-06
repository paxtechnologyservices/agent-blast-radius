(function () {
  "use strict";
  let reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function ready(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  ready(function () {
    nav();
    reveal();
    heroCanvas();
    terminalDemo();
    stickyCta();
    quiz();
    copyButtons();
    toc();
    parallaxLogos();
  });

  function nav() {
    let toggle = document.querySelector(".nav-toggle");
    let links = document.querySelector(".nav-links");
    if (!toggle || !links) return;
    function setOpen(open) {
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      links.classList.toggle("open", open);
      if (open) {
        let first = links.querySelector("a");
        if (first) first.focus();
      }
    }
    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setOpen(false);
    });
    links.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () { setOpen(false); });
    });
  }

  function reveal() {
    let nodes = document.querySelectorAll(".reveal");
    if (!nodes.length) return;
    if (reduce || !("IntersectionObserver" in window)) {
      nodes.forEach(function (n) { n.classList.add("in"); });
      return;
    }
    let io = new IntersectionObserver(function (entries) {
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
    let canvas = document.getElementById("hero-canvas");
    if (!canvas || reduce) return;
    let ctx = canvas.getContext("2d");
    if (!ctx) return;
    let dots = [];
    let running = true;
    let raf;
    function resize() {
      let rect = canvas.getBoundingClientRect();
      let dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(1, Math.floor(rect.width * dpr));
      canvas.height = Math.max(1, Math.floor(rect.height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      let count = Math.min(36, Math.floor((rect.width * rect.height) / 22000));
      dots = [];
      for (let i = 0; i < count; i++) {
        dots.push({
          x: Math.random() * rect.width,
          y: Math.random() * rect.height,
          r: 0.5 + Math.random() * 1.5,
          vx: (Math.random() - 0.5) * 0.18,
          vy: (Math.random() - 0.5) * 0.18,
          a: 0.1 + Math.random() * 0.22,
          gold: Math.random() < 0.2
        });
      }
    }
    function step() {
      if (!running) return;
      let w = canvas.clientWidth, h = canvas.clientHeight;
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < dots.length; i++) {
        let d = dots[i];
        d.x += d.vx; d.y += d.vy;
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
      let io = new IntersectionObserver(function (entries) {
        running = entries[0] && entries[0].isIntersecting;
        if (running) step();
        else if (raf) cancelAnimationFrame(raf);
      });
      io.observe(canvas);
    }
  }

  function terminalDemo() {
    let pre = document.getElementById("term-output");
    if (!pre) return;
    let full = pre.getAttribute("data-script") || pre.textContent || "";
    if (reduce) { pre.textContent = full; return; }
    pre.style.height = pre.offsetHeight + "px";
    pre.textContent = "";
    let i = 0, started = false;
    function tick() {
      if (i >= full.length) return;
      let chunk = (Math.random() < 0.3) ? Math.min(3, full.length - i) : 1;
      pre.textContent = full.slice(0, i + chunk);
      i += chunk;
      window.setTimeout(tick, full.charAt(i) === "\n" ? 40 : 8 + Math.floor(Math.random() * 14));
    }
    function start() {
      if (started) return;
      started = true;
      window.setTimeout(tick, 240);
    }
    if ("IntersectionObserver" in window) {
      let io = new IntersectionObserver(function (entries) {
        if (entries[0] && entries[0].isIntersecting) { start(); io.disconnect(); }
      }, { threshold: 0.3 });
      io.observe(pre);
    } else start();
  }

  function stickyCta() {
    let bar = document.getElementById("sticky-cta");
    let hero = document.querySelector(".hero") || document.querySelector(".article-hero");
    if (!bar) return;
    if (!hero || !("IntersectionObserver" in window)) { bar.classList.add("on"); return; }
    let io = new IntersectionObserver(function (entries) {
      let show = !(entries[0] && entries[0].isIntersecting);
      bar.classList.toggle("on", show);
      document.body.classList.toggle("sticky-on", show);
    }, { threshold: 0 });
    io.observe(hero);
  }

  function quiz() {
    let root = document.getElementById("quiz");
    if (!root) return;
    let questions = [
      "Do you start your coding agent in a folder that has a .env file, cloud credentials or production access?",
      "Have you used skip-all-prompts, bypass-permissions or a full-access sandbox on a machine that holds real keys?",
      "Could .claude/settings.local.json, a .env file or another secrets file be committed to git?",
      "Have you added an MCP server without writing down the account or token scope it can reach?",
      "Is the Claude Code or Codex sandbox off, or have you never turned it on?",
      "Could your agent run terminal commands that read files your ignore list is supposed to hide?"
    ];
    let i = 0, yes = 0;
    let qEl = root.querySelector(".quiz-q");
    let meta = root.querySelector(".quiz-meta");
    let bar = root.querySelector(".quiz-bar");
    let actions = root.querySelector(".quiz-actions");
    let result = root.querySelector(".quiz-result");
    let live = root.querySelector("[data-live]");

    function render() {
      qEl.hidden = false;
      meta.hidden = false;
      qEl.textContent = questions[i];
      meta.textContent = "Question " + (i + 1) + " of " + questions.length + ". About one minute. Yes or no is enough.";
      if (bar) bar.style.width = (i / questions.length * 100) + "%";
      actions.hidden = false;
      result.classList.remove("on");
    }

    function finish() {
      if (bar) bar.style.width = "100%";
      actions.hidden = true;
      qEl.hidden = true;
      meta.hidden = true;
      result.classList.add("on");
      let pill = result.querySelector(".score-pill");
      let body = result.querySelector("[data-body]");
      let steps = result.querySelector("[data-steps]");
      let title, text, level, next;
      if (yes >= 4) {
        level = "wide"; title = "Wide blast radius";
        text = "Several common gaps showed up. Start with the inventory, then lock git and a sandbox on a non-production project.";
        next = ["Run the 15-minute inventory in the same terminal you use for the agent.", "Add the gitignore block so .env and local settings stay out of git.", "Turn on a deny list and a sandbox, then retest a .env read."];
      } else if (yes >= 2) {
        level = "mid"; title = "A few gaps to close";
        text = "You have some controls in place, and a couple of holes worth fixing this week.";
        next = ["Confirm .env and .claude/settings.local.json are gitignored.", "Check sandbox and approval settings against the 10-minute audit.", "Write down the scope of every MCP server."];
      } else {
        level = "tight"; title = "A tighter setup";
        text = "This looks more intentional. Use the worksheet to confirm the last edges and set a monthly rerun.";
        next = ["Rerun the inventory after the next MCP server or cloud login.", "Skim the permissions audit so the settings still match your version.", "Keep skip-all-prompts modes off on any machine with real keys."];
      }
      pill.className = "score-pill " + level;
      pill.textContent = yes + " of " + questions.length + " risk flags. " + title;
      body.textContent = text;
      if (steps) {
        steps.innerHTML = "";
        next.forEach(function (s) {
          let li = document.createElement("li");
          li.textContent = s;
          steps.appendChild(li);
        });
      }
      if (live) live.textContent = "Result: " + yes + " of " + questions.length + " risk flags. " + title + " " + text;
    }

    actions.addEventListener("click", function (e) {
      let btn = e.target.closest("button[data-val]");
      if (!btn) return;
      if (btn.getAttribute("data-val") === "yes") yes += 1;
      i += 1;
      if (i >= questions.length) finish();
      else render();
    });
    render();
  }

  function copyButtons() {
    document.addEventListener("click", function (e) {
      let btn = e.target.closest(".copy-btn");
      if (!btn) return;
      let block = btn.closest(".code-block");
      let pre = block && block.querySelector("pre");
      if (!pre || !navigator.clipboard) return;
      navigator.clipboard.writeText(pre.innerText).then(function () {
        let old = btn.textContent;
        btn.textContent = btn.getAttribute("data-copied") || "Copied";
        window.setTimeout(function () { btn.textContent = old; }, 1600);
      });
    });
  }

  function toc() {
    let tocEl = document.querySelector(".toc");
    if (!tocEl || !("IntersectionObserver" in window)) return;
    let links = tocEl.querySelectorAll("a[href^='#']");
    let map = {};
    links.forEach(function (a) {
      let id = a.getAttribute("href").slice(1);
      let t = document.getElementById(id);
      if (t) map[id] = a;
    });
    let io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          links.forEach(function (a) { a.removeAttribute("aria-current"); });
          let a = map[e.target.id];
          if (a) a.setAttribute("aria-current", "true");
        }
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    Object.keys(map).forEach(function (id) { io.observe(document.getElementById(id)); });
  }

  function parallaxLogos() {
    let nodes = document.querySelectorAll(".brand-watermark[data-parallax]");
    if (!nodes.length) return;
    let mqMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let mqSmall = window.matchMedia("(max-width: 700px)");
    let raf = 0;
    let listening = false;

    function enabled() {
      return !mqMotion.matches && !mqSmall.matches;
    }

    function reset() {
      nodes.forEach(function (el) {
        el.style.transform = "translate3d(0,-50%,0)";
      });
    }

    function tick() {
      raf = 0;
      if (!enabled()) {
        reset();
        return;
      }
      let vh = window.innerHeight || 1;
      nodes.forEach(function (el) {
        let r = el.getBoundingClientRect();
        let y = (r.top + r.height / 2 - vh / 2) * -0.14;
        el.style.transform = "translate3d(0,calc(-50% + " + y.toFixed(1) + "px),0)";
      });
    }

    function onScroll() {
      if (raf) return;
      raf = window.requestAnimationFrame(tick);
    }

    function bind() {
      if (!listening) {
        window.addEventListener("scroll", onScroll, { passive: true });
        window.addEventListener("resize", onScroll, { passive: true });
        listening = true;
      }
    }

    function refresh() {
      if (enabled()) {
        bind();
        tick();
      } else {
        if (raf) {
          window.cancelAnimationFrame(raf);
          raf = 0;
        }
        reset();
      }
    }

    if (mqMotion.addEventListener) {
      mqMotion.addEventListener("change", refresh);
      mqSmall.addEventListener("change", refresh);
    }
    refresh();
  }

})();
