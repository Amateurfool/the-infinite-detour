/* The Infinite Detour — shared interactions */
(() => {
  'use strict';
  const root = document.documentElement;
  const toggle = document.querySelector('.theme-toggle');
  const icon = document.querySelector('.theme-icon');
  const storageKey = 'tid-theme';

  const readTheme = () => {
    try {
      const saved = localStorage.getItem(storageKey);
      return saved === 'light' || saved === 'dark' ? saved : 'dark';
    } catch (_) { return 'dark'; }
  };
  const applyTheme = (theme, persist = false) => {
    const selected = theme === 'light' ? 'light' : 'dark';
    root.dataset.theme = selected;
    if (persist) {
      try { localStorage.setItem(storageKey, selected); } catch (_) {}
    }
    const light = selected === 'light';
    if (icon) icon.textContent = light ? '☾' : '☼';
    if (toggle) {
      toggle.setAttribute('aria-label', light ? 'Switch to dark theme' : 'Switch to light theme');
      toggle.setAttribute('aria-pressed', String(light));
      toggle.title = light ? 'Switch to dark theme' : 'Switch to light theme';
    }
    const themeColor = document.querySelector('meta[name="theme-color"]');
    if (themeColor) themeColor.setAttribute('content', light ? '#f3f1ec' : '#101820');
  };

  applyTheme(readTheme());
  toggle?.addEventListener('click', () => {
    applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true);
  });

  // Resolve relative and absolute links to the same section before ordering.
  const sections = ['', 'create', 'explore', 'technology', 'learning', 'adhd', 'faith', 'journal', 'about'];
  const names = ['Home', 'Create', 'Explore', 'Technology', 'Learning', 'ADHD & Me', 'Faith', 'Journal', 'About'];
  const prefix = '/the-infinite-detour';
  const sectionOf = pathname => pathname.replace(/^\/the-infinite-detour(?=\/|$)/, '').replace(/^\/+/, '').split('/')[0].replace(/^index\.html$/, '');
  const current = sectionOf(location.pathname);
  const siteBase = location.pathname === prefix || location.pathname.startsWith(prefix + '/') ? prefix : '';
  [document.querySelector('.desktop-nav'), document.querySelector('#mobile-nav')].forEach(nav => {
    if (!nav) return;
    const links = new Map();
    nav.querySelectorAll('a[href]').forEach(link => {
      const url = new URL(link.href, location.href);
      if (url.origin !== location.origin) return;
      const section = sectionOf(url.pathname);
      if (!sections.includes(section)) return;
      if (links.has(section)) { link.remove(); return; }
      links.set(section, link);
    });
    const home = links.get('');
    const authoredBase = home && new URL(home.href, location.href).pathname.startsWith(prefix + '/') ? prefix : siteBase;
    sections.forEach((section, index) => {
      let link = links.get(section);
      if (!link) {
        link = document.createElement('a');
        link.href = authoredBase + '/' + (section ? section + '/' : '');
        link.textContent = names[index];
      }
      // Preserve authored deployment paths: the root and prefixed routes may differ on Cloudflare.
      const active = current === section && sections.includes(current);
      link.classList.toggle('active', active);
      if (active) {
        const exact = location.pathname.replace(/index\.html$/, '').replace(/\/$/, '') === new URL(link.href, location.href).pathname.replace(/index\.html$/, '').replace(/\/$/, '');
        link.setAttribute('aria-current', exact ? 'page' : 'location');
      } else link.removeAttribute('aria-current');
      nav.appendChild(link);
    });
  });

  // Shared copyright and attribution notice.
  const footer = document.querySelector('.site-footer') || document.body.appendChild(Object.assign(document.createElement('footer'), { className: 'site-footer' }));
  const notice = footer.querySelector('.footer-note') || (footer.querySelector('.footer-inner') || footer).appendChild(document.createElement('p'));
  notice.classList.add('footer-note');
  notice.style.textAlign = 'center';
  notice.replaceChildren(document.createTextNode('© 2026' + (new Date().getFullYear() > 2026 ? '–' + new Date().getFullYear() : '') + ' The Infinite Detour. All rights reserved where applicable. '));
  const credits = document.createElement('a');
  credits.href = siteBase + '/copyright/';
  credits.textContent = 'Copyright & Credits';
  const about = document.createElement('a');
  about.href = siteBase + '/about/';
  about.textContent = 'About';
  notice.append(credits, ' · ', about);
  // Official social profiles: ordinary links, no embeds or tracking scripts.
  const facebook = document.createElement('a');
  facebook.href = 'https://www.facebook.com/theinfinitedetourpage';
  facebook.textContent = 'Facebook';
  const youtube = document.createElement('a');
  youtube.href = 'https://www.youtube.com/@The-Infinite-Detour';
  youtube.textContent = 'YouTube';
  notice.append(' · ', facebook, ' · ', youtube);

  // Retain the original image reference and caption if an external host fails.
  function noteImageFailure(img) {
    const original = img.getAttribute('src');
    if (!original || img.hasAttribute('data-load-failed')) return;
    const url = new URL(original, location.href);
    if (!/^https?:$/.test(url.protocol) || url.origin === location.origin) return;
    img.setAttribute('data-load-failed', 'true');
    const figure = img.closest('figure');
    if (!figure || img.closest('a')) return;
    const note = document.createElement('p');
    note.className = 'image-load-note';
    note.append('Image temporarily unavailable. ');
    const link = document.createElement('a');
    link.href = url.href;
    link.textContent = 'Open original image';
    note.append(link);
    figure.appendChild(note);
  }
  document.querySelectorAll('main img[src]').forEach(img => {
    img.addEventListener('error', () => noteImageFailure(img));
    if (img.complete && img.naturalWidth === 0) noteImageFailure(img);
  });

  const menuButton = document.querySelector('.menu-toggle');
  const mobileNav = document.querySelector('#mobile-nav');
  const closeMenu = () => {
    if (!menuButton || !mobileNav) return;
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.setAttribute('aria-label', 'Open navigation');
    mobileNav.hidden = true;
  };
  menuButton?.addEventListener('click', () => {
    if (!mobileNav) return;
    const opening = menuButton.getAttribute('aria-expanded') !== 'true';
    menuButton.setAttribute('aria-expanded', String(opening));
    menuButton.setAttribute('aria-label', opening ? 'Close navigation' : 'Open navigation');
    mobileNav.hidden = !opening;
  });
  mobileNav?.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') closeMenu();
  });
  const desktopQuery = window.matchMedia('(min-width: 1101px)');
  desktopQuery.addEventListener?.('change', event => { if (event.matches) closeMenu(); });
})();
