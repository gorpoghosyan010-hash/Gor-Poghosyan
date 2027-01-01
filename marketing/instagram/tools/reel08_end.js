// node reel08_end.js <out.png>
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const logo = fs.readFileSync('public/brand/garon-logo-dark.svg', 'utf8').replace('<svg', '<svg height="230"');
  await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@300;400&family=Montserrat:wght@400;500&display=swap" rel="stylesheet"><style>body{margin:0;background:transparent;text-align:center;color:#fbf6ec;font-family:'Noto Sans Armenian'}</style><div style="padding-top:500px"><div style="font-weight:300;font-size:80px;line-height:1.3;letter-spacing:.02em">ՈՐՈՇԵՔ<br>ՎԵՐԱՆՈՐՈԳՈՒՄԻՑ<br>ԱՌԱՋ</div><div style="width:120px;height:2px;background:#d6b98a;margin:64px auto"></div>${logo}<div style="font-size:40px;margin-top:56px">Ամբողջական վերանորոգում</div><div style="font:500 44px Montserrat;margin-top:36px">+374 33 03 40 30</div><div style="font:400 32px Montserrat;letter-spacing:.2em;margin-top:28px;color:#d6b98a">GARON.AM</div></div>`);
  await p.waitForLoadState('networkidle').catch(() => {}); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: process.argv[2], omitBackground: true }); await b.close();
})();
