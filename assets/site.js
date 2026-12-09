// Theme toggle (light by default, dark on request, remembered per browser), nav dropdowns,
// and current-page marking. Loaded in <head> so the theme applies before the page paints.
(function () {
  var root = document.documentElement;

  var saved = null;
  try { saved = localStorage.getItem("theme"); } catch (e) {}
  root.dataset.theme = saved === "dark" ? "dark" : "light";

  function normalise(path) {
    return path.replace(/index\.html$/, "");
  }

  document.addEventListener("DOMContentLoaded", function () {
    var menus = Array.prototype.slice.call(document.querySelectorAll(".site-nav .menu"));

    // Mark the current page, and the menu that holds it.
    var here = normalise(location.pathname);
    document.querySelectorAll(".site-nav .panel a").forEach(function (a) {
      if (normalise(new URL(a.href).pathname) === here) {
        a.setAttribute("aria-current", "page");
        a.closest(".menu").classList.add("active");
      }
    });

    // One menu open at a time; close on outside click or Escape.
    menus.forEach(function (menu) {
      menu.addEventListener("toggle", function () {
        if (!menu.open) return;
        menus.forEach(function (other) { if (other !== menu) other.open = false; });
      });
    });
    document.addEventListener("click", function (e) {
      menus.forEach(function (menu) { if (!menu.contains(e.target)) menu.open = false; });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      menus.forEach(function (menu) {
        if (!menu.open) return;
        menu.open = false;
        menu.querySelector("summary").focus();
      });
    });

    // Theme toggle.
    var btn = document.getElementById("theme-toggle");
    if (!btn) return;
    function label() {
      var dark = root.dataset.theme === "dark";
      btn.setAttribute("aria-label", "Switch to " + (dark ? "light" : "dark") + " mode");
      btn.title = dark ? "Light mode" : "Dark mode";
    }
    label();
    btn.addEventListener("click", function () {
      var next = root.dataset.theme === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
      label();
    });
  });
})();
