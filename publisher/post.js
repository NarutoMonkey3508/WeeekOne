// WeeekOne laptop publisher: posts the next due item from queue.json to YouTube Studio or Instagram
// in a dedicated Chrome profile the founder signed into. Never types passwords; stops at any security check.
// Usage: node post.js            (scheduled: post 1 due item)
//        node post.js --login    (open YouTube Studio + Instagram so the founder can sign in, press Enter when done)
//        node post.js --id yt-04 --confirm   (post that item now, ask before the final click)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), https = require('https'), os = require('os');
const { execSync } = require('child_process');
const readline = require('readline');

const DIR = __dirname, PROFILE = 'C:\\WeeekOne\\chrome-profile';
const QUEUE = 'https://raw.githubusercontent.com/NarutoMonkey3508/WeeekOne/media-tmp/queue.json';
const DONE = path.join(DIR, 'done.json'), LOG = path.join(DIR, 'log.txt'), SHOTS = path.join(DIR, 'shots');
const args = process.argv.slice(2), flag = f => args.includes(f), val = f => { const i = args.indexOf(f); return i >= 0 ? args[i + 1] : null; };
fs.mkdirSync(SHOTS, { recursive: true });
const log = m => { const l = `[${new Date().toISOString()}] ${m}`; console.log(l); fs.appendFileSync(LOG, l + '\n'); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const human = () => sleep(1000 + Math.random() * 2000);
const ask = q => new Promise(r => { const rl = readline.createInterface({ input: process.stdin, output: process.stdout }); rl.question(q, a => { rl.close(); r(a.trim()); }); });
function popup(msg) { try { execSync(`powershell -NoProfile -Command "Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('${msg.replace(/'/g, "''")}','WeeekOne publisher')"`, { stdio: 'ignore', timeout: 600000 }); } catch (e) {} }
function get(url, file) {
  return new Promise((res, rej) => {
    const go = u => https.get(u, r => {
      if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location) return go(r.headers.location);
      if (r.statusCode !== 200) return rej(new Error(`HTTP ${r.statusCode} for ${u}`));
      if (!file) { let b = ''; r.setEncoding('utf8'); r.on('data', d => b += d); r.on('end', () => res(b)); return; }
      const w = fs.createWriteStream(file); r.pipe(w); w.on('finish', () => w.close(() => res(file)));
    }).on('error', rej);
    go(url);
  });
}
const torontoNow = () => new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Toronto' }));

class Blocked extends Error {}
async function guard(page, where) {
  const u = page.url(), t = (await page.locator('body').innerText().catch(() => '')).slice(0, 4000).toLowerCase();
  const bad = /accounts\.google\.com|\/accounts\/login|\/challenge|checkpoint|suspended/.test(u) ||
    /verify it's you|confirm it's you|suspicious|unusual activity|try again later|action blocked|we restrict certain activity|captcha|i'm not a robot|log in to instagram|sign in to continue/.test(t);
  if (bad) { const s = path.join(SHOTS, `STOPPED-${where}-${Date.now()}.png`); await page.screenshot({ path: s }).catch(() => {}); throw new Blocked(`Security/sign-in screen on ${where} (${u}). Screenshot: ${s}`); }
}
async function clickText(page, re, opts = {}) { const l = page.getByRole(opts.role || 'button', { name: re }).first(); await l.waitFor({ timeout: opts.timeout || 30000 }); await human(); await l.click(); }

async function youtube(page, it, dl, confirm) {
  await page.goto('https://www.youtube.com/upload', { waitUntil: 'domcontentloaded' }); await sleep(4000); await guard(page, 'youtube');
  await page.locator('input[type=file]').first().setInputFiles(dl.video); log('YouTube: file selected, uploading');
  const title = page.locator('#title-textarea #textbox'); await title.waitFor({ timeout: 120000 }); await human();
  await title.click(); await page.keyboard.press('Control+A'); await page.keyboard.insertText(it.title.slice(0, 100));
  const desc = page.locator('#description-textarea #textbox'); await desc.click(); await human(); await page.keyboard.insertText(it.description.slice(0, 4900));
  if (dl.cover) { const th = page.locator('input#file-loader, #still-picker input[type=file]').first(); await th.setInputFiles(dl.cover).catch(e => log('cover not set: ' + e.message)); await sleep(3000); }
  await page.locator('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"], [name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').first().click(); await human();
  await page.getByRole('button', { name: /show more/i }).first().click().catch(() => {}); await sleep(1500);
  if (it.alteredContent) {
    const yes = page.locator('[name="VIDEO_HAS_ALTERED_CONTENT_YES"]').first();
    if (await yes.count()) await yes.click(); else log('WARNING: altered-content "Yes" not found; set it in Studio');
  }
  if (it.tags && it.tags.length) { const tg = page.locator('input[aria-label="Tags"], #tags-container input').first(); if (await tg.count()) { await tg.click(); await page.keyboard.insertText(it.tags.join(',') + ','); } }
  await human(); await page.screenshot({ path: path.join(SHOTS, `${it.id}-details.png`) });
  for (let i = 0; i < 3; i++) { await page.locator('#next-button').click(); await sleep(2500); await guard(page, 'youtube'); }
  await page.locator('tp-yt-paper-radio-button[name="PUBLIC"], [name="PUBLIC"]').first().click(); await human();
  // wait for the upload to finish (closing the browser earlier would cancel it)
  for (let i = 0; i < 360; i++) { const p = (await page.locator('.progress-label, ytcp-video-upload-progress').first().innerText().catch(() => '')).toLowerCase(); if (p && !/uploading|%/.test(p)) break; await sleep(5000); }
  const shot = path.join(SHOTS, `${it.id}-before-publish.png`); await page.screenshot({ path: shot });
  if (confirm && (await ask(`Screenshot saved: ${shot}\nPublish "${it.title}" now? (y/n) `)).toLowerCase() !== 'y') throw new Error('Founder said no');
  await page.locator('#done-button').click(); await sleep(6000);
  const link = await page.locator('a[href*="youtu.be"], a[href*="youtube.com/shorts"], a[href*="watch?v="]').first().getAttribute('href').catch(() => null);
  await page.screenshot({ path: path.join(SHOTS, `${it.id}-published.png`) });
  return link || 'published (link not read; see YouTube Studio)';
}

async function instagram(page, it, dl, confirm) {
  await page.goto('https://www.instagram.com/', { waitUntil: 'domcontentloaded' }); await sleep(5000); await guard(page, 'instagram');
  for (const t of [/not now/i]) await page.getByRole('button', { name: t }).first().click({ timeout: 3000 }).catch(() => {});
  const create = page.locator('svg[aria-label="New post"], svg[aria-label="Create"]').first(); await create.waitFor({ timeout: 30000 }); await human(); await create.click();
  await page.getByRole('link', { name: /^post$/i }).first().click({ timeout: 5000 }).catch(() => {}); await sleep(2000);
  await page.locator('input[type=file]').last().setInputFiles(dl.video); await sleep(5000); await guard(page, 'instagram');
  await page.getByRole('button', { name: /^ok$/i }).first().click({ timeout: 4000 }).catch(() => {});
  const crop = page.locator('svg[aria-label="Select crop"]').first();
  if (await crop.count()) { await crop.click(); await human(); await page.getByText(/^original$/i).first().click().catch(() => {}); }
  for (let i = 0; i < 2; i++) { await human(); await page.getByRole('button', { name: /^next$/i }).first().click(); await sleep(2500); }
  const cap = page.locator('div[aria-label^="Write a caption"]').first(); await cap.waitFor({ timeout: 30000 }); await cap.click(); await human();
  await page.keyboard.insertText(it.caption.slice(0, 2150));
  if (it.aiLabel) {
    await page.getByText(/advanced settings/i).first().click({ timeout: 4000 }).catch(() => {}); await sleep(1500);
    const ai = page.getByRole('switch', { name: /ai label/i }).first();
    if (await ai.count()) { if ((await ai.getAttribute('aria-checked')) !== 'true') await ai.click(); } else log('note: no "Add AI label" switch shown');
  }
  const shot = path.join(SHOTS, `${it.id}-before-share.png`); await page.screenshot({ path: shot });
  if (confirm && (await ask(`Screenshot saved: ${shot}\nShare this reel now? (y/n) `)).toLowerCase() !== 'y') throw new Error('Founder said no');
  await clickText(page, /^share$/i);
  await page.getByText(/(reel|post) has been shared|your reel has been shared/i).first().waitFor({ timeout: 600000 });
  await page.screenshot({ path: path.join(SHOTS, `${it.id}-shared.png`) });
  return 'shared on instagram.com/weeek.one';
}

function chromeExe() {
  const c = [process.env.ProgramFiles + '\\Google\\Chrome\\Application\\chrome.exe', (process.env['ProgramFiles(x86)'] || '') + '\\Google\\Chrome\\Application\\chrome.exe', (process.env.LOCALAPPDATA || '') + '\\Google\\Chrome\\Application\\chrome.exe'];
  return c.find(f => fs.existsSync(f));
}

(async () => {
  if (flag('--login')) {
    // Sign-in happens in a NORMAL Chrome window (not controlled by Playwright), because Google refuses
    // sign-in inside automated browsers. The founder signs in themselves; later runs reuse this profile.
    const exe = chromeExe(); if (!exe) { console.log('Google Chrome not found. Install Chrome and run again.'); return; }
    const { spawn } = require('child_process');
    spawn(exe, ['--user-data-dir=' + PROFILE, '--no-first-run', 'https://accounts.google.com/ServiceLogin?continue=https://studio.youtube.com', 'https://www.instagram.com/accounts/login/'], { detached: true, stdio: 'ignore' }).unref();
    await ask('A normal Chrome window opened. Sign in to Google/YouTube (WeeekOne channel) and Instagram (weeek.one) yourself, tick "remember me", then CLOSE that Chrome window completely and press Enter here... ');
    log('login step done'); return;
  }
  const ctx = await chromium.launchPersistentContext(PROFILE, { channel: 'chrome', headless: false, viewport: { width: 1366, height: 860 } });
  const page = ctx.pages()[0] || await ctx.newPage();
  try {
    const q = JSON.parse(await get(QUEUE)); const done = fs.existsSync(DONE) ? JSON.parse(fs.readFileSync(DONE, 'utf8')) : [];
    const ids = new Set(done.map(d => d.id)); const now = torontoNow();
    let it = val('--id') ? q.items.find(i => i.id === val('--id')) : q.items.filter(i => !ids.has(i.id) && new Date(i.when) <= now).sort((a, b) => a.when.localeCompare(b.when))[0];
    if (!it) { log('nothing due'); return; }
    if (ids.has(it.id)) { log(`${it.id} already posted`); return; }
    log(`posting ${it.id} (${it.platform})`);
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'wk-')); const dl = { video: await get(it.video, path.join(tmp, 'v.mp4')) };
    if (it.cover) dl.cover = await get(it.cover, path.join(tmp, 'c.jpg'));
    const link = it.platform === 'youtube' ? await youtube(page, it, dl, flag('--confirm')) : await instagram(page, it, dl, flag('--confirm'));
    done.push({ id: it.id, platform: it.platform, link, time: new Date().toISOString() }); fs.writeFileSync(DONE, JSON.stringify(done, null, 1));
    log(`DONE ${it.id}: ${link}`);
  } catch (e) {
    log('STOPPED: ' + e.message); await page.screenshot({ path: path.join(SHOTS, `error-${Date.now()}.png`) }).catch(() => {});
    popup('WeeekOne publisher stopped: ' + e.message.slice(0, 300) + '  Please check Instagram/YouTube. Log: C:\\WeeekOne\\publisher\\log.txt');
    process.exitCode = 1;
  } finally { await sleep(3000); await ctx.close(); }
})();
