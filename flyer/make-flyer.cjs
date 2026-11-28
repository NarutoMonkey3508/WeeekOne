// Makes the printable flyer: weeekone-flyer.pdf (US Letter) and weeekone-flyer.png (for sharing).
// Usage: node make-flyer.cjs [link for the QR code]
//   e.g. node make-flyer.cjs https://weeekone.netlify.app/#business
// Without a link, the QR code goes to the WeeekOne Instagram.
const QRCode = require('qrcode');
const { PNG } = require('pngjs');
const jsQR = require('jsqr');
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

const URL_FOR_QR = process.argv[2] || 'https://www.instagram.com/weeek.one/';
const root = path.resolve(__dirname, '..');

(async () => {
  // QR code as a crisp PNG, high error correction so it still scans if the print smudges
  const qrPng = await QRCode.toBuffer(URL_FOR_QR, { errorCorrectionLevel: 'H', margin: 1, width: 900, color: { dark: '#02070A', light: '#FFFFFF' } });
  const check = PNG.sync.read(qrPng);
  const decoded = jsQR(new Uint8ClampedArray(check.data), check.width, check.height);
  if (!decoded || decoded.data !== URL_FOR_QR) throw new Error('QR code did not decode back to the link');
  const shown = URL_FOR_QR.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');

  // Tiny static server so the page can load the logo from ../assets
  const types = { '.html': 'text/html', '.svg': 'image/svg+xml', '.png': 'image/png' };
  const srv = http.createServer((req, res) => {
    const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    if (!p.startsWith(root)) { res.writeHead(403); return res.end(); }
    fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); });
  }).listen(8798);

  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 816, height: 1056 }, deviceScaleFactor: 3 });
  await page.goto('http://localhost:8798/flyer/flyer.html', { waitUntil: 'networkidle' });
  await page.evaluate(({ src, shown }) => {
    document.getElementById('qr').src = src;
    document.getElementById('qr-url').textContent = shown;
  }, { src: 'data:image/png;base64,' + qrPng.toString('base64'), shown });
  await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode().catch(() => {}))]));
  await page.pdf({ path: path.join(__dirname, 'weeekone-flyer.pdf'), width: '8.5in', height: '11in', printBackground: true, pageRanges: '1' });
  await page.screenshot({ path: path.join(__dirname, 'weeekone-flyer.png'), clip: { x: 0, y: 0, width: 816, height: 1056 } });
  await b.close(); srv.close();

  // Check the QR code still scans in the finished flyer picture
  const out = PNG.sync.read(fs.readFileSync(path.join(__dirname, 'weeekone-flyer.png')));
  const again = jsQR(new Uint8ClampedArray(out.data), out.width, out.height);
  console.log('QR link:', URL_FOR_QR, '| scans in the finished flyer:', !!again && again.data === URL_FOR_QR);
  console.log('saved weeekone-flyer.pdf and weeekone-flyer.png');
})().catch(e => { console.error(e); process.exit(1); });
