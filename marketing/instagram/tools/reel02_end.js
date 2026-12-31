const {chromium}=require('playwright');const fs=require('fs');
const L=h=>fs.readFileSync('public/brand/garon-logo-dark.svg','utf8').replace('<svg',`<svg height="${h}"`);
const F=`<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wght@300;400&family=Montserrat:wght@400;500&display=swap" rel="stylesheet"><style>*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;color:#f6f2ea;text-align:center}</style>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(F+`<div style="position:absolute;inset:0;background:rgba(24,19,14,.62)"></div><div style="position:absolute;left:0;right:0;top:600px">${L(230)}<div style="width:110px;height:3px;background:#d6b98a;margin:56px auto 50px"></div><div style="font-family:'Noto Serif Armenian';font-weight:300;font-size:74px;line-height:1.2">Լողավազանների<br>կառուցում</div><div style="font-family:Montserrat;font-weight:500;font-size:58px;margin-top:64px">+374 33 03 40 30</div><div style="font-family:Montserrat;font-size:32px;letter-spacing:.25em;margin-top:26px;color:#d6b98a">GARON.AM</div></div>`);
await p.waitForLoadState('networkidle').catch(()=>{});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:process.argv[2],omitBackground:true});await b.close();})();
