// The theme button of the start page and of its copies of Markdown pages.
if (typeof document !== "undefined") (() => {
  const themes = ["system", "light", "dark"], button = document.getElementById("theme");
  let theme = "system";
  try { theme = localStorage.getItem("speccen-start-theme") || theme; } catch { /* a local file can refuse storage */ }
  const apply = () => {
    if (theme === "system") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = theme;
    button.textContent = "Theme: " + theme;
  };
  button.onclick = () => {
    theme = themes[(themes.indexOf(theme) + 1) % 3];
    try { localStorage.setItem("speccen-start-theme", theme); } catch { /* the choice then lasts for this visit */ }
    apply();
  };
  apply();
})();
