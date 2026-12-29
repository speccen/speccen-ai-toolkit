// The search and the theme of the architecture start page. `StartPage` is pure and runs in node for the tests.
const StartPage = (() => {
  function href(data, item) {
    const [name, , unit, key, id] = item; // an item has an id only when the name is not the id
    return data.units[unit].view + (key ? "#" + key + "=" + encodeURIComponent(id ?? name) : "");
  }

  // All words must be in the name. First an exact name, then a name that starts with the text, then the shortest name.
  function search(data, query, limit) {
    const text = query.trim().toLowerCase(), words = text.split(/\s+/).filter(Boolean);
    if (!words.length) return { total: 0, results: [] };
    const hits = [];
    for (const item of data.items) {
      const name = item[0].toLowerCase();
      if (words.every((w) => name.includes(w))) hits.push([name === text ? 0 : name.startsWith(text) ? 1 : 2, item]);
    }
    hits.sort((a, b) => a[0] - b[0] || a[1][0].length - b[1][0].length || (a[1][0] < b[1][0] ? -1 : a[1][0] > b[1][0] ? 1 : 0));
    const results = hits.slice(0, limit).map(([, item]) => ({
      name: item[0], kind: data.kinds[item[1]], layer: data.units[item[2]].layer, codebase: data.units[item[2]].name, href: href(data, item) }));
    return { total: hits.length, results };
  }

  const matches = (conclusion, choice) => !choice || conclusion === choice;

  return { search, matches };
})();

if (typeof document !== "undefined") (() => {
  const $ = (id) => document.getElementById(id), LIMIT = 50;
  const input = $("search"), list = $("results"), found = $("found");

  function show() {
    const { total, results } = StartPage.search(window.START_DATA, input.value, LIMIT);
    list.replaceChildren(...results.map((r) => {
      const li = document.createElement("li"), a = document.createElement("a"), where = document.createElement("span");
      a.href = r.href;
      where.className = "where";
      where.textContent = r.kind + " · " + r.layer + " · " + r.codebase;
      a.append(r.name, where);
      li.append(a);
      return li;
    }));
    found.textContent = !input.value.trim() ? "" : total > LIMIT ? "The first " + LIMIT + " of " + total + " results. Type more to find less."
      : total === 1 ? "1 result" : total + " results";
  }

  if (window.START_DATA) { input.addEventListener("input", show); show(); }
  else { input.disabled = true; found.textContent = "The search data are missing: index-data.js must be next to this page."; }

  if ($("filter")) {
    const choice = $("conclusion"), rows = [...document.querySelectorAll("#differences tbody tr")];
    const filter = () => rows.forEach((r) => { r.hidden = !StartPage.matches(r.dataset.conclusion, choice.value); });
    choice.addEventListener("change", filter);
    $("filter").hidden = false;
    filter();
  }

  document.addEventListener("keydown", (e) => {
    const links = [...list.querySelectorAll("a")], at = links.indexOf(document.activeElement);
    if (e.key === "/" && document.activeElement !== input) { e.preventDefault(); input.focus(); }
    else if (e.key === "Escape" && (at >= 0 || document.activeElement === input)) { input.value = ""; show(); input.focus(); }
    else if (e.key === "ArrowDown" && links.length && (at >= 0 || document.activeElement === input)) { e.preventDefault(); links[Math.min(at + 1, links.length - 1)].focus(); }
    else if (e.key === "ArrowUp" && at >= 0) { e.preventDefault(); (links[at - 1] || input).focus(); }
  });

  const themes = ["system", "light", "dark"];
  let theme = "system";
  try { theme = localStorage.getItem("speccen-start-theme") || theme; } catch { /* a local file can refuse storage */ }
  const apply = () => {
    if (theme === "system") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = theme;
    $("theme").textContent = "Theme: " + theme;
  };
  $("theme").onclick = () => {
    theme = themes[(themes.indexOf(theme) + 1) % 3];
    try { localStorage.setItem("speccen-start-theme", theme); } catch { /* the choice then lasts for this visit */ }
    apply();
  };
  apply();
})();
