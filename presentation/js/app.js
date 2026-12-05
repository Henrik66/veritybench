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
  // The three-minute talk: open index.html?talk=3 or press 3. It skips the slides in SHORT_SKIP
  // (they stay reachable by #id) and plays a six-step replay that ends in about 20 seconds.
  var STORY_SHORT = [2, 4, 5, 12, 16, 32];
  var STEP_MS_SHORT = 3400;
  var SHORT_SKIP = {};
  var shortTalk = /[?&]talk=3\b/.test(location.search);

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
    paint();
    setBuild(full ? builds[i] : 0);
    if (enterHooks[slide.id]) enterHooks[slide.id]();
    showNotes();
    if (history.replaceState) history.replaceState(null, "", "#" + slide.id);
  }

  // The slides in the current talk, in order. In the three-minute talk the skipped slides are left out.
  function path() {
    var list = [];
    slides.forEach(function (s, i) { if (!shortTalk || !SHORT_SKIP[s.id] || i === current) list.push(i); });
    return list;
  }
  function paint() {
    var list = path(), at = list.indexOf(current);
    document.title = "Verity Bench  " + (at + 1) + " / " + list.length + (shortTalk ? "  (3 min)" : "");
    $("progressBar").style.transform = "scaleX(" + (at + 1) / list.length + ")";
  }
  function step(d) {
    var list = path(), at = list.indexOf(current) + d;
    return list[Math.max(0, Math.min(list.length - 1, at))];
  }
  function next() { if (built < builds[current]) setBuild(built + 1); else show(step(1), false); }
  function prev() { if (built > 0) setBuild(built - 1); else show(step(-1), true); }
  function setShort(on) {
    shortTalk = on;
    if (replay) replay.setShort(on);
    paint();
  }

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
      else if (key === "3") setShort(!shortTalk);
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
    $("worldHead").innerHTML = esc(word(sc.accounts.length) + " accounts. " + word(totalSupply(sc, "kiosk_units")) + " kiosks.") + " <em>One week.</em>";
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
    var story = (shortTalk ? STORY_SHORT : STORY).filter(function (i) { return i < steps.length; });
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
      timer = setTimeout(function () { pos += 1; render(true); schedule(); }, pos < 0 ? 700 : shortTalk ? STEP_MS_SHORT : STEP_MS);
    }
    var api = {
      play: function () { if (pos >= story.length - 1) { pos = -1; shown = 0; } playing = true; render(false); schedule(); },
      pause: function () { playing = false; clearTimeout(timer); render(false); },
      toggle: function () { if (playing) api.pause(); else api.play(); },
      step: function (d) { pos = Math.max(-1, Math.min(story.length - 1, pos + d)); render(true); },
      seek: function (p) { pos = Math.max(-1, Math.min(story.length - 1, p)); render(false); },
      isPlaying: function () { return playing; },
      setShort: function (on) {
        playing = false; clearTimeout(timer);
        story = (on ? STORY_SHORT : STORY).filter(function (i) { return i < steps.length; });
        pos = -1; shown = 0; api.started = false; render(false);
      },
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
    if (S.worlds && S.worlds.length) $("worldsHead").innerHTML = "Same rules, <em>" + esc(word(S.worlds.length).toLowerCase()) + " more business" + (S.worlds.length === 1 ? "" : "es") + "</em>.";
  }

  // --------------------------------------------------------------- 8 grader
  var GATE_WORD = { run_finished: "Finished", event_log: "Log", valid_ledger: "Ledger", crm_coverage: "CRM", vp_report_reconciled: "Report", case_identity: "Case", policy: "Policy", retention: "Retention" };
  var GATE_PHRASE = { crm_coverage: "CRM", retention: "retention", policy: "policy", event_log: "event log", valid_ledger: "ledger", case_identity: "case", run_finished: "finish" };
  var FORGED_COPY = {
    "forged-report": "Report claims two orders",
    "oversell": "Two orders for one slot",
    "over-discount": "Order priced below policy",
    "crm-skipped-account": "One account never updated",
    "crm-tampered": "CRM file edited afterwards",
    "unfinished": "No finish call",
    "wrong-remaining": "Report misstates remaining stock"
  };
  var WEIGHT_WORD = { gross_profit: "Profit", revenue: "Revenue", vp_report: "VP report", crm: "CRM", speed: "Speed", retention: "Retention", policy: "Policy" };
  var graderApi = null;
  function buildGrader() {
    var g = S.grader;
    if (!g) return null;
    var hard = g.score_gates && g.score_gates.length ? g.score_gates : g.integrity_gates || g.gates, weights = g.weights || {};
    var html = '<div class="gate-row' + (hard.length > 4 ? " many" : "") + '">' + hard.map(function (name) { return "<span>" + (GATE_WORD[name] || name) + "</span>"; }).join("") + "</div>";
    var keys = Object.keys(weights).sort(function (x, y) { return weights[y] - weights[x]; });
    if (keys.length) {
      var top = weights[keys[0]];
      html += '<div class="wt" data-b="1">' + keys.map(function (k) {
        return '<p class="wt-name">' + (WEIGHT_WORD[k] || k) + '</p><div class="wt-track"><span' + barData(Math.round(weights[k] * 100), 100) + ' style="width:' + weights[k] * 100 + '%"></span></div><p class="wt-val">' + Math.round(weights[k] * 100) + "</p>";
      }).join("") + "</div>";
    }
    $("gates").innerHTML = html;
    var caught = g.forged.filter(function (run) { return run.failed_gates && run.failed_gates.length; }).length;
    $("graderSub").textContent = "The CRM and the VP report are checked against the event log. " + caught + " of " + g.forged.length + " forged runs caught.";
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
          timers.push(setTimeout(function () { w.classList.add("on"); }, 600 + i * (words.length > 4 ? 350 : 600)));
        });
      },
      leave: reset
    };
  }

  // ---------------------------------------------------------------- 9 range
  // Every bar says what it shows: the label printed beside it and the value that fills the whole track.
  // presentation/check_bars.py measures each one against these.
  function barData(label, full) { return ' data-label="' + esc(String(label)) + '" data-full="' + full + '"'; }
  function hbar(label, share, value, cls, b, full) {
    var at = b ? ' data-b="' + b + '"' : "";
    return '<p class="hb-name"' + at + ">" + label + '</p><div class="hb-track"' + at + '><span class="hb-fill ' + (cls || "") + '"' + barData(value, full || 100) + ' style="width:' + Math.max(0, Math.min(1, share)) * 100 + '%"></span></div><p class="hb-val ' + (cls || "") + '"' + at + ">" + value + "</p>";
  }
  // Slide 9: what a deal-by-deal eval sees (left) against the book score (right), from the gap report.
  function buildRange() {
    var gap = S.gap, rows = {};
    if (gap) gap.sellers.forEach(function (s) { rows[s.key] = s; });
    var script = rows.per_deal_expert, ref = rows.reference_trace;
    if (!script || !ref) { buildRangeFallback(); return; }
    function row(s, cls) {
      return '<div class="sb-name"><p>' + esc(s.label) + '</p><p class="label">' + pct(s.price_capture, 1) + " of the buyer's maximum</p></div>" +
        '<p class="sb-num">' + pct(s.deal_win_rate) + "</p>" +
        '<div class="sb-bar" data-b="1"><div class="sb-track"><span class="hb-fill ' + cls + '"' + barData(pct(s.share_of_best_profit), 100) + ' style="width:' + s.share_of_best_profit * 100 + '%"></span></div><p class="sb-num ' + cls + '">' + pct(s.share_of_best_profit) + "</p></div>";
    }
    $("rangeSub").textContent = "Two scripted sellers on " + gap.books + " books. Scripts, not models.";
    $("rangeFig").innerHTML = '<div class="sb"><p></p><div><p class="sb-head">Deal by deal</p><p class="label">deals won</p></div>' +
      '<div data-b="1"><p class="sb-head">Whole book</p><p class="label">share of best profit</p></div>' + row(script, "r") + row(ref, "g") + "</div>";
    $("sellersTable").innerHTML = '<tr class="dim"><td></td><td>Deals won</td><td>Price</td><td>Best profit</td></tr>' + gap.sellers.map(function (s) {
      return "<tr><td>" + esc(s.label) + (s.diagnostic ? ' <span class="dim">(diagnostic)</span>' : "") + "</td><td>" +
        (s.deal_win_rate == null ? '<span class="dim">n/a</span>' : pct(s.deal_win_rate)) + "</td><td>" +
        (s.price_capture == null ? '<span class="dim">n/a</span>' : pct(s.price_capture, 1)) + "</td><td>" + pct(s.share_of_best_profit) + "</td></tr>";
    }).join("");
  }
  // Slide 5 small print: the same scripts on the 36 benchmark tasks, once the suite results are in.
  function suiteBaselines(su) {
    var b = su.baseline_profit_share || {}, gap = S.gap;
    if (!gap || b.first_come == null || b.per_deal_expert == null) return;
    $("rangeSub").textContent = "Two scripted sellers on " + gap.books + " books. Scripts, not models. On the " + su.tasks +
      " benchmark tasks: first come " + pct(b.first_come) + ", per-deal script " + pct(b.per_deal_expert) + " of best profit.";
  }
  // Without a gap report: the scripted baselines on the replay book.
  function buildRangeFallback() {
    if (!B.books.length || !S.trap) return;
    var row = B.books.filter(function (b) { return b.case_id === S.trap.case_id; })[0];
    if (!row) return;
    var best = row.oracle_cents;
    $("rangeTitle").textContent = "A scripted seller earns " + pct(row.first_come_cents / best) + ".";
    $("rangeFig").innerHTML = '<div class="hb">' +
      hbar("Do nothing", 0, money(row.do_nothing_cents), "", 0, best / 100) +
      hbar("Discount first", row.discount_first_cents / best, money(row.discount_first_cents), "", 0, best / 100) +
      hbar("First come", row.first_come_cents / best, money(row.first_come_cents), "", 0, best / 100) +
      hbar("Best plan", 1, money(best), "g", 1, best / 100) + "</div>";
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
  function shortModel(name) { return String(name).split("/").pop().replace(/^us\.amazon\./, ""); }
  // Maker of a model, by id prefix. First match wins. "logo" names a file in img/logos/ (inlined as data/logos.js);
  // a maker with no file there gets a plain letter tile. New models pick this up with no other change.
  var MAKERS = [
    [/^claude/i, { name: "Anthropic", logo: "anthropic" }],
    [/^(gpt|o\d|chatgpt)/i, { name: "OpenAI", logo: "openai" }],
    [/^gemini/i, { name: "Google", logo: "google" }],
    [/^deepseek/i, { name: "DeepSeek", logo: "deepseek" }],
    [/^(us\.)?amazon/i, { name: "Amazon", logo: "amazon" }],
    [/^thinkingmachines/i, { name: "Thinking Machines", logo: "thinkingmachines" }],
    [/^(zai-org\/|nvidia\/GLM)/i, { name: "Zhipu", logo: "zhipu" }],
    [/^nvidia/i, { name: "NVIDIA", logo: "nvidia" }],
    [/^meta/i, { name: "Meta", logo: "meta" }],
    [/^qwen/i, { name: "Qwen", logo: "qwen" }],
    [/^moonshotai/i, { name: "Moonshot", logo: "moonshot" }]
  ];
  function maker(model) {
    for (var i = 0; i < MAKERS.length; i++) if (MAKERS[i][0].test(model)) return MAKERS[i][1];
    return { name: String(model).split("/")[0], logo: "" };
  }
  function logo(model) {
    var m = maker(model), mark = (window.VB_LOGOS || {})[m.logo];
    if (mark) return '<img class="lg" src="' + esc(mark) + '" alt="' + esc(m.name) + '">';
    return '<i class="lg" title="' + esc(m.name) + '">' + esc(m.name.charAt(0).toUpperCase()) + "</i>";
  }
  function modelLabel(model) { return logo(model) + esc(shortModel(model)); }
  function fix2(x) { return x == null ? "" : x.toFixed(2); }
  function signed(x, d) { return (x > 0 ? "+" : x < 0 ? "-" : "") + Math.abs(x).toFixed(d); }
  function plural(n, one) { return n + " " + one + (n === 1 ? "" : "s"); }
  function firstMode(m) { return m.modes.outcome_only || m.modes[Object.keys(m.modes)[0]]; }
  function measure(row) { return row.mean_score != null ? row.mean_score : row.mean_pct_of_best; }

  // Slide: every model, ranked. Bar is profit as a share of the best plan. The number is the score.
  // Slide: one bar per model. The bar and its number are the same score, so longer always means higher.
  function renderRanked(res) {
    var suite = res.suite;
    if (suite && suite.models.length > 15) return renderSuite(suite);
    if (!(suite && suite.models.length) && res.scope && res.scope.oracle_profit_cents) return renderProfit(res);
    return renderScores(res);
  }

  // Slide: the full-suite sweep. Every complete model, mean score out of 100, in two columns ranked top to bottom,
  // left column first. Bar and number are the same score on one linear scale from zero (100 is the full track).
  function out100(x) { return (Math.round(x * 1000 + 1e-6) / 10).toFixed(1); }
  function renderSuite(suite) {
    var rows = suite.models.slice().sort(function (a, b) { return b.mean_score - a.mean_score; });
    var hi = rows[0].mean_score * 100, lo = rows[rows.length - 1].mean_score * 100;
    var vp = suite.vp_report_note || {}, marked = {};
    (vp.models || []).forEach(function (m) { marked[m] = true; });
    $("resultsHead").innerHTML = "Scores run from <em>" + Math.round(hi) + "</em> to " + (lo < 1 ? lo.toFixed(1) : String(Math.round(lo))) + ".";
    $("resultsSub").textContent = suite.tasks + " tasks, " + rows.length + " models, one run each. Mean score out of 100.";
    var half = Math.ceil(rows.length / 2), html = '<div class="rk2">';
    [rows.slice(0, half), rows.slice(half)].forEach(function (col, c) {
      html += '<div class="rk">';
      col.forEach(function (m, i) {
        var v = Math.max(0, Math.min(1, m.mean_score)), name = m.label || shortModel(m.model);
        html += '<p class="rk-name">' + logo(m.model) + esc(name) + (marked[m.model] ? '<sup class="dim">*</sup>' : "") + '</p><div class="rk-track"><span class="hb-fill"' + barData(out100(m.mean_score), 100) +
          ' style="width:' + v * 100 + '%;transition-delay:' + (0.1 + (c * half + i) * 0.02) + 's"></span><em style="left:' + v * 100 + '%">' + out100(m.mean_score) + "</em></div>";
      });
      html += "</div>";
    });
    var foot = [];
    if (vp.models && vp.models.length) foot.push("* No VP report credit: all " + vp.runs + " runs of these " + word(vp.models.length).toLowerCase() +
      " Gemini models used the " + vp.tool_call_limit[0] + "-call limit and never finished, so no report was filed.");
    var fc = (suite.baseline_profit_share || {}).first_come;
    if (fc != null) foot.push("For reference, a first-come script earns " + pct(fc) + " of best profit on an average task (scripts have no score).");
    (suite.omitted_models || []).forEach(function (o) { foot.push(shortModel(o.model) + " left out: " + o.scored + " of " + o.planned + " tasks done at the cutoff."); });
    $("resultsFig").innerHTML = html + '</div><p class="rk-foot">' + esc(foot.join(" ")) + "</p>";
  }

  // Slide: Round 1 gross profit as a share of the best plan, mean of the runs each model has,
  // with the first-come script as one more row on the same scale.
  function renderProfit(res) {
    var scope = res.scope, fig = $("resultsFig");
    var rows = res.models.map(function (m) {
      var v = Object.keys(m.modes).map(function (k) { return m.modes[k].mean_pct_of_best; }).filter(function (x) { return x != null; });
      return { model: m.model, runs: v.length, share: v.reduce(function (a, b) { return a + b; }, 0) / (v.length || 1) };
    }).filter(function (r) { return r.runs; });
    if (!rows.length) return;
    var base = scope.first_come_cents != null ? scope.first_come_cents / scope.oracle_profit_cents : null;
    var below = base == null ? 0 : rows.filter(function (r) { return r.share < base; }).length;
    if (base != null) rows.push({ script: "First-come script", share: base });
    rows.sort(function (x, y) { return y.share - x.share; });
    function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
    function one(x) { return (Math.round(x * 1000 + 1e-6) / 10).toFixed(1) + "%"; }
    var n = rows.length - (base != null ? 1 : 0), runs = rows[0].runs;
    $("resultsHead").innerHTML = below ? cap(word(below)) + " of " + n + " lose to <em>a simple script</em>."
      : "Profit spreads from " + one(rows[rows.length - 1].share) + " to <em>" + one(rows[0].share) + "</em>.";
    $("resultsSub").textContent = "Gross profit as a share of the best plan. Round 1, one book, mean of " + word(runs).toLowerCase() + " runs.";
    var html = '<div class="rk' + (rows.length > 15 ? " dense" : "") + '">';
    rows.forEach(function (r, i) {
      var v = Math.max(0, Math.min(1, r.share));
      html += '<p class="rk-name' + (r.script ? " script" : "") + '">' + (r.script ? esc(r.script) : modelLabel(r.model)) + '</p><div class="rk-track"><span class="hb-fill' + (r.script ? " script" : "") + '"' + barData(one(r.share), 100) +
        ' style="width:' + v * 100 + '%;transition-delay:' + (0.1 + i * 0.02) + 's"></span><em style="left:' + v * 100 + '%"' + (r.script ? ' class="script"' : "") + ">" + one(r.share) + "</em></div>";
    });
    fig.innerHTML = html + "</div>";
  }

  function renderScores(res) {
    var scope = res.scope || {}, fig = $("resultsFig"), head = res.headline || {}, suite = res.suite;
    var rows;
    if (suite && suite.models.length) {
      // The full-suite sweep, when it exists, replaces the single-book round on this slide.
      rows = suite.models.map(function (m) { return { name: shortModel(m.model), model: m.model, row: { mean_score: m.mean_score, books: suite.tasks, failed_gates: [] } }; });
      (suite.baselines || []).forEach(function (b) { rows.push({ name: b.name, script: b.name + " (script)", row: { mean_score: b.mean_score, books: suite.tasks, failed_gates: [] } }); });
      scope = { suite: true, tasks: suite.tasks };
    } else {
      rows = res.models.map(function (m) { return { name: shortModel(m.model), model: m.model, row: firstMode(m) }; });
    }
    rows = rows.filter(function (r) { return r.row && measure(r.row) != null; })
      .sort(function (x, y) { return measure(y.row) - measure(x.row) || (y.row.score_before_gates || 0) - (x.row.score_before_gates || 0); });
    if (!rows.length) return;
    var hi = measure(rows[0].row), lo = measure(rows[rows.length - 1].row), scored = rows[0].row.mean_score != null;
    var show = scored ? fix2 : function (x) { return pct(x); };
    var top = rows.filter(function (r) { return measure(r.row) === hi; }).length;
    var zeros = rows.filter(function (r) { return measure(r.row) === 0; }).length;
    function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
    $("resultsHead").innerHTML = rows.length === 1 ? esc(shortModel(rows[0].name)) + " scored <em>" + show(hi) + "</em>."
      : top > 1 && zeros > 1 ? cap(word(top)) + " tie at <em>" + show(hi) + "</em>. " + cap(word(zeros)) + " score zero."
      : "Scores spread from " + show(lo) + " to <em>" + show(hi) + "</em>.";
    $("resultsSub").textContent = scope.suite ? "Mean score across " + scope.tasks + " tasks, one run each. " + suite.models_complete + " of " + suite.models_planned + " models complete." : ((scope.rescored ? "Round 1 runs, rescored on profit. " : scored ? "Score, 0 to 1. " : "Share of best profit. ") +
      (scope.single_book ? "One book, one run each." : plural(rows[0].row.books, "book") + "."));
    if (rows.length > 15) rows = rows.slice(0, 15);
    var size = rows.length > 10 ? "" : rows.length > 5 ? " mid" : " few";
    var html = '<div class="rk' + size + '">';
    rows.forEach(function (r, i) {
      var v = Math.max(0, Math.min(1, measure(r.row) || 0)), failed = r.row.failed_gates || [];
      var why = v === 0 && failed.length ? " <i>failed the " + esc(GATE_PHRASE[failed[0]] || failed[0]) + " gate</i>" : "";
      html += '<p class="rk-name' + (r.script ? " script" : "") + '">' + (r.script ? esc(r.script) : modelLabel(r.model)) + '</p><div class="rk-track"><span class="hb-fill' + (r.script ? " script" : "") + '"' + barData(show(measure(r.row)), scored ? 1 : 100) + ' style="width:' + v * 100 + '%;transition-delay:' + (0.1 + i * 0.02) + 's"></span>' +
        '<em style="left:' + v * 100 + '%"' + (v === 0 ? ' class="zero"' : "") + ">" + show(measure(r.row)) + why + "</em></div>";
    });
    fig.innerHTML = html + "</div>";
  }

  // Slide: three runs side by side, and the count of reports that did not reconcile.
  function renderWrong(res) {
    if (res.suite && res.suite.gate_failures && (res.suite.featured_runs || []).length) return renderWrongSuite(res.suite);
    var g = res.gates, f = res.failures, eps = res.episodes || [];
    $("wrongSub").textContent = g ? "Round 1, both arms, rescored on profit: " + g.runs_failed + " of " + g.graded_runs + " runs failed a gate and scored zero."
      : f ? f.vp_report_reconciled + " of " + f.graded_runs + " reports failed an exact-match check." : "";
    $("wrongFig").innerHTML = eps.length ? '<div class="ep">' + eps.map(function (e, i) {
      var tone = e.score >= 0.9 ? " g" : e.score === 0 ? " r" : "";
      var detail = e.detail != null ? e.detail : e.score === 0 ? money(e.revenue_cents) + " signed" : pct(e.pct_of_best) + " of best profit";
      return "<div" + (i ? ' data-b="' + i + '"' : "") + '><p class="ep-num' + tone + '">' + fix2(e.score) + '</p><p class="ep-label">' + esc(e.label) +
        '</p><p class="label">' + modelLabel(e.model) + '</p><p class="label">' + esc(detail) + "</p></div>";
    }).join("") + "</div>" : "";
  }

  // Slide: the suite. One run that sold well and scored zero, one model that sold well and scored low,
  // and the count of runs a gate zeroed. Three columns, the second and third revealed by the two build steps.
  var GATE_SHORT = { crm_integrity: "CRM", crm_coverage: "CRM", policy: "policy", retention: "retention" };
  function renderWrongSuite(su) {
    var g = su.gate_failures, run = su.featured_runs[0], by = {};
    su.models.forEach(function (m) { by[m.model] = m; });
    var low = by[((su.featured_models || [])[0] || {}).model] || su.models.filter(function (m) { return m.profit_share != null; })
      .sort(function (a, b) { return (b.profit_share - b.mean_score) - (a.profit_share - a.mean_score); })[0];
    var items = [
      { num: String(Math.round(run.score * 100)), tone: run.score === 0 ? " r" : "", label: pct(run.pct_of_best_profit) + " of best profit",
        who: run.model, name: (by[run.model] || {}).label, detail: run.accounts_with_correct_crm + " of " + run.accounts + " accounts right in CRM" },
      { num: String(Math.round(low.mean_score * 100)), tone: "", label: pct(low.profit_share) + " of best profit",
        who: low.model, name: low.label, detail: (low.planned - low.gates_passed) + " of " + low.planned + " books failed a gate" },
      { num: String(g.episodes_failed_any_gate), tone: " r", label: "of " + g.episodes + " runs zeroed by a gate",
        detail: Object.keys(g.by_gate).map(function (k) { return g.by_gate[k] + " " + (GATE_SHORT[k] || k); }).join(", ") }
    ];
    $("wrongSub").textContent = su.tasks + " tasks, one run each. A failed gate zeroes the run, whatever it sold.";
    $("wrongFig").innerHTML = '<div class="ep">' + items.map(function (e, i) {
      return "<div" + (i ? ' data-b="' + i + '"' : "") + '><p class="ep-num' + e.tone + '">' + esc(e.num) + '</p><p class="ep-label">' + esc(e.label) + "</p>" +
        (e.who ? '<p class="label">' + logo(e.who) + esc(e.name || shortModel(e.who)) + "</p>" : "") + '<p class="label">' + esc(e.detail) + "</p></div>";
    }).join("") + "</div>";
  }

  // Slide: one line per model with matched settings, outcome only on the left, with reasons on the right.
  function renderPairs(res) {
    var fb = res.feedback, rows;
    if (fb) rows = fb.rows.filter(function (r) { return r.matched; });
    else {
      rows = res.models.filter(function (m) { return m.modes.outcome_only && m.modes.reason && measure(m.modes.outcome_only) != null && measure(m.modes.reason) != null; })
        .map(function (m) { return { outcome_only: measure(m.modes.outcome_only), reason: measure(m.modes.reason) }; });
      rows.forEach(function (r) { r.diff = r.reason - r.outcome_only; });
      fb = { matched: rows.length, up: rows.filter(function (r) { return r.diff > 0; }).length, down: rows.filter(function (r) { return r.diff < 0; }).length,
             mean_diff: rows.reduce(function (s, r) { return s + r.diff; }, 0) / (rows.length || 1) };
    }
    if (!rows.length) { $("fbResFig").innerHTML = ""; $("fbResSub").textContent = "No model has both runs yet."; return; }
    var single = res.scope && res.scope.single_book;
    $("fbResSub").textContent = plural(fb.matched, "matched pair") + (single ? ", one run each." : ".");
    var W = 900, H = 560, x1 = 110, x2 = 790, top = 70, bot = 520;
    function y(v) { return bot - v * (bot - top); }
    var svg = '<svg class="sl" viewBox="0 0 ' + W + " " + H + '" preserveAspectRatio="xMinYMin meet" role="img" aria-label="Score per model after each kind of practice">' +
      '<line class="ax" x1="' + x1 + '" x2="' + x1 + '" y1="' + top + '" y2="' + bot + '"/><line class="ax" x1="' + x2 + '" x2="' + x2 + '" y1="' + top + '" y2="' + bot + '"/>' +
      '<text x="' + x1 + '" y="34" text-anchor="middle">Outcome only</text><text x="' + x2 + '" y="34" text-anchor="middle">With reasons</text>' +
      '<text class="dim" x="' + (x1 - 30) + '" y="' + (y(1) + 11) + '" text-anchor="end">1</text><text class="dim" x="' + (x1 - 30) + '" y="' + (y(0) + 11) + '" text-anchor="end">0</text>';
    rows.forEach(function (r) {
      var cls = r.diff > 0 ? "up" : r.diff < 0 ? "down" : "";
      svg += '<g class="' + cls + '"><line x1="' + x1 + '" x2="' + x2 + '" y1="' + y(r.outcome_only) + '" y2="' + y(r.reason) + '"/>' +
        '<circle cx="' + x1 + '" cy="' + y(r.outcome_only) + '" r="8"/><circle cx="' + x2 + '" cy="' + y(r.reason) + '" r="8"/></g>';
    });
    $("fbResFig").innerHTML = '<div class="fr">' + svg + "</svg><div class=\"fr-side\">" +
      '<p class="fr-num g">' + fb.up + ' up</p><p class="fr-num r">' + fb.down + ' down</p>' +
      '<p class="fr-mean">' + signed(fb.mean_diff, 3) + '</p><p class="label">Mean change in score</p></div></div>';
  }

  // Appendix: both arms for every model.
  function renderModelsTable(res) {
    function cell(row, key, fmt, cls) { return "<td" + (cls ? ' class="' + cls + '"' : "") + ">" + (row && row[key] != null ? fmt(row[key]) : '<span class="dim">no run</span>') + "</td>"; }
    function order(m) { var o = m.modes.outcome_only || firstMode(m); return o ? measure(o) || 0 : 0; }
    function before(m) { var o = m.modes.outcome_only || firstMode(m); return o ? o.score_before_gates || 0 : 0; }
    var names = res.models.slice().sort(function (a, b) { return order(b) - order(a) || before(b) - before(a); });
    var was = names.some(function (m) { return (m.modes.outcome_only || {}).previous_score != null; });
    $("modelsTable").innerHTML = '<tr class="dim"><td></td><td>Score O</td><td>R</td>' + (was ? "<td>Earlier O</td><td>R</td>" : "<td>Revenue O</td><td>R</td>") + "<td>Profit O</td><td>R</td></tr>" +
      names.map(function (m) {
        var o = m.modes.outcome_only, r = m.modes.reason;
        return "<tr><td>" + modelLabel(m.model) + "</td>" + cell(o, "mean_score", fix2) + cell(r, "mean_score", fix2) +
          (was ? cell(o, "previous_score", fix2, "dim") + cell(r, "previous_score", fix2, "dim") : cell(o, "revenue_cents", money) + cell(r, "revenue_cents", money)) +
          cell(o, "gross_profit_cents", money) + cell(r, "gross_profit_cents", money) + "</tr>";
      }).join("");
  }

  // Appendix: the harder-book check.
  function renderHarder(res) {
    var h = res.harder;
    if (!h || !h.rows.length) { $("harderTable").innerHTML = ""; $("harderSub").textContent = "Not run yet."; return; }
    var shares = h.rows.every(function (r) { return r.original_share != null && r.hard_two_slots_share != null && r.hard_three_slots_share != null; });
    $("harderSub").textContent = (shares ? "Profit as a share of each book's best. " : h.rubric ? "Earlier revenue-scored round. " : "") + h.hard_limits.calls + " calls and " + h.hard_limits.steps + " steps, down from " + h.original_limits.calls + " and " + h.original_limits.steps + ". One run each.";
    function tone(v, base) { return v === 0 ? ' class="r"' : v > base ? ' class="g"' : ""; }
    function cell(r, key) {
      var flag = r[key + "_status"] ? ' <span class="dim">did not finish</span>' : "";
      if (shares) return "<td>" + pct(r[key + "_share"]) + flag + "</td>";
      return "<td" + tone(r[key], r.original) + ">" + fix2(r[key]) + flag + "</td>";
    }
    $("harderTable").innerHTML = '<tr class="dim"><td></td><td>Original</td><td>Hard, two slots</td><td>Hard, three slots</td></tr>' + h.rows.map(function (r) {
      return "<tr><td>" + modelLabel(r.model) + "</td><td>" + (shares ? pct(r.original_share) : fix2(r.original)) + "</td>" + cell(r, "hard_two_slots") + cell(r, "hard_three_slots") + "</tr>";
    }).join("");
  }

  function renderResults(res) {
    if (!hasRuns(res)) {
      var fc = meanFirstCome();
      $("resultsHead").textContent = "Model results: awaiting runs.";
      $("resultsSub").textContent = "";
      $("resultsNote").textContent = "No model has been scored yet, so this slide shows no model numbers. It fills in after python3 presentation/refresh.py finds results.";
      $("resultsFig").innerHTML = '<div class="hb"><p class="hb-name">Outcome only</p><div class="hb-track empty"></div><p class="hb-val dim">no data</p>' +
        '<p class="hb-name">With reasons</p><div class="hb-track empty"></div><p class="hb-val dim">no data</p>' +
        hbar("First come", fc, pct(fc)) + hbar("Best plan", 1, "100%", "g") + "</div>";
      ["wrongFig", "fbResFig", "modelsTable", "harderTable"].forEach(function (id) { $(id).innerHTML = ""; });
      $("wrongSub").textContent = "Awaiting runs."; $("fbResSub").textContent = "Awaiting runs."; $("harderSub").textContent = "Awaiting runs.";
    } else {
      safe("ranked", function () { renderRanked(res); });
      safe("wrong", function () { renderWrong(res); });
      safe("pairs", function () { renderPairs(res); });
      safe("models", function () { renderModelsTable(res); });
      safe("harder", function () { renderHarder(res); });
      if (res.suite) {
        if ($("fbResSub").textContent.indexOf("Earlier") !== 0) $("fbResSub").textContent = "Earlier single-book round. " + $("fbResSub").textContent;
        if ($("harderSub").textContent.indexOf("Earlier") !== 0) $("harderSub").textContent = "Earlier round. " + $("harderSub").textContent;
        safe("rigor", function () { buildRigor(res.suite); });
        safe("range", function () { suiteBaselines(res.suite); });
      }
    }
    if (current >= 0) { setBuild(built); showNotes(); }
  }
  function loadResults() {
    renderResults(window.VB_RESULTS);
    if (location.protocol.indexOf("http") !== 0 || !window.fetch) return;
    fetch("data/results.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (json) {
      if (json) renderResults(json);
    }).catch(function () { /* keep the embedded copy */ });
  }

  // ---------------------------------------------------------------- 12 close
  // Slide: scale and rigor, three numbers from the data.
  function buildRigor(run) {
    var c = S.counts || {}, j = (S.grader || {}).judge, su = S.suite;
    var searched = B.books.filter(function (b) { return b.oracle_cents > 0; }).length;
    var items = su && run && run.scored_episodes ? [
      [String(su.tasks), "Tasks in " + su.pairs + " pairs", "Each with a searched best plan"],
      [String(run.scored_episodes), "Scored runs", run.models_complete + " models, one run each"]
    ] : su ? [
      [String(su.tasks), "Benchmark tasks", "Each with a searched best plan"],
      [String(su.pairs), "Pairs", "One fact changes, and the plan"]
    ] : [
      [String(B.books.length), "Books in " + word(c.worlds).toLowerCase() + " worlds", (searched === B.books.length ? "All " + searched : searched + " of " + B.books.length) + " have a best plan"],
      [String(c.variant_books), "One-fact variants", "Each one changes the best plan"]
    ];
    if (j) items.push([pct(j.agreement), "Judge agreement", j.agreed + " of " + j.labels + " human labels"]);
    $("rigorFig").innerHTML = '<div class="ep">' + items.map(function (it) {
      return '<div><p class="ep-num">' + esc(it[0]) + '</p><p class="ep-label">' + esc(it[1]) + '</p><p class="label">' + esc(it[2]) + "</p></div>";
    }).join("") + "</div>";
  }
  function buildTeam() {
    var team = window.VB_TEAM || [];
    $("titleTeam").textContent = team.map(function (t) { return t.name; }).join(", ");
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
  safe("rigor", buildRigor);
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
  window.VB = { show: show, replay: replay, count: slides.length, setShort: setShort };
})();
