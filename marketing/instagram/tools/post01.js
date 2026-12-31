const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
const S='/tmp/claude-0/s/518614551105/scratchpad/';
const img=f=>'data:image/jpeg;base64,'+fs.readFileSync(f).toString('base64');
const t={bg:'#e6e5e1',ink:'#1f2022',mut:'#5f6064',acc:'#a8864f'};
const logo=(h,v='light')=>fs.readFileSync(`public/brand/garon-logo-${v}.svg`,'utf8').replace('<svg',`<svg height="${h}"`);
const css=`<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wght@300;400&family=Noto+Sans+Armenian:wght@300;400;500&family=Montserrat:wght@400;500&display=swap" rel="stylesheet"><style>*{box-sizing:border-box}body{margin:0;width:1080px;height:1350px;background:${t.bg};color:${t.ink};font-family:'Noto Sans Armenian';position:relative;overflow:hidden}
.eb{font-family:Montserrat;font-size:22px;letter-spacing:.34em;color:${t.acc};font-weight:500;margin-bottom:24px}.h{font-family:'Noto Serif Armenian';font-weight:300;font-size:92px;line-height:1.08}.h span{color:${t.acc}}
.line{width:90px;height:2px;background:${t.acc};margin:34px 0 30px}.t{font-size:30px;line-height:1.5;color:${t.mut};font-weight:300}
.dirs{font-family:Montserrat;font-size:20px;letter-spacing:.28em;color:${t.mut};margin-top:30px}</style>`;
const P=S+'ai/ext2.jpg';
const lead='Նախագծից մինչև բանալիների հանձնում՝ մեկ թիմ, մեկ պատասխանատու և հստակ պայմանավորվածություններ։';
const V={
'A':`<div style="position:absolute;inset:0;background:url(${img(P)}) center 35%/cover"></div><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,18,16,.35) 0%,rgba(20,18,16,0) 22%,rgba(20,18,16,0) 45%,rgba(20,18,16,.78) 100%)"></div>
<div style="position:absolute;left:80px;top:70px">${logo(70,'dark')}</div>
<div style="position:absolute;left:80px;right:80px;bottom:90px;color:#f4f1ea"><div class="eb" style="color:#d6b98a">GARON CONSTRUCTION</div><div class="h" style="color:#f4f1ea">Կառուցում ենք <span style="color:#d6b98a">վստահություն</span></div><div class="line" style="background:#d6b98a"></div><div class="t" style="color:rgba(244,241,234,.85)">${lead}</div></div>`,
'B':`<div style="position:absolute;left:70px;right:70px;top:160px;height:640px;background:url(${img(P)}) center 40%/cover;box-shadow:0 30px 60px rgba(0,0,0,.18)"></div><div style="position:absolute;left:70px;top:794px;width:220px;height:12px;background:${t.acc}"></div>
<div style="position:absolute;left:80px;right:80px;top:60px;display:flex;justify-content:space-between;align-items:center"><div>${logo(70)}</div><div style="font-family:Montserrat;font-size:20px;letter-spacing:.3em;color:${t.mut}">GARON.AM</div></div>
<div style="position:absolute;left:80px;right:80px;top:870px"><div class="h" style="font-size:80px">Կառուցում ենք <span>վստահություն</span></div><div class="line"></div><div class="t">${lead}</div></div>`,
'C':`<div style="position:absolute;left:0;right:0;top:0;height:1350px;background:url(${img(P)}) center 35%/cover"></div>
<div style="position:absolute;left:0;top:0;bottom:0;width:560px;background:${t.bg}"></div>
<div style="position:absolute;left:560px;top:0;bottom:0;width:6px;background:${t.acc}"></div>
<div style="position:absolute;left:70px;top:80px">${logo(66)}</div>
<div style="position:absolute;left:70px;width:440px;top:400px"><div class="eb">ՄԵՐ ՄԱՍԻՆ</div><div class="h" style="font-size:64px">Կառուցում ենք <span>վստահություն</span></div><div class="line"></div><div class="t" style="font-size:27px">${lead}</div><div class="dirs">ԼՈՂԱՎԱԶԱՆՆԵՐ<br>ՏՆԵՐ<br>ՎԵՐԱՆՈՐՈԳՈՒՄ</div></div>
<div style="position:absolute;left:70px;bottom:70px;font-family:Montserrat;font-size:20px;letter-spacing:.3em;color:${t.mut}">GARON.AM</div>`,
};
for(const k in V){await p.setContent('<html><head>'+css+'</head><body>'+V[k]+'</body></html>');await p.waitForLoadState('networkidle').catch(()=>{});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:'social/posts/p01/variant-'+k+'.jpg',type:'jpeg',quality:93});}
await b.close()})();
