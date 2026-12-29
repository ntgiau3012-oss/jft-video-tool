// node tools/check_safe.js WORKDIR -> báo chữ lấn vùng bị TikTok che/cắt hoặc đè lên nhau, tại cuối mỗi câu đọc
const {chromium}=require('playwright'),path=require('path'),http=require('http'),fs=require('fs');const wd=path.resolve(process.argv[2]);
const MT={'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css','.jpg':'image/jpeg','.png':'image/png'};
const srv=http.createServer((q,a)=>{const f=path.join(wd,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(wd)||!fs.existsSync(f))return a.writeHead(404).end();a.writeHead(200,{'content-type':MT[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(a)}).listen(0,'127.0.0.1',async()=>{
const T=JSON.parse(fs.readFileSync(wd+'/timeline.js','utf8').slice(10,-1)),ts=T.scenes.flatMap(g=>g.segs.map(s=>s.end-.2)),J=3;let bad=0;
await Promise.all([...Array(J)].map(async(_,j)=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);await p.waitForFunction('window.READY',null,{timeout:120000});
for(let i=j;i<ts.length;i+=J){const R=await p.evaluate(async t=>{await render(t);const B=[],add=(k,r,s)=>{if(r.width>2&&r.height>2)B.push({k,l:r.left,r:r.right,t:r.top,b:r.bottom,s:s.slice(0,40)})};
const txt=n=>{const g=document.createRange();g.selectNodeContents(n);return g.getBoundingClientRect()};
for(const d of document.querySelectorAll('#ov>*'))if(d.style.display!=='none'&&+d.style.opacity>.6){if(d.matches('.media,.pin,.clip,.doc'))continue;if(d.matches('.title')){for(const l of d.querySelectorAll('.scr,.ln'))add('title',txt(l),l.textContent)}else add(d.className,(d.matches('.count')?d.querySelector('.n'):d).getBoundingClientRect(),d.matches('.count')?'số đếm':d.textContent)}
for(const k of['cap','note','foot','brand']){const d=document.getElementById(k);if(d.textContent.trim())add(k,txt(d),d.textContent)}
document.querySelectorAll('#svg text').forEach(d=>add('svg',d.getBoundingClientRect(),d.textContent));const o=[];
for(const x of B){if(x.l<60||x.r>1020)o.push(['MÉP',x]);if(x.t<223)o.push(['TRÊN',x]);if(x.b>1650)o.push(['DƯỚI',x]);if(x.r>903&&x.b>1045)o.push(['NÚT',x])}
for(let a=0;a<B.length;a++)for(let c=a+1;c<B.length;c++){const x=B[a],y=B[c];if(x.k===y.k&&(x.k==='title'||x.k==='svg'))continue;const w=Math.min(x.r,y.r)-Math.max(x.l,y.l),h=Math.min(x.b,y.b)-Math.max(x.t,y.t);if(w>6&&h>8)o.push([`ĐÈ ${Math.round(h)}px: ${y.k} "${y.s}"`,x])}
return o.map(([m,x])=>`${m} | ${x.k} "${x.s}" [${[x.l,x.t,x.r,x.b].map(Math.round)}]`)},ts[i]);for(const r of R){bad++;console.log(ts[i].toFixed(2),r)}}await b.close()}));
console.log(bad?`${bad} lỗi`:`Đạt: ${ts.length} mốc, không chữ nào bị che`);process.exit(bad?1:0)});
