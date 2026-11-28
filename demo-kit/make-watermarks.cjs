// Renders the transparent watermark pictures in demo-kit/ (for putting over screenshots).
// Usage: node demo-kit/make-watermarks.cjs   (needs Playwright)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  for (const [name, w, h] of [['watermark-phone.png', 1080, 1920], ['watermark-desktop.png', 1920, 1080]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.setContent(`<html><body style="margin:0;background:transparent;width:${w}px;height:${h}px;overflow:hidden;font-family:Arial,Helvetica,sans-serif">
      <div style="position:absolute;inset:-40%;display:flex;flex-wrap:wrap;gap:90px 120px;transform:rotate(-28deg);align-content:center;justify-content:center">
        ${Array.from({ length: 120 }, () => '<span style="font-size:54px;font-weight:800;color:rgba(255,255,255,.30);text-shadow:0 0 2px rgba(2,7,10,.35);white-space:nowrap">DEMO · WeeekOne</span>').join('')}
      </div>
      <div style="position:absolute;left:0;right:0;top:0;padding:22px;background:rgba(2,7,10,.88);color:#fff;text-align:center;font-size:34px;font-weight:800">
        <span style="color:#FC734D">Demo</span> by WeeekOne · not for use until approved and paid</div>
    </body></html>`);
    await p.screenshot({ path: path.join(__dirname, name), omitBackground: true });
    console.log('saved', name);
    await p.close();
  }
  await b.close();
})();
