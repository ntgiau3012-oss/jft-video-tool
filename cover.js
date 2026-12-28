// Usage: node cover.js WORKDIR OUT.png   (chạy sau make.sh; tập cần có trường "cover")
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const [wd,out]=process.argv.slice(2).map(p=>path.resolve(p));
(async()=>{fs.copyFileSync(path.join(__dirname,'template/cover.html'),wd+'/cover.html');
const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
pg.on('pageerror',e=>{console.error('PAGE ERROR',e.message);process.exit(1)});
await pg.goto('file://'+wd+'/cover.html');await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(200);
await pg.screenshot({path:out});await b.close();console.log('OK '+out)})().catch(e=>{console.error(e);process.exit(1)});
