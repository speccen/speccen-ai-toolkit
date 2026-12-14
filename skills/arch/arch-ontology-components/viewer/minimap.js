"use strict";
/* minimap.js: an overview of the whole diagram with the visible area; click or drag to move there. */
const Minimap = (() => {
  function create(host, onCenter) {
    const svg = Core.svg("svg", { xmlns: Core.NS, "aria-hidden": "true" }, host);
    const boxes = Core.svg("g", {}, svg);
    const viewRect = Core.svg("rect", { class: "mm-v" }, svg);
    function draw(pos, sizes, bounds, sel, looks) {
      svg.setAttribute("viewBox", `${bounds.x} ${bounds.y} ${bounds.w} ${bounds.h}`);
      svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
      boxes.textContent = "";
      for (const id in pos) {
        const b = sizes[id];
        if (!b) continue;
        const r = Core.svg("rect", { class: "mm-t" + (id === sel ? " sel" : ""), x: pos[id].x, y: pos[id].y, width: b.w, height: b.h, rx: 4 }, boxes);
        const fill = looks && looks[id] && looks[id].fill;
        if (fill && id !== sel) r.style.fill = fill;
      }
    }
    function view(v, stageW, stageH) {
      viewRect.setAttribute("x", -v.x / v.k);
      viewRect.setAttribute("y", -v.y / v.k);
      viewRect.setAttribute("width", stageW / v.k);
      viewRect.setAttribute("height", stageH / v.k);
    }
    const toDiagram = (ev) => {
      const pt = svg.createSVGPoint();
      pt.x = ev.clientX; pt.y = ev.clientY;
      return pt.matrixTransform(svg.getScreenCTM().inverse());
    };
    let dragging = false;
    host.addEventListener("pointerdown", (ev) => {
      dragging = true; host.setPointerCapture(ev.pointerId);
      const p = toDiagram(ev); onCenter(p.x, p.y);
      ev.stopPropagation();
    });
    host.addEventListener("pointermove", (ev) => { if (dragging) { const p = toDiagram(ev); onCenter(p.x, p.y); } });
    host.addEventListener("pointerup", () => { dragging = false; });
    host.addEventListener("wheel", (ev) => ev.stopPropagation(), { passive: true });
    return { draw, view };
  }
  return { create };
})();
