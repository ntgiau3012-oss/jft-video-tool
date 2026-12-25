// Tien ich ve/chuyen dong dung chung cho map01 va mau don hang
export const TL=await (await fetch('timeline.json')).json();
const cx=document.getElementById('ov').getContext('2d'),ui=document.getElementById('ui');
export const L=Object.fromEntries(TL.lines.map(l=>[l.id,l]));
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
// ---------- VUNG AN TOAN TIKTOK (do tu anh chup that tren iPhone, khung 1080x1920)
// App phong video cho day man hinh -> cat ~54px moi ben; o tim kiem che toi y~225; cot nut che x>905 tu y~930; mo ta che tu y~1540.
export const SAFE={x0:95,x1:985,xb:890,yb:900,y0:250,y1:1505};
const right=y=>y>SAFE.yb?SAFE.xb:SAFE.x1;
// toa do thiet ke cu (54..1026, 150..1560) -> vung an toan. x=540 giu giua man hinh.
const mx=x=>x===540?540:SAFE.x0+(x-54)*.82,my=y=>SAFE.y0+(y-150)*.87,KS=.85;
// raw: khong keo vao vung an toan (anh toan man hinh, ten bien/dao gan voi ban do)
function put(d,x,y,o,{s=1,r=0,ax=.5,ay=.5,z=0,raw=false}={}){
 if(!raw){const W=d.offsetWidth*s,H=d.offsetHeight*s;y=cl(y,SAFE.y0+(d.className.includes('chip')&&ay===1?128:0)+H*ay,SAFE.y1-H*(1-ay));x=cl(x,SAFE.x0+W*ax,Math.max(SAFE.x0+W*ax,right(y+H*(1-ay))-W*(1-ax)))}
 d.style.opacity=cl(o);d.style.zIndex=z;d.style.transformOrigin=`${ax*100}% ${ay*100}%`;d.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px) translate(${-ax*100}%,${-ay*100}%) rotate(${r}deg) scale(${s})`}
// chu/khung co dinh: tu thu nho de vua be ngang con thay duoc
function pop(id,cls,html,x,y,t,a,b,o={}){const v=win(t,a,b,.18,.25);if(v<=0)return;const d=el(id,cls,html),X=mx(x),Y=my(y),ax=o.ax??.5,k=(o.s||1)*KS,R=right(Y+d.offsetHeight*k/2),room=ax===0?R-X:2*Math.min(R-X,X-SAFE.x0);put(d,X,Y+(1-out((t-a)/.45))*46,v,{...o,s:Math.min(k,room/(d.offsetWidth||1))*(.8+.2*back((t-a)/.45))})}
function glow(pts,col,wd,a=1){if(pts.length<2)return;cx.save();cx.globalAlpha=a;cx.lineCap=cx.lineJoin='round';cx.beginPath();pts.forEach((p,i)=>i?cx.lineTo(p.x,p.y):cx.moveTo(p.x,p.y));cx.strokeStyle=col;cx.shadowColor=col;cx.shadowBlur=26;cx.globalAlpha=a*.45;cx.lineWidth=wd*2.6;cx.stroke();cx.globalAlpha=a;cx.shadowBlur=10;cx.lineWidth=wd;cx.stroke();cx.shadowBlur=0;cx.strokeStyle='#ffffffcc';cx.lineWidth=wd*.35;cx.stroke();cx.restore()}
function dot(p,r,col='#fff',a=1){cx.save();cx.globalAlpha=a;cx.shadowColor=col;cx.shadowBlur=30;cx.fillStyle='#fff';cx.beginPath();cx.arc(p.x,p.y,r,0,7);cx.fill();cx.fill();cx.restore()}
function pin(P,lo,la,id,html,cls,t,a,b,lift=130,sc=1,dx=0){const v=win(t,a,b,.25);if(v<=0)return;const p=P(lo,la);if(!p.ok)return;const h=lift*out((t-a)/.5);cx.save();cx.globalAlpha=v;cx.strokeStyle='#fff';cx.lineWidth=3;cx.beginPath();cx.moveTo(p.x,p.y);cx.lineTo(p.x+dx,p.y-h);cx.stroke();cx.restore();dot(p,9,'#8fe9ff',v);put(el(id,'chip '+cls,html),p.x+dx,p.y-h,v,{ay:1,s:sc*.88})}
// anh: pop len kem nhan, ben trong zoom cham
function card(id,img,label,t,a,b,o={}){const v=win(t,a,b,.2,.25);if(v<=0)return;const{x:x_=234,y:y_=1310,w:w_=360,h:h_=430,z=2,fix=false}=o,x=fix?x_:mx(x_),y=fix?y_:my(y_),cw=fix?w_:w_*.82,h=fix?h_:h_*.82,d=el(id,'card',`<img src="ph/${img}.jpg">`+(label?`<span>${label}</span>`:''));d.style.width=cw+'px';d.style.height=h+'px';d.firstChild.style.transform=`scale(${1.03+.035*(t-a)})`;put(d,x,y+(1-out((t-a)/.5))*70,v,{z,r:(1-out((t-a)/.5))*-5,s:.85+.15*back((t-a)/.5)})}
function full(id,img,t,a,b){const v=win(t,a,b,.4,.35);if(v<=0)return;const d=el(id,'full',`<img src="ph/${img}.jpg">`);d.firstChild.style.transform=`scale(${1.02+.018*(t-a)})`;put(d,0,0,v,{ax:0,ay:0,raw:true})}
const flag='<svg width="42" height="28" style="vertical-align:-3px;margin-right:12px"><rect width="42" height="28" rx="4" fill="#fff"/><circle cx="21" cy="14" r="8.5" fill="#d4122e"/></svg>';
function beam(P,lo,la,km,col,id,html,t,a,b){const v=win(t,a,b,.25);if(v<=0)return;const g=out((t-a)/1.1),p=P(lo,la),q=P(lo,la,km*g),W=30;cx.save();cx.globalAlpha=v;const gr=cx.createLinearGradient(p.x,p.y,q.x,q.y);gr.addColorStop(0,col+'66');gr.addColorStop(1,col+'ff');cx.shadowColor=col;cx.shadowBlur=34;cx.fillStyle=gr;cx.beginPath();cx.ellipse(p.x,p.y,W,W*.45,0,0,Math.PI);cx.lineTo(q.x-W,q.y);cx.ellipse(q.x,q.y,W,W*.45,0,Math.PI,0,true);cx.closePath();cx.fill();cx.shadowBlur=0;cx.fillStyle='#ffffffcc';cx.beginPath();cx.ellipse(q.x,q.y,W,W*.45,0,0,7);cx.fill();cx.restore();put(el(id,'chip',html),q.x,q.y-26,v,{ay:1,s:.88})}
const num=(id,html,t,a,b,g='')=>pop(id,'chip num '+g,html,452,1430,t,a,b,{ax:0,z:3});
const I={yen:'<svg viewBox="0 0 24 24"><path d="M5 3l7 9 7-9M12 12v9M7 13h10M7 17h10"/></svg>',home:'<svg viewBox="0 0 24 24"><path d="M3 11l9-8 9 8M5 10v11h14V10M10 21v-6h4v6"/></svg>',clock:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>',train:'<svg viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="14" rx="4"/><path d="M5 11h14M9 14h.01M15 14h.01M8 21l2-4M16 21l-2-4"/></svg>'};
export {beam,num,I,count,vn,back,cx,w,cl,ss,out,win,camera,E,el,put,pop,glow,dot,pin,card,full,flag};
