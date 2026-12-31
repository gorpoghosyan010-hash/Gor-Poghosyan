// Renovation single-image posts: interior render + smart caption band + logo in corner
const {chromium}=require('playwright');const fs=require('fs');const A='marketing/instagram/assets/ai/';
const img=f=>'data:image/jpeg;base64,'+fs.readFileSync(A+f).toString('base64');
const logo=(h,v)=>fs.readFileSync(`public/brand/garon-logo-${v}.svg`,'utf8').replace('<svg',`<svg height="${h}"`);
const F=`<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Armenian:wght@300;400&family=Noto+Sans+Armenian:wght@300;400&family=Montserrat:wght@400;500&display=swap" rel="stylesheet"><style>*{box-sizing:border-box}body{margin:0;width:1080px;height:1350px;position:relative;overflow:hidden;background:#e6e5e1;color:#1f2022;font-family:'Noto Sans Armenian'}</style>`;
const P=[
['render-1.jpg','Լավ ինտերիերը սկսվում է <span>լույսից</span>','Նախ որոշեք, թե որտեղից է գալիս լույսը և որտեղ եք նստելու երեկոյան։ Կահույքը հետո կգա։'],
['render-2.jpg','Լավ խոհանոցը <span>քայլերով է չափվում</span>','Սառնարանը, լվացարանը և սալօջախը պետք է իրար մոտ լինեն. ամեն ավելորդ քայլ ամեն օր կրկնվում է։'],
['render-3.jpg','Փոքր լոգասենյակը <span>կարող է մեծ թվալ</span>','Մեծ սալիկներ, քիչ կարեր, մեկ գույն պատին ու հատակին և կախովի կահույք. տարածքն ավելի լայն է երևում։'],
['render-4.jpg','Ննջասենյակում <span>ավելորդ ոչինչ</span>','Մեղմ գույներ, պատի մեջ թաքնված պահարաններ և լույս, որ աչքին չի խփում։'],
['render-5.jpg','Կարգուկանոնը <span>սկսվում է նախասրահից</span>','Կոշիկների, վերարկուների ու պայուսակների համար ներկառուցված պահարանը տունը մաքուր է պահում հենց մուտքից։'],
['render-6.jpg','Քար և փայտ՝ <span>մեկ պատի վրա</span>','Քարը սենյակին շուք է տալիս, փայտը՝ ջերմություն։ Միասին նրանք դառնում են սենյակի գլխավոր զարդը։'],
['render-7.jpg','Քար և փայտ՝ <span>մեկ սենյակում</span>','Քարը սենյակին շուք է տալիս, փայտը՝ ջերմություն։'],
];
const page=([im,h,t])=>`<div style="position:absolute;left:0;right:0;top:0;height:960px;background:url(${img(im)}) center 55%/cover"></div>
<div style="position:absolute;left:0;right:0;top:0;height:220px;background:linear-gradient(180deg,rgba(20,18,16,.45),rgba(20,18,16,0))"></div>
<div style="position:absolute;left:64px;top:56px">${logo(70,'dark')}</div>
<div style="position:absolute;left:0;top:948px;width:240px;height:12px;background:#a8864f"></div>
<div style="position:absolute;left:80px;right:80px;top:1010px"><div style="font-family:'Noto Serif Armenian';font-weight:300;font-size:58px;line-height:1.1">${h.replace('<span>','<span style="color:#a8864f">')}</div><div style="font-size:28px;line-height:1.45;color:#5f6064;font-weight:300;margin-top:20px">${t}</div></div>
<div style="position:absolute;right:80px;bottom:40px;font-family:Montserrat;font-size:18px;letter-spacing:.3em;color:#8a8b8f">ՎԵՐԱՆՈՐՈԳՈՒՄ · GARON.AM</div>`;
(async()=>{const out='social/posts/renders';fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(let i=0;i<P.length;i++){await p.setContent('<html><head>'+F+'</head><body>'+page(P[i])+'</body></html>');await p.waitForLoadState('networkidle').catch(()=>{});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:`${out}/0${i+1}.jpg`,type:'jpeg',quality:93});}
await b.close();})();
