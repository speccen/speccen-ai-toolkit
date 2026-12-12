// minimap.js — an overview of the whole diagram with the visible area; click or drag to move there.
ERD.minimap = (() => {
  function create(host, onCenter) {
    const S = ERD.svg;
    const svg = S('svg', { xmlns: ERD.NS, 'aria-hidden': 'true' }, host);
    const gT = S('g', {}, svg);
    const viewRect = S('rect', { class: 'mm-v' }, svg);
    let box = { x: 0, y: 0, w: 1, h: 1 };

    function draw(state, bounds) {
      box = bounds;
      svg.setAttribute('viewBox', `${box.x} ${box.y} ${box.w} ${box.h}`);
      svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
      gT.textContent = '';
      for (const [id, p] of state.pos) {
        if (!state.sizes.has(id)) continue;
        const sz = state.sizes.get(id);
        S('rect', { class: 'mm-t' + (id === state.sel ? ' sel' : ''), x: p.x, y: p.y, width: sz.w, height: sz.h, rx: 4 }, gT);
      }
    }

    function view(v, stageW, stageH) {
      viewRect.setAttribute('x', -v.x / v.k);
      viewRect.setAttribute('y', -v.y / v.k);
      viewRect.setAttribute('width', stageW / v.k);
      viewRect.setAttribute('height', stageH / v.k);
    }

    function toDiagram(ev) {
      const pt = svg.createSVGPoint();
      pt.x = ev.clientX; pt.y = ev.clientY;
      return pt.matrixTransform(svg.getScreenCTM().inverse());
    }
    let dragging = false;
    host.addEventListener('pointerdown', ev => {
      dragging = true; host.setPointerCapture(ev.pointerId);
      const p = toDiagram(ev); onCenter(p.x, p.y);
      ev.stopPropagation();
    });
    host.addEventListener('pointermove', ev => { if (dragging) { const p = toDiagram(ev); onCenter(p.x, p.y); } });
    host.addEventListener('pointerup', () => { dragging = false; });
    host.addEventListener('wheel', ev => ev.stopPropagation(), { passive: true });

    return { draw, view };
  }
  return { create };
})();
