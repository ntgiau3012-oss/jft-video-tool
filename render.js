// Usage: node render.js WORKDIR OUT.mp4   (WORKDIR has index.html, episode.js, timeline.js, audio.wav)
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
const [wd,out]=process.argv.slice(2).map(p=>path.resolve(p));
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
pg.on('pageerror',e=>{console.error('PAGE ERROR',e.message);process.exit(1)});
await pg.goto('file://'+wd+'/index.html');await pg.evaluate(()=>document.fonts.ready);
if(process.env.PREVIEW){for(const t of process.env.PREVIEW.split(',')){await pg.evaluate(t=>render(+t),t);await pg.screenshot({path:`${wd}/preview_${t}.png`})}await b.close();return}
const T=await pg.evaluate(()=>TOTAL),FPS=30,n=Math.round(T*FPS);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',''+FPS,'-i','-','-i',wd+'/audio.wav','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
// Nhiều trình duyệt chụp song song, khung hình vẫn được ghi đúng thứ tự
const J=Math.max(1,Math.min(+process.env.JOBS||require('os').cpus().length-1,8)),done=new Map();let next=0,wrote=0;
const work=async()=>{const wb=await chromium.launch();const p=await wb.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>{console.error('PAGE ERROR',e.message);process.exit(1)});
 await p.goto('file://'+wd+'/index.html');await p.evaluate(()=>document.fonts.ready);
 while(next<n){if(next-wrote>90){await new Promise(r=>setTimeout(r,20));continue}
  const i=next++;await p.evaluate(t=>render(t),i/FPS);done.set(i,await p.screenshot({type:'jpeg',quality:95}))}
 await wb.close()};
const writer=async()=>{while(wrote<n){const buf=done.get(wrote);if(!buf){await new Promise(r=>setTimeout(r,5));continue}
 done.delete(wrote);if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(wrote%300===0)console.log(`frame ${wrote}/${n}`);wrote++}};
await Promise.all([writer(),...Array.from({length:J},work)]);
ff.stdin.end();ff.on('close',c=>{console.log(c===0?'OK '+out:'ffmpeg failed '+c);b.close();process.exit(c)})})().catch(e=>{console.error(e);process.exit(1)});
