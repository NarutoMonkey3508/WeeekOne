// Records a scripted tour of a demo site with CDP screencast, then resamples to 30 fps JPEG frames.
// node rec.js <site> <outdir>
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [site, outdir] = process.argv.slice(2);
const W = 1280, H = 1000;
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto(`http://localhost:8765/${site}/index.html`, { waitUntil: 'networkidle' });
  await p.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; return Promise.all([...document.images].map(i => { i.loading = 'eager'; return i.decode().catch(() => {}); })); });
  // make sure every lazy image is loaded before recording
  await p.evaluate(async () => { const H = document.body.scrollHeight; for (let y = 0; y < H; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } scrollTo(0, 0); await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
  await p.reload({ waitUntil: 'networkidle' });
  await p.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; });
  const cdp = await p.context().newCDPSession(p); const frames = [];
  cdp.on('Page.screencastFrame', f => { frames.push({ t: f.metadata.timestamp, d: f.data }); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 88, maxWidth: W, maxHeight: H, everyNthFrame: 1 });
  const tour = require(path.resolve(__dirname, `tour-${site}.js`));
  const abs = {};
  await tour(p, name => { abs[name] = Date.now() / 1000; });
  await cdp.send('Page.stopScreencast');
  await b.close();
  fs.mkdirSync(outdir, { recursive: true }); fs.readdirSync(outdir).forEach(f => fs.unlinkSync(path.join(outdir, f)));
  const start = frames[0].t, end = frames[frames.length - 1].t; const marks = Object.fromEntries(Object.entries(abs).map(([k, v]) => [k, +(v - start).toFixed(2)])); fs.writeFileSync(outdir + '.marks.json', JSON.stringify(marks)); const n = Math.floor((end - start) * 30);
  let j = 0;
  for (let i = 0; i < n; i++) { const t = start + i / 30; while (j + 1 < frames.length && frames[j + 1].t <= t) j++; fs.writeFileSync(path.join(outdir, `f${String(i + 1).padStart(3, '0')}.jpg`), Buffer.from(frames[j].d, 'base64')); }
  const gaps = frames.slice(1).map((f, i) => f.t - frames[i].t);
  console.log(site, 'captured', frames.length, 'frames over', (end - start).toFixed(2), 's; avg fps', (frames.length / (end - start)).toFixed(1), 'max gap', Math.max(...gaps).toFixed(3), '-> wrote', n, 'frames; marks', JSON.stringify(marks));
})();
