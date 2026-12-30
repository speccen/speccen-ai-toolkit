// The picture of the system map: a click on a box shows its card beside the picture, and only its own lines stay clear.
// Without this script, a click goes to the card lower on the page.
(() => {
  const picture = document.getElementById('picture'), panel = document.getElementById('panel');
  if (!picture || !panel) return;
  const boxes = [...picture.querySelectorAll('[data-node]')], lines = [...picture.querySelectorAll('[data-from]')];
  const start = panel.innerHTML;
  let chosen = null;

  function choose(id) {
    chosen = id;
    const near = new Set([id]);
    for (const line of lines) {
      const own = line.dataset.from === id || line.dataset.to === id;
      if (own) near.add(line.dataset.from).add(line.dataset.to);
      line.classList.toggle('hot', Boolean(id) && own);
      line.classList.toggle('dim', Boolean(id) && !own);
    }
    for (const box of boxes) {
      box.classList.toggle('dim', Boolean(id) && !near.has(box.dataset.node));
      box.classList.toggle('chosen', box.dataset.node === id);
    }
    if (!id) { panel.innerHTML = start; return; }
    const card = document.getElementById(`n=${id}`).cloneNode(true);
    card.removeAttribute('id');
    panel.replaceChildren(card);
  }

  picture.addEventListener('click', event => {
    const box = event.target.closest('[data-node]');
    event.preventDefault();
    choose(box && box.dataset.node !== chosen ? box.dataset.node : null);
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && chosen) choose(null); });
})();
