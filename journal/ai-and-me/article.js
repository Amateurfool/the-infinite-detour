(() => {
  const items = Array.from(document.querySelectorAll('.ai-contents a'));
  const sections = items.map(a => document.querySelector(a.hash));
  let active = -1;
  function update() {
    let i = 0;
    sections.forEach((s,n) => {if (s.getBoundingClientRect().top <= 160) i=n;});
    if (scrollY+innerHeight >= document.documentElement.scrollHeight - 5) i=items.length-1;
    if (active === i) return;
    if (active >= 0) items[active].removeAttribute('aria-current');
    items[i].setAttribute('aria-current','location');
    active = i;
  }
  update();
  window.addEventListener('scroll', update, {passive:true});
  window.addEventListener('resize', update);
})();
