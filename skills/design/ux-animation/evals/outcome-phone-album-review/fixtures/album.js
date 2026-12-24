const $ = (id) => document.getElementById(id);
const viewer = $('viewer');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
let animating = false;

function fitTitle() {
  let size = 28;
  while ($('title').scrollWidth > innerWidth - 120 && size > 9) $('title').style.fontSize = `${--size}px`;
}
fitTitle();

function toast(message, ms) {
  $('toast').textContent = message;
  $('toast').classList.add('show');
  setTimeout(() => $('toast').classList.remove('show'), ms);
}

$('grid').addEventListener('click', (e) => {
  const tile = e.target.closest('.tile');
  if (!tile || animating) return;
  if (e.target.matches('.remove')) {
    fetch(`/photos/${tile.dataset.id}`, { method: 'DELETE' });
    tile.remove();
    toast('Photo removed', 10000);
    return;
  }
  animating = true;
  $('full').src = tile.querySelector('img').src;
  viewer.hidden = false;
  requestAnimationFrame(() => viewer.classList.add('open'));
  setTimeout(() => { animating = false; }, 700);
});

$('full').addEventListener('click', () => {
  if (animating) return;
  viewer.classList.remove('open');
  viewer.hidden = true;
  window.scrollTo(0, 0);
});

$('tools').addEventListener('click', (e) => {
  if (reduce) return;
  const tool = e.target.dataset.tool;
  if (!tool) return;
  const move = $('full').animate([{ scale: 1 }, { scale: 0.96 }, { scale: 1 }], 400);
  move.onfinish = () => fetch('/edits', { method: 'POST', body: tool });
});

$('delete-album').addEventListener('click', () => {
  fetch('/album', { method: 'DELETE' });
  toast('Album deleted', 3000);
});
