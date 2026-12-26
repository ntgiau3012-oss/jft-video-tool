// TP.HCM moi va Tokyo: ban can dat dai - dan so - tui tien -> metro -> nguoi tre -> don hang Hiroshima
import {createEngine,LAYERS} from './engine.js';
import {TL,L,cx,w,cl,ss,out,back,win,vn,count,camera,E,el,put,pop,glow,dot,pin,card,full,flag} from './ui.js';
const J=async f=>await (await fetch(f)).json(),PH=await J('photos.json'),HC=await J('tex/hcm.json'),TKY=await J('tex/spot_13955_3568.json');
const G=await createEngine(document.getElementById('gl'),{asia:LAYERS.asia,L1:LAYERS.L1,L2:LAYERS.L2,hiro:LAYERS.hiro,[TKY.ten]:TKY.box,hcm:HC.box});
const src=document.getElementById('src'),IM={},s=id=>L[id].start,e=id=>L[id].end,AX=1.21;
const BY=[...new Set(Object.values(PH).map(p=>p.by).filter(Boolean))],CRED='Ảnh vệ tinh: ESA WorldCover · Copernicus · NASA<br>Ảnh (CC BY 2.0): '+BY.map((n,i)=>n+(i==BY.length-1?'':i%4==2?'<br>':' · ')).join('')+'<br>Ảnh minh hoạ: Canva AI';
const HN=[105.85,21.03],SG=[106.7,10.8],TK=[139.75,35.68],vf='<svg width="42" height="28" style="vertical-align:-3px;margin-right:12px"><rect width="42" height="28" rx="4" fill="#da251d"/><path fill="#ff0" d="M21 5l2.1 6.4h6.8l-5.5 4 2.1 6.4-5.5-4-5.5 4 2.1-6.4-5.5-4h6.8z"/></svg>';
const METRO=[[106.698,10.772],[106.703,10.7762],[106.7078,10.7815],[106.7155,10.796],[106.7232,10.7985],[106.7335,10.8005],[106.7425,10.8022],[106.7555,10.8085],[106.7585,10.8215],[106.764,10.8325],[106.772,10.8465],[106.789,10.859],[106.801,10.8662],[106.814,10.8795]];
// ---------- moc canh
const c0=s('a2')-.1,c1=s('c1')-.2,cd=s('d1')-.15,cf=s('f1')-.15,cg=s('g1')-.15,cg2=s('g2')-.1,ch=s('h1')-.15,cj=s('j1')-.15,q0=s('j3')-.05;
const w1=w('e2','Còn Tokyo'),tb=w('c2','gấp ba');
const GC=camera([[c0-.2,107,11.5,2.6,0],[c0+1.2,120,24,2.5,0],[e('a2'),136,33,2.05,0],[s('b1')+1.6,124,24,3.1,0],[e('b1')-.6,112,14,2.6,0],[c1+.5,106.9,10.9,1.3,0]]);
const CH=camera([[c1-.3,106.95,10.85,9,0,0],[c1+1.6,106.95,10.62,4.7,8,0],[e('c1'),106.95,10.6,4.4,14,0],[tb,106.95,10.7,4.2,4,0],[cd+.3,106.95,10.7,4.05,6,0]]);
const CJ=camera([[cd-.2,139.6,35.62,4.2,20,0],[s('e1'),139.65,35.6,2.7,40,-14],[s('e2'),139.7,35.58,2.2,48,-22],[cf,139.75,35.6,1.7,54,-34],
 [cg-.1,139.72,35.55,3.0,20,0],[cg2,139.76,35.66,.95,46,18],[ch,139.73,35.6,1.8,50,-10],[e('h1'),139.72,35.62,1.35,56,8],[s('h2')+.6,139.6,35.4,3.4,30,10],[e('h2'),138.6,35.6,6,28,6],[s('h3')+1.5,135.6,34.2,21,6,0],[e('h3'),136,34.6,18.5,10,3],
 [s('i1')+1.6,138.73,35.32,1.5,66,-6],[e('i1'),138.73,35.34,1.2,70,14],[cj,138.75,35.36,1.05,71,34]]);
const CI=camera([[cj-.2,133.2,34.4,7,16,0],[cj+1.8,132.6,34.35,2.6,40,4],[s('j2'),132.47,34.33,1.7,50,-8],[q0,132.45,34.33,1.25,54,-26],[TL.total,132.46,34.33,1.9,46,-50]]);
// ---------- ve
function outline(P,V,a,col='#ffd34d',wd=5){if(a<=0)return;for(const r of V){let g=[];const fl=()=>{glow(g,col,wd,a);g=[]};for(const q of [...r,r[0]]){const p=P(q[0],q[1]);if(p.ok&&Math.abs(p.x)<5000&&Math.abs(p.y)<5000)g.push(p);else fl()}fl()}}
// Tokyo dat dung ti le len ban do TP.HCM (km that)
const TM=TKY.vien.reduce((a,b)=>b.length>a.length?b:a),tc=[139.42,35.7];
function tokyoAt(P,lo,la,rot,a,col,lab){if(a<=0)return;const q=TM.map(([x,y])=>{const X=(x-tc[0])*111.32*.812,Y=(y-tc[1])*111,c=Math.cos(rot),n=Math.sin(rot);return P(lo+(X*c-Y*n)/109.3,la+(X*n+Y*c)/110.6)});
 cx.save();cx.globalAlpha=a*.62;cx.fillStyle=col;cx.beginPath();q.forEach((p,i)=>i?cx.lineTo(p.x,p.y):cx.moveTo(p.x,p.y));cx.closePath();cx.fill();cx.globalAlpha=a;cx.lineWidth=4;cx.strokeStyle='#fff';cx.stroke();cx.restore();if(lab){const p=P(lo,la);txt(lab,p.x,p.y+14,38,a)}}
function txt(t,x,y,z,a=1,col='#fff',al='center'){cx.save();cx.globalAlpha=cl(a);cx.font=`900 ${z}px 'Be Vietnam Pro'`;cx.textAlign=al;cx.shadowColor='#000';cx.shadowBlur=14;cx.fillStyle=col;cx.fillText(t,x,y);cx.restore()}
function rr(x,y,W,H,r){cx.beginPath();cx.roundRect(x,y,W,H,r)}
// chu/khung dat theo toa do that (da nam trong vung an toan)
function at(id,cls,html,x,y,t,a,b,o={}){const v=win(t,a,b,.18,.25);if(v<=0)return;const d=el(id,cls,html);put(d,x,y+(1-out((t-a)/.45))*40,v,{z:3,...o,s:(o.s||.85)*(.8+.2*back((t-a)/.45))})}
const pic=(id,k,lab,x,y,W,H,t,a,b,z=2)=>card(id,k,lab+(PH[k].lic.includes('AI')&&W>260?' (minh hoạ)':''),t,a,b,{fix:true,x,y,w:W,h:H,z});
const shade=a=>{if(a>0){cx.save();cx.globalAlpha=a;cx.fillStyle='#020a1a';cx.fillRect(0,0,1080,1920);cx.restore()}};
// can dia: tilt>0 = ben phai (Tokyo) nang hon
function scale(x,y,k,tilt,a){if(a<=0)return;cx.save();cx.globalAlpha=a;cx.translate(x,y);cx.scale(k,k);const gd=cx.createLinearGradient(-330,0,330,0);gd.addColorStop(0,'#f3d58a');gd.addColorStop(.5,'#c89a45');gd.addColorStop(1,'#f3d58a');cx.shadowColor='#000a';cx.shadowBlur=24;cx.fillStyle=gd;cx.strokeStyle=gd;
 rr(-11,-20,22,520,8);cx.fill();rr(-130,490,260,26,12);cx.fill();cx.beginPath();cx.arc(0,-22,24,0,7);cx.fill();
 cx.save();cx.rotate(tilt);rr(-300,-9,600,18,9);cx.fill();cx.restore();
 [[-1,'ubnd'],[1,'shibuya']].forEach(([q,im])=>{const X=q*290*Math.cos(tilt),Y=q*290*Math.sin(tilt);cx.lineWidth=4;cx.beginPath();cx.moveTo(X-105,Y+215);cx.lineTo(X,Y);cx.lineTo(X+105,Y+215);cx.stroke();
  const I=IM[im],h=140,W=200;cx.save();rr(X-W/2,Y+75,W,h,12);cx.clip();const r=Math.max(W/I.width,h/I.height);cx.drawImage(I,X-I.width*r/2,Y+75+h/2-I.height*r/2,I.width*r,I.height*r);cx.restore();cx.strokeStyle='#fff';rr(X-W/2,Y+75,W,h,12);cx.stroke();cx.strokeStyle=gd;
  cx.beginPath();cx.ellipse(X,Y+218,128,20,0,0,Math.PI);cx.fill()});cx.restore();
 [[-1,'TP.HCM'],[1,'TOKYO']].forEach(([q,n])=>txt(n,x+q*290*Math.cos(tilt)*k,y+(q*290*Math.sin(tilt)+290)*k,40*k+4,a))}
// chong tien: 1 xap = 10 ty USD
function stack(x,base,n,a){cx.save();cx.globalAlpha=a;for(let i=0;i<n;i++){const y=base-(i+1)*7.6,j=((i*37)%7-3)*1.5;cx.fillStyle=i%2?'#e9efe2':'#cfdcc6';rr(x-105+j,y,210,7,2);cx.fill();cx.fillStyle='#3f8f5c';cx.fillRect(x-24+j,y,48,7)}
 if(n>0){const y=base-n*7.6;cx.fillStyle='#bfe0c4';cx.beginPath();cx.moveTo(x-105,y);cx.lineTo(x-78,y-26);cx.lineTo(x+78,y-26);cx.lineTo(x+105,y);cx.fill();cx.fillStyle='#3f8f5c';cx.beginPath();cx.ellipse(x,y-13,26,9,0,0,7);cx.fill()}cx.restore()}
function man(x,y,k,f,col,a){const P=()=>{cx.beginPath();cx.arc(x,y-62*k,17*k,0,7);cx.closePath();cx.roundRect(x-25*k,y-40*k,50*k,84*k,20*k)};cx.save();cx.globalAlpha=a;P();cx.fillStyle='#ffffff40';cx.fill();cx.strokeStyle='#ffffffb0';cx.lineWidth=2;cx.stroke();if(f>0){cx.save();cx.beginPath();cx.rect(x-26*k,y-82*k,52*k*Math.min(1,f),130*k);cx.clip();P();cx.fillStyle=col;cx.shadowColor=col;cx.shadowBlur=16;cx.fill();cx.restore()}cx.restore()}
// 2 hang: TP.HCM tren, Tokyo duoi
const D=Math.PI/180;
function duo(t,t0,H,T,hi=1,pts=[]){let Q=[];const R=[[0,880,640],[880,1920,1190]];[[H,HC.vien,0],[T,[TM],1]].forEach(([c,V,i])=>{const[a,b,mid]=R[i],h=b-a,m=(mid-(a+b)/2)/h*.689*c.dist/Math.cos(c.pitch*D),P=G.map({...c,lat:c.lat+m},{dim:0},[0,a,1080,h]);cx.save();cx.beginPath();cx.rect(0,a,1080,h);cx.clip();outline(P,V,hi);cx.restore();if(!i)Q=pts.map(m=>P(m[0],m[1]))});return Q} // pts: chieu ngay khi camera con o hang tren
const bar=()=>{cx.fillStyle='#fff';cx.fillRect(0,876,1080,8)};
const arc=(P,A,B,g,col,wd,a)=>{const q=[];for(let i=0;i<=50*g;i++){const u=i/50,p=P(A[0]+(B[0]-A[0])*u+3*Math.sin(Math.PI*u),A[1]+(B[1]-A[1])*u,250*Math.sin(Math.PI*u));if(p.ok)q.push(p)}glow(q,col,wd,a);if(q.length&&g<1)dot(q[q.length-1],10,col,a)};
const isl=(P,a,g)=>[['QĐ. Hoàng Sa',112,16.5],['QĐ. Trường Sa',113.8,9.6]].forEach(([n,lo,la],i)=>{const p=P(lo,la);if((g?p.vis:p.ok)&&a>0&&p.x>80&&p.x<1000&&p.y>0&&p.y<1900)put(el('is'+i,'isl',n),p.x,p.y,a,{raw:true})});
const TH='<b style="font-size:46px">',cuts=[c0,c1,cd,cf,cg,cg2,ch,cj];
function frame(t){
 for(const k in E)E[k]._s=0;cx.clearRect(0,0,1080,1920);G.clear();let SR='';
 if(t<c0){ // ===== BIA: hai thanh pho
  duo(t,0,{lon:106.95,lat:10.92,dist:3.0-.05*t,pitch:0,ax:AX},{lon:139.5,lat:35.68,dist:2.05-.04*t,pitch:0});shade(.22);bar();
  at('t1','title','TP.HCM <em>và</em> TOKYO',540,470,t,-.5,c0,{s:.98});
  pic('k1','ubnd','TP. Hồ Chí Minh',270,705,340,290,t,-.5,c0);pic('k2','shibuya','Tokyo',270,1130,340,330,t,-.5,c0);
  at('a','chip num',`${TH}${vf}14 triệu dân</b>`,480,640,t,.1,c0,{ax:0,s:.9});at('b','chip num',`${TH}${flag}14 triệu dân</b>`,480,1030,t,.25,c0,{ax:0,s:.88});
  at('c','head','KINH TẾ GẤP 7',480,1175,t,w('a1','gấp bảy')-.1,c0,{ax:0,s:.76});
  at('d','head','Vì sao?',540,1400,t,w('a1','gấp bảy')+.5,c0,{s:.95});
 }else if(t<c1){ // ===== QUA DIA CAU + BAN CAN
  const c=GC(t),P=G.globe({lon:c.lon,lat:c.lat,r:c.dist},t*.0022,1-ss((t-c1+1.4)/1.2)),b=s('b1');
  const g=ss((t-c0-.2)/1.8),pts=[];for(let i=0;i<=60*g;i++){const u=i/60,p=P(SG[0]+(TK[0]-SG[0])*u,SG[1]+(TK[1]-SG[1])*u+4*Math.sin(Math.PI*u),1+.17*Math.sin(Math.PI*u));if(p.vis)pts.push(p)}glow(pts,'#ffd34d',7,1-ss((t-c1+1)/.6));if(pts.length&&g<1)dot(pts[pts.length-1],12,'#ffd34d');
  isl(P,1-ss((t-c1+.9)/.3),1);
  at('t2','title','Tokyo đang<br><em>rất thiếu</em> thứ gì?',540,520,t,w('a2','một thứ')-.1,b-.1,{s:.95});
  at('t3','head','VIỆT NAM LẠI CÓ',540,1330,t,w('a2','còn Việt'),b-.1,{s:.9});
  const v=win(t,b+.1,c1-.25,.4,.3);shade(.45*v);scale(540,720,1.0,Math.sin(t*2.2)*.07,v);
  [['ĐẤT ĐAI','đất đai',225],['DÂN SỐ','dân số',500],['TÚI TIỀN','và túi',775]].forEach(([n,p,x],i)=>at('m'+i,'job',n,x,500,t,w('b1',p)-.05,c1-.25,{s:.72}));
 }else if(t<cd){ // ===== DAT DAI
  const P=G.map({...CH(t),ax:AX},{}),z=w('c1','rộng gần'),y=s('c2');
  outline(P,HC.vien,ss((t-c1-.8)/.6));
  at('l1','job','ĐẤT ĐAI',220,440,t,c1+.3,cd,{s:.66});
  if(t<y+.2){const v=win(t,s('c1')+.5,y,.4,.2);[['TP.HCM cũ',106.60,10.86],['Bình Dương',106.68,11.24],['Bà Rịa – Vũng Tàu',107.25,10.60]].forEach(([n,lo,la],i)=>{const p=P(lo,la),a=[s('c1')+.4,w('c1','Bình Dương'),w('c1','Bà Rịa')][i];txt(n,p.x,p.y,34,v*ss((t-a)/.3))})}
  at('n1','chip num',`<small>TP.HCM MỚI</small><b>${count(t,z+.1,6797,1.2)}</b><i>km²</i>`,455,1400,t,z,y+.1,{ax:0});pic('k3','benthanh','Chợ Bến Thành',265,1300,320,310,t,c1+.5,y+.1);
  const f=ss((t-tb)/.7);tokyoAt(P,107.17,10.02,0,win(t,y+.2,tb+.1,.4,.3),'#ff5a4d','TOKYO');
  [[106.70,11.27,.55,'#ff5a4d'],[106.72,10.83,.35,'#ff9d3c'],[107.24,10.56,.42,'#e84fa0']].forEach(([lo,la,r,col],i)=>{const g=ss((t-tb-.05-i*.28)/.4);tokyoAt(P,lo,la+(1-g)*.25,r,g,col,'TOKYO '+(i+1))});
  at('n2','chip num',`<small>TOKYO</small><b>${count(t,w('c2','hai nghìn'),2200,.7)}</b><i>km²</i>`,700,480,t,w('c2','hai nghìn')-.1,tb+.1,{s:.72});
  at('g3','big','×3',690,1330,t,tb+.1,cd,{s:.8});pic('k4','pho_tokyo','Tokyo',265,1310,320,290,t,y+.15,cd);
  SR=t<y?'Nguồn: Thống kê đất đai TP.HCM 2025':'Hình Tokyo cùng tỉ lệ, chưa vẽ các đảo xa';
 }else if(t<cf){ // ===== DAN SO, TUI TIEN
  G.map(CJ(t),{});const a=s('e1'),b=s('e2')-.1;shade(.5);
  const tp=ss((t-w('e1','thế cờ'))/.9),sw=Math.sin((t-cd)*3)*.10*Math.exp(-(t-cd)*.7)+tp*(.30+.03*Math.sin((t-a)*5)*Math.exp(-(t-a)));
  scale(540,t<b?690:690,1.0,sw,win(t,cd,b,.3,.25));
  at('l2','job','DÂN SỐ',220,440,t,cd+.1,a,{s:.66});at('l3','job y','TÚI TIỀN',240,440,t,a,cf,{s:.45});
  const p=w('d1','Mỗi bên');
  at('n3','chip num',`<small>TP.HCM</small>${TH}~14 triệu</b>`,290,1330,t,p,a,{s:.85});at('n4','chip num',`<small>TOKYO</small>${TH}14,29 triệu</b>`,690,1330,t,p+.15,a,{s:.85});
  if(t>a&&t<b+.3){pic('k5','xemay','TP.HCM',290,1360,330,250,t,a+.2,b);pic('k6','giaolo','Tokyo',690,1360,330,250,t,a+.35,b)}
  if(t>=b){const h=w('e2','khoảng một trăm'),v=ss((t-b)/.3),n1=12*out((t-h)/1),n2=86*ss((t-w1-.2)/2);
   cx.save();cx.globalAlpha=v;cx.fillStyle='#3a2214';rr(95,1200,795,34,10);cx.fill();cx.restore();stack(290,1200,Math.round(n1),v);stack(690,1200,Math.round(n2),v);
   if(t>h-.1)txt(`~${vn(116*out((t-h)/1))} tỷ USD`,290,1200-n1*7.6-50,46,v);if(t>w1)txt(`~${vn(865*ss((t-w1-.2)/2))} tỷ USD`,690,Math.max(500,1200-n2*7.6-50),52,v,'#ffd34d');
   pic('k7','skyline','TP.HCM',290,1355,300,200,t,b,cf);pic('k8','shibuya','Tokyo',690,1355,300,200,t,b+.1,cf);
   txt('1 xấp = 10 tỷ USD',290,1000,28,v*win(t,h+1,cf));at('g7','big','×7',290,800,t,w('e3','gấp khoảng')-.1,cf,{s:.9});
   SR='TP.HCM: 2025 · Tokyo: năm tài khoá 2023, tỷ giá bình quân';
  }else SR=t<a?'Nguồn: Chính quyền Tokyo, 11/2026 · Cục Thống kê':'';
 }else if(t<cg){ // ===== 1 GIO LAM VIEC
  const u=t-cf,m=w('f2','hai mươi lăm'),y=w('f2','một nghìn'),k=w('f2','khoảng hai trăm'),x=s('f3')-.05;
  duo(t,cf,{lon:106.72,lat:10.82,dist:1.3-.012*u,pitch:0,ax:AX},{lon:139.72,lat:35.68,dist:1.0-.012*u,pitch:0},.5);shade(.25);bar();
  at('t4','title','<em>1 giờ</em> làm việc',540,440,t,cf+.1,x,{s:.8});
  pic('k9','xemay','TP.HCM',260,690,320,290,t,cf+.2,x);pic('ka','yen','Tokyo',260,1150,320,330,t,cf+.35,x);
  at('n5','chip num',`<small>LƯƠNG TỐI THIỂU VÙNG I</small><b>${count(t,m,25500,.9)}</b><i>đồng</i>`,450,690,t,m-.1,x,{ax:0,s:.85});
  at('n6','chip num',`<small>LƯƠNG TỐI THIỂU TOKYO</small><b>${count(t,y,1280,.8)}</b><i>yên</i>`,450,1040,t,y-.1,x,{ax:0,s:.8});
  at('n7','chip num gold',`<b>≈ ${count(t,k,200000,.7)}</b><i>đồng</i>`,450,1250,t,k-.05,x,{ax:0,s:.66});
  at('t5','title','Nhưng chi phí<br><em>cũng rất đắt!</em>',540,560,t,x+.1,cg,{s:.92});
  pic('kb','danchi','Tiền nhà',300,1160,380,440,t,w('f3','Tiền nhà')-.1,cg);pic('kc','pho_tokyo','Ăn uống, sinh hoạt',700,1160,360,440,t,w('f3','tiền ăn')-.1,cg);
  SR=t<x?'NĐ 293/2025 · Bộ Lao động Nhật, 10/2026 · ~156 đồng/yên':'';
 }else if(t<cg2){ // ===== METRO
  G.map(CJ(t),{});const q=w('g1','Một phần');
  at('t6','title','Vì sao Tokyo<br><em>đi nhanh đến vậy?</em>',540,540,t,cg+.1,q,{s:.88});at('t7','title','Câu trả lời ở<br><em>dưới lòng đất</em>',540,540,t,q+.05,cg2,{s:.95});
  pic('kd','metro_tokyo','Đường hầm tàu điện ngầm',540,1240,620,420,t,cg+.4,cg2);
 }else if(t<ch){
  const u=t-cg2,x=w('g2','Còn Thành'),z=w('g2','chưa tới'),a=w('g2','ba trăm');
  const q=duo(t,cg2,{lon:106.757,lat:10.826,dist:.62-.006*u,pitch:0,ax:AX},{lon:139.72,lat:35.69,dist:1.3-.012*u,pitch:0},.5,METRO);shade(.18);
  const g=ss((t-x-.2)/1.6),n=g*(q.length-1),ln=q.slice(0,Math.floor(n)+1);if(n%1>0){const i=Math.floor(n),f=n%1;ln.push({x:q[i].x+(q[i+1].x-q[i].x)*f,y:q[i].y+(q[i+1].y-q[i].y)*f})}
  cx.save();cx.beginPath();cx.rect(0,0,1080,880);cx.clip();if(g>0){glow(ln,'#53e6ff',10,1);q.forEach((p,i)=>i<=n&&dot(p,7,'#53e6ff'))}cx.restore();bar();
  if(g>.02)txt('Bến Thành',q[0].x-10,q[0].y+50,30,g*2);if(g>.95)txt('Suối Tiên',q[13].x-20,q[13].y-26,30,(g-.95)*20);
  pic('ke','metro_tokyo','Tàu điện ngầm',260,1200,320,330,t,cg2+.1,ch);
  at('n8','chip num',`<small>TÀU ĐIỆN NGẦM TOKYO</small><b>~${count(t,a,304,.9)}</b><i>km</i>`,450,1140,t,a-.1,ch,{ax:0,s:.85});
  at('n9','chip num gold',`<small>METRO SỐ 1 TP.HCM</small><b>19,7</b><i>km</i>`,890,770,t,z-.1,ch,{ax:1,s:.72});
  // cung ti le: 304 km = 420 px
  const L1=420*out((t-a)/1.2),L2=27*out((t-z)/.6);cx.save();cx.lineCap='round';cx.lineWidth=20;cx.strokeStyle='#ffd34d';if(t>a){cx.beginPath();cx.moveTo(465,1290);cx.lineTo(465+L1,1290);cx.stroke()}cx.strokeStyle='#53e6ff';if(t>z){cx.beginPath();cx.moveTo(465,1350);cx.lineTo(465+L2,1350);cx.stroke()}cx.restore();if(t>z)txt('TP.HCM',520,1362,32,1,'#fff','left');
  SR='Nguồn: Tokyo Metro · Toei · Metro TP.HCM';
 }else if(t<cj){ // ===== NGUOI TRE
  const c=CJ(t),P=G.map(c,{}),a=s('h2')-.1,b=s('h3')-.1,i=s('i1')-.1,i2=s('i2')-.05,tr=w('h1','người trẻ');
  if(t<a){at('t8','title','Tokyo <em>đang thiếu</em>',540,460,t,ch+.15,tr-.05,{s:.95});at('t9','title','Thiếu <em>NGƯỜI TRẺ</em>',540,460,t,tr,a,{s:1});pic('kf','gia','Nước Nhật già đi',540,1040,620,840,t,w('h1','thiếu một')-.2,a)}
  else if(t<b){shade(.62*win(t,a,b,.3,.2));const v=win(t,a,b,.3,.2),h=w('h2','gần ba'),z=w('h2','chưa tới'),V=w('h2','Ở Việt');
   txt('TỪ 65 TUỔI TRỞ LÊN',540,440,46,v);
   [[570,'NHẬT BẢN',2.96,h,'#ff6a5a','29,6%',flag,1],[1080,'VIỆT NAM',.93,z,'#ffd34d','9,3%',vf,ss((t-V)/.4)]].forEach(([y,n,k,q,col,pc,f,o],r)=>{if(o<=0)return;for(let j=0;j<10;j++)man(150+j*(r?76:82),y+170,.95,cl(k*ss((t-q+.1)/.8)-j),col,v*o);at('lb'+r,'lb',f+n,r?145:145,y+10,t,r?V:a+.1,b,{ax:0,s:1});at('pc'+r,'chip num'+(r?' gold':''),`<b>${pc}</b><i>dân số</i>`,540-(r?50:0),y+310,t,q,b,{s:.8})});
   SR='Nguồn: Cục Thống kê Nhật Bản, 9/2026 · Cục Thống kê VN, 2024';
  }else if(t<i){const y=w('h3','hơn hai triệu'),z=w('h3','người Việt')-.1,v=win(t,b,i,.4,.3);
   [HN,SG].forEach((A,k)=>[TK,[136.9,35.17],[135.5,34.7],[132.46,34.39],[130.4,33.59]].forEach((B,j)=>{const g=ss((t-b-.5-j*.12-k*.2)/1.6);if(g>0)arc(P,A,B,g,k?'#7ff0ff':'#ffd34d',4,v)}));isl(P,v,0);
   at('na','chip num',`<small>LAO ĐỘNG NƯỚC NGOÀI Ở NHẬT</small><b>${count(t,y,2571037,1)}</b>`,540,480,t,y-.1,i,{s:.85});
   at('nb','chip num gold',`<small>ĐÔNG NHẤT: NGƯỜI VIỆT</small><b>${count(t,w('h3','hơn sáu trăm'),605906,.9)}</b>`,880,1230,t,z,i,{ax:1,s:.72});pic('kg','nguoitre','Người trẻ đi làm',255,1265,310,380,t,z,i);
   SR='Nguồn: Bộ Lao động Nhật Bản, 10/2025';
  }else if(t<i2){const o=w('i1','Nhưng'),K=[['TAY NGHỀ','elec',w('i1','tay nghề')],['TIẾNG NHẬT','tiengnhat',w('i1','tiếng Nhật')],['TÁC PHONG','nguoitre',w('i1','và tác')]];
   at('u1','title','Không cần là<br><em>Tokyo thứ hai</em>',540,520,t,i+.1,o,{s:.95});pic('kh','skyline','TP. Hồ Chí Minh',540,1150,600,440,t,i+.2,o);
   at('u2','title','Đáng <em>mang về</em>',540,470,t,o+.05,i2,{s:1});
   K.forEach(([n,m,a],k)=>{pic('q'+k,m,n,225+k*265,1100,250,430,t,a-.1,i2);const p=win(t,a+.45,i2,.2,.2);if(p>0)put(el('o'+k,'ok','✓'),225+k*265+95,890,p,{z:4})});if(t>o)SR='Ảnh minh hoạ';
  }else{at('u3','title','Đáng mang về <em>nhất</em>?',540,470,t,i2+.1,cj,{s:.95});
   [['1. TIỀN','yen',w('i2','tiền')],['2. TAY NGHỀ','elec',w('i2','tay nghề')],['3. TIẾNG NHẬT','tiengnhat',w('i2','tiếng Nhật')]].forEach(([n,m,a],k)=>pic('v'+k,m,n,225+k*265,980,250,430,t,a-.1,cj));
   at('u4','head','COMMENT 1, 2 HAY 3',500,1340,t,w('i2','Comment')-.1,cj,{s:.9});SR='Ảnh minh hoạ'}
 }else{ // ===== HIROSHIMA + LIEN HE
  const a=s('j1'),b=s('j2')-.1,P=G.map(CI(t),{pref1:[0,win(t,cj+.8,999,.5,.5),0]}),h=w('j1','Hi rô si ma')-.1,n=w('j1','hơn mười lăm');
  if(t<b+.4){pin(P,132.459,34.392,'ph',flag+'HIROSHIMA','gold',t,h,b,150,1.2);at('j0','title','Không chỉ<br><em>có Tokyo</em>',540,500,t,a+.1,w('j1','người Việt')-.05,{s:.95});
   at('nj','chip num gold',`<small>LAO ĐỘNG VIỆT Ở HIROSHIMA</small><b>${count(t,n,15468,.8)}</b><i>người</i>`,540,490,t,n-.15,b,{s:.8});
   pic('h1','hiroshima','Lâu đài Hiroshima',295,1265,370,380,t,h+.2,b);pic('h2','miyajima','Đảo Miyajima',690,1265,370,380,t,h+.5,b);if(t<b)SR='Nguồn: Cục Lao động Hiroshima, 10/2025'}
  full('fe','elec',t,b,q0+.15);const q=q0;
  pop('r0','head','VINAMEX HR TUYỂN DỤNG',540,440,t,b+.2,q,{s:.9,z:4});
  pop('r1','job y','10 NỮ',540,1010,t,w('j2','mười bạn')-.05,q,{z:4});pop('r2','job','18 – 28 TUỔI',540,1160,t,w('j2','từ mười tám')-.05,q,{z:4});
  pop('r3','job','LẮP RÁP LINH KIỆN ĐIỆN TỬ',540,1290,t,w('j2','lắp ráp')-.05,q,{z:4});pop('r4','job','📍 HIROSHIMA, NHẬT BẢN',540,1420,t,w('j2','tại Hi')-.05,q,{z:4});
  if(t>b&&t<q)SR='Ảnh minh hoạ';
  pop('z1','title','Đăng ký<br><em>đơn hàng Hiroshima</em>',540,460,t,q+.15,999,{z:4});
  pop('z2','tel','<img src="logo.png"><small>Gọi tư vấn & đăng ký: Anh Giàu</small><b>0935 100 583</b><i>www.vinamexhr.vn</i>',540,860,t,q+.3,999,{z:4});
  pop('z3','job','10 Nữ · 18–28 tuổi · Lắp ráp điện tử',540,1200,t,q+.7,999,{s:.8,z:4});
  pop('z4','head','＋ Theo dõi Vinamex HR',540,1350,t,s('k1'),999,{s:.85,z:4});pop('c3','chip',CRED,540,1530,t,s('k1')+.3,999,{s:.74,z:4});
 }
 src.textContent=SR;src.style.opacity=SR?.95:0;
 const fl=Math.max(...cuts.map(c=>1-Math.abs(t-c)/.16));if(fl>0){cx.save();cx.globalAlpha=fl*.45;cx.fillStyle='#cfeaff';cx.fillRect(0,0,1080,1920);cx.restore()}
 for(const k in E)if(!E[k]._s)E[k].style.opacity=0;
}
await Promise.all(Object.keys(PH).map(k=>{const i=new Image();IM[k]=i;i.src=`ph/${k}.jpg`;return i.decode()}));await document.fonts.ready;
window.TOTAL=TL.total;window.render=frame;
window.SFX={whoosh:[...cuts,s('h3'),s('i1'),s('j2')-.1],impact:[.02,w('a1','gấp bảy'),w('e1','thế cờ')+.3,w('e3','gấp khoảng'),w('h1','người trẻ')],pop:[w('b1','đất đai'),w('b1','dân số'),w('b1','và túi'),tb,tb+.28,tb+.56,w('d1','Mỗi bên'),w('f2','hai mươi lăm'),w('f2','một nghìn'),w('f3','Tiền nhà'),w('f3','tiền ăn'),w('i2','tiền'),w('i2','tay nghề'),w('i2','tiếng Nhật')],ding:[w('c1','rộng gần'),w('c2','hai nghìn'),w('f2','khoảng hai trăm'),w('g2','ba trăm'),w('g2','chưa tới'),w('h2','gần ba'),w('h2','chưa tới'),w('h3','hơn sáu trăm'),w('i1','tay nghề')+.4,w('i1','tiếng Nhật')+.4,w('i1','và tác')+.4,w('j1','hơn mười lăm'),w('j2','mười bạn'),w('j2','từ mười tám'),w('j2','lắp ráp'),w('j2','tại Hi'),s('j3')+.2,s('k1')]};
window.READY=1;
