// GARON Instagram post/carousel renderer (1080x1350). Usage: require + render(outDir, slides)
const {chromium}=require('playwright');const fs=require('fs');
const t={bg:'#e6e5e1',ink:'#1f2022',mut:'#5f6064',acc:'#a8864f',lacc:'#d6b98a'};
const img=f=>'data:image/'+(f.endsWith('.png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64');
const logo=(h,v='light')=>fs.readFileSync(`public/brand/garon-logo-${v}.svg`,'utf8').replace('<svg',`<svg height="${h}"`);
const css=`<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wght@300;400&family=Noto+Sans+Armenian:wght@300;400;500&family=Montserrat:wght@400;500&display=swap" rel="stylesheet"><style>*{box-sizing:border-box}body{margin:0;width:1080px;height:1350px;background:${t.bg};color:${t.ink};font-family:'Noto Sans Armenian';position:relative;overflow:hidden}
.eb{font-family:Montserrat;font-size:22px;letter-spacing:.34em;color:${t.acc};font-weight:500;margin-bottom:24px}.h{font-family:'Noto Serif Armenian';font-weight:300;font-size:84px;line-height:1.08}.h span{color:${t.acc}}
.line{width:90px;height:2px;background:${t.acc};margin:32px 0 28px}.t{font-size:30px;line-height:1.5;color:${t.mut};font-weight:300}
.row{display:flex;gap:30px;padding:24px 0;border-top:1px solid rgba(31,32,34,.14)}.n{font-family:Montserrat;font-size:20px;letter-spacing:.2em;color:${t.acc};width:44px;padding-top:10px;flex:none}
.rt{font-family:'Noto Serif Armenian';font-size:38px;line-height:1.2}.rd{font-size:26px;color:${t.mut};font-weight:300;margin-top:6px;line-height:1.45}
.top{position:absolute;left:80px;right:80px;top:60px;display:flex;justify-content:space-between;align-items:center;font-family:Montserrat;font-size:20px;letter-spacing:.3em;color:${t.mut}}</style>`;
const num=(i,n)=>n>1?`${String(i).padStart(2,'0')} / ${String(n).padStart(2,'0')}`:'GARON.AM';
const L={
 // full-bleed photo, text bottom (variant A)
 full:(s,i,n)=>`<div style="position:absolute;inset:0;background:url(${img(s.img)}) ${s.pos||'center'}/cover"></div><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,18,16,.35) 0%,rgba(20,18,16,0) 22%,rgba(20,18,16,0) ${s.dark?30:42}%,rgba(20,18,16,${s.dark?.9:.8}) ${s.dark?78:100}%,rgba(20,18,16,${s.dark?.92:.8}) 100%)"></div>
 <div class="top" style="color:rgba(244,241,234,.85)"><div>${logo(66,'dark')}</div><div>${num(i,n)}</div></div>
 <div style="position:absolute;left:80px;right:80px;bottom:${s.swipe?130:90}px">${s.eb?`<div class="eb" style="color:${t.lacc}">${s.eb}</div>`:''}<div class="h" style="color:#f4f1ea;font-size:${s.fs||84}px">${s.h.replace(/<span>/g,`<span style="color:${t.lacc}">`)}</div>${s.t?`<div class="line" style="background:${t.lacc}"></div><div class="t" style="color:rgba(244,241,234,.86)">${s.t}</div>`:''}</div>
 ${s.swipe?`<div style="position:absolute;right:80px;bottom:70px;font-family:Montserrat;font-size:20px;letter-spacing:.3em;color:rgba(244,241,234,.8)">ԹԵՐԹԵՔ →</div>`:''}`,
 // cream with photo card on top
 card:(s,i,n)=>`<div class="top"><div>${logo(66)}</div><div>${num(i,n)}</div></div>
 <div style="position:absolute;left:70px;right:70px;top:160px;height:${s.ch||560}px;background:url(${img(s.img)}) ${s.pos||'center'}/cover;box-shadow:0 30px 60px rgba(0,0,0,.18)"></div><div style="position:absolute;left:70px;top:${160+(s.ch||560)-6}px;width:220px;height:12px;background:${t.acc}"></div>
 <div style="position:absolute;left:80px;right:80px;top:${160+(s.ch||560)+60}px">${s.eb?`<div class="eb">${s.eb}</div>`:''}${s.h?`<div class="h" style="font-size:${s.fs||64}px">${s.h}</div>`:''}${s.t?`<div class="line"></div><div class="t">${s.t}</div>`:''}${s.list?`<div style="margin-top:${s.h?30:0}px">${s.list.map(([a,d],k)=>`<div class="row"><div class="n">${a.split('|')[0]}</div><div><div class="rt">${a.split('|')[1]}</div><div class="rd">${d}</div></div></div>`).join('')}<div style="border-top:1px solid rgba(31,32,34,.14)"></div></div>`:''}</div>`,
 // cream text only
 text:(s,i,n)=>`<div class="top"><div>${logo(66)}</div><div>${num(i,n)}</div></div>
 <div style="position:absolute;left:80px;right:80px;top:${s.top||330}px">${s.q?`<div style="font-family:'Noto Serif Armenian';font-size:150px;line-height:.6;color:${t.acc}">«</div>`:''}${s.eb?`<div class="eb">${s.eb}</div>`:''}<div class="h" style="font-size:${s.fs||80}px;line-height:1.12">${s.h}</div>${s.t?`<div class="line"></div><div class="t">${s.t}</div>`:''}${s.list?`<div style="margin-top:40px">${s.list.map(([a,d])=>`<div class="row"><div class="n">${a.split('|')[0]}</div><div><div class="rt">${a.split('|')[1]}</div><div class="rd">${d}</div></div></div>`).join('')}<div style="border-top:1px solid rgba(31,32,34,.14)"></div></div>`:''}</div>`,
 // final contact slide
 cta:(s,i,n)=>`<div class="top"><div></div><div>${num(i,n)}</div></div>
 <div style="position:absolute;left:0;right:0;top:250px;text-align:center">${logo(150)}</div>
 <div style="position:absolute;left:80px;right:80px;top:560px;text-align:center"><div class="h" style="font-size:72px">${s.h||'Պատրա՞ստ եք <span>սկսել</span>'}</div><div style="width:90px;height:2px;background:${t.acc};margin:36px auto"></div><div style="font-family:Montserrat;font-size:22px;letter-spacing:.3em;color:${t.mut}">ԼՈՂԱՎԱԶԱՆՆԵՐ · ՏՆԵՐ · ՎԵՐԱՆՈՐՈԳՈՒՄ</div>
 <div style="margin:56px auto 0;display:inline-block;background:#fff;padding:34px 56px;box-shadow:0 20px 40px rgba(0,0,0,.08);border-left:10px solid ${t.acc}"><div style="font-family:Montserrat;font-size:54px;font-weight:500;letter-spacing:.03em">+374 33 03 40 30</div><div style="font-family:Montserrat;font-size:20px;letter-spacing:.3em;color:${t.acc};margin-top:14px">ԶԱՆԳ · WHATSAPP · VIBER · TELEGRAM</div></div>
 <div style="font-family:Montserrat;font-size:30px;letter-spacing:.2em;margin-top:50px">GARON.AM</div></div>`,
};
async function render(out,slides){fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
 for(let i=0;i<slides.length;i++){const s=slides[i];await p.setContent('<html><head>'+css+'</head><body>'+L[s.l](s,i+1,slides.length)+'</body></html>');await p.waitForLoadState('networkidle').catch(()=>{});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);await p.screenshot({path:`${out}/${String(i+1).padStart(2,'0')}.jpg`,type:'jpeg',quality:93});}
 await b.close();}
module.exports={render};
