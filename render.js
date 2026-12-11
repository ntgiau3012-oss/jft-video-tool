// Usage: node render.js WORKDIR OUT.mp4   (WORKDIR has index.html, episode.js, timeline.js, audio.wav)
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
const [wd,out]=process.argv.slice(2).map(p=>path.resolve(p));
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
pg.on('pageerror',e=>{console.error('PAGE ERROR',e.message);process.exit(1)});
await pg.goto('file://'+wd+'/index.html');await pg.evaluate(()=>document.fonts.ready);
if(process.env.PREVIEW){for(const t of process.env.PREVIEW.split(',')){await pg.evaluate(t=>render(+t),t);await pg.screenshot({path:`${wd}/preview_${t}.png`})}await b.close();return}
const T=await pg.evaluate(()=>TOTAL),FPS=30,n=Math.round(T*FPS);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',''+FPS,'-i','-','-i',wd+'/audio.wav','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){await pg.evaluate(t=>render(t),i/FPS);const buf=await pg.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300===0)console.log(`frame ${i}/${n}`)}
ff.stdin.end();ff.on('close',c=>{console.log(c===0?'OK '+out:'ffmpeg failed '+c);b.close();process.exit(c)})})();
