const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const mode = process.argv[2], only = process.argv[3] ? process.argv[3].split(',') : null;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const rec = fs.readFileSync(__dirname + '/rec.json', 'utf8');
  await p.addInitScript(`window.REC=${rec};`);
  await p.goto('file://' + __dirname + '/'+(process.env.PAGE||'reels.html')); await p.evaluate(() => document.fonts.ready);
  const dur = await p.evaluate(() => DUR());
  const wait = () => p.evaluate(async () => { await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); });
  fs.mkdirSync('stills', { recursive: true }); fs.mkdirSync('reels', { recursive: true });
  for (const n of Object.keys(dur)) {
    if (only && !only.includes(n)) continue;
    const d = dur[n];
    if (mode === 'stills') {
      for (const f of [.25, .5, .75, .97]) { await p.evaluate(([n, t]) => render(n, t), [n, d * f]); await wait(); await p.waitForTimeout(80);
        await p.screenshot({ path: `stills/${n}-${Math.round(f * 100)}.jpg`, type: 'jpeg', quality: 70 }); }
      console.log(n, d.toFixed(1)); continue;
    }
    const tmp = `reels/${n}.tmp.mp4`, frames = Math.round(d * 30);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', tmp]);
    for (let i = 0; i < frames; i++) {
      await p.evaluate(([n, t]) => render(n, t), [n, i / 30]); await wait();
      const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
    if (code === 0) fs.renameSync(tmp, `reels/${n}.mp4`); console.log(n, d.toFixed(1), code === 0 ? 'ok' : 'FAIL');
  }
  await b.close();
})();
