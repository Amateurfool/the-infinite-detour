/* Unexpected Detour: independent phrase and destination selection. */
(() => {
  'use strict';
  const root = window.detourSiteBase;
  const phrases = ["The robot ate this page. We told it not to.","You have taken a slightly more infinite detour than intended.","This is not the page you are looking for.","The page exists, just not in this particular universe.","Have you tried turning the universe off and on again?","A wild 404 appeared. It was super effective.","The page has been assimilated. Resistance was futile.","Our hamster-powered server is investigating.","You have discovered the edge of the known internet.","The page was last seen heading towards Alpha Centauri.","Loading page from cassette. Please wait 45 minutes.","Congratulations! You've found absolutely nothing.","The server rolled a natural one.","Someone forgot to install the required expansion pack.","The probability of this page existing is approximately 42%.","The internet goblins have been at it again.","You have wandered outside the playable area.","The page was here a minute ago. Probably.","Well, that's another unexpected plot twist.","The page is currently experiencing a minor existential crisis.","The robot insists this was a perfectly valid dietary choice.","We followed the rabbit hole. The rabbit was not home.","All systems nominal, apart from the one you actually need.","Unfortunately, this page has joined the dark side of the cache.","The page has achieved escape velocity.","The good news: you found the error page. The bad news: see above.","An infinite universe, and somehow we ran out of pages.","Out of cheese error. Please reboot the robot.","The page is on a side quest and has forgotten the main objective.","The navigation computer is having a very British cup of tea.","This sector is temporarily occupied by space potatoes.","The page was deleted by a cat walking across the keyboard.","Please insert disk two. There is no disk two.","The time machine arrived yesterday. The page arrives tomorrow.","We consulted the ancient scrolls. They said 404.","The page has been promoted to a higher plane of non-existence.","An unexpected detour has become unexpectedly detourish.","The robot has requested seconds. The webmaster has declined.","The map ends here. The adventure does not.","This page is not dead. It is merely extremely difficult to locate."];
  const fallback = [{"title":"Create","path":"create/","description":"Make something unexpected."},{"title":"Explore","path":"explore/","description":"Follow another thread of curiosity."},{"title":"Technology","path":"technology/","description":"Discover how things work."},{"title":"Learning","path":"learning/","description":"Learn something along the way."},{"title":"ADHD & Me","path":"adhd/","description":"A personal journey of understanding."},{"title":"Faith","path":"faith/","description":"Explore some bigger questions."},{"title":"Journal","path":"journal/","description":"Notes from the detour."},{"title":"About","path":"about/","description":"Find out what this place is all about."}];
  let destinations = fallback;
  const storage = 'tid-404-last-v1';
  let previous = {};
  try { previous = JSON.parse(sessionStorage.getItem(storage) || '{}') || {}; } catch (_) {}
  const message = document.getElementById('detour-message');
  const title = document.getElementById('detour-title');
  const description = document.getElementById('detour-description');
  const link = document.getElementById('detour-link');
  const button = document.getElementById('detour-shuffle');
  function pick(list, last, key) {
    const options = list.filter(item => key(item) !== last);
    const pool = options.length ? options : list;
    return pool[Math.floor(Math.random() * pool.length)];
  }
  function safeItem(item) {
    if (!item || typeof item.title !== 'string' || typeof item.description !== 'string' || typeof item.path !== 'string') return false;
    if (!item.path || item.path.startsWith('/') || /[?#\\:\x00-\x1f]/.test(item.path)) return false;
    try { const url = new URL(item.path, root); return url.href.startsWith(root) && !decodeURIComponent(item.path).split('/').some(p => p === '.' || p === '..'); } catch (_) { return false; }
  }
  function shuffle() {
    const phrase = pick(phrases, previous.phrase, x => x);
    const target = pick(destinations, previous.path, x => x.path);
    message.textContent = phrase;
    title.textContent = target.title;
    description.textContent = target.description;
    link.href = new URL(target.path, root).href;
    link.setAttribute('aria-label', 'Take this detour to ' + target.title);
    previous = {phrase, path:target.path};
    try { sessionStorage.setItem(storage, JSON.stringify(previous)); } catch (_) {}
  }
  function init(list) {
    if (Array.isArray(list)) {
      const safe = list.filter(safeItem);
      const unique = Array.from(new Map(safe.map(item => [item.path,item])).values());
      if (unique.length >= 2) destinations = unique;
    }
    shuffle();
    button.hidden = false;
    button.addEventListener('click', shuffle);
  }
  if (Array.isArray(window.detourPreviewDestinations)) { init(window.detourPreviewDestinations); return; }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 1800);
  fetch(new URL('assets/404-destinations.json', root), {signal:controller.signal})
    .then(response => { if (!response.ok) throw Error('inventory unavailable'); return response.json(); })
    .then(init, () => init(fallback)).finally(() => clearTimeout(timer));
})();
