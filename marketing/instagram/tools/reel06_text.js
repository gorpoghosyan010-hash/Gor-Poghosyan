// Renders text overlays listed in <dir>/text.json to transparent PNGs cropped to content. node reel06_text.js <dir>
const { chromium } = require('playwright'); const fs = require('fs'); const d = process.argv[2];
(async () => {
  const L = JSON.parse(fs.readFileSync(d + '/text.json')), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 600 } });
  await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;500;600&display=swap" rel="stylesheet"><style>div{padding:14px}body{margin:0;background:transparent;font-family:'Noto Sans Armenian'}span{display:inline-block;white-space:nowrap}
.t{font-weight:400;font-size:76px;line-height:1.18;letter-spacing:.02em;padding:6px}.d{color:#2e2620}.l{color:#f8f1e6}
.c{font-weight:600;font-size:47px;color:#fff;background:rgba(30,24,19,.82);border-radius:22px;padding:14px 30px 16px}
.p{font-weight:500;font-size:36px;color:#2e2620;background:#f6ead2;border-radius:40px;padding:9px 26px 11px}</style>` + L.map(x => `<div><span id="${x.id}" class="${x.cls}">${x.html}</span></div>`).join(''));
  await p.waitForLoadState('networkidle').catch(() => {}); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  for (const x of L) await p.locator('#' + x.id).screenshot({ path: `${d}/${x.id}.png`, omitBackground: true });
  await b.close();
})();
