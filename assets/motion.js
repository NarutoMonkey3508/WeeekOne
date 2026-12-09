// WeeekOne motion layer (with assets/motion.css): 3D scroll reveals, a 3D wipe when switching
// between Home / My business / My idea, pointer tilt on cards, a floating 3D phone, a scroll-linked
// 3D gallery and a scroll progress bar. Purely decorative: if this file fails or reduced motion is
// on, the page looks and works exactly as before.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const root = document.documentElement, body = document.body;
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  root.classList.add('motion');

  /* ---------- 3D reveals ---------- */
  const REVEAL = [
    '.section-head > *', '.hero h1', '.hero .lead', '.hero .hero-ctas', '.hero .assure', '.hero .stage',
    '.card', '.step', '.price', '.mix-row', '.gallery figure', '.examples-note', '.path-card',
    '#questions details', '.start-card', '.offer .wrap > *', '#who .wrap > *', '#contact .wrap > *', '#ideas .wrap > *',
  ].join(',');
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('m-in'); io.unobserve(e.target);
  }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });

  const seen = new WeakSet();
  function prepare() {
    // stagger siblings so rows of cards arrive one after another
    document.querySelectorAll(REVEAL).forEach(el => {
      if (seen.has(el)) return; seen.add(el);
      const sibs = [...el.parentElement.children].filter(c => c.matches(REVEAL));
      el.style.setProperty('--md', Math.min(sibs.indexOf(el), 6) * 0.08 + 's');
      if (el.matches('h1, .section-head > h2')) splitWords(el); else el.classList.add('m-rise');
      io.observe(el);
    });
  }
  function splitWords(el) {
    el.classList.add('m-words');
    let i = 0;
    const walk = node => [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const f = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(w => {
          if (!w) return;
          if (/^\s+$/.test(w)) { f.appendChild(document.createTextNode(w)); return; }
          const s = document.createElement('span'); s.className = 'm-w'; s.style.setProperty('--i', i++); s.textContent = w; f.appendChild(s);
        });
        n.replaceWith(f);
      } else if (n.nodeType === 1 && !n.matches('svg')) walk(n);
    });
    walk(el);
  }
  prepare();

  /* ---------- path switch: 3D wipe ---------- */
  const LABEL = { home: 'WeeekOne', business: 'My business', idea: 'My idea' };
  let lastPath = body.dataset.path;
  new MutationObserver(() => {
    const p = body.dataset.path;
    if (p === lastPath) return;
    lastPath = p;
    wipe(LABEL[p] || 'WeeekOne');
    // re-arm reveals for the newly shown page so it builds in again
    document.querySelectorAll('.m-in').forEach(el => { if (el.offsetParent !== null && el.getBoundingClientRect().top < innerHeight) { el.classList.remove('m-in'); io.observe(el); } });
  }).observe(body, { attributes: true, attributeFilter: ['data-path'] });

  function wipe(text) {
    const w = document.createElement('div'); w.className = 'm-wipe'; w.setAttribute('aria-hidden', 'true');
    w.innerHTML = '<i></i><i></i><i></i><b></b>'; w.querySelector('b').textContent = text;
    body.appendChild(w);
    const panels = [...w.querySelectorAll('i')];
    panels.forEach((el, k) => el.animate([
      { transform: 'rotateY(0deg)', filter: 'brightness(1)' },
      { transform: 'rotateY(-95deg)', filter: 'brightness(.55)' }],
      { duration: 650, delay: 120 + k * 90, easing: 'cubic-bezier(.6,0,.3,1)', fill: 'forwards' }));
    w.querySelector('b').animate([
      { opacity: 1, transform: 'translate(-50%,-50%) scale(1)' },
      { opacity: 0, transform: 'translate(-50%,-50%) scale(1.25) translateZ(0)' }],
      { duration: 420, delay: 80, easing: 'ease-in', fill: 'forwards' });
    setTimeout(() => w.remove(), 1100);
  }

  /* ---------- pointer tilt ---------- */
  if (finePointer) {
    document.querySelectorAll('.card, .price, .path-card, .gallery figure, .start-card').forEach(el => {
      el.classList.add('m-tilt');
      const g = document.createElement('span'); g.className = 'm-glare'; g.setAttribute('aria-hidden', 'true'); el.appendChild(g);
      const max = el.matches('.gallery figure') ? 6 : 9;
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        el.classList.add('m-tilting');
        el.style.transform = `perspective(900px) rotateY(${(x - .5) * max * 2}deg) rotateX(${(.5 - y) * max * 2}deg) translateZ(6px)`;
        el.style.setProperty('--gx', x * 100 + '%'); el.style.setProperty('--gy', y * 100 + '%');
      });
      el.addEventListener('pointerleave', () => { el.classList.remove('m-tilting'); el.style.transform = ''; });
    });
  }

  /* ---------- scroll-linked 3D: hero phone, gallery, progress bar ---------- */
  const bar = document.createElement('div'); bar.className = 'm-progress'; bar.setAttribute('aria-hidden', 'true'); body.appendChild(bar);
  let mx = 0, my = 0;
  if (finePointer) addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; }, { passive: true });
  let ticking = false;
  function frame() {
    ticking = false;
    const vh = innerHeight, max = root.scrollHeight - vh;
    bar.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`;
    document.querySelectorAll('.hero .phone').forEach(ph => {
      if (ph.offsetParent === null) return;
      const r = ph.getBoundingClientRect(), c = (r.top + r.height / 2 - vh / 2) / vh;
      ph.style.transform = `rotateY(${-12 + mx * 16}deg) rotateX(${6 - my * 10 + c * -14}deg) translateY(${c * 40}px) rotateZ(${mx * -2}deg)`;
    });
    document.querySelectorAll('.gallery figure').forEach(f => {
      if (f.offsetParent === null || f.classList.contains('m-tilting') || !f.dataset.mDone) return;
      const r = f.getBoundingClientRect(), c = Math.max(-1, Math.min(1, (r.top + r.height / 2 - vh / 2) / vh));
      f.style.transform = `rotateX(${c * -16}deg) translateZ(${-Math.abs(c) * 60}px)`;
    });
  }
  const kick = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', kick);
  if (finePointer) addEventListener('pointermove', kick, { passive: true });
  // gallery figures keep their reveal transition until it finishes, then follow the scroll
  document.querySelectorAll('.gallery figure').forEach(f => f.addEventListener('transitionend', e => { if (e.propertyName !== 'transform' || !f.classList.contains('m-in')) return; f.dataset.mDone = 1; f.style.transition = 'transform .15s linear'; kick(); }));
  kick();
})();
