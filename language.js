// Language preference + root detection.
// Explicit choice (clicking a language link) is persisted and always wins.
// On the neutral root only, fall back to the device languages; English otherwise.
// Explicit locale URLs (/it/, /es/, ...) are never redirected.
(function () {
  var KEY = "portfolio.language";
  var LEGACY_KEY = "portfolio-language";
  var PATHS = {
    "en": "/",
    "it": "/it/",
    "es": "/es/",
    "pt-BR": "/pt-br/",
    "fr": "/fr/",
    "de": "/de/",
    "zh-Hans": "/zh-hans/"
  };
  function stored() {
    try {
      var value = localStorage.getItem(KEY);
      if (!Object.prototype.hasOwnProperty.call(PATHS, value)) {
        var legacy = localStorage.getItem(LEGACY_KEY);
        if (Object.prototype.hasOwnProperty.call(PATHS, legacy)) {
          localStorage.setItem(KEY, legacy);
          value = legacy;
        } else if (value !== null) {
          localStorage.removeItem(KEY);
          value = null;
        }
      }
      if (localStorage.getItem(LEGACY_KEY) !== null) localStorage.removeItem(LEGACY_KEY);
      return value;
    } catch (e) { return null; }
  }
  function store(lang) {
    try { localStorage.setItem(KEY, lang); localStorage.removeItem(LEGACY_KEY); } catch (e) { /* private mode */ }
  }
  // Map a device language tag to a supported locale, or null.
  // Portuguese variants use pt-BR (the only Portuguese locale);
  // Traditional Chinese (zh-Hant/zh-TW/zh-HK) is not served as Simplified.
  function match(tag) {
    tag = String(tag || "").toLowerCase();
    if (!tag) return null;
    if (tag === "zh" || tag.indexOf("zh-hans") === 0 ||
        tag === "zh-cn" || tag === "zh-sg" || tag === "zh-my") return "zh-Hans";
    if (tag.indexOf("zh") === 0) return null;
    var base = tag.split("-")[0];
    if (base === "pt") return "pt-BR";
    return Object.prototype.hasOwnProperty.call(PATHS, base) ? base : null;
  }
  document.addEventListener("DOMContentLoaded", function () {
    var select = document.getElementById("language");
    if (select) {
      select.closest("label").hidden = false;
      select.addEventListener("change", function () {
        var option = select.options[select.selectedIndex];
        store(option.getAttribute("data-lang"));
        location.assign(select.value);
      });
    }
    document.querySelectorAll(".language-menu a[hreflang]").forEach(function (a) {
      a.addEventListener("click", function () { store(a.getAttribute("hreflang")); });
    });
  });
  if (location.pathname !== "/") return;
  var choice = stored();
  if (choice && Object.prototype.hasOwnProperty.call(PATHS, choice)) {
    if (choice !== "en") location.replace(PATHS[choice]);
    return;
  }
  var langs = navigator.languages && navigator.languages.length
    ? navigator.languages : [navigator.language || ""];
  for (var i = 0; i < langs.length; i++) {
    var locale = match(langs[i]);
    if (locale) {
      if (locale !== "en") location.replace(PATHS[locale]);
      return;
    }
  }
})();
