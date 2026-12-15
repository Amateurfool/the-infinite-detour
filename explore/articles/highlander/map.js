(() => {
 const map=document.querySelector('#map'), buttons=[...map.querySelectorAll('[data-id]')], panel=map.querySelector('.detail');
 const parents={ii:'original',tv:'original',iii:'original',cut:'ii',raven:'tv',game:'tv',source:'game'};
 function trace(button){
  const id=button?.dataset.id, route=[];
  for(let n=id;n;n=parents[n])route.push(n);
  for(const b of buttons){
   b.setAttribute('aria-pressed',String(b===button));
   b.classList.toggle('on',route.includes(b.dataset.id));
  }
  for(const line of map.querySelectorAll('path'))line.classList.toggle('on',route.includes(line.dataset.to));
  panel.querySelector('b').textContent=button?button.lastChild.textContent+' · '+button.firstChild.textContent:'One ending. Three ways round it.';
  panel.querySelector('p').textContent=button?.dataset.note||'II adds aliens, III finds more immortals in a cave and the television series lets Connor win the fight without winning the Prize. The broken line marks a different cut of the same film.';
  const link=panel.querySelector('a');
  link.hidden=!id||id==='anime';
  link.href='#'+(id==='anime'?'map':id||'original');
  link.textContent=['raven','game','source','animated','reboot'].includes(id)?'Read this part ↓':'Read this part ↑';
 }
 buttons.forEach(b=>b.addEventListener('click',()=>trace(b)));
 map.querySelector('#reset').addEventListener('click',()=>trace());
 trace();
})();
