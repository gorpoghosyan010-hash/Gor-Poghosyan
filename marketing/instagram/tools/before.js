// Full-bleed carousel: decide before renovation, 1080x1350. node marketing/instagram/tools/before.js
const { chromium } = require('playwright'); const fs = require('fs');
const S = [ // n, title lines, sub lines, x, y, width, size, theme, align
  [1, ['ՈՐՈՇԵՔ', 'ՎԵՐԱՆՈՐՈԳՈՒՄԻՑ', 'ԱՌԱՋ'], ['Հինգ բան, որ հետո դժվար է փոխել'], 0, 105, 1080, 64, 'd', 'center'],
  [2, ['ՄԱՀՃԱԿԱԼԻ', 'ՏԵՂԸ'], ['դրանից են կախված', 'վարդակներն ու լույսը'], 92, 150, 700, 80, 'l', 'left'],
  [3, ['ԾՈՐԱԿ՝', 'ՊԱՏԻ ՎՐԱ'], ['լվացարանն ազատ է,', 'խողովակները չեն երևում'], 300, 205, 700, 84, 'd', 'left'],
  [4, ['ԼՈՒՅՍԻ', 'ԳԾԵՐԸ'], ['լարերն անցկացվում են', 'առաստաղից առաջ'], 128, 370, 470, 78, 'l', 'left'],
  [5, ['ԴՈՒՌ՝', 'ՊԱՏԻ', 'ԳՈՒՅՆՈՎ'], ['երբ փակ է,', 'գրեթե չի երևում'], 110, 190, 490, 80, 'd', 'left'],
  [6, ['ՊԱՀԱՐԱՆԻ', 'ՉԱՓԸ'], ['որոշվում է դեռ', 'հատակագծում'], 158, 290, 390, 62, 'd', 'left'],
];
const dir = 'marketing/instagram/assets/before/', out = 'social/posts/before/';
(async () => {
  const b = await chromium.launch();
  await Promise.all(S.map(async ([n, T, U, x, y, w, s, th, al]) => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1350 } }), dk = th === 'd', c = dk ? '#2e2620' : '#f6efe4';
    const img = fs.readFileSync(dir + n + '.jpg').toString('base64');
    const lt = n === 3 || !dk, logo = fs.readFileSync(`public/brand/garon-logo${lt ? '-dark' : '-light'}.svg`, 'utf8').replace('<svg', '<svg height="92"');
    const line = `<i style="display:block;width:${n === 1 ? 200 : 150}px;height:2px;background:${c};opacity:.75;margin:${al === 'center' ? '0 auto' : '0'}"></i>`;
    await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@200;300;400&family=Montserrat:wght@200;300&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box}body{margin:0;width:1080px;height:1350px;position:relative;overflow:hidden;color:${c};font-family:Montserrat,'Noto Sans Armenian'}</style>
<img src="data:image/jpeg;base64,${img}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;text-align:${al}">${line}
<div style="font-weight:${dk ? 300 : 200};font-size:${s}px;line-height:1.17;letter-spacing:.02em;margin:${s * .42}px 0 ${U.length ? s * .3 : s * .42}px;white-space:nowrap">${T.map(t => t === '2027' ? `<span style="font-size:1.42em;line-height:1.1;font-weight:200">${t}</span>` : t).join('<br>')}</div>
${U.length ? `<div style="font-weight:${dk ? 400 : 300};font-size:${n === 6 || n === 4 ? 36 : 39}px;line-height:1.36;margin-bottom:${s * .42}px;white-space:nowrap">${U.join('<br>')}</div>` : ''}${line}</div>
<div style="position:absolute;${n >= 5 ? 'right' : 'left'}:46px;bottom:40px">${logo}</div>
${n === 1 ? `<div style="position:absolute;right:56px;bottom:92px;font-size:32px;font-weight:400">Թերթեք →</div>` : ''}`);
    await p.waitForLoadState('networkidle').catch(() => {}); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: `${out}0${n}.jpg`, type: 'jpeg', quality: 94 });
  }));
  await b.close();
})();
