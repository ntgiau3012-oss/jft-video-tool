import {createEngine,LAYERS} from './engine.js';
const TL=await (await fetch('timeline.json')).json(),G=await createEngine(document.getElementById('gl'));
const cx=document.getElementById('ov').getContext('2d'),ui=document.getElementById('ui'),src=document.getElementById('src');
// ---------- tien ich
const L=Object.fromEntries(TL.lines.map(l=>[l.id,l]));
const norm=s=>s.toLowerCase().replace(/[.,?!:]/g,'');
function w(id,phrase){const ws=L[id].words,p=norm(phrase).split(' ');for(let i=0;i<ws.length;i++)if(p.every((x,k)=>ws[i+k]&&norm(ws[i+k][1])===x))return ws[i][0];throw Error('khong thay tu "'+phrase+'" trong '+id+': '+ws.map(x=>x[1]).join(' '))}
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=x=>{x=cl(x);return x*x*(3-2*x)},out=x=>1-Math.pow(1-cl(x),4),back=x=>{x=cl(x);const c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const win=(t,a,b,i=.35,o=.3)=>Math.min(ss((t-a)/i),1-ss((t-b)/o));
const vn=n=>Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g,'.');
const count=(t,a,n,d=.9)=>vn(n*out((t-a)/d));
// noi suy PCHIP: camera luon troi muot, khong bao gio dung han
function track(keys,f){const x=keys.map(k=>k.t),y=keys.map(f),n=x.length,d=[],m=[];for(let i=0;i<n-1;i++)d[i]=(y[i+1]-y[i])/(x[i+1]-x[i]);m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:3*(x[i+1]-x[i-1])/((2*x[i+1]-x[i]-x[i-1])/d[i-1]+(x[i+1]+x[i]-2*x[i-1])/d[i]);
 return t=>{t=cl(t,x[0],x[n-1]);let i=0;while(i<n-2&&t>x[i+1])i++;const h=x[i+1]-x[i],s=(t-x[i])/h,s2=s*s,s3=s2*s;return y[i]*(2*s3-3*s2+1)+h*m[i]*(s3-2*s2+s)+y[i+1]*(-2*s3+3*s2)+h*m[i+1]*(s3-s2)}}
function camera(K){const k=K.map(([t,lon,lat,dist,pitch,bearing=0])=>({t,lon,lat,dist,pitch,bearing}));const T={lon:track(k,a=>a.lon),lat:track(k,a=>a.lat),dist:track(k,a=>Math.log(a.dist)),pitch:track(k,a=>a.pitch),bearing:track(k,a=>a.bearing)};
 return t=>({lon:T.lon(t),lat:T.lat(t),dist:Math.exp(T.dist(t)),pitch:T.pitch(t),bearing:T.bearing(t)})}
const E={};function el(id,cls,html){if(!E[id]){const d=document.createElement('div');d.className='e '+cls;ui.appendChild(d);E[id]=d}const d=E[id];if(d._h!==html){d.innerHTML=html;d._h=html}d._s=1;return d}
function put(d,x,y,o,{s=1,r=0,ax=.5,ay=.5,z=0}={}){d.style.opacity=cl(o);d.style.zIndex=z;d.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px) translate(${-ax*100}%,${-ay*100}%) rotate(${r}deg) scale(${s})`}
function pop(id,cls,html,x,y,t,a,b,o={}){const v=win(t,a,b,.18,.25);if(v<=0)return;put(el(id,cls,html),x,y+(1-out((t-a)/.45))*46,v,{...o,s:(o.s||1)*(.8+.2*back((t-a)/.45))})}
function glow(pts,col,wd,a=1){if(pts.length<2)return;cx.save();cx.globalAlpha=a;cx.lineCap=cx.lineJoin='round';cx.beginPath();pts.forEach((p,i)=>i?cx.lineTo(p.x,p.y):cx.moveTo(p.x,p.y));cx.strokeStyle=col;cx.shadowColor=col;cx.shadowBlur=26;cx.globalAlpha=a*.45;cx.lineWidth=wd*2.6;cx.stroke();cx.globalAlpha=a;cx.shadowBlur=10;cx.lineWidth=wd;cx.stroke();cx.shadowBlur=0;cx.strokeStyle='#ffffffcc';cx.lineWidth=wd*.35;cx.stroke();cx.restore()}
function dot(p,r,col='#fff',a=1){cx.save();cx.globalAlpha=a;cx.shadowColor=col;cx.shadowBlur=30;cx.fillStyle='#fff';cx.beginPath();cx.arc(p.x,p.y,r,0,7);cx.fill();cx.fill();cx.restore()}
function pin(P,lo,la,id,html,cls,t,a,b,lift=130,sc=1,dx=0){const v=win(t,a,b,.25);if(v<=0)return;const p=P(lo,la);if(!p.ok)return;const h=lift*out((t-a)/.5);cx.save();cx.globalAlpha=v;cx.strokeStyle='#fff';cx.lineWidth=3;cx.beginPath();cx.moveTo(p.x,p.y);cx.lineTo(p.x+dx,p.y-h);cx.stroke();cx.restore();dot(p,9,'#8fe9ff',v);put(el(id,'chip '+cls,html),p.x+dx,p.y-h,v,{ay:1,s:sc})}
function beam(P,lo,la,km,col,id,html,t,a,b){const v=win(t,a,b,.25);if(v<=0)return;const g=out((t-a)/1.1),p=P(lo,la),q=P(lo,la,km*g),W=30;cx.save();cx.globalAlpha=v;const gr=cx.createLinearGradient(p.x,p.y,q.x,q.y);gr.addColorStop(0,col+'66');gr.addColorStop(1,col+'ff');cx.shadowColor=col;cx.shadowBlur=34;cx.fillStyle=gr;cx.beginPath();cx.ellipse(p.x,p.y,W,W*.45,0,0,Math.PI);cx.lineTo(q.x-W,q.y);cx.ellipse(q.x,q.y,W,W*.45,0,Math.PI,0,true);cx.closePath();cx.fill();cx.shadowBlur=0;cx.fillStyle='#ffffffcc';cx.beginPath();cx.ellipse(q.x,q.y,W,W*.45,0,0,7);cx.fill();cx.restore();put(el(id,'chip',html),q.x,q.y-26,v,{ay:1})}
const I={yen:'<svg viewBox="0 0 24 24"><path d="M5 3l7 9 7-9M12 12v9M7 13h10M7 17h10"/></svg>',home:'<svg viewBox="0 0 24 24"><path d="M3 11l9-8 9 8M5 10v11h14V10M10 21v-6h4v6"/></svg>',clock:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>',train:'<svg viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="14" rx="4"/><path d="M5 11h14M9 14h.01M15 14h.01M8 21l2-4M16 21l-2-4"/></svg>'};
const flag='<svg width="42" height="28" style="vertical-align:-3px;margin-right:12px"><rect width="42" height="28" rx="4" fill="#fff"/><circle cx="21" cy="14" r="8.5" fill="#d4122e"/></svg>';
// ---------- toa do
const TK=[139.767,35.681],NG=[136.882,35.171],OS=[135.500,34.70],TY=[137.156,35.083],MZ=[131.42,31.91];
const RT=[OS,[135.758,34.985],[136.29,35.315],[136.686,35.316],NG,[137.06,34.969],[137.382,34.763],[137.735,34.704],[138.015,34.769],[138.389,34.972],[138.663,35.142],[138.911,35.127],[139.078,35.104],[139.155,35.256],[139.617,35.507],[139.739,35.628],TK];
const RS=[];for(let i=0;i<RT.length-1;i++){const p=j=>RT[cl(j,0,RT.length-1)],a=p(i-1),b=p(i),c=p(i+1),d=p(i+2);for(let k=0;k<14;k++){const s=k/14;RS.push([0,1].map(q=>.5*(2*b[q]+(c[q]-a[q])*s+(2*a[q]-5*b[q]+4*c[q]-d[q])*s*s+(3*b[q]-a[q]-3*c[q]+d[q])*s*s*s)))}}RS.push(TK);const iNG=4*14;
// ---------- camera
const s=id=>L[id].start,e=id=>L[id].end;
const tB=w('b2','vịnh Tokyo'),tA=w('b2','vịnh I sê'),tO=w('b2','vịnh Osaka'),port=w('d2','cảng Nagoya'),many=w('d2','Nhiều nhà máy'),mz=w('g2','Miyazaki');
const cut0=s('b1')-.35,split1=[tB-.35,s('c1')-.12],split2=[s('i1')-.1,e('i1')+.1];
const CAM=camera([
 [cut0-.3,136.2,35.5,20.5,0,0],[s('b1')+1.7,137.3,36.1,12,14,0],[e('b1'),137.6,35.5,9.6,24,6],[tB,137.3,35.1,8.6,28,14],
 [s('c1')-.1,139.85,35.25,2.9,24,0],[s('c1')+1.6,139.83,35.42,1.95,40,-14],[w('c2','Nhưng'),139.79,35.47,1.55,52,-30],[e('c2')-.2,139.75,35.52,1.3,56,-42],
 [s('d1')+.9,137.25,35.0,4.2,34,-6],[e('d1'),136.98,34.93,2.75,42,6],[port-1.1,137.02,34.99,1.9,48,12],[port+.8,136.87,35.02,.62,56,24],[many-.1,136.865,35.03,.52,60,44],[many+1.6,137.0,34.98,1.7,50,26],[e('d3'),137.0,34.96,1.9,46,14],
 [s('e1')+1.1,135.4,34.66,2.7,38,4],[e('e1'),135.32,34.6,1.75,50,20],[s('e2')+1.2,136.15,34.75,4.1,52,28],[e('e2'),136.2,34.8,3.8,56,32],[s('e3')+1.1,135.36,34.6,1.9,50,22],[e('e3'),135.36,34.6,1.65,54,30],
 [s('f1')+1.3,137.6,34.9,9,36,34],[w('f1','năm mươi phút'),136.6,34.95,4.8,48,38],[w('f1','đi Tokyo')+.8,138.0,35.05,8.0,44,40],[e('f1'),138.1,35.05,7.6,46,42],
 [s('g1')+1,138.6,35.3,3.0,62,20],[e('g1'),138.65,35.3,2.6,64,10],[mz+.4,135.5,32.8,22.5,0,4],[e('g2'),135.6,33.0,19,12,9],
 [s('g3')+1.2,139.7,35.55,2.2,48,-10],[e('g3'),139.72,35.6,1.6,54,-22],
 [s('h1')+1.4,138.73,35.28,1.25,70,-4],[e('h1'),138.73,35.3,1.05,71,24],
 [split2[1],138.2,35.6,6,30,10],[s('i2')+1.6,137.6,36.2,11,16,2],[TL.total,137.6,36.4,12.2,10,0]]);
const GC=camera([[0,108,10,4.3,0],[s('a1')+1.5,111,16,3.0,0],[s('a2')+.6,130,32,1.95,0],[e('a2')-.4,136.2,35.6,1.55,0],[cut0+.6,136.2,35.5,1.262,0]]);
const sub={tokyo:t=>({lon:139.87,lat:35.40,dist:1.75-.05*t,pitch:38+t*1.6,bearing:-12-3*t}),ise:t=>({lon:136.78,lat:34.83,dist:2.1-.05*t,pitch:36+t*1.6,bearing:4+3*t}),osaka:t=>({lon:135.24,lat:34.52,dist:1.75-.05*t,pitch:38+t*1.6,bearing:8+3*t})};
function split(t,t0,t1,ap,names){const v=win(t,t0,t1,.01,.01);if(v<=0)return false;G.clear();const hh=640;[['tokyo',[1,0,0]],['ise',[0,0,1]],['osaka',[0,1,0]]].forEach(([k,b],i)=>{
  const g=out((t-ap[i])/.45);G.map(sub[k](t-t0),{bay:b.map(q=>q*g),pulse:Math.sin(t*5),dim:.45*(1-g)},[0,i*hh,1080,hh]);
  if(g>0)put(el('sp'+i,'chip num',names[i]),540,i*hh+hh-46,g,{ay:1,s:.8+.2*g})});
 cx.fillStyle='#fff';[1,2].forEach(i=>cx.fillRect(0,i*hh-4,1080,8));return true}
// ---------- ve 1 khung hinh
function frame(t){
 for(const k in E)E[k]._s=0;cx.clearRect(0,0,1080,1920);src.style.opacity=0;G.clear();const pulse=Math.sin(t*4);let SR='';
 const gl=document.getElementById('gl');gl.style.opacity=1;
 if(t<cut0+.0){ // ===== QUA DIA CAU
  const c=GC(t),P=G.globe({lon:c.lon,lat:c.lat,r:c.dist},t*.0022,1-ss((t-cut0+1.6)/1.4));
  [[105.85,21.03,'#ffd34d',.5],[106.7,10.8,'#7ff0ff',.9]].forEach(([lo,la,col,d],q)=>[TK,NG,OS].forEach((D,j)=>{const g=ss((t-d-j*.18)/1.5);if(g<=0)return;const pts=[];for(let i=0;i<=60*g;i++){const u=i/60,r=1+.17*Math.sin(Math.PI*u);const p=P(lo+(D[0]-lo)*u,la+(D[1]-la)*u+4*Math.sin(Math.PI*u),r);if(p.vis)pts.push(p)}glow(pts,col,5,.9*(1-ss((t-cut0+1)/.8)));if(pts.length&&g<1)dot(pts[pts.length-1],10,col)}));
  const kp=w('a1','không phải');
  pop('t1','title','Nơi <em>đông người Việt nhất</em><br>nước Nhật?',540,470,t,-.5,s('a2')-.05);
  pop('t2','head','KHÔNG PHẢI TOKYO!',540,1330,t,kp,s('a2')-.05);
  pop('t3','title','Ngôi <em>số 1</em><br>vừa đổi chủ!',540,470,t,s('a2')+.25,cut0-.3);
  [['QĐ. Hoàng Sa',112,16.5],['QĐ. Trường Sa',113.8,9.6]].forEach(([n,lo,la],i)=>{const p=P(lo,la);if(p.vis&&t<2)put(el('is'+i,'isl',n),p.x,p.y,1-ss((t-1.35)/.3))});
 }else if(split(t,...split1,[tB-.3,tA-.3,tO-.3],['<b style="font-size:46px">'+flag+'VỊNH TOKYO</b>','<b style="font-size:46px">'+flag+'VỊNH ISE</b>','<b style="font-size:46px">'+flag+'VỊNH OSAKA</b>'])){}
 else if(split(t,...split2,[s('i1')-.1,s('i1')-.0,s('i1')+.1],[['TOKYO','1.280'],['AICHI','1.195'],['OSAKA','1.231']].map(([n,y])=>`<b style="font-size:50px">${flag}${n}</b><i>${y} yên/giờ</i>`))){
  pop('q','head','BẠN CHỌN VỊNH NÀO?',540,652,t,s('i1')+.15,split2[1],{s:.72,z:5});
 }else{
  let bay=[0,0,0],pref=[0,0,0],p1=[0,0,0],dim=0;const on=(a,b)=>win(t,a,b,.5,.5);
  const kC=on(s('c1')-.1,e('c2')+.2),kD=on(s('d1')+.1,e('d3')+.2),kE=on(s('e1')+.1,e('e3')+.2),kF=on(s('f1'),e('f1')+.2),kE2=on(s('e2')+.2,e('e2'));
  const b3=on(w('b2','ba vùng vịnh'),tB+.2);
  bay=[Math.max(kC,b3,kF*.7),Math.max(kE,b3,kF*.7),Math.max(kD,b3,kF*.7)];
  pref=[0,Math.max(on(s('e1')+.4,e('e1')+.3),kE2)*.9,Math.max(on(s('d1')+.4,port-.9),kE2)*.9];dim=.28*Math.max(kC,kD,kE,b3,kF);
  const kG=on(s('g2')+.2,e('g2'));p1=[kG,0,kG];dim=Math.max(dim,.35*kG);
  const P=G.map(CAM(t),{bay,pref,pref1:p1,dim,pulse});
  // b1
  pop('n0','chip num',`<small>NGƯỜI VIỆT Ở NHẬT · 6/2026</small><b>${count(t,w('b1','gần bảy trăm'),693750,1.1)}</b><i>người</i>`,540,1420,t,w('b1','gần bảy trăm')-.1,tB-.4);
  pop('t4','title','Người Việt ở Nhật<br><em>đông nhất ở đâu?</em>',540,480,t,s('b1')+.15,tB-.45);
  if(t<tB)SR='Nguồn: Cục Quản lý Xuất nhập cảnh Nhật Bản';
  // chu tren mat vinh
  const bayName=(id,h,lo,la,r,a,b)=>{const v=win(t,a,b,.4);if(v>0){const p=P(lo,la);put(el(id,'bay',h),p.x,p.y,v,{r})}};
  // ===== TOKYO
  if(t>=s('c1')-.2&&t<s('d1')+.3){
   bayName('bt','VỊNH TOKYO',139.86,35.42,-32,s('c1')+.5,w('c2','Lương')+.6);
   pin(P,...TK,'pt',flag+'TOKYO','gold',t,s('c1')+.4,e('c2')+.1,150);
   pop('n1','chip num',`<small>TOKYO · NGƯỜI VIỆT</small><b>${count(t,w('c1','gần năm mươi'),58809)}</b><i>người</i>`,540,1390,t,w('c1','gần năm mươi')-.1,s('c2')-.02);
   pop('n2','chip num',`<small>LƯƠNG TỐI THIỂU · CAO NHẤT NƯỚC</small><b>${count(t,w('c2','một nghìn'),1280)}</b><i>yên/giờ</i>`,540,1390,t,w('c2','cao nhất')-.1,w('c2','Nhưng')-.05);
   pop('n3','chip icon',I.home+'NHÀ ĐẮT',540,1380,t,w('c2','tiền thuê')-.1,e('c2')+.05,{s:1.15});
   SR=t<s('c2')?'Nguồn: Cục Quản lý XNC Nhật Bản, 6/2026':'Nguồn: Bộ Lao động Nhật Bản, từ 10/2026';
  }
  // ===== AICHI
  if(t>=s('d1')-.2&&t<s('e1')+.3){
   pin(P,...NG,'pn',flag+'TỈNH AICHI','gold',t,w('d1','tỉnh Ai chi')-.1,s('d2')+.1,170);
   bayName('bi','VỊNH ISE',136.72,34.75,0,w('d1','vịnh I sê')-.1,s('d2')+.5);
   pop('n4','chip num',`<small>AICHI · NGƯỜI VIỆT</small><b>${count(t,w('d1','gần bảy mươi'),72875,.8)}</b><i>người</i>`,540,1400,t,w('d1','gần bảy mươi')-.15,s('d2')+.15);
   pin(P,...TY,'py','TP. TOYOTA','',t,w('d2','quê hương')-.1,port-.1,190,1.1,-70);
   pin(P,136.86,35.045,'pp','CẢNG NAGOYA','',t,port,many+.3,170,1.15);
   pop('n5','chip num',`<small>LƯỢNG HÀNG HOÁ</small><b style="line-height:1.3">SỐ 1</b><i>Nhật Bản</i>`,540,1400,t,w('d2','lớn nhất')-.1,many-.1);
   pop('n6','head','NHIỀU NHÀ MÁY → NHIỀU VIỆC',540,1400,t,many,s('d3')-.03,{s:.82});
   pop('n7','chip num',`<small>AICHI · LƯƠNG TỐI THIỂU</small><b>${count(t,w('d3','một nghìn'),1195,.7)}</b><i>yên/giờ</i>`,540,1400,t,s('d3')+.1,e('d3')+.15);
   SR=t<s('d2')?'Nguồn: Cục Quản lý XNC Nhật Bản, 6/2026':t>s('d3')?'Nguồn: Bộ Lao động Nhật Bản, từ 10/2026':t>port?'Nguồn: Cảng vụ Nagoya, số liệu 2025':'';
  }
  // ===== OSAKA
  if(t>=s('e1')-.2&&t<s('f1')+.3){
   pin(P,...OS,'po',flag+'OSAKA','gold',t,w('e1','Osaka')-.1,s('e2')+.2,170);
   bayName('bo','VỊNH OSAKA',135.22,34.50,-20,w('e1','Osaka')+.2,s('e2')+.2);
   pop('h1','head','👑 VỊ TRÍ SỐ 1',540,480,t,s('e1')+.1,e('e1')+.1);
   pop('n8','chip num',`<small>OSAKA · NGƯỜI VIỆT</small><b>${count(t,w('e1','với hơn'),73072,.9)}</b><i>người</i>`,540,1400,t,w('e1','với hơn')-.1,s('e2')+.1);
   beam(P,...OS,73072/2200,'#ffd34d','bm1','OSAKA <b>73.072</b>',t,s('e2')+.35,e('e2'));
   beam(P,...NG,72875/2200,'#53e6ff','bm2','AICHI <b>72.875</b>',t,s('e2')+.5,e('e2'));
   pop('n9','chip num gold',`<small>CHỈ HƠN</small><b>${count(t,w('e2','một trăm'),197,.6)}</b><i>người</i>`,540,1420,t,w('e2','chỉ hơn')-.05,e('e2')+.05);
   pop('n10','chip num',`<small>OSAKA · LƯƠNG TỐI THIỂU</small><b>${count(t,w('e3','một nghìn'),1231,.7)}</b><i>yên/giờ</i>`,540,1400,t,s('e3')+.2,e('e3')+.15);
   SR=t<s('e3')?'Nguồn: Cục Quản lý XNC Nhật Bản, 6/2026':'Nguồn: Bộ Lao động Nhật Bản, từ 10/2026';
  }
  // ===== SHINKANSEN
  if(t>=s('f1')-.1&&t<s('g1')+.4){
   const v=win(t,s('f1'),e('f1')+.1),q=RS.map(p=>P(p[0],p[1],.35)),gr=ss((t-s('f1')-.2)/2.2),n=Math.max(2,Math.floor(q.length*gr));
   glow(q.slice(0,n),'#5aa8ff',9,v);if(n<q.length)dot(q[n-1],14,'#5aa8ff',v);
   const t5=w('f1','đi Osaka'),t9=w('f1','đi Tokyo');
   if(t>t5){const u=ss((t-t5)/1.5);glow(q.slice(Math.round(iNG*(1-u)),iNG+1),'#ff5fd0',11,v);dot(q[Math.round(iNG*(1-u))],15,'#ff5fd0',v)}
   if(t>t9){const u=ss((t-t9)/1.7),k=Math.round(iNG+(q.length-1-iNG)*u);glow(q.slice(iNG,k+1),'#ffd34d',11,v);dot(q[k],15,'#ffd34d',v)}
   pin(P,...OS,'fo','OSAKA','gold',t,s('f1')+1.9,t9,90,1);pin(P,...NG,'fn','NAGOYA','gold',t,s('f1')+.9,e('f1')+.1,110,1);pin(P,...TK,'ft','TOKYO','gold',t,s('f1')+1.8,e('f1')+.1,90,1);
   pop('n11','chip num',`<small>NAGOYA → OSAKA</small><b>~50</b><i>phút</i>`,540,1420,t,w('f1','năm mươi')-.2,t9-.05);
   pop('n12','chip num',`<small>NAGOYA → TOKYO</small><b>~1,5</b><i>tiếng</i>`,540,1420,t,t9,e('f1')+.1);
  }
  // ===== CHENH LUONG
  pop('w1','title','Đừng chọn chỉ vì<br><em>lương giờ!</em>',540,520,t,w('g1','đừng'),e('g1')+.1);
  if(t>=s('g2')-.1&&t<s('g3')+.2){
   const a=mz-.1,b=e('g2')+.05,x=w('g2','cao hơn'),c=w('g2','Làm'),d=w('g2','chênh');
   pin(P,...MZ,'pm','MIYAZAKI <b>1.085</b>','',t,a,b,150,1.05,120);pin(P,...TK,'pk','TOKYO <b>1.280</b>','gold',t,x-.6,b,120,1.05,-250);
   pop('n13','chip num',`<small>CHÊNH MỖI GIỜ</small><b>+${count(t,x+.3,195,.6)}</b><i>yên</i>`,540,1390,t,x,c-.02);
   if(t>c)pop('n14','chip num gold',`<small>195 YÊN × 160 GIỜ</small><b>${count(t,c+.35,31200,Math.max(1,d-c+.3))}</b><i>yên/tháng</i>`,540,1390,t,c,b);
   SR='Nguồn: Bộ Lao động Nhật Bản, 10/2026 · lương trước thuế';
  }
  if(t>=s('g3')-.1&&t<s('h1')+.3){const a=w('g3','tiền nhà')-.05,b=e('g3')+.1;
   pop('m1','title','Nhưng <em>vơi rất nhanh</em>',540,480,t,w('g3','có thể'),b);
   pop('i1','chip icon',I.home+'TIỀN NHÀ',380,1390,t,a,b,{s:1.1});pop('i2','chip icon',I.train+'ĐI LẠI',700,1390,t,w('g3','đi lại')-.05,b,{s:1.1})}
  // ===== 3 CAU HOI
  if(t>=s('h1')-.1&&t<s('i1')){const b=split2[0],q=[['THỰC NHẬN?',I.yen,w('h1','Thực nhận')],['TIỀN NHÀ?',I.home,w('h1','Tiền nhà')],['TĂNG CA?',I.clock,w('h1','tăng ca')]];
   pop('h3','title','Trước khi ký,<br>hỏi đủ <em>3 câu</em>',540,520,t,s('h1')+.15,b);
   q.forEach(([n,i,a],k)=>{const x=210+k*330;pop('k'+k,'chip icon',i+n,x,1360,t,a-.1,b,{s:1.08});const z=a+1.1;pop('o'+k,'ok','✓',x+135,1262,t,z,b,{z:3})})}
  // ===== CTA
  if(t>=s('i2')-.1){pop('c1','title','Comment<br><em>vịnh bạn chọn</em> 👇',540,560,t,s('i2'),99);pop('c2','head','＋ Follow Vinamex HR',540,1400,t,w('i2','follow')-.05,99);
   pop('c3','chip','Ảnh vệ tinh: ESA WorldCover · Copernicus · NASA',540,1530,t,w('i2','follow')+.3,99,{s:.72})}
 }
 if(SR){src.textContent=SR;src.style.opacity=.95}
 // chuyen canh dia cau -> ban do: loe sang nhe
 const fl=Math.max(...[cut0,split1[0],split1[1],split2[0],split2[1]].map(c=>1-Math.abs(t-c)/.16));if(fl>0){cx.save();cx.globalAlpha=fl*.5;cx.fillStyle='#cfeaff';cx.fillRect(0,0,1080,1920);cx.restore()}
 for(const k in E)if(!E[k]._s)E[k].style.opacity=0;
}
await document.fonts.ready;
window.TOTAL=TL.total;window.render=frame;
window.SFX={whoosh:[cut0,split1[0],split1[1],s('d1'),port-.4,s('e1'),s('f1'),s('g1'),split2[0],split2[1],s('h1')],impact:[0.02,w('a1','không phải'),s('e1')+.1,w('g1','đừng')],pop:[tA-.3,tO-.3,w('c1','gần năm mươi'),w('c2','cao nhất'),w('c2','tiền thuê'),w('d1','gần bảy mươi'),w('d2','quê hương'),many,s('d3')+.1,s('e3')+.2,w('f1','năm mươi'),w('f1','đi Tokyo'),w('g3','tiền nhà'),w('g3','đi lại'),w('h1','Thực nhận'),w('h1','Tiền nhà'),w('h1','tăng ca')],ding:[w('e1','với hơn'),w('e2','một trăm'),w('g2','chênh'),w('h1','Thực nhận')+1.1,w('h1','Tiền nhà')+1.1,w('h1','tăng ca')+1.1,w('i2','follow')]};
window.READY=1;
