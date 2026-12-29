// The search and the tooltips of the architecture start page. `StartPage` is pure and runs in node for the tests.
const StartPage = (() => {
  // An item is [name, kind, unit, key of the anchor, id when the name is not the id, sentence, 1 when nobody certified the sentence].
  function href(data, [name, , unit, key, id]) {
    return data.units[unit].view + (key ? "#" + key + "=" + encodeURIComponent(id || name) : "");
  }

  // All words must be in the name and the sentence together. First an exact name, then a name that starts with the text, the complete text
  // in the name, in the sentence, all words in the name, and then the others. In each group the shortest name is first.
  function search(data, query, limit) {
    const text = query.trim().toLowerCase().replace(/\s+/g, " "), words = text.split(" ").filter(Boolean);
    if (!words.length) return { total: 0, results: [] };
    const hits = [];
    for (const item of data.items) {
      const name = item[0].toLowerCase(), sentence = (item[5] || "").toLowerCase();
      if (!words.every((w) => name.includes(w) || sentence.includes(w))) continue;
      hits.push([name === text ? 0 : name.startsWith(text) ? 1 : name.includes(text) ? 2 : sentence.includes(text) ? 3 : words.every((w) => name.includes(w)) ? 4 : 5, item]);
    }
    hits.sort((a, b) => a[0] - b[0] || a[1][0].length - b[1][0].length || (a[1][0] < b[1][0] ? -1 : a[1][0] > b[1][0] ? 1 : 0));
    const results = hits.slice(0, limit).map(([, item]) => ({
      name: item[0], kind: data.kinds[item[1]], layer: data.units[item[2]].layer, codebase: data.units[item[2]].name, href: href(data, item),
      sentence: item[5] || "", id: item[4] || null, inferred: Boolean(item[6]) }));
    return { total: hits.length, results };
  }

  return { search };
})();

if (typeof document !== "undefined") (() => {
  const LIMIT = 30, input = document.getElementById("q"), list = document.getElementById("r"), data = window.START_DATA;
  const element = (tag, className, ...content) => {
    const x = document.createElement(tag); // each text goes in as text, never as HTML
    if (className) x.className = className;
    x.append(...content);
    return x;
  };

  function show() {
    list.replaceChildren();
    if (!input.value.trim()) return;
    const { total, results } = StartPage.search(data, input.value, LIMIT);
    const count = element("li", "n", !total ? "Nothing found" : total > LIMIT ? `The first ${LIMIT} of ${total} results` : total === 1 ? "1 result" : `${total} results`);
    count.setAttribute("role", "status");
    list.append(count, ...results.map((r) => {
      const a = element("a"), dot = element("i"), id = r.sentence ? r.name : r.kind === "rule" ? r.id : "";
      dot.style.background = `var(--${data.colours[r.kind] || "mute"})`;
      const text = element("span", "", r.sentence || r.name, ...(r.inferred ? [" ", element("em", "", "inferred")] : []));
      text.append(element("small", "", [id, r.layer, r.codebase].filter(Boolean).join(" · ")));
      a.href = r.href;
      a.append(element("span", "k", dot, r.kind), text);
      return element("li", "", a);
    }));
  }

  if (data) input.addEventListener("input", show);
  else { input.disabled = true; input.placeholder = "No search: index-data.js must be next to this page"; }
  if (data && input.value) show(); // the browser can keep the text when a person comes back
  document.addEventListener("click", (e) => { if (!e.target.closest(".find")) list.replaceChildren(); });
  input.addEventListener("focus", () => { if (data && !list.children.length) show(); });

  document.addEventListener("keydown", (e) => {
    const links = [...list.querySelectorAll("a")], at = links.indexOf(document.activeElement), here = at >= 0 || document.activeElement === input;
    if (e.key === "/" && document.activeElement !== input) { e.preventDefault(); input.focus(); }
    else if (e.key === "Escape") { tip.style.display = "none"; if (here) { input.value = ""; list.replaceChildren(); input.focus(); } }
    else if (e.key === "ArrowDown" && links.length && here) { e.preventDefault(); links[Math.min(at + 1, links.length - 1)].focus(); }
    else if (e.key === "ArrowUp" && at >= 0) { e.preventDefault(); (links[at - 1] || input).focus(); }
  });

  const tip = document.getElementById("tip");
  function put(el, x, y) {
    tip.replaceChildren(...el.dataset.tip.split("|").slice(0, 3).map((text, n) => element(["b", "span", "small"][n], "", text)));
    tip.style.display = "block";
    tip.style.left = Math.max(8, Math.min(x + 14, innerWidth - tip.offsetWidth - 8)) + "px";
    tip.style.top = Math.max(8, Math.min(y + 16, innerHeight - tip.offsetHeight - 8)) + "px";
  }
  for (const el of document.querySelectorAll("[data-tip]")) {
    el.addEventListener("mousemove", (e) => put(el, e.clientX, e.clientY));
    el.addEventListener("focus", () => { const box = el.getBoundingClientRect(); put(el, box.left, box.bottom - 10); });
    for (const end of ["mouseleave", "blur"]) el.addEventListener(end, () => { tip.style.display = "none"; });
  }
})();
