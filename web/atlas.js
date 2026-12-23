"use strict";
(function () {
  var REPO = "https://github.com/gentoo/portage/";
  var index, files = {}, current = null;
  var $ = function (id) { return document.getElementById(id); };

  function el(tag, attrs) {
    var e = document.createElement(tag), i, c;
    for (i in attrs || {}) e.setAttribute(i, attrs[i]);
    for (i = 2; i < arguments.length; i++) {
      c = arguments[i];
      if (c !== null && c !== undefined) e.append(c);
    }
    return e;
  }

  function source(path, line, text) {
    return el("a", { href: REPO + "blob/" + index.commit + "/" + path + "#L" + line }, text || path + ":" + line);
  }

  function funcLink(id) {
    var short = id.split("::")[1];
    var found = index.funcs.some(function (f) { return f[0] === id; });
    return found ? el("a", { href: "#" + encodeURIComponent(id), title: id }, short) : el("span", { title: id + " (not exported)" }, short);
  }

  function list(filter) {
    var box = $("list"), groups = new Map(), needle = filter.toLowerCase(), shown = 0;
    box.textContent = "";
    index.funcs.forEach(function (f) {
      if (needle && f[0].toLowerCase().indexOf(needle) < 0) return;
      var path = f[0].split("::")[0];
      if (!groups.has(path)) groups.set(path, []);
      groups.get(path).push(f);
    });
    groups.forEach(function (funcs, path) {
      var d = el("details", {}, el("summary", {}, path + " (" + funcs.length + ")"));
      var fill = function () {
        if (d.dataset.filled) return;
        d.dataset.filled = "1";
        funcs.forEach(function (f) {
          var a = el("a", { href: "#" + encodeURIComponent(f[0]) }, f[1] + (f[4] ? " · EAPI" : ""));
          if (f[0] === current) a.setAttribute("aria-current", "page");
          d.append(a);
        });
      };
      d.addEventListener("toggle", fill);
      if ((needle && shown < 200) || (current && current.split("::")[0] === path)) { d.open = true; fill(); shown += funcs.length; }
      box.append(d);
    });
  }

  function sourceRef(path, s) {
    var type = s[0], ref = s[1], label = type + " " + ref, link;
    if (type === "commit") link = el("a", { href: REPO + "commit/" + ref }, "commit " + ref.slice(0, 9));
    else if (type === "bug") link = el("a", { href: "https://bugs.gentoo.org/" + ref.replace(/\D/g, "") }, "bug " + ref);
    else if (/^(code|comment|docstring)$/.test(type)) link = source(path, parseInt(ref.replace(/\D*/, ""), 10), type + " at line " + ref);
    else link = el("span", {}, label);
    return el("div", { class: "quote" }, link, ": “" + s[2] + "”");
  }

  function forkRow(path, f) {
    var row = el("div", { class: "fork-row", id: "fork-" + f.o, style: "margin-left:" + Math.min(f.depth, 6) * 1.2 + "rem" });
    row.append(el("div", {}, "#" + f.o + " ", source(path, f.line, "L" + f.line), " " + f.kind + " ", el("code", {}, f.cond)));
    if (f.eapi) {
      var want = $("eapi").value, table = el("div", { class: "eapi-table" }, el("strong", {}, "EAPI: ")), by = new Map();
      Object.keys(f.eapi).forEach(function (k) {
        if (want && k !== want) return;
        if (!by.has(f.eapi[k])) by.set(f.eapi[k], []);
        by.get(f.eapi[k]).push(k);
      });
      by.forEach(function (eapis, outcome) { table.append(el("span", {}, eapis.join(", ") + " → " + outcome)); });
      row.append(table);
    }
    f.comments.forEach(function (c) { row.append(el("div", { class: "comment" }, c)); });
    if (f.why) {
      row.append(el("div", {}, el("span", { class: "badge " + f.why.review.replace(" ", "-") }, f.why.review), " " + f.why.text));
      f.why.src.forEach(function (s) { row.append(sourceRef(path, s)); });
    }
    return row;
  }

  function pick(ord, node, scrollRow) {
    var main = $("main");
    main.querySelectorAll(".picked").forEach(function (e) { e.classList.remove("picked"); });
    var row = $("fork-" + ord), g = main.querySelector(".graph #n" + node);
    if (g) { g.classList.add("picked"); if (!scrollRow) g.scrollIntoView({ block: "center", inline: "center" }); }
    if (row) { row.classList.add("picked"); if (scrollRow) row.scrollIntoView({ block: "center" }); }
  }

  function render(id, page) {
    var main = $("main"), path = id.split("::")[0];
    main.textContent = "";
    main.scrollTop = 0;
    main.append(el("h1", {}, page.qual),
      el("p", {}, source(path, page.line, path + ":" + page.line + "-" + page.end)));
    if (page.purpose) main.append(el("p", {}, page.purpose + " ", el("span", { class: "badge" }, "model-written, not reviewed")));
    if (page.svg) {
      var graph = el("div", { class: "graph" }), scale = 1, size;
      graph.innerHTML = page.svg;
      var svg = graph.querySelector("svg");
      size = [parseFloat(svg.getAttribute("width")), parseFloat(svg.getAttribute("height"))];
      var zoom = function (k) {
        scale = Math.min(3, Math.max(0.15, scale * k));
        svg.setAttribute("width", size[0] * scale + "pt");
        svg.setAttribute("height", size[1] * scale + "pt");
      };
      var buttons = [["Zoom in", 1.25], ["Zoom out", 0.8]].map(function (b) {
        var e = el("button", { type: "button" }, b[0]);
        e.addEventListener("click", function () { zoom(b[1]); });
        return e;
      });
      main.append(el("p", {}, buttons[0], " ", buttons[1], " Orange nodes behave differently by EAPI. Click a fork to see its details."), graph);
      graph.addEventListener("click", function (ev) {
        var g = ev.target.closest(".node.fork");
        if (!g) return;
        var f = page.forks.find(function (x) { return "n" + x.node === g.id; });
        if (f) pick(f.o, f.node, true);
      });
    } else main.append(el("p", {}, "No graph for this function."));
    main.append(el("h2", {}, "Forks (" + page.forks.length + ")"));
    page.forks.forEach(function (f) {
      var row = forkRow(path, f);
      if (f.node !== null) row.addEventListener("click", function (ev) { if (ev.target.tagName !== "A") pick(f.o, f.node, false); });
      main.append(row);
    });
    main.append(el("h2", {}, "Calls"));
    var calls = el("ul");
    page.calls.forEach(function (c) {
      calls.append(el("li", {}, source(path, c[0], "L" + c[0]), " ", funcLink(c[1]), c[3] === null ? "" : " (under fork #" + c[3] + ")",
        c[2] === "by-name" || c[2] === "unique-name" ? " (matched by name)" : ""));
    });
    main.append(calls, el("h2", {}, "Called by"));
    var callers = el("ul");
    page.callers.forEach(function (c) {
      callers.append(el("li", {}, funcLink(c[0]), " ", source(c[0].split("::")[0], c[1], "L" + c[1]), c[2] ? " when " + c[2] + " is " + c[3] : ""));
    });
    main.append(callers);
  }

  function route() {
    var id = decodeURIComponent(location.hash.slice(1));
    var entry = index.funcs.find(function (f) { return f[0] === id; });
    if (!entry) return;
    current = id;
    var file = entry[5];
    files[file] = files[file] || fetch("data/" + encodeURIComponent(file)).then(function (r) { return r.json(); });
    files[file].then(function (pages) { if (current === id) render(id, pages[id]); });
    list($("search").value);
  }

  fetch("data/index.json").then(function (r) { return r.json(); }).then(function (data) {
    index = data;
    $("version").textContent = data.version || data.commit.slice(0, 9);
    ["5", "7", "8", "9", "10-pre"].forEach(function (e) { $("eapi").append(el("option", { value: e }, e)); });
    $("search").addEventListener("input", function () { list(this.value); });
    $("eapi").addEventListener("change", function () { if (current) route(); });
    addEventListener("hashchange", route);
    list("");
    route();
  });
})();
