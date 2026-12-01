/* Writing Library v1.0 — no external dependencies */
(() => {
  'use strict';
  const controls = document.getElementById('library-controls');
  const grid = document.getElementById('story-catalogue');
  const search = document.getElementById('library-search');
  const reset = document.getElementById('library-reset');
  const results = document.getElementById('library-results');
  const empty = document.getElementById('library-empty');
  if (!controls || !grid || !search || !reset || !results || !empty) return;
  const buttons = [...controls.querySelectorAll('button[data-genre]')];
  const labels = new Map(buttons.map(b => [b.dataset.genre, b.firstChild.textContent.trim()]));
  const normalise = value => value.toLowerCase().normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '').replace(/['’]/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  const stories = [...grid.querySelectorAll('a.story-tile')].map(tile => {
    const genres = (tile.dataset.genres || '').split(/\s+/).filter(Boolean);
    return {
      tile, genres,
      haystack: normalise([tile.textContent, tile.dataset.subgenre || '', ...genres.map(g => labels.get(g) || g)].join(' '))
    };
  });
  let activeGenre = 'all';
  function render() {
    const terms = normalise(search.value).split(' ').filter(Boolean);
    let shown = 0;
    stories.forEach(({tile, genres, haystack}) => {
      const matches = (activeGenre === 'all' || genres.includes(activeGenre)) &&
        terms.every(term => haystack.includes(term));
      tile.hidden = !matches;
      if (matches) shown++;
    });
    buttons.forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.genre === activeGenre));
      const count = button.querySelector('.library-count');
      if (count) count.textContent = String(stories.filter(s => button.dataset.genre === 'all' || s.genres.includes(button.dataset.genre)).length);
    });
    results.textContent = shown + ' of ' + stories.length + ' stories · Alphabetical order';
    empty.hidden = shown !== 0;
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    activeGenre = button.dataset.genre;
    render();
  }));
  search.addEventListener('input', render);
  reset.addEventListener('click', () => {
    activeGenre = 'all';
    search.value = '';
    render();
    search.focus();
  });
  render();
  controls.hidden = false;
})();
