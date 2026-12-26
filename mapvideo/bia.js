// Anh bia TikTok 1080x1920. node bia.js stories/map02/bia.json ../output/<slug>_bia.jpg
// Chu nam trong x 95-985, y 260-1500: khong bi cat o trang ca nhan (khung 3:4 o giua) va khong bi nut TikTok che.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,j,out]=process.argv,B=JSON.parse(fs.readFileSync(j)),D=path.dirname(path.resolve(j)),T=path.resolve(__dirname,'../template'),C=JSON.parse(fs.readFileSync(__dirname+'/donhang/congty.json'));
const b64=f=>`data:image/${f.endsWith('png')?'png':'jpeg'};base64,`+fs.readFileSync(f).toString('base64'),ph=k=>b64(`${D}/ph/${k}.jpg`);
const P=JSON.parse(fs.readFileSync(D+'/photos.json'));
const sdt=C.sdt.replace(/(\d{4})(\d{3})(\d{3})/,'$1 $2 $3');
const h=`<meta charset=utf-8><style>${fs.readFileSync(T+'/fonts.css','utf8')}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;background:#061226;color:#fff;font-family:'Be Vietnam Pro',sans-serif;font-weight:900}
.p{position:absolute;left:0;width:1080px;background-size:cover}.a{top:0;height:1010px;background-image:url(${ph(B.tren.anh)});background-position:${B.tren.vi_tri||'50% 50%'};clip-path:polygon(0 0,100% 0,100% 82%,0 100%)}
.b{top:828px;height:1092px;background-image:url(${ph(B.duoi.anh)});background-position:${B.duoi.vi_tri||'50% 50%'};clip-path:polygon(0 16.7%,100% 0,100% 100%,0 100%)}
.v{position:absolute;inset:0;background:linear-gradient(#04102499,#04102400 24%,#04102400 32%,#041024a0 50%,#04102430 66%,#041024e6 82%,#041024)}
svg.l{position:absolute;inset:0}
.x{position:absolute}.t{left:95px;font-size:150px;line-height:1;letter-spacing:-4px;text-shadow:0 8px 30px #000c,0 3px 6px #000c}
.y{color:#ffd21f}.r{left:95px;right:95px}
</style><body><div class="p a"></div><div class="p b"></div><div class=v></div>
<svg class=l width=1080 height=1920><path d="M0 1010L1080 828" stroke="#ffd21f" stroke-width="16"/></svg>
<div class=x style="left:95px;top:262px;display:flex;gap:14px;align-items:center;background:linear-gradient(150deg,#e8243f,#b80d28);border:3px solid #fff;border-radius:60px;padding:10px 28px 12px"><div><div style="font-size:23px;font-weight:700">Tư vấn: ${C.nguoi}</div><div style="font-size:42px;line-height:1.1">${sdt}</div></div></div>
<div class=x style="right:95px;top:266px;background:#fff;border-radius:16px;padding:12px 18px"><img src="${b64(T+'/logo.png')}" width=230 style="display:block"></div>
<div class="x t" style="top:640px">${B.tren.ten}</div>
<div class="x t y" style="top:985px;left:auto;right:95px">${B.duoi.ten}</div>
<div class="x" style="left:540px;top:905px;transform:translate(-50%,-50%) rotate(-9.5deg);width:128px;height:128px;border-radius:50%;background:#ffd21f;color:#0b2142;display:grid;place-items:center;font-size:62px;border:8px solid #fff;box-shadow:0 10px 30px #000a">VS</div>
<div class="x r" style="top:1190px;text-align:center"><div style="display:inline-block;background:#fff;color:#0b2142;font-size:50px;padding:10px 30px 14px;border-radius:14px">${B.dong1}</div>
<div style="font-size:94px;line-height:1.12;margin-top:20px;letter-spacing:-2px;white-space:nowrap;text-shadow:0 6px 24px #000">${B.dong2}</div></div><div style="position:absolute;left:0;right:0;top:1640px;text-align:center;font-size:19px;font-weight:500;color:#ffffff90">Ảnh: ${[...new Set([B.tren.anh,B.duoi.anh].map(k=>P[k].by&&P[k].by+' ('+P[k].lic+')').filter(Boolean))].join(' · ')}</div></body>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
 const o=await p.evaluate(()=>[...document.querySelectorAll('.x')].map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom,e.scrollWidth>e.clientWidth+1].map(v=>typeof v=='number'?Math.round(v):v)}));console.log(JSON.stringify(o));
 await p.screenshot({path:out,type:'jpeg',quality:95});await b.close()})();
