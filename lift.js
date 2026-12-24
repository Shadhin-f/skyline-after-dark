// The lift panel, the enlarged pictures and the torch at the bottom. The page works without this file.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement, panel = document.querySelector('.panel');
  const digits = panel.querySelector('.digits'), engine = panel.querySelector('.engine'), led = panel.querySelector('.led');

  // ---- seven-segment display ----
  const ON = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', '-': 'g', ' ': '' };
  const SEG = { a: '2,1 10,1 8.4,3 3.6,3', b: '11,2 11,9.4 9.8,10 9,9.2 9,3.8', c: '11,18 11,10.6 9.8,10 9,10.8 9,16.2', d: '2,19 10,19 8.4,17 3.6,17',
                e: '1,18 1,10.6 2.2,10 3,10.8 3,16.2', f: '1,2 1,9.4 2.2,10 3,9.2 3,3.8', g: '3.4,9 8.6,9 9.6,10 8.6,11 3.4,11 2.4,10' };
  const draw = text => {
    let x = 0, s = '';
    for (const ch of text) {
      if (ch === '.') { s += `<circle class="on" cx="${x + .6}" cy="18" r="1.25"/>`; x += 3.4; continue; }
      s += `<g transform="translate(${x} 0)">` + Object.entries(SEG).map(([k, p]) => `<polygon points="${p}"${(ON[ch] || '').includes(k) ? ' class="on"' : ''}/>`).join('') + '</g>';
      x += 13.4;
    }
    digits.innerHTML = `<svg viewBox="-1 0 ${x + 1} 20" preserveAspectRatio="xMinYMid meet">${s}</svg>`;
  };

  // ---- which floor is in view ----
  const floors = [...document.querySelectorAll('[data-led]')], links = [...panel.querySelectorAll('.plate a')];
  const list = panel.querySelector('.plate');
  let here = null, timer = 0, riding = false;
  const show = f => {
    if (f === here) return;
    const down = here && floors.indexOf(f) > floors.indexOf(here); here = f;
    for (const a of links) { const on = a.hash === '#' + f.id; if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); if (on) follow(a); }
    if (riding) return;
    clearTimeout(timer); led.dataset.go = down ? 'down' : 'up'; led.classList.toggle('wrong', f.id === 'thirteen');
    if (!still) digits.innerHTML = '';
    timer = setTimeout(() => { draw(f.dataset.led); engine.textContent = f.dataset.era; timer = setTimeout(() => delete led.dataset.go, 900); }, still ? 0 : 90);
  };
  const follow = a => {           // keeps the lit button in sight in the bar of a small screen
    if (list.scrollWidth <= list.clientWidth + 2) return;
    const r = a.getBoundingClientRect(), b = list.getBoundingClientRect();
    list.scrollTo({ left: list.scrollLeft + r.left - b.left - (b.width - r.width) / 2, behavior: still ? 'auto' : 'smooth' });
  };
  const look = () => { const y = innerHeight * .42; let f = floors[0]; for (const x of floors) if (x.getBoundingClientRect().top <= y) f = x; show(f); };
  let asked = false;
  const later = () => { if (!asked) { asked = true; requestAnimationFrame(() => { asked = false; look(); }); } };
  addEventListener('scroll', later, { passive: true }); addEventListener('resize', later);
  draw(floors[0].dataset.led); look();

  // ---- arriving: the display runs up through all versions, then the doors open ----
  if (root.classList.contains('arrive') && !still) {
    const all = floors.filter(f => f.id && f.id !== 'thirteen').reverse(); let i = 0; riding = true; led.dataset.go = 'up';
    const step = () => {
      if (i < all.length) { draw(all[i].dataset.led); engine.textContent = all[i].dataset.era; i++; setTimeout(step, 62); return; }
      riding = false; delete led.dataset.go; const f = here; here = null; show(f);
    };
    step();
  }

  // ---- pictures ----
  const box = document.querySelector('.zoom'), big = box.querySelector('img'), words = box.querySelector('p');
  if (box.showModal) {
    document.addEventListener('click', ev => {
      const a = ev.target.closest('a[data-zoom]'); if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
      ev.preventDefault(); const im = a.querySelector('img'); big.src = a.href; big.alt = im.alt; words.textContent = a.nextElementSibling.textContent; box.showModal();
    });
    box.addEventListener('click', ev => { if (ev.target !== words) box.close(); });
    box.addEventListener('close', () => big.removeAttribute('src'));
  }

  // ---- only one film at a time ----
  const films = [...document.querySelectorAll('video')];
  for (const v of films) v.addEventListener('play', () => films.forEach(o => o !== v && o.pause()));

  // ---- the torch ----
  const dark = document.querySelector('.thirteen');
  const aim = ev => { const r = dark.getBoundingClientRect(); dark.style.setProperty('--x', ev.clientX - r.left + 'px'); dark.style.setProperty('--y', ev.clientY - r.top + 'px'); };
  dark.addEventListener('pointermove', aim); dark.addEventListener('pointerdown', aim);
})();
