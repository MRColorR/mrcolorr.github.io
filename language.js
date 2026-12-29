// Language preference + root detection.
// Explicit choice (clicking a language link) is persisted and always wins.
// On the neutral root only, fall back to the device languages; English otherwise.
// Explicit locale URLs (/it/) are never redirected.
(function () {
  var KEY = "portfolio-language";
  function stored() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function store(lang) {
    try { localStorage.setItem(KEY, lang); } catch (e) { /* private mode */ }
  }
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".languages a[hreflang]").forEach(function (a) {
      a.addEventListener("click", function () { store(a.getAttribute("hreflang")); });
    });
  });
  if (location.pathname !== "/") return;
  var choice = stored();
  if (choice === "it") { location.replace("/it/"); return; }
  if (choice === "en") return;
  var langs = navigator.languages && navigator.languages.length
    ? navigator.languages : [navigator.language || ""];
  for (var i = 0; i < langs.length; i++) {
    var tag = String(langs[i]).toLowerCase();
    if (tag === "it" || tag.indexOf("it-") === 0) { location.replace("/it/"); return; }
    if (tag === "en" || tag.indexOf("en-") === 0) return;
  }
})();
