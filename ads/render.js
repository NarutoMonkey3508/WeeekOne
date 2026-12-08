// Renders ads/launch-ad/ad.html to ads/launch-ad/weeekone-ad.mp4 (1080x1920, 30 fps) with the voiceover in launch-ad/voice/.
// Usage: node render.js            full video (AD=launch-ad-v2 node render.js for the v2 ad)
//        node render.js --encode-only   reuse rendered frames, just redo audio + encoding
//        node render.js 1.5 4.5    just those moments, as PNG stills (for checking)
const { chromium } = require('playwright'); const serve = require('./serve');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const FPS = 30, AD = process.env.AD || 'launch-ad', dir = path.join(__dirname, AD);
(async () => {
  const srv = await serve();
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('page error:', e.message));
  await p.goto(`http://localhost:8799/ads/${AD}/ad.html`, { waitUntil: 'networkidle' });
  await p.evaluate(() => window.ready);
  const { DURATION, VOICE_STARTS } = await p.evaluate(() => ({ DURATION: window.DURATION, VOICE_STARTS: window.VOICE_STARTS }));
  console.log('duration', DURATION.toFixed(2), 's');
  const args = process.argv.slice(2), encodeOnly = args.includes('--encode-only');
  const stills = args.filter(a => a !== '--encode-only').map(Number);
  if (stills.length) {
    for (const t of stills) { await p.evaluate(t => renderFrame(t), t); await p.screenshot({ path: path.join(dir, `still-${t}.png`) }); }
  } else {
    const fdir = path.join(dir, 'frames');
    const have = fs.existsSync(fdir) ? fs.readdirSync(fdir).filter(f => f.endsWith('.jpg')).length : 0;
    const skipFrames = encodeOnly && have === Math.round(FPS * DURATION);
    if (encodeOnly && !skipFrames) console.log('frames missing or out of date, rendering them');
    if (!skipFrames) { fs.rmSync(fdir, { recursive: true, force: true }); fs.mkdirSync(fdir); }
    const n = Math.round(FPS * DURATION), t0 = Date.now();
    for (let i = 0; i < (skipFrames ? 0 : n); i++) {
      await p.evaluate(t => renderFrame(t), i / FPS);
      await p.screenshot({ path: path.join(fdir, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 92 });
      if (i % 60 === 0) console.log(`frame ${i}/${n} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
    }
    // Voiceover: each line placed at its start time, mixed, then normalised to social-media loudness
    const ids = Object.keys(VOICE_STARTS), vdir = path.join(dir, 'voice');
    const inputs = ids.flatMap(id => ['-i', path.join(vdir, id + '.wav')]);
    const delays = ids.map((id, i) => `[${i + 1}]adelay=${Math.round(VOICE_STARTS[id] * 1000)}:all=1[a${i}]`).join(';');
    // Optional background music (music/music.wav): quieter overall, and ducked further whenever the voice speaks
    const musicFile = path.join(dir, 'music', 'music.wav'), hasMusic = fs.existsSync(musicFile);
    const voiceMix = `${delays};${ids.map((_, i) => `[a${i}]`).join('')}amix=inputs=${ids.length}:normalize=0,apad`;
    const mix = hasMusic
      ? `${voiceMix},asplit=2[vo][vsc];[${ids.length + 1}]volume=${process.env.MUSIC_VOL || 0.22}[m0];[m0][vsc]sidechaincompress=threshold=0.012:ratio=6:attack=25:release=450[mduck];` +
        `[vo][mduck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]`
      : `${voiceMix},loudnorm=I=-14:TP=-1.5:LRA=11[aout]`;
    if (hasMusic) { inputs.push('-i', musicFile); console.log('mixing in music:', musicFile); }
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(fdir, 'f%04d.jpg'), ...inputs,
      '-filter_complex', mix, '-map', '0:v', '-map', '[aout]', '-t', DURATION.toFixed(3),
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
      '-movflags', '+faststart', path.join(dir, 'weeekone-ad.mp4')]);
    console.log('done:', path.join(dir, 'weeekone-ad.mp4'));
  }
  await b.close(); srv.close();
})();
