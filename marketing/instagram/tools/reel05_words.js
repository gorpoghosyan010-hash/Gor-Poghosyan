// Word overlays for reel05 (transparent 1080x1920 PNG each). node marketing/instagram/tools/reel05_words.js <outdir>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const W = [['a1','ՍԿԶԲՈՒՄ',178,100,'#1f1c19'],['a2','ԳԾԱԳԻՐ',298,100,'#1f1c19'],['b1','ՀԵՏՈ',178,100,'#7d5526'],['b2','ՏՈՒՆ',298,100,'#7d5526']];
  for (const [n, t, y, s, c] of W) {
    await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wdth,wght@75,600&display=swap" rel="stylesheet"><style>*{margin:0}body{background:transparent}div{position:absolute;left:0;width:1080px;top:${y}px;text-align:center;font:600 ${s}px/1.25 'Noto Serif Armenian';font-stretch:75%;letter-spacing:.01em;color:${c}}</style><div>${t}</div>`);
    await p.waitForLoadState('networkidle').catch(() => {});
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    await p.screenshot({ path: `${process.argv[2]}/${n}.png`, omitBackground: true });
  }
  await b.close();
})();
