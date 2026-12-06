const { chromium } = require('playwright');
const O = process.argv[2] + '/img/';
(async () => {
  const b = await chromium.launch({ args: ['--lang=en-GB'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, locale: 'en-GB' });
  await ctx.route('**/dashboard/dash.js*', async r => { const res = await r.fetch(); let t = await res.text();
    t = t.replace("one: 'gig', many: 'gigs'", "one: 'booking', many: 'bookings'"); r.fulfill({ response: res, body: t }); });
  let p = await ctx.newPage();
  await p.goto('http://localhost:8765/dashboard/?demo=1'); await p.waitForTimeout(2500);
  await p.screenshot({ path: O + 'dash-overview.png' });
  await p.click('[data-tab=calendar]'); await p.waitForTimeout(800); await p.screenshot({ path: O + 'dash-calendar.png' });
  const m = { viewport: { width: 412, height: 892 }, deviceScaleFactor: 2.62, locale: 'en-GB', isMobile: true, hasTouch: true };
  p = await b.newPage(m);
  await p.goto('http://localhost:8765/book/?u=demo&name=Maria%20Borg&tag=Singer%20%C2%B7%20Malta'); await p.waitForTimeout(2500);
  await p.screenshot({ path: O + 'book-page.png' });
  await b.close();
})();
