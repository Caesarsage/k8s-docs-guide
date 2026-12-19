// Plan pages: mirror ticks from the Tracking issue (read-only, public API) and add copy buttons.
(function () {
  var TICK = /^- \[([ xX])\] .*<!-- task:([\w-]+) -->\s*$/gm;

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (text) e.textContent = text;
    return e;
  }

  function mirror(box) {
    var repo = box.dataset.repo, issue = box.dataset.issue;
    var boxes = document.querySelectorAll("input[data-task]");
    if (!repo || !issue) {
      box.textContent = "Tracking issue not created yet, so nothing is ticked.";
      return;
    }
    var url = "https://github.com/" + repo + "/issues/" + issue;
    fetch("https://api.github.com/repos/" + repo + "/issues/" + issue, {
      headers: { Accept: "application/vnd.github+json" }
    })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status === 403 ? "GitHub rate limit hit, try again later" : "HTTP " + r.status);
        return r.json();
      })
      .then(function (data) {
        var ticked = {}, m;
        while ((m = TICK.exec(data.body || ""))) ticked[m[2]] = m[1] !== " ";
        var done = 0;
        boxes.forEach(function (b) {
          b.checked = !!ticked[b.dataset.task];
          if (b.checked) done++;
        });
        box.textContent = "";
        box.append(
          el("strong", {}, done + " of " + boxes.length + " done"),
          " · ticked by the Lead in ",
          el("a", { href: url }, "the tracking issue"),
          " · updated " + new Date(data.updated_at).toLocaleString()
        );
        var bar = el("progress", { max: boxes.length, value: done, "aria-hidden": "true" });
        box.append(bar);
      })
      .catch(function (e) {
        box.textContent = "";
        box.append("Couldn't load ticks (" + e.message + "). See ", el("a", { href: url }, "the tracking issue"), ".");
      });
  }

  function copyButtons() {
    document.querySelectorAll("main pre").forEach(function (pre) {
      if (pre.classList.contains("mermaid")) return;
      var btn = el("button", { type: "button", class: "copy" }, "Copy");
      btn.addEventListener("click", function () {
        var code = pre.querySelector("code") || pre;
        navigator.clipboard.writeText(code.innerText.replace(/\n$/, "")).then(function () {
          btn.textContent = "Copied";
          setTimeout(function () { btn.textContent = "Copy"; }, 1500);
        });
      });
      pre.classList.add("has-copy");
      pre.prepend(btn);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var box = document.getElementById("plan-progress");
    if (!box) return;
    mirror(box);
    copyButtons();
  });
})();
