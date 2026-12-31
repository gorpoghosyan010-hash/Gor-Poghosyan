// Word overlays for reel04 (transparent 1080x1920 PNG each). node marketing/instagram/tools/reel04_words.js <outdir>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const W = [['a1', 'ԴՈՒՔ', 320, 150, '#1f1c19'], ['a2', 'ՊԱՏԿԵՐԱՑՐԵՔ', 495, 96, '#1f1c19'], ['b1', 'ՄԵՆՔ', 320, 150, '#ecd3a4'], ['b2', 'ԿԿԱՌՈՒՑԵՆՔ', 495, 96, '#ecd3a4']];
  for (const [n, t, y, s, c] of W) {
    await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wdth,wght@75,600&display=swap" rel="stylesheet"><style>*{margin:0}body{background:transparent}div{position:absolute;left:0;width:1064px;top:${y}px;text-align:center;font:600 ${s}px/1.25 'Noto Serif Armenian';font-stretch:75%;letter-spacing:.01em;color:${c}}</style><div>${t}</div>`);
    await p.waitForLoadState('networkidle').catch(() => {});
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    await p.screenshot({ path: `${process.argv[2]}/${n}.png`, omitBackground: true });
  }
  await b.close();
})();
