// Renders the reel covers: cover-open.jpg and cover-phone.jpg (1080x1920),
// plus grid previews showing how Instagram's profile grid crops them (3:4, middle).
// Usage: node ads/launch-ad-v2/covers/make-covers.cjs   (needs Playwright)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../../..');
const types = { '.html': 'text/html', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg' };
(async () => {
  const srv = http.createServer((req, res) => {
    const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    if (!p.startsWith(root)) { res.writeHead(403); return res.end(); }
    fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); });
  }).listen(8797);
  const b = await chromium.launch();
  for (const v of ['open', 'phone']) {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto(`http://localhost:8797/ads/launch-ad-v2/covers/cover.html?v=${v}`, { waitUntil: 'networkidle' });
    await p.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => {}))]));
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(__dirname, `cover-${v}.jpg`), type: 'jpeg', quality: 92 });
    await p.screenshot({ path: path.join(__dirname, `grid-preview-${v}.jpg`), type: 'jpeg', quality: 85, clip: { x: 0, y: 240, width: 1080, height: 1440 } });
    console.log('saved cover-' + v + '.jpg');
    await p.close();
  }
  await b.close(); srv.close();
})();
