// Tien ich ve/chuyen dong dung chung cho mau don hang (tach tu stories/map01/scene.js)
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
function put(d,x,y,o,{s=1,r=0,ax=.5,ay=.5,z=0}={}){d.style.opacity=cl(o);d.style.zIndex=z;d.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px) translate(${-ax*100}%,${-ay*100}%) rotate(${r}deg) scale(${s})`}
function pop(id,cls,html,x,y,t,a,b,o={}){const v=win(t,a,b,.18,.25);if(v<=0)return;const d=el(id,cls,html);put(d,x,y+(1-out((t-a)/.45))*46,v,{...o,s:(o.s||1)*Math.min(1,980/((d.offsetWidth||1)*(o.s||1)))*(.8+.2*back((t-a)/.45))})}
function glow(pts,col,wd,a=1){if(pts.length<2)return;cx.save();cx.globalAlpha=a;cx.lineCap=cx.lineJoin='round';cx.beginPath();pts.forEach((p,i)=>i?cx.lineTo(p.x,p.y):cx.moveTo(p.x,p.y));cx.strokeStyle=col;cx.shadowColor=col;cx.shadowBlur=26;cx.globalAlpha=a*.45;cx.lineWidth=wd*2.6;cx.stroke();cx.globalAlpha=a;cx.shadowBlur=10;cx.lineWidth=wd;cx.stroke();cx.shadowBlur=0;cx.strokeStyle='#ffffffcc';cx.lineWidth=wd*.35;cx.stroke();cx.restore()}
function dot(p,r,col='#fff',a=1){cx.save();cx.globalAlpha=a;cx.shadowColor=col;cx.shadowBlur=30;cx.fillStyle='#fff';cx.beginPath();cx.arc(p.x,p.y,r,0,7);cx.fill();cx.fill();cx.restore()}
function pin(P,lo,la,id,html,cls,t,a,b,lift=130,sc=1,dx=0){const v=win(t,a,b,.25);if(v<=0)return;const p=P(lo,la);if(!p.ok)return;const h=lift*out((t-a)/.5);cx.save();cx.globalAlpha=v;cx.strokeStyle='#fff';cx.lineWidth=3;cx.beginPath();cx.moveTo(p.x,p.y);cx.lineTo(p.x+dx,p.y-h);cx.stroke();cx.restore();dot(p,9,'#8fe9ff',v);put(el(id,'chip '+cls,html),p.x+dx,p.y-h,v,{ay:1,s:sc})}
// anh: pop len kem nhan, ben trong zoom cham
function card(id,img,label,t,a,b,o={}){const v=win(t,a,b,.2,.25);if(v<=0)return;const{x=234,y=1310,w:cw=360,h=430,z=2}=o,d=el(id,'card',`<img src="ph/${img}.jpg">`+(label?`<span>${label}</span>`:''));d.style.width=cw+'px';d.style.height=h+'px';d.firstChild.style.transform=`scale(${1.03+.035*(t-a)})`;put(d,x,y+(1-out((t-a)/.5))*70,v,{z,r:(1-out((t-a)/.5))*-5,s:.85+.15*back((t-a)/.5)})}
function full(id,img,t,a,b){const v=win(t,a,b,.4,.35);if(v<=0)return;const d=el(id,'full',`<img src="ph/${img}.jpg">`);d.firstChild.style.transform=`scale(${1.02+.018*(t-a)})`;put(d,0,0,v,{ax:0,ay:0})}
const flag='<svg width="42" height="28" style="vertical-align:-3px;margin-right:12px"><rect width="42" height="28" rx="4" fill="#fff"/><circle cx="21" cy="14" r="8.5" fill="#d4122e"/></svg>';
export {cx,w,cl,ss,out,win,vn,camera,E,el,put,pop,glow,dot,pin,card,full,flag};
