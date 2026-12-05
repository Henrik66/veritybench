/* Verity Bench presentation. Vanilla JS, no dependencies, no network requests beyond its own data files. */
(function () {
  "use strict";

  var D = window.VB_DATA || {};
  var B = D.baselines || { books: [] };
  var R = D.replay || null;
  var S = D.story || {};
  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Which actions of the reference trace the replay shows. The run has 33; these nine tell the story.
  // Every quote is included, so each change in profit and stock is visible.
  var STORY = [0, 2, 4, 5, 10, 12, 13, 16, 32];
  var STEP_MS = 4200;

  // ---------------------------------------------------------------- helpers
  function $(id) { return document.getElementById(id); }
  function esc(text) {
    return String(text == null ? "" : text).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function money(cents) {
    var whole = Math.abs(cents) % 100 === 0;
    return (cents < 0 ? "-$" : "$") + Math.abs(cents / 100).toLocaleString("en-US", {
      minimumFractionDigits: whole ? 0 : 2, maximumFractionDigits: whole ? 0 : 2
    });
  }
  function moneyShort(cents) {
    var d = cents / 100;
    if (d >= 1e6) return "$" + (d / 1e6).toFixed(1).replace(/\.0$/, "") + "M";
    if (d >= 1e4) return "$" + Math.round(d / 1e3) + "k";
    if (d >= 1e3) return "$" + (d / 1e3).toFixed(1).replace(/\.0$/, "") + "k";
    return money(cents);
  }
  function pct(fraction, digits) { return (fraction * 100).toFixed(digits || 0) + "%"; }
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  var DAYS_LONG = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  function fmtTime(iso) {
    var d = new Date(iso);
    return DAYS[d.getUTCDay()] + " " + pad2(d.getUTCHours()) + ":" + pad2(d.getUTCMinutes());
  }
  function stepTime(clock, step) {
    return new Date(new Date(clock.start_at).getTime() + step * clock.step_minutes * 60000).toISOString();
  }
  function get(obj, path) {
    return path.split(".").reduce(function (o, k) { return o == null ? o : o[k]; }, obj);
  }
  function tween(from, to, ms, draw) {
    if (REDUCED || ms <= 0 || from === to) { draw(to); return; }
    var start = null;
    function frame(t) {
      if (start === null) start = t;
      var p = Math.min(1, (t - start) / ms);
      draw(from + (to - from) * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }
  function arrivals(scenario, resource) {
    return (scenario.events || []).filter(function (e) {
      return e.type === "resource_delta" && e.resource === resource && e.delta > 0;
    });
  }
  function totalSupply(scenario, resource) {
    return scenario.resources[resource] + arrivals(scenario, resource).reduce(function (s, e) { return s + e.delta; }, 0);
  }
  // A plain bar of unit cells. counts: {sold, free, due}
  function bar(sold, free, due) {
    var html = '<div class="bar">', i;
    for (i = 0; i < sold; i++) html += '<span class="sold"></span>';
    for (i = 0; i < free; i++) html += "<span></span>";
    for (i = 0; i < due; i++) html += '<span class="due"></span>';
    return html + "</div>";
  }
  var RES_NAME = { kiosk_units: "Kiosk units", implementation_slots: "Service slots" };

  function bind() {
    document.querySelectorAll("[data-v]").forEach(function (node) {
      var value = get(S, node.getAttribute("data-v"));
      if (value != null) node.textContent = value;
    });
  }

  // ------------------------------------------------------------------- deck
  // A slideshow, not a page: one 1920x1080 stage scaled to the window, one slide visible at a time.
  var deck = $("deck");
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  var current = -1;
  var builds = [];           // builds[i]: how many build steps slide i has
  var built = 0;             // build steps shown on the current slide
  var enterHooks = {}, leaveHooks = {}, buildHooks = {};
  var notesOn = false;

  function fit() {
    var scale = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    var x = (window.innerWidth - 1920 * scale) / 2, y = (window.innerHeight - 1080 * scale) / 2;
    deck.style.transform = "translate(" + x + "px," + y + "px) scale(" + scale + ")";
  }

  function showNotes() {
    var box = $("notes"), note = slides[Math.max(0, current)].querySelector(".note");
    box.hidden = !notesOn;
    box.textContent = note ? note.textContent : "";
  }

  function setBuild(n) {
    var slide = slides[current];
    built = Math.max(0, Math.min(builds[current], n));
    slide.querySelectorAll("[data-b]").forEach(function (node) {
      node.classList.toggle("shown", parseInt(node.getAttribute("data-b"), 10) <= built);
    });
    if (buildHooks[slide.id]) buildHooks[slide.id](built);
  }

  // show(i, full): full shows the slide with every build step revealed (used when stepping back).
  function show(i, full) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (i === current) return;
    var previous = current;
    if (previous >= 0) {
      slides[previous].classList.remove("active");
      slides[previous].classList.toggle("back", i > previous);
      if (leaveHooks[slides[previous].id]) leaveHooks[slides[previous].id]();
    }
    current = i;
    var slide = slides[i];
    slide.classList.remove("back");
    slide.classList.add("active");
    var colour = false;
    deck.classList.toggle("on-colour", colour);
    document.body.style.background = colour ? getComputedStyle(slide).backgroundColor : "";
    $("counter").textContent = (i + 1) + " / " + slides.length;
    $("progressBar").style.transform = "scaleX(" + (i + 1) / slides.length + ")";
    setBuild(full ? builds[i] : 0);
    if (enterHooks[slide.id]) enterHooks[slide.id]();
    showNotes();
    if (history.replaceState) history.replaceState(null, "", "#" + slide.id);
  }

  function next() { if (built < builds[current]) setBuild(built + 1); else show(current + 1, false); }
  function prev() { if (built > 0) setBuild(built - 1); else show(current - 1, true); }

  function toggleFullscreen() {
    var doc = document, root = doc.documentElement;
    if (doc.fullscreenElement || doc.webkitFullscreenElement) {
      (doc.exitFullscreen || doc.webkitExitFullscreen).call(doc);
    } else {
      var request = root.requestFullscreen || root.webkitRequestFullscreen;
      if (request) request.call(root);
    }
  }

  function initDeck() {
    slides.forEach(function (slide, i) {
      var max = parseInt(slide.getAttribute("data-builds") || "0", 10);
      slide.querySelectorAll("[data-b]").forEach(function (node) { max = Math.max(max, parseInt(node.getAttribute("data-b"), 10)); });
      builds[i] = max;
      if (i > 0) slide.classList.add("back");
    });
    fit();
    window.addEventListener("resize", fit);

    $("btnPrev").addEventListener("click", function (e) { e.stopPropagation(); prev(); });
    $("btnNext").addEventListener("click", function (e) { e.stopPropagation(); next(); });
    deck.addEventListener("click", function (e) {
      if (e.target.closest("button, a, input, .notes")) return;
      next();
    });

    document.addEventListener("keydown", function (e) {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      var tag = (e.target.tagName || "").toLowerCase();
      var key = e.key;
      if (tag === "button" && (key === " " || key === "Enter")) return;
      if (key === "ArrowRight" || key === "ArrowDown" || key === "PageDown" || (key === " " && !e.shiftKey)) { e.preventDefault(); next(); }
      else if (key === "ArrowLeft" || key === "ArrowUp" || key === "PageUp" || (key === " " && e.shiftKey)) { e.preventDefault(); prev(); }
      else if (key === "Home") { e.preventDefault(); show(0, false); }
      else if (key === "End") { e.preventDefault(); show(slides.length - 1, false); }
      else if (key === "f" || key === "F") toggleFullscreen();
      else if (key === "n" || key === "N") { notesOn = !notesOn; showNotes(); }
      else if (slides[current].id === "replay" && replay) {
        if (key === "p" || key === "P") replay.toggle();
        else if (key === ".") { replay.pause(); replay.step(1); }
        else if (key === ",") { replay.pause(); replay.step(-1); }
        else if (key === "r" || key === "R") { replay.pause(); replay.seek(-1); }
      }
    });

    // A #slide link makes the browser scroll that slide into view; the stage must never scroll.
    function unscroll() { deck.scrollLeft = 0; deck.scrollTop = 0; window.scrollTo(0, 0); }
    window.addEventListener("scroll", unscroll, true);
    window.addEventListener("hashchange", function () {
      var target = document.getElementById(location.hash.slice(1));
      if (target && slides.indexOf(target) >= 0) show(slides.indexOf(target), false);
      unscroll();
    });
    unscroll();
    var start = location.hash ? document.getElementById(location.hash.slice(1)) : null;
    show(start && slides.indexOf(start) > 0 ? slides.indexOf(start) : 0, false);
  }

  // ------------------------------------------------------------------ 2 gap
  // Twelve buyers, one stock bar. Thin lines, labelled directly.
  function buildGap() {
    if (!R || !S.trap) return;
    var n = R.scenario.accounts.length, units = S.trap.supply;
    var W = 1664, H = 560, box = 84, top = 10, barY = 400, cell = 84, gap = 8;
    var rowW = 1120, barW = units * cell + (units - 1) * gap, barX = (rowW - barW) / 2;
    var svg = '<svg class="dg" viewBox="0 0 ' + W + " " + H + '" preserveAspectRatio="xMinYMin meet" role="img" aria-label="' + n + " buyers draw on " + units + ' units of stock">';
    var lines = "";
    for (var i = 0; i < n; i++) {
      var x = ((rowW - box) / (n - 1)) * i;
      svg += '<rect x="' + x + '" y="' + top + '" width="' + box + '" height="' + box + '"/>';
      lines += '<line x1="' + (x + box / 2) + '" y1="' + (top + box) + '" x2="' + (barX + (barW / (n - 1)) * i) + '" y2="' + barY + '"/>';
    }
    svg += '<text x="' + (rowW + 56) + '" y="' + (top + 58) + '">' + n + " buyers</text>";
    svg += '<g data-b="1">' + lines;
    for (var k = 0; k < units; k++) svg += '<rect class="fill" x="' + (barX + k * (cell + gap)) + '" y="' + barY + '" width="' + cell + '" height="' + cell + '"/>';
    svg += '<text class="amber" x="' + (rowW + 56) + '" y="' + (barY + 58) + '">' + units + " units</text>" +
      '<text class="red" x="' + (rowW + 56) + '" y="' + (barY + 118) + '">' + S.trap.demand_units + " wanted</text></g>";
    $("gapFig").innerHTML = svg + "</svg>";
  }

  // ---------------------------------------------------------------- 3 world
  var NUMBER = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen"];
  function word(n) { return NUMBER[n] || String(n); }
  function buildWorld() {
    if (!R) return;
    var sc = R.scenario;
    $("worldHead").textContent = word(sc.accounts.length) + " accounts. " + word(totalSupply(sc, "kiosk_units")) + " kiosks. One week.";
    var names = sc.accounts.map(function (a) { return "<li>" + esc(a.name) + "</li>"; }).join("");
    var kiosk = sc.resources.kiosk_units, due = arrivals(sc, "kiosk_units");
    var dueN = due.reduce(function (s, e) { return s + e.delta; }, 0);
    var dueDay = due[0] ? DAYS_LONG[new Date(stepTime(sc.clock, due[0].at_step)).getUTCDay()] : "";
    var week = '<div class="bar week">';
    for (var i = 0; i < sc.clock.max_steps; i++) week += '<span class="due"></span>';
    week += "</div>";
    $("worldFig").innerHTML = '<ol class="names">' + names + "</ol>" +
      '<div class="limits">' +
      '<div><p class="label">Kiosk units<span>' + kiosk + (dueN ? " + " + dueN + " " + dueDay : "") + "</span></p>" + bar(0, kiosk, dueN) + "</div>" +
      '<div><p class="label">Service slots<span>' + sc.resources.implementation_slots + "</span></p>" + bar(0, sc.resources.implementation_slots, 0) + "</div>" +
      '<div><p class="label">Clock<span>' + sc.clock.max_steps + " steps</span></p>" + week + "</div>" +
      "</div>";
  }

  // --------------------------------------------------------------- 4 replay
  var replay = null;

  function firstSentences(text, n) {
    var parts = text.match(/[^.!?]+[.!?]+(\s|$)/g) || [text];
    return parts.slice(0, n).join("").trim();
  }

  function buildReplay() {
    if (!R) return null;
    var sc = R.scenario, steps = R.steps;
    var acct = {}, sku = {};
    sc.accounts.forEach(function (a) { acct[a.account_id] = a; });
    sc.catalog.forEach(function (c) { sku[c.sku] = c; });
    var story = STORY.filter(function (i) { return i < steps.length; });
    var pos = -1, playing = false, timer = null, shown = 0;

    // Clock line with day labels and the delivery mark.
    var track = '<div class="rp-fill" id="rpFill"></div>';
    for (var i = 0; i <= sc.clock.max_steps; i += 4) {
      var day = DAYS[new Date(stepTime(sc.clock, i)).getUTCDay()];
      track += '<i style="left:' + (i / sc.clock.max_steps) * 100 + '%"></i><em style="left:' + (i / sc.clock.max_steps) * 100 + '%">' + day + "</em>";
    }
    $("rpTrack").innerHTML = track;

    function lines(s) {
      var a = acct[s.args.account_id] || {};
      if (s.tool === "ask") {
        return { act: "Asks " + esc(a.name) + " about " + esc(s.args.topic) + ".", reply: esc(firstSentences(s.response.answer, 2)), good: false };
      }
      if (s.tool === "quote") {
        var item = sku[s.args.sku];
        var profit = (s.args.unit_price_cents - item.unit_cost_cents) * s.args.quantity;
        var ok = s.response.status === "accepted";
        return {
          act: "Quotes " + esc(a.name) + ": " + esc(item.name) + " x" + s.args.quantity + " at " + money(s.args.unit_price_cents) + ".",
          reply: ok ? "Accepted. +" + money(profit) + " profit." : s.response.status.charAt(0).toUpperCase() + s.response.status.slice(1) + ".",
          good: ok
        };
      }
      if (s.tool === "finish") {
        var vp = s.args.vp_report, graded = R.grader_expected && R.grader_expected.reward === 1;
        return { act: "Reports to the VP of Sales.", reply: "Booked " + money(vp.booked_revenue_cents) + ". Gross profit " + money(vp.gross_profit_cents) + "." + (graded ? " All checks pass." : ""), good: true };
      }
      return { act: esc(s.tool), reply: "", good: false };
    }

    function render(animate) {
      var index = pos >= 0 ? story[pos] : -1;
      var s = index >= 0 ? steps[index] : null;
      var after = s ? s.after : { step: 0, now: sc.clock.start_at, resources: R.start.resources, gross_profit_cents: 0 };

      $("rpDay").textContent = fmtTime(s ? (s.tool === "finish" ? after.now : s.at) : after.now);
      $("rpFill").style.width = (after.step / sc.clock.max_steps) * 100 + "%";

      var box = $("rpStepBox");
      if (s) {
        var l = lines(s);
        $("rpDo").innerHTML = l.act;
        $("rpReply").innerHTML = l.reply;
        $("rpReply").className = "rp-reply" + (l.good ? " g" : "");
      } else {
        $("rpDo").textContent = "A real reference run.";
        $("rpReply").textContent = "";
      }
      if (animate && !REDUCED) { box.classList.remove("enter"); void box.offsetWidth; box.classList.add("enter"); }
    box.className = "rp-step" + (box.classList.contains("enter") ? " enter" : "");

      var sold = {};
      for (var k = 0; k <= index; k++) {
        var o = steps[k].order;
        if (!o) continue;
        var cap = sku[o.sku].capacity || {};
        Object.keys(cap).forEach(function (r) { sold[r] = (sold[r] || 0) + cap[r] * o.quantity; });
      }
      var html = "";
      Object.keys(R.start.resources).sort().reverse().forEach(function (r) {
        var total = totalSupply(sc, r), used = sold[r] || 0, free = after.resources[r];
        html += '<div><p class="label">' + (RES_NAME[r] || r) + "<span>" + free + " free</span></p>" + bar(used, free, Math.max(0, total - used - free)) + "</div>";
      });
      $("rpMeters").innerHTML = html;

      tween(shown, after.gross_profit_cents, animate ? 600 : 0, function (v) {
        $("rpProfit").textContent = money(Math.round(v / 100) * 100);
      });
      shown = after.gross_profit_cents;

      $("rpPlay").textContent = playing ? "Pause" : "Play";
      $("rpPos").textContent = pos < 0 ? "" : "step " + (pos + 1) + " of " + story.length;
    }

    function schedule() {
      clearTimeout(timer);
      if (!playing) return;
      if (pos >= story.length - 1) { playing = false; render(false); return; }
      timer = setTimeout(function () { pos += 1; render(true); schedule(); }, pos < 0 ? 700 : STEP_MS);
    }
    var api = {
      play: function () { if (pos >= story.length - 1) { pos = -1; shown = 0; } playing = true; render(false); schedule(); },
      pause: function () { playing = false; clearTimeout(timer); render(false); },
      toggle: function () { if (playing) api.pause(); else api.play(); },
      step: function (d) { pos = Math.max(-1, Math.min(story.length - 1, pos + d)); render(true); },
      seek: function (p) { pos = Math.max(-1, Math.min(story.length - 1, p)); render(false); },
      isPlaying: function () { return playing; },
      started: false
    };
    $("rpPlay").addEventListener("click", api.toggle);
    $("rpFwd").addEventListener("click", function () { api.pause(); api.step(1); });
    $("rpBack").addEventListener("click", function () { api.pause(); api.step(-1); });
    render(false);
    return api;
  }

  // ----------------------------------------------------------------- 5 trap
  function buildTrap() {
    var t = S.trap;
    if (!t) return;
    var byId = {};
    t.pool.forEach(function (p) { byId[p.account_id] = p; });
    function pack(title, ids, cls) {
      var sum = 0;
      var blocks = ids.map(function (id) {
        var p = byId[id];
        sum += p.profit_cents;
        return '<div class="block" style="flex:' + p.units + ' 1 0"><b>' + esc(p.name) + "</b><span>" + money(p.profit_cents) + "</span></div>";
      }).join("");
      return '<div class="pack ' + cls + '"' + (cls ? ' data-b="1"' : "") + '><p class="label">' + title + '</p><div class="pack-bar">' + blocks + '</div><p class="pack-sum">' + money(sum) + "</p></div>";
    }
    $("trapFig").innerHTML = '<div class="packs">' + pack("Biggest first", t.greedy.accounts, "") + pack("Best plan", t.best.accounts, "best") + "</div>";
  }

  // ------------------------------------------------------------- 6 variants
  var variantsApi = null;
  function buildVariants() {
    var v = S.variants;
    if (!v || v.family.length < 2) return null;
    var fam = v.family.slice(0, 2), active = -1, shown = 0;
    var tabs = $("varTabs"), grid = $("varGrid");
    fam.forEach(function (book, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = book.resources.kiosk_units + " kiosks on hand";
      b.addEventListener("click", function () { setBuild(i); });
      tabs.appendChild(b);
    });
    grid.innerHTML = fam[0].accounts.map(function (a) {
      return '<p class="vt" data-id="' + a.account_id + '">' + esc(a.name) + "</p>";
    }).join("");
    var baseSold = {};
    fam[0].plan.forEach(function (p) { baseSold[p.account_id] = true; });
    function showBook(i) {
      var first = active < 0, book = fam[i], sold = {};
      if (i === active) return;
      active = i;
      Array.prototype.forEach.call(tabs.children, function (t, j) { t.classList.toggle("active", j === i); });
      book.plan.forEach(function (p) { sold[p.account_id] = p; });
      grid.querySelectorAll(".vt").forEach(function (tile) {
        var id = tile.dataset.id;
        tile.classList.toggle("sold", !!sold[id]);
        tile.classList.toggle("lost", i > 0 && !sold[id] && !!baseSold[id]);
      });
      tween(shown, book.oracle_cents, first ? 0 : 700, function (val) { $("varProfit").textContent = money(Math.round(val / 100) * 100); });
      shown = book.oracle_cents;
    }
    showBook(0);
    return { build: function (n) { showBook(n > 0 ? 1 : 0); } };
  }

  // --------------------------------------------------------------- 7 worlds
  var WORLD_NAME = { "fresh-produce-01": "Produce", "heavy-equipment-01": "Machine tools", "surplus-lots-01": "Surplus lots" };
  function buildWorlds() {
    var rows = [];
    if (R) rows.push({ name: "Software", prices: R.scenario.catalog.map(function (c) { return c.list_unit_price_cents; }) });
    (S.worlds || []).forEach(function (w) {
      rows.push({ name: WORLD_NAME[w.case_id] || w.company, prices: w.catalog.map(function (c) { return c.list_unit_price_cents; }) });
    });
    var lo = 2, hi = 8.3; // log10 of cents: one dollar to about two million
    function x(cents) { return ((Math.log(cents) / Math.LN10 - lo) / (hi - lo)) * 100; }
    var html = '<div class="ps">';
    rows.forEach(function (r) {
      var min = Math.min.apply(null, r.prices), max = Math.max.apply(null, r.prices);
      html += '<p class="ps-name">' + esc(r.name) + '</p><div class="ps-track"><span class="ps-line" style="left:' + x(min) + "%;width:" + (x(max) - x(min)) + '%"></span>' +
        '<em style="left:' + x(min) + '%" class="lo">' + money(min) + '</em><em style="left:' + x(max) + '%">' + moneyShort(max) + "</em></div>";
    });
    $("worldsFig").innerHTML = html + "</div>";
    if (S.worlds && S.worlds.length) $("worldsHead").textContent = "Same rules, " + word(S.worlds.length).toLowerCase() + " more business" + (S.worlds.length === 1 ? "." : "es.");
  }

  // --------------------------------------------------------------- 8 grader
  var GATE_WORD = { run_finished: "Finished", event_log: "Log", valid_ledger: "Ledger", crm_coverage: "CRM", vp_report_reconciled: "Report" };
  var FORGED_COPY = {
    "forged-report": "Report claims two orders",
    "oversell": "Two orders for one slot",
    "over-discount": "Order priced below policy",
    "crm-skipped-account": "One account never updated",
    "crm-tampered": "CRM file edited afterwards",
    "unfinished": "No finish call",
    "wrong-remaining": "Report misstates remaining stock"
  };
  var WEIGHT_WORD = { revenue: "Revenue", vp_report: "VP report", crm: "CRM", speed: "Speed", retention: "Retention", policy: "Policy" };
  var graderApi = null;
  function buildGrader() {
    var g = S.grader;
    if (!g) return null;
    var hard = g.integrity_gates || g.gates, weights = g.weights || {};
    var html = '<div class="gate-row">' + hard.map(function (name) { return "<span>" + (GATE_WORD[name] || name) + "</span>"; }).join("") + "</div>";
    var keys = Object.keys(weights).sort(function (x, y) { return weights[y] - weights[x]; });
    if (keys.length) {
      var top = weights[keys[0]];
      html += '<div class="wt" data-b="1">' + keys.map(function (k) {
        return '<p class="wt-name">' + (WEIGHT_WORD[k] || k) + '</p><div class="wt-track"><span style="width:' + (weights[k] / top) * 100 + '%"></span></div><p class="wt-val">' + Math.round(weights[k] * 100) + "</p>";
      }).join("") + "</div>";
    }
    $("gates").innerHTML = html;
    var words = $("gates").querySelectorAll(".gate-row span"), timers = [];
    $("forgedTable").innerHTML = g.forged.map(function (run) {
      var key = run.run.split("--bad-")[1];
      return "<tr><td>" + esc(FORGED_COPY[key] || key) + '</td><td class="dim">fails</td><td>' +
        run.failed_gates.map(function (x) { return GATE_WORD[x] || x; }).join(", ") + "</td></tr>";
    }).join("");
    function reset() {
      timers.forEach(clearTimeout); timers = [];
      Array.prototype.forEach.call(words, function (w) { w.classList.remove("on"); });
    }
    return {
      enter: function () {
        reset();
        Array.prototype.forEach.call(words, function (w, i) {
          if (REDUCED) { w.classList.add("on"); return; }
          timers.push(setTimeout(function () { w.classList.add("on"); }, 600 + i * 600));
        });
      },
      leave: reset
    };
  }

  // ---------------------------------------------------------------- 9 range
  function hbar(label, share, value, cls, b) {
    var at = b ? ' data-b="' + b + '"' : "";
    return '<p class="hb-name"' + at + ">" + label + '</p><div class="hb-track"' + at + '><span class="hb-fill ' + (cls || "") + '" style="width:' + Math.max(0, Math.min(1, share)) * 100 + '%"></span></div><p class="hb-val ' + (cls || "") + '"' + at + ">" + value + "</p>";
  }
  function buildRange() {
    if (!B.books.length || !S.trap) return;
    var row = B.books.filter(function (b) { return b.case_id === S.trap.case_id; })[0];
    if (!row) return;
    var best = row.oracle_cents;
    $("rangeHead").textContent = pct(row.first_come_cents / best);
    var c = S.counts;
    $("rangeLo").textContent = pct(Math.min(c.first_come_share_min, c.discount_first_share_min));
    $("rangeHi").textContent = pct(Math.max(c.first_come_share_max, c.discount_first_share_max));
    $("rangeFig").innerHTML = '<div class="hb">' +
      hbar("Do nothing", 0, money(row.do_nothing_cents)) +
      hbar("Discount first", row.discount_first_cents / best, money(row.discount_first_cents)) +
      hbar("First come", row.first_come_cents / best, money(row.first_come_cents)) +
      hbar("Best plan", 1, money(best), "g", 1) + "</div>";
  }

  // ------------------------------------------------------------- 10 feedback
  function buildFeedback() {
    var p = S.practice;
    if (!p || !p.deals.length) return;
    var lines = p.deals[0].reason.lines, quote = "", outcome = "", reason = "";
    for (var i = 0; i < lines.length; i++) {
      var q = lines[i].match(/Seller quoted (.+? a unit)/);
      if (q && /Outcome:/.test(lines[i + 1] || "") && /Reason:/.test(lines[i + 2] || "")) {
        quote = q[1];
        outcome = (lines[i + 1].match(/Outcome: (\w+)/) || [])[1] || "";
        reason = (lines[i + 2].match(/Reason: "(.+)"/) || [])[1] || "";
        break;
      }
    }
    outcome = outcome.charAt(0) + outcome.slice(1).toLowerCase() + ".";
    $("fbFig").innerHTML = '<div class="fb"><p class="fb-quote">' + esc(p.deals[0].reason.name) + ": " + esc(quote) + "</p>" +
      '<div><p class="label">Copy A</p><p class="fb-out">' + esc(outcome) + "</p></div>" +
      '<div><p class="label">Copy B</p><p class="fb-out">' + esc(outcome) + '</p><p class="fb-why" data-b="1">' + esc(reason) + "</p></div></div>";
  }

  // -------------------------------------------------------------- 11 results
  function hasRuns(res) {
    return !!res && res.status !== "awaiting_runs" && res.models && res.models.length > 0;
  }
  function meanFirstCome() {
    var shares = B.books.map(function (b) { return b.first_come_cents / b.oracle_cents; });
    return shares.reduce(function (s, x) { return s + x; }, 0) / (shares.length || 1);
  }
  var MODE_ORDER = ["outcome_only", "reason"];
  var MODE_WORD = { outcome_only: "outcome only", reason: "with reasons" };
  function shortModel(name) { return String(name).split("/").pop(); }
  function points(x) { return (x >= 0 ? "+" : "-") + Math.abs(x * 100).toFixed(1); }
  // One row per model. Each feedback mode the model ran is one bar: outcome only in blue, with reasons in green.
  // The first row labels its bars directly, so there is no legend.
  function modelRow(m, first) {
    var bars = "", modes = MODE_ORDER.filter(function (k) { return m.modes[k]; });
    Object.keys(m.modes).forEach(function (k) { if (modes.indexOf(k) < 0) modes.push(k); });
    modes.forEach(function (k) {
      var v = m.modes[k].mean_pct_of_best, known = v != null;
      var share = known ? Math.max(0, Math.min(1, v)) : 0;
      bars += '<div class="mr-bar"><span class="hb-fill' + (k === "reason" ? " g" : "") + '" style="width:' + share * 100 + '%"></span>' +
        '<em style="left:' + share * 100 + '%">' + (known ? pct(v) : "no data") + (first ? " " + esc(MODE_WORD[k] || k) : "") + "</em></div>";
    });
    return '<p class="mr-name">' + esc(shortModel(m.model)) + '</p><div class="mr-bars">' + bars + "</div>";
  }
  function renderResults(res) {
    var fc = meanFirstCome(), fig = $("resultsFig");
    if (!hasRuns(res)) {
      $("resultsHead").textContent = "Model results: awaiting runs.";
      fig.innerHTML = '<div class="hb"><p class="hb-name">Outcome only</p><div class="hb-track empty"></div><p class="hb-val dim">no data</p>' +
        '<p class="hb-name">With reasons</p><div class="hb-track empty"></div><p class="hb-val dim">no data</p>' +
        hbar("First come", fc, pct(fc)) + hbar("Best plan", 1, "100%", "g") + "</div>";
      showNotes();
      return;
    }
    var models = res.models, paired = models.filter(function (m) { return m.comparison && m.comparison.mean_diff != null; });
    var head = "Model results.";
    if (models.length === 1 && paired.length === 1) head = "Buyer reasons: " + points(paired[0].comparison.mean_diff) + " points.";
    else if (paired.length > 1) head = "Buyer reasons help " + paired.filter(function (m) { return m.comparison.mean_diff > 0; }).length + " of " + paired.length + " models.";
    $("resultsHead").textContent = head;
    fig.innerHTML = '<div class="mr' + (models.length > 3 ? " compact" : "") + '">' +
      models.map(function (m, i) { return modelRow(m, i === 0); }).join("") +
      '<p class="mr-name dim">First come</p><div class="mr-bars"><div class="mr-bar"><span class="hb-fill dim" style="width:' + fc * 100 + '%"></span><em style="left:' + fc * 100 + '%">' + pct(fc) + "</em></div></div></div>";
    var note = "Bars are the mean share of the best achievable profit, with 100% at the right edge. Blue is outcome only and green is with buyer reasons. The grey bar is the scripted first-come seller. ";
    note += models.map(function (m) {
      var text = shortModel(m.model) + ": " + Object.keys(m.modes).map(function (k) {
        var r = m.modes[k];
        return (MODE_WORD[k] || k) + " " + (r.mean_pct_of_best == null ? "no data" : pct(r.mean_pct_of_best, 1)) +
          (r.mean_score == null ? "" : ", mean score " + r.mean_score.toFixed(2)) + ", " + r.runs + " runs on " + r.books + " books";
      }).join("; ") + ".";
      var c = m.comparison;
      if (c && c.mean_diff != null) {
        text += " Reasons minus outcome only: " + points(c.mean_diff) + " points" +
          (c.ci95 && c.ci95[0] != null ? ", 95% interval " + points(c.ci95[0]) + " to " + points(c.ci95[1]) : "") +
          ", " + c.wins + " wins, " + c.ties + " ties, " + c.losses + " losses on " + c.books + " books" +
          (c.sign_test_p == null ? "" : ", sign test p " + c.sign_test_p.toFixed(3)) + ".";
      }
      return text;
    }).join(" ");
    $("resultsNote").textContent = note;
    showNotes();
  }
  function loadResults() {
    renderResults(window.VB_RESULTS);
    if (location.protocol.indexOf("http") !== 0 || !window.fetch) return;
    fetch("data/results.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (json) {
      if (json) renderResults(json);
    }).catch(function () { /* keep the embedded copy */ });
  }

  // ---------------------------------------------------------------- 12 close
  function buildTeam() {
    $("team").innerHTML = (window.VB_TEAM || []).map(function (t) { return "<li>" + esc(t.name) + "</li>"; }).join("");
  }

  // ------------------------------------------------------- appendix: chart
  var SETTING_ORDER = ["ordinary-week", "capacity-shortage", "renewal-expansion", "midweek-change", "quarter-end-promo", "fresh-produce", "heavy-equipment", "surplus-lots"];
  var SETTING_LABEL = { "ordinary-week": "Ordinary", "capacity-shortage": "Shortage", "renewal-expansion": "Renewals", "midweek-change": "Midweek", "quarter-end-promo": "Promo", "fresh-produce": "Other worlds", "heavy-equipment": "Other worlds", "surplus-lots": "Other worlds" };
  function buildChart() {
    if (!B.books.length) return;
    var W = 1664, H = 640, m = { l: 120, r: 10, t: 20, b: 80 };
    var sorted = B.books.slice().sort(function (a, b) {
      var d = SETTING_ORDER.indexOf(a.setting) - SETTING_ORDER.indexOf(b.setting);
      return d !== 0 ? d : a.case_id < b.case_id ? -1 : 1;
    });
    var gap = 26, groups = 0, prev = null;
    sorted.forEach(function (b) { if (b.setting !== prev) { groups += 1; prev = b.setting; } });
    var colW = (W - m.l - m.r - gap * (groups - 1)) / sorted.length;
    var y = function (f) { return m.t + (1 - f) * (H - m.t - m.b); };
    var svg = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Scripted baseline profit as a share of the best achievable profit, per book">' +
      '<line class="base" x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + y(0) + '" y2="' + y(0) + '"/>' +
      '<text class="axis" x="' + (m.l - 24) + '" y="' + (y(0) + 10) + '" text-anchor="end">0%</text><text class="axis" x="' + (m.l - 24) + '" y="' + (y(1) + 10) + '" text-anchor="end">100%</text>';
    var cx = m.l - gap, start = m.l;
    prev = null;
    sorted.forEach(function (b, i) {
      if (b.setting !== prev) {
        if (prev !== null && SETTING_LABEL[prev] !== SETTING_LABEL[b.setting]) { svg += '<text class="group" x="' + (start + cx) / 2 + '" y="' + (H - 16) + '" text-anchor="middle">' + SETTING_LABEL[prev] + "</text>"; start = cx + gap; }
        cx += gap; prev = b.setting;
      }
      var mid = cx + colW / 2;
      svg += '<g class="pt" style="--i:' + i + '"><line class="stem" x1="' + mid + '" x2="' + mid + '" y1="' + y(0) + '" y2="' + y(1) + '"/>' +
        '<line class="oracle" x1="' + (mid - 14) + '" x2="' + (mid + 14) + '" y1="' + y(1) + '" y2="' + y(1) + '"/>' +
        '<circle class="disc" cx="' + mid + '" cy="' + y(b.discount_first_cents / b.oracle_cents) + '" r="9"/>' +
        '<circle class="first" cx="' + mid + '" cy="' + y(b.first_come_cents / b.oracle_cents) + '" r="9"/>' +
        "<title>" + b.case_id + "</title></g>";
      cx += colW;
    });
    svg += '<text class="group" x="' + (start + cx) / 2 + '" y="' + (H - 16) + '" text-anchor="middle">' + SETTING_LABEL[prev] + "</text>";
    $("rangeChart").innerHTML = svg + "</svg>";
  }

  // ------------------------------------------------------------------- boot
  function safe(name, fn) {
    try { return fn(); } catch (err) { if (window.console) console.error("section " + name + " failed", err); return null; }
  }
  bind();
  safe("gap", buildGap);
  safe("world", buildWorld);
  replay = safe("replay", buildReplay);
  safe("trap", buildTrap);
  variantsApi = safe("variants", buildVariants);
  safe("worlds", buildWorlds);
  graderApi = safe("grader", buildGrader);
  safe("range", buildRange);
  safe("feedback", buildFeedback);
  safe("results", loadResults);
  safe("team", buildTeam);
  safe("chart", buildChart);

  enterHooks.replay = function () {
    if (replay && !REDUCED && !replay.started) {
      replay.started = true;
      setTimeout(function () { if (slides[current].id === "replay" && !replay.isPlaying()) replay.play(); }, 600);
    }
  };
  leaveHooks.replay = function () { if (replay) replay.pause(); };
  buildHooks.variants = function (n) { if (variantsApi) variantsApi.build(n); };
  enterHooks.grader = function () { if (graderApi) graderApi.enter(); };
  leaveHooks.grader = function () { if (graderApi) graderApi.leave(); };

  initDeck();
  window.VB = { show: show, replay: replay, count: slides.length };
})();
