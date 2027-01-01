// Subtitles and end card as transparent PNGs at a given pixel scale. node reel07_text.js <dir> <scale>
const { chromium } = require('playwright'); const fs = require('fs'); const [d, k] = process.argv.slice(2);
(async () => {
  const L = JSON.parse(fs.readFileSync(d + '/text.json')), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: +k });
  const logo = fs.readFileSync('public/brand/garon-logo-dark.svg', 'utf8').replace('<svg', '<svg height="270"');
  const F = `<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;500&family=Noto+Serif+Armenian:wght@300&family=Montserrat:wght@400&display=swap" rel="stylesheet"><style>body{margin:0;background:transparent;text-align:center}.s{width:1080px;height:170px;display:flex;align-items:center;justify-content:center;font:500 47px/1.3 'Noto Sans Armenian';color:#fbf6ec;text-shadow:0 2px 14px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}.k{color:#2b2520;text-shadow:none}</style>`;
  const ready = async () => { await p.waitForLoadState('networkidle').catch(() => {}); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); };
  await p.setContent(F + L.map((x, i) => `<div class="s ${x.k ? 'k' : ''}" id="s${i}">${x.t}</div>`).join('')); await ready();
  for (let i = 0; i < L.length; i++) await p.locator('#s' + i).screenshot({ path: `${d}/s${i}.png`, omitBackground: true });
  await p.setContent(F + `<div style="padding-top:640px;color:#f6f0e4">${logo}<div style="width:120px;height:2px;background:#d6b98a;margin:60px auto 52px"></div><div style="font:300 52px/1.45 'Noto Serif Armenian'">Նախ՝ նախագիծ,<br>հետո՝ շինարարություն</div><div style="font:400 44px Montserrat;letter-spacing:.2em;margin-top:70px;color:#d6b98a">GARON.AM</div></div>`); await ready();
  await p.screenshot({ path: d + '/end.png', omitBackground: true }); await b.close();
})();
