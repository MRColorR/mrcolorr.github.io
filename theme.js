(() => {
  const storageKey = "portfolio-theme";
  const root = document.documentElement;
  let preference = "system";

  try {
    const saved = localStorage.getItem(storageKey);
    if (saved === "light" || saved === "dark") preference = saved;
  } catch {
    // The control still works when storage is disabled.
  }

  if (preference !== "system") root.dataset.theme = preference;

  document.addEventListener("DOMContentLoaded", () => {
    const select = document.getElementById("theme");
    select.value = preference;
    select.closest("label").hidden = false;

    select.addEventListener("change", () => {
      preference = select.value;
      if (preference === "system") delete root.dataset.theme;
      else root.dataset.theme = preference;

      try {
        if (preference === "system") localStorage.removeItem(storageKey);
        else localStorage.setItem(storageKey, preference);
      } catch {
        // Keep the selected theme for the current page.
      }
    });
  });
})();
