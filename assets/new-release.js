// "Start a release" page: build releases/vX.Y/release.yaml in the browser, preview the plan,
// and open it on GitHub as a new file (which becomes a PR). Data comes from new-release.json.
(function () {
  var ROLES = ["lead", "shadow", "chair", "branch-manager", "release-manager", "release-lead", "comms"];
  var data, s; // s = form state

  function esc(t) {
    return String(t == null ? "" : t).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function slug(t) { return String(t || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }

  // ---------- dates (mirrors gen/dates.py) ----------
  function addDays(iso, n) {
    var d = new Date(iso + "T00:00:00Z");
    d.setUTCDate(d.getUTCDate() + n);
    return d;
  }
  function short(d) {
    return d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" })
      .replace(",", "");
  }
  // A Key date: the one typed into the form, else an estimate from the release date.
  function keyDate(anchor) {
    if (anchor === "R") return { iso: s.date, estimated: false };
    if (s.dates[anchor]) return { iso: s.dates[anchor], estimated: false };
    var k = data.key_dates.find(function (x) { return x.name === anchor; });
    return { iso: addDays(s.date, k.days).toISOString().slice(0, 10), estimated: true };
  }
  function dueLabel(t) {
    if (!s.date) return "—";
    var base = keyDate(t.anchor), d = addDays(base.iso, t.days), est = base.estimated ? "~" : "";
    if (t.repeats) {
      var last = keyDate(t.until.anchor);
      return (base.estimated || last.estimated ? "~" : "") + t.repeats + ", " + short(d) + " to " +
        short(addDays(last.iso, t.until.days));
    }
    if (t.mod === "AoE") return est + short(d) + " AoE (" + short(addDays(base.iso, t.days + 1)) + ", 12:00 UTC)";
    if (t.mod === "cut-24h") return est + short(d) + ", " + (s.cut ? s.cut + " UTC" : "24h before the cut");
    return est + short(d);
  }

  // ---------- people and refs ----------
  function keyed() { return s.people.filter(function (p) { return p.key; }); }
  function label(ref) {
    if (!ref) return "";
    var p = s.people.find(function (x) { return x.key === ref; });
    if (p) return "@" + (p.gh || "?");
    var byRole = s.people.filter(function (x) { return x.role === ref; });
    if (byRole.length === 1) return "@" + (byRole[0].gh || "?");
    return data.roles[ref] || ref;
  }
  function title(t) {
    var parts = s.release.split(".").map(Number), ok = parts.length === 2 && !isNaN(parts[1]);
    var v = function (m) { return ok ? parts[0] + "." + m : "X.Y"; };
    return t.title
      .replace(/\{\{\s*release\s*\}\}/g, v(parts[1]))
      .replace(/\{\{\s*prev\s*\}\}/g, v(parts[1] - 1))
      .replace(/\{\{\s*next\s*\}\}/g, v(parts[1] + 1));
  }
  function current(t) {
    var a = s.assign[t.id] || {};
    return {
      owner: a.owner || t.owner,
      helper: a.helper != null ? a.helper : (t.helpers[0] || ""),
      reviewer: a.reviewer != null ? a.reviewer : (t.reviewer || "")
    };
  }

  // ---------- state from the latest release ----------
  function initialState() {
    var l = data.latest || {};
    var people = Object.keys(l.people || {}).map(function (k) {
      var p = l.people[k];
      return { key: k, gh: p.gh || "", slack: p.slack || "", role: p.role || k };
    });
    var assign = {};
    Object.keys(l.assign || {}).forEach(function (id) {
      var a = l.assign[id];
      assign[id] = typeof a === "string" ? { owner: a }
        : { owner: a.owner, reviewer: a.reviewer, helper: (a.helpers || [])[0] };
    });
    return { release: data.suggested, date: "", cut: l.cut_utc || "", dates: {}, people: people, assign: assign,
             skip: new Set(l.skip || []) };
  }

  // ---------- validation and YAML ----------
  function problems() {
    var out = [];
    if (!/^\d+\.\d+$/.test(s.release)) out.push("Release must look like 1.39.");
    else if (data.existing.indexOf("v" + s.release) !== -1 || s.remoteExists)
      out.push("releases/v" + s.release + " already exists. Edit its release.yaml by PR instead.");
    if (!s.date) out.push("Pick the release date.");
    var leads = s.people.filter(function (p) { return p.role === "lead"; });
    if (leads.length !== 1) out.push("The team needs exactly one person with the role lead (found " + leads.length + ").");
    var seen = {};
    s.people.forEach(function (p, i) {
      var who = p.gh || "row " + (i + 1);
      if (!/^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$/.test(p.gh)) out.push(who + ": GitHub username is missing or invalid.");
      if (!p.slack.trim()) out.push(who + ": Slack display name is missing.");
      if (p.key && seen[p.key]) out.push(who + ": appears twice.");
      seen[p.key] = true;
    });
    return out;
  }

  function q(t) { return JSON.stringify(String(t)); } // JSON strings are valid YAML
  function yaml() {
    var L = [
      "# Release config for v" + s.release + ". Made with the Start a release page; edit by PR.",
      "# Ticks happen in the Tracking issue, not here. Fill in cut_utc once the Branch Manager confirms it.",
      "",
      "release: " + q(s.release),
      "release_date: " + (s.date || "null"),
      "cut_utc: " + (s.cut ? q(s.cut) : "null"),
      "tracking_repo: " + data.repo
    ];
    var given = data.key_dates.filter(function (k) { return s.dates[k.name]; });
    if (given.length) {
      L.push("dates:");
      given.forEach(function (k) { L.push("  " + k.name + ": " + s.dates[k.name]); });
    } else {
      L.push("dates: {}   # key dates from the release timeline; estimated until filled in");
    }
    L.push("", "people:");
    keyed().forEach(function (p) {
      L.push("  " + p.key + ": {gh: " + q(p.gh) + ", slack: " + q(p.slack) + ", role: " + p.role + "}");
    });
    var assign = [];
    data.tasks.forEach(function (t) {
      if (s.skip.has(t.id)) return;
      var c = current(t), d = { owner: t.owner, helper: t.helpers[0] || "", reviewer: t.reviewer || "" };
      if (c.owner === d.owner && c.helper === d.helper && c.reviewer === d.reviewer) return;
      if (c.helper === d.helper && c.reviewer === d.reviewer) { assign.push("  " + t.id + ": " + c.owner); return; }
      var f = ["owner: " + c.owner];
      if (c.reviewer) f.push("reviewer: " + c.reviewer);
      if (c.helper) f.push("helpers: [" + c.helper + "]");
      assign.push("  " + t.id + ": {" + f.join(", ") + "}");
    });
    L.push("", assign.length ? "assign:" : "assign: {}");
    L = L.concat(assign);
    var skip = data.tasks.filter(function (t) { return s.skip.has(t.id); }).map(function (t) { return t.id; });
    L.push("", "skip: [" + skip.join(", ") + "]", "", "facts: {}", "");
    return L.join("\n");
  }

  // ---------- rendering ----------
  function options(selected, dflt) {
    var o = '<option value="">' + esc(dflt ? "Default: " + label(dflt) : "—") + "</option>";
    keyed().forEach(function (p) {
      o += '<option value="' + esc(p.key) + '"' + (p.key === selected ? " selected" : "") + ">@" + esc(p.gh) + "</option>";
    });
    ROLES.forEach(function (r) {
      if (s.people.some(function (p) { return p.key === r; })) return; // the person key wins
      o += '<option value="' + r + '"' + (r === selected ? " selected" : "") + ">" + esc(data.roles[r]) + "</option>";
    });
    return o;
  }

  function renderTeam() {
    var rows = s.people.map(function (p, i) {
      return "<tr>" +
        '<td><input data-i="' + i + '" data-f="gh" value="' + esc(p.gh) + '" aria-label="GitHub username" placeholder="octocat"></td>' +
        '<td><input data-i="' + i + '" data-f="slack" value="' + esc(p.slack) + '" aria-label="Slack display name" placeholder="Display name"></td>' +
        '<td><select data-i="' + i + '" data-f="role" aria-label="Role">' + ROLES.map(function (r) {
          return '<option value="' + r + '"' + (r === p.role ? " selected" : "") + ">" + r + "</option>";
        }).join("") + "</select></td>" +
        '<td><button type="button" data-remove="' + i + '" aria-label="Remove ' + esc(p.gh || "person") + '">Remove</button></td></tr>';
    }).join("");
    document.getElementById("nr-team").innerHTML =
      "<table><thead><tr><th>GitHub</th><th>Slack display name</th><th>Role</th><th></th></tr></thead><tbody>" +
      rows + "</tbody></table>";
  }

  function renderPlan() {
    var html = "";
    data.phases.forEach(function (ph) {
      var ts = data.tasks.filter(function (t) { return t.phase === ph[0]; });
      if (!ts.length) return;
      html += "<h3>" + esc(ph[1]) + "</h3><table><thead><tr><th>Skip</th><th>Task</th><th>Owner</th><th>Helper</th>" +
        "<th>Reviewer</th><th>Due</th></tr></thead><tbody>";
      ts.forEach(function (t) {
        var a = s.assign[t.id] || {}, off = s.skip.has(t.id);
        html += '<tr class="' + (off ? "nr-skipped" : "") + '">' +
          '<td><input type="checkbox" data-skip="' + t.id + '"' + (off ? " checked" : "") + ' aria-label="Skip ' + esc(t.id) + '"></td>' +
          "<td>" + esc(title(t)).replace(/`([^`]+)`/g, "<code>$1</code>") + "</td>" +
          '<td><select data-t="' + t.id + '" data-f="owner" aria-label="Owner">' + options(a.owner, t.owner) + "</select></td>" +
          '<td><select data-t="' + t.id + '" data-f="helper" aria-label="Helper">' + options(a.helper, t.helpers[0]) + "</select></td>" +
          '<td><select data-t="' + t.id + '" data-f="reviewer" aria-label="Reviewer">' + options(a.reviewer, t.reviewer) + "</select></td>" +
          '<td class="nr-due">' + esc(dueLabel(t)) + "</td></tr>";
      });
      html += "</tbody></table>";
    });
    document.getElementById("nr-plan").innerHTML = html;
  }

  function renderOutput() {
    var probs = problems();
    document.getElementById("nr-problems").innerHTML = probs.length
      ? "<strong>Fix these first:</strong><ul>" + probs.map(function (p) { return "<li>" + esc(p) + "</li>"; }).join("") + "</ul>"
      : "Ready. GitHub will open with <code>releases/v" + esc(s.release) + "/release.yaml</code> filled in.";
    document.getElementById("nr-submit").disabled = probs.length > 0;
    document.getElementById("nr-yaml").textContent = yaml();
  }

  function refresh(team) {
    if (team) renderTeam();
    renderPlan();
    renderOutput();
  }

  var checkTimer;
  function checkRemote() {
    clearTimeout(checkTimer);
    s.remoteExists = false;
    if (!/^\d+\.\d+$/.test(s.release)) return;
    var v = s.release;
    checkTimer = setTimeout(function () {
      fetch("https://api.github.com/repos/" + data.repo + "/contents/releases/v" + v)
        .then(function (r) { if (v === s.release) { s.remoteExists = r.ok; renderOutput(); } })
        .catch(function () {});
    }, 400);
  }

  function build(root) {
    root.innerHTML =
      '<form id="nr-form" novalidate>' +
      "<h2>Release</h2><div class=\"nr-row\">" +
      '<label>Release <input id="nr-release" value="' + esc(s.release) + '" inputmode="decimal" placeholder="1.39"></label>' +
      '<label>Release date (R) <input id="nr-date" type="date"></label>' +
      '<label>Cut time, UTC (optional) <input id="nr-cut" type="time" value="' + esc(s.cut) + '"></label></div>' +
      "<h2>Key dates</h2><p>From the release timeline in <code>kubernetes/sig-release</code>. Leave one empty and " +
      "the plan estimates it from the release date, marked <code>~</code>. You can add them later by PR.</p>" +
      '<div class="nr-row">' + data.key_dates.map(function (k) {
        return "<label>" + esc(k.label) + ' <input type="date" data-key="' + k.name + '"></label>';
      }).join("") + "</div>" +
      "<h2>Team</h2><p>Prefilled from v" + esc(data.latest.release) + ". Replace it with this cycle's team: " +
      "one <code>lead</code>, the shadows, and anyone tasks are assigned to.</p>" +
      '<div id="nr-team"></div><button type="button" id="nr-add">Add person</button>' +
      "<h2>Plan preview</h2><p>Every task, its owner and due date. Leave a select on Default to use the " +
      "Task catalog's choice; tick Skip to leave a task out of this release.</p>" +
      '<div id="nr-plan"></div>' +
      '<h2>Submit</h2><div id="nr-problems" role="status"></div>' +
      '<p><button type="submit" id="nr-submit">Open on GitHub to propose a PR</button> ' +
      '<button type="button" id="nr-copy">Copy YAML</button></p>' +
      "<details><summary>The release.yaml this makes</summary><pre><code id=\"nr-yaml\"></code></pre></details>" +
      "</form>";

    var form = root.querySelector("form");
    form.addEventListener("input", function (e) {
      var el = e.target;
      if (el.id === "nr-release") { s.release = el.value.trim(); checkRemote(); }
      else if (el.id === "nr-date") s.date = el.value;
      else if (el.id === "nr-cut") s.cut = el.value;
      else if (el.dataset.key) s.dates[el.dataset.key] = el.value;
      else if (el.dataset.i != null && el.dataset.f !== "role") { s.people[el.dataset.i][el.dataset.f] = el.value.trim(); renderOutput(); return; }
      else return;
      renderPlan(); renderOutput();
    });
    form.addEventListener("change", function (e) {
      var el = e.target;
      if (el.dataset.i != null) {
        var p = s.people[el.dataset.i];
        if (el.dataset.f === "role") p.role = el.value;
        if (el.dataset.f === "gh" && !p.key && p.gh) { // a new person gets a key once named
          var k = slug(p.gh), n = 2;
          while (s.people.some(function (x) { return x.key === k; })) k = slug(p.gh) + "-" + n++;
          p.key = k;
        }
        refresh(false);
      } else if (el.dataset.t) {
        var a = s.assign[el.dataset.t] = s.assign[el.dataset.t] || {};
        a[el.dataset.f] = el.value || undefined;
        renderPlan(); renderOutput();
      } else if (el.dataset.skip) {
        el.checked ? s.skip.add(el.dataset.skip) : s.skip.delete(el.dataset.skip);
        renderPlan(); renderOutput();
      }
    });
    form.addEventListener("click", function (e) {
      var el = e.target;
      if (el.id === "nr-add") {
        s.people.push({ key: "", gh: "", slack: "", role: "shadow" });
        refresh(true);
        var inputs = root.querySelectorAll('#nr-team input[data-f="gh"]');
        inputs[inputs.length - 1].focus();
      } else if (el.dataset.remove != null) {
        var gone = s.people.splice(+el.dataset.remove, 1)[0];
        Object.keys(s.assign).forEach(function (id) { // drop assignments to the removed person
          ["owner", "helper", "reviewer"].forEach(function (f) { if (s.assign[id][f] === gone.key) delete s.assign[id][f]; });
        });
        refresh(true);
      } else if (el.id === "nr-copy") {
        navigator.clipboard.writeText(yaml()).then(function () {
          el.textContent = "Copied";
          setTimeout(function () { el.textContent = "Copy YAML"; }, 1500);
        });
      }
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (problems().length) return;
      window.open("https://github.com/" + data.repo + "/new/main/releases/v" + encodeURIComponent(s.release) +
        "?filename=release.yaml&value=" + encodeURIComponent(yaml()), "_blank", "noopener");
    });
    refresh(true);
    checkRemote();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var root = document.getElementById("new-release");
    if (!root) return;
    var src = document.querySelector('script[src$="new-release.js"]').src;
    fetch(src.replace(/new-release\.js$/, "new-release.json"))
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (d) { data = d; s = initialState(); build(root); })
      .catch(function (e) { root.textContent = "Couldn't load the form data (" + e.message + "). Run ./build.sh."; });
  });
})();
