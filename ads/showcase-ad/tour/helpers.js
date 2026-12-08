// smooth eased scroll to an absolute y (or element top + offset) over ms
exports.scroll = (p, target, ms) => p.evaluate(([target, ms]) => new Promise(res => {
  const y0 = scrollY; let y1 = typeof target === 'number' ? target : (document.querySelector(target[0]).getBoundingClientRect().top + scrollY + (target[1] || 0));
  y1 = Math.min(y1, document.documentElement.scrollHeight - innerHeight);
  const t0 = performance.now(), ease = k => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
  const f = t => { const k = Math.min(1, (t - t0) / ms); scrollTo(0, y0 + (y1 - y0) * ease(k)); k < 1 ? requestAnimationFrame(f) : res(); };
  requestAnimationFrame(f);
}), [target, ms]);
exports.glide = async (p, x0, y0, x1, y1, ms) => { const n = Math.max(2, Math.round(ms / 33)); for (let i = 0; i <= n; i++) { await p.mouse.move(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); await p.waitForTimeout(ms / n); } };
