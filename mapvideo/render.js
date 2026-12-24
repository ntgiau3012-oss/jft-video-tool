// node render.js WORKDIR OUT.mp4 | PREVIEW=1,2,3 node render.js WORKDIR  — chia N tien trinh render song song
const {chromium}=require('playwright'),{spawn}=require('child_process'),http=require('http'),fs=require('fs'),path=require('path');
const wd=path.resolve(process.argv[2]),out=process.argv[3]&&path.resolve(process.argv[3]),FPS=30,N=+process.env.WORKERS||4;
const MT={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'};
const srv=http.createServer((q,r)=>{const f=path.join(wd,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(wd)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MT[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
const run=(c,a)=>new Promise((ok,no)=>spawn(c,a,{stdio:'inherit'}).on('close',x=>x?no(Error(c+' '+x)):ok()));
async function page(){const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error('PAGE ERROR',e.message);process.exit(1)});p.on('console',m=>{if(m.type()==='error'||/THREE/.test(m.text()))console.error(m.text().slice(0,900))});
 await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);await p.waitForFunction('window.READY',null,{timeout:120000});return[b,p]}
(async()=>{await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 if(process.env.PREVIEW){const T=process.env.PREVIEW.split(',');await Promise.all([...Array(Math.min(N,T.length))].map(async(_,k)=>{const[b,p]=await page();if(!k)fs.writeFileSync(wd+'/sfx.json',JSON.stringify(await p.evaluate(()=>SFX)));for(let i=k;i<T.length;i+=N){const t0=Date.now();await p.evaluate(t=>render(t),+T[i]);await p.screenshot({path:`${wd}/pv_${String(i).padStart(2,'0')}.jpg`,type:'jpeg',quality:88});if(i<N)console.log(T[i],Date.now()-t0,'ms')}await b.close()}));process.exit(0)}
 const total=JSON.parse(fs.readFileSync(wd+'/timeline.json')).total,n=Math.round(total*FPS),st=Date.now();let done=0;
 // moi tien trinh 1 doan lien tuc -> noi lai khong ma hoa lai
 const M=N*3,seg=[...Array(M)].map((_,k)=>[Math.round(n*k/M),Math.round(n*(k+1)/M),`${wd}/seg${String(k).padStart(2,'0')}.mp4`]),q=seg.slice();
 await Promise.all([...Array(N)].map(async()=>{const[b,p]=await page();let s;while(s=q.shift()){const[a,z,f]=s;const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',''+FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','19','-threads','1','-pix_fmt','yuv420p',f],{stdio:['pipe','inherit','inherit']});
  for(let i=a;i<z;i++){await p.evaluate(t=>render(t),i/FPS);const u=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(u))await new Promise(r=>ff.stdin.once('drain',r));if(++done%200===0)console.log(`${done}/${n} ${((Date.now()-st)/1e3).toFixed(0)}s`)}
  ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(Error('ffmpeg')):r()))}await b.close()}));
 fs.writeFileSync(wd+'/list.txt',seg.map(s=>`file '${s[2]}'`).join('\n'));
 await run('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',wd+'/list.txt','-i',wd+'/audio.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out]);console.log('OK',out);process.exit(0)})();
