// Mau video DON HANG: qua dia cau -> bay toi noi lam viec -> anh dia diem -> thong tin don -> lien he. Noi dung lay tu don.json.
import {createEngine,LAYERS} from './engine.js';
import {count,TL,L,cx,w,cl,ss,out,win,camera,E,el,put,pop,glow,dot,pin,card,full,flag} from './ui.js';
const D=await (await fetch('don.json')).json(),PH=await (await fetch('photos.json')).json(),SP=await (await fetch(`tex/${D.spot}.json`)).json(),SG=D.spot_gan&&await (await fetch(`tex/${D.spot_gan}.json`)).json(),NG=D.gan,LG=D.luong,CH=D.chuong_trinh,C=D.cong_ty,N=D.noi,Q=D.cue;
const G=await createEngine(document.getElementById('gl'),{asia:LAYERS.asia,L1:LAYERS.L1,L2:LAYERS.L2,[SP.ten]:SP.box,...(SG?{[SG.ten]:SG.box}:{})});
const src=document.getElementById('src');document.querySelector('#call small').textContent='Tư vấn: '+C.nguoi;document.querySelector('#call b').textContent=D.sdt_hien;document.getElementById('web').textContent=C.web;
const s=id=>L[id].start,e=id=>L[id].end,AI=k=>/AI/.test(PH[k].lic),nB=D.canh.length,CT=D.chi_tiet||[],bs=D.canh.map((_,i)=>'b'+(i+1)),last=bs[nB-1];
const BY=[...new Set(Object.values(PH).filter(p=>p.by).map(p=>`${p.by} (${p.lic})`))],CRED='Ảnh vệ tinh: ESA WorldCover · Copernicus · NASA'+(BY.length?'<br>Ảnh: '+BY.map((n,i)=>n+(i==BY.length-1?'':i%2?'<br>':' · ')).join(''):'')+(Object.keys(PH).some(AI)?'<br>Ảnh minh hoạ: AI':'');
const cut=s('b1')-.35,c0=s('c1')-.15,y0=s('y1')-.05,z0=s('z1'),lE=CH?s('k0')-.15:y0,cE=LG?s('l1')-.15:lE,X=N.lon,Y=N.lat,Z=N.gan||1;
const GC=camera([[0,108,11,4.0,0],[cut*.35,113,17,2.7,0],[cut-.9,X-.8,Y-.6,1.5,0],[cut+.6,X,Y,1.262,0]]);
const mid=bs.slice(1).map((b,i)=>[s(b)+.6,X+(i%2?.05:-.05),Y,2.1*Z,46,i%2?18:-14]);
// nha may that: bay sat xuong nha may -> ga tau -> lui ra thay duong toi ga lon
const H=[],e1=NG&&e('b1');if(NG){const g=NG.ga,q=NG.den,a=(X+g.lon)/2,b=(Y+g.lat)/2;H.push([cut-.3,X,Y,20.5,0,0],[cut+1.5,X,Y,.9,18,0],[e1-.2,X,Y+.005,.062,42,-14]);if(g)H.push([s('b2')+1,a,b+.0042,.034,44,-10],[e('b2')-.1,a,b+.0038,.031,44,-14]);if(q)H.push([s('b3')+1.4,(X+q.lon)/2+.027,(Y+q.lat)/2+.030,.42,8,0],[c0+.6,(X+q.lon)/2+.026,(Y+q.lat)/2+.029,.41,8,0]);H.push([y0+.2,X,Y,.09,46,-20],[TL.total,X,Y,.16,44,-40])}
const CAM=NG?camera(H):camera([[cut-.3,X,Y,20.5,0,0],[Math.min(cut+2.2,e('b1')),X,Y,3.3*Z,34,6],...mid,[c0+.4,X,Y-.02,1.7*Z,50,-20],[y0,X,Y-.02,1.45*Z,50,-26],[TL.total,X,Y,2.3*Z,42,-48]].filter((k,i,a)=>!i||k[0]>a[i-1][0]+.05));
function outline(P,a){if(a<=0)return;for(const r of SP.vien){let seg=[];const fl=()=>{glow(seg,'#ffd34d',5,a);seg=[]};for(const q of [...r,r[0]]){const p=P(q[0],q[1]);if(p.ok&&Math.abs(p.x)<6000&&Math.abs(p.y)<6000)seg.push(p);else fl()}fl()}}
function frame(t){
 for(const k in E)E[k]._s=0;cx.clearRect(0,0,1080,1920);G.clear();let SR='';
 if(t<cut){
  const c=GC(t),P=G.globe({lon:c.lon,lat:c.lat,r:c.dist},t*.0022,1-ss((t-cut+1.6)/1.4));
  [[105.85,21.03,'#ffd34d',.3],[106.7,10.8,'#7ff0ff',.6]].forEach(([lo,la,col,d])=>{const g=ss((t-d)/1.7);if(g<=0)return;const pts=[];for(let i=0;i<=60*g;i++){const u=i/60,p=P(lo+(X-lo)*u,la+(Y-la)*u+4*Math.sin(Math.PI*u),1+.17*Math.sin(Math.PI*u));if(p.vis)pts.push(p)}glow(pts,col,6,.9*(1-ss((t-cut+.7)/.6)));if(pts.length&&g<1)dot(pts[pts.length-1],11,col)});
  [['QĐ. Hoàng Sa',112,16.5],['QĐ. Trường Sa',113.8,9.6]].forEach(([n,lo,la],i)=>{const p=P(lo,la);if(p.vis&&t<2)put(el('is'+i,'isl',n),p.x,p.y,1-ss((t-1.35)/.3),{raw:true})});
  pop('t1','title',(D.hook&&D.hook.chu)||`Tuyển <em>${D.so_nguoi}</em><br>đi Nhật làm việc`,540,470,t,-.5,cut-.1);
  pop('t2','head',(D.hook&&D.hook.phu)||D.cong_viec.toUpperCase(),540,1330,t,Math.min(1.1,cut*.4),cut-.1,{s:.86});
 }else{
  const P=G.map(CAM(t),{dim:.18});
  outline(P,ss((t-cut-1.1)/.7)*(NG?ss((CAM(t).dist-.5)/1.5):1));   // vien tinh ve tho, an di khi bay sat dat
  if(NG){const g=NG.ga,q=NG.den,a=P(X,Y),b=P(g.lon,g.lat),w2=s('b2'),w3=nB>2?s('b3'):c0;
   const line=(p0,p1,k,bend,col,wd,al)=>{const pts=[],mx=(p0.x+p1.x)/2-(p1.y-p0.y)*bend,my=(p0.y+p1.y)/2+(p1.x-p0.x)*bend;for(let i=0;i<=40*k;i++){const u=i/40,v=1-u;pts.push({x:v*v*p0.x+2*u*v*mx+u*u*p1.x,y:v*v*p0.y+2*u*v*my+u*u*p1.y})}glow(pts,col,wd,al)};
   if(t<w3)pin(P,X,Y,'pn',flag+NG.ten.toUpperCase(),'gold',t,cut+1.2,w3+.1,130,1.2);
   if(t>w2+.3&&t<w3+.4){line(a,b,out((t-w2-.4)/1.4),.12,'#ffd34d',9,win(t,w2+.3,w3));pin(P,g.lon,g.lat,'pg','🚉 '+g.ten+(g.phut?`<br><span style="color:#ffd34d">${g.phut}</span>`:''),'',t,w2+.9,w3,-185,1.1)}
   if(nB>2&&t>w3+.6&&t<c0+.4){const d=P(q.lon,q.lat);line(a,d,out((t-w3-1)/1.8),.12,'#ffd34d',9,win(t,w3+.8,c0));pin(P,X,Y,'pn2',flag+NG.ten.toUpperCase(),'gold',t,w3+.7,c0,60,1);pin(P,q.lon,q.lat,'pq','🚄 '+q.ten,'',t,w3+1.2,c0,40,1.05)}
  }else if(t<c0+.4)pin(P,X,Y,'pn',flag+N.ten.toUpperCase(),'gold',t,cut+.9,c0+.1,170,1.25);
  D.canh.forEach((c,i)=>{const a=s(bs[i])+(i?0:1),b=(i<nB-1?s(bs[i+1]):c0)+.05,A=c.anh||[],n=A.length;
   if(c.chu)pop('ct'+i,'title',c.chu,540,500,t,s(bs[i])+(i?.15:.6),b-.3);
   A.slice(0,2).forEach((h,k)=>{const ad=a+k*Math.max(.25,(b-a)*.35),o=n>1?{x:310+k*460,y:1320,w:420,h:450}:NG?{x:860,y:900,w:420,h:450}:{x:540,y:1320,w:680,h:450};card(`k${i}_${k}`,h.ten,(h.nhan||'')+(AI(h.ten)?' (minh hoạ)':''),t,ad,b,o)})});
  full('fe',D.anh_viec,t,c0,cE+.15);
  pop('r0','head',C.ten.toUpperCase()+' TUYỂN DỤNG',540,440,t,c0+.2,cE,{s:.9,z:4});
  const eC=CT.length?s('d1')-.05:cE;let y=D.dot?955:1010;
  [['r1','job y',D.so_nguoi,Q.so,150],D.tuoi&&['r2','job',`${D.tuoi[0]} – ${D.tuoi[1]} TUỔI`,Q.tuoi,130],['r3','job',D.cong_viec.toUpperCase(),Q.viec,130],['r4','job','📍 '+N.ten.toUpperCase()+', NHẬT BẢN',Q.noi,130]].filter(Boolean).forEach(([id,cls,h,q,dy])=>{pop(id,cls,h,540,y,t,q===Q.noi?wl('c1',q)-.05:w('c1',q)-.05,eC,{z:4});y+=dy});if(D.dot)pop('dot','job bonus',`TUYỂN LẦN THỨ ${D.dot}<small>Đơn hàng truyền thống</small>`,540,y+32,t,s('c2')-.05,cE,{z:4});
  CT.forEach((c,i)=>pop('d'+i,'job'+(c.noi_bat?' y':''),`<small class="nh">${c.nhan}</small>${c.chu}`,540,1430-(CT.length-1-i)*165,t,s('d'+(i+1))-.05,cE,{z:4,s:c.noi_bat?.8:1}));
  if(t>c0&&t<cE&&AI(D.anh_viec))SR='Ảnh minh hoạ';
  if(LG){const a=s('l1')-.15,b=lE;full('fl',LG.anh,t,a,b+.15);pop('l0','head','THU NHẬP MỖI THÁNG',540,440,t,a+.2,b,{s:.9,z:4});
   pop('l1','pay',`<small>LƯƠNG CƠ BẢN</small><b>${count(t,s('l1'),LG.co_ban.yen)}<u>yên</u></b><i>${LG.co_ban.vnd}</i>`,540,730,t,s('l1'),b,{z:4});
   pop('l2','pay y',`<small>${LG.thuc_nhan.nhan||'THỰC NHẬN'}</small><b>${count(t,s('l2'),LG.thuc_nhan.yen,1.4)}<u>yên</u></b><i>${LG.thuc_nhan.vnd}</i>`,540,1085,t,s('l2'),b,{z:4});
   if(LG.tang_ca)pop('l3','job bonus',`${LG.tang_ca.chu}<small>${LG.tang_ca.phu}</small>`,540,1370,t,s('l3')-.05,b,{z:4});if(t>a&&t<b)SR=LG.ghi_chu||''}
  if(CH){const a=lE;full('fk',CH.anh,t,a,y0+.15);pop('k0','head','CHƯƠNG TRÌNH '+CH.ten,540,440,t,a+.2,y0,{s:.95,z:4});pop('k00','chip gold',CH.phu,540,570,t,a+.8,y0,{z:4,s:1.05});
   (CH.y||[]).forEach((c,i)=>pop('ky'+i,'job'+(i?' y':''),c.chu,540,1180+i*150,t,s('k'+(i+1))-.05,y0,{z:4,s:i?.56:1}));if(t>a&&t<y0&&AI(CH.anh))SR='Ảnh minh hoạ'}
  pop('z1','title',`Đăng ký<br><em>đơn hàng ${N.ten}</em>`,540,460,t,y0+.15,999,{z:4});
  pop('z2','tel',`<img src="logo.png"><small>Gọi tư vấn & đăng ký: ${C.nguoi}</small><b>${D.sdt_hien}</b><i>${C.web}</i>`,540,860,t,y0+.3,999,{z:4});
  pop('z3','job',D.tom_tat,540,1200,t,y0+.7,999,{s:.8,z:4});
  pop('z4','head','＋ Theo dõi '+C.ten,540,1350,t,z0,999,{s:.85,z:4});
  pop('z5','chip',CRED,540,1520,t,z0+.3,999,{s:.74,z:4});
 }
 src.textContent=SR;src.style.opacity=SR?.95:0;
 const f=1-Math.abs(t-cut)/.16;if(f>0){cx.save();cx.globalAlpha=f*.5;cx.fillStyle='#cfeaff';cx.fillRect(0,0,1080,1920);cx.restore()}
 for(const k in E)if(!E[k]._s)E[k].style.opacity=0;
}
// tu xuat hien LAN CUOI trong cau (ten noi lam viec nam cuoi cau tuyen dung)
function wl(id,ph){const n=x=>x.toLowerCase().replace(/[.,?!:]/g,''),p=n(ph).split(' '),W=L[id].words;for(let i=W.length-1;i>=0;i--)if(p.every((x,k)=>W[i+k]&&n(W[i+k][1])===x))return W[i][0];throw Error('khong thay "'+ph+'" trong '+id)}
await Promise.all(Object.keys(PH).map(k=>{const i=new Image();i.src=`ph/${k}.jpg`;return i.decode()}));await document.fonts.ready;
window.TOTAL=TL.total;window.render=frame;
window.SFX={whoosh:[cut,...bs.slice(1).map(s),c0,...(LG?[cE]:[]),...(CH?[lE]:[]),y0],impact:[.02,c0+.2],pop:D.canh.flatMap((c,i)=>[s(bs[i])+(i?0:1)]),ding:[w('c1',Q.so),...(D.tuoi?[w('c1',Q.tuoi)]:[]),w('c1',Q.viec),wl('c1',Q.noi),...CT.map((_,i)=>s('d'+(i+1))),...(D.dot?[s('c2')]:[]),...(LG?['l1','l2','l3'].filter(k=>L[k]).map(s):[]),...((CH&&CH.y)||[]).map((_,i)=>s('k'+(i+1))),y0+.3,z0]};
window.READY=1;
