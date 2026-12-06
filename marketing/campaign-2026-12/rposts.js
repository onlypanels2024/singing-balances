const { chromium } = require('playwright');
const only = process.argv[2] ? process.argv[2].split(',') : null;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + __dirname + '/posts.html'); await p.evaluate(() => document.fonts.ready);
  for (const n of await p.evaluate(() => NAMES)) {
    if (only && !only.some(o => n.startsWith(o))) continue;
    const [w, h] = await p.evaluate(n => show(n), n);
    await p.setViewportSize({ width: w, height: h });
    await p.evaluate(async () => { await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); });
    await p.waitForTimeout(150);
    await p.screenshot({ path: `out/${n}.png` });
  }
  await b.close();
})();
