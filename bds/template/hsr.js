// Đường sắt tốc độ cao: cầu cạn dầm hộp, cầu dây văng, đoàn tàu, ga vòm (đặt trên bản đồ thật) và các "sân khấu" riêng: ga ngầm, máy đào hầm, bãi đúc dầm, lao dầm.
// Bật bằng "hsr": {...} trong tệp tập. Kích thước lấy từ số nhà đầu tư công bố ghi trong tệp nguồn của tập; phần còn lại là minh họa.
export function mkHsr(T,{C,off,at,tan,LEN,near3,scene}){
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,u)=>a+(b-a)*u,ss=u=>{u=cl(u);return u*u*(3-2*u)},eo=u=>1-Math.pow(1-cl(u),3);
let sd=77;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const K1=LEN/1000,BR=C.bridge,DK=C.deck||12,UP=C.portal||3.17;
const lam=(c,o={})=>new T.MeshLambertMaterial({color:c,side:T.DoubleSide,...o}),pho=(c,o={})=>new T.MeshPhongMaterial({color:c,side:T.DoubleSide,shininess:50,specular:0x444444,...o});
const conc=lam(0xd9d6cc),conc2=lam(0xc4c1b8),slab=lam(0x8f9092),railM=pho(0x6d6f74,{shininess:90,specular:0xaaaaaa}),mast=lam(0x9aa3ab),wire=new T.MeshBasicMaterial({color:0x30363c,side:T.DoubleSide}),steel=pho(0x9fb4c6),tower=lam(0xeeece4),cable=new T.MeshBasicMaterial({color:0xf3f1e8}),red=pho(0xd0232c),blueS=pho(0x1f5fae),yel=pho(0xf0b21c),dark=lam(0x24282e),glass=pho(0x35506a,{shininess:120,specular:0xffffff}),white=lam(0xf4f2ec);
// cao độ mặt cầu theo km: chui lên từ hầm, vồng cao ở cầu vượt sông lớn
const dk=k=>{let h=DK*ss((k-UP+.12)/.6)+.4;if(BR){const d=Math.max(0,Math.abs(k-BR.km)-BR.len/2000);h+=(BR.h-DK)*(1-ss(d/BR.appr))}return h};
const W=(k,o,y)=>{const p=off(k,o,.06);return new T.Vector3(p[0],dk(k)+y,p[1])};
const PROF=[[-6.3,0],[-6.3,1.15],[-6.05,1.15],[-6.05,.05],[6.05,.05],[6.05,1.15],[6.3,1.15],[6.3,-.3],[3.2,-.75],[2.7,-3.1],[-2.7,-3.1],[-3.2,-.75],[-6.3,-.3],[-6.3,0]];
const G=new T.Group();near3.add(G);
function mesh(V,m,g=G){const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(V,3));q.computeVertexNormals();const r=new T.Mesh(q,m);r.castShadow=r.receiveShadow=true;g.add(r);return r}
// quét mặt cắt, chia khúc 3 km để máy bỏ qua khúc ngoài khung hình
function sweep(prof,mat,k0,k1,step=.02,sh=true){for(let a=k0;a<k1-1e-6;a+=3){const b=Math.min(k1,a+3),n=Math.max(1,Math.ceil((b-a)/step)),V=[];const row=i=>{const k=a+(b-a)*i/n;return prof.map(([o,y])=>{const p=off(k,o,.06);return[p[0],dk(k)+y,p[1]]})};let A=row(0);for(let i=1;i<=n;i++){const B=row(i);for(let j=0;j<prof.length-1;j++)V.push(...A[j],...A[j+1],...B[j+1],...A[j],...B[j+1],...B[j]);A=B}mesh(V,mat).castShadow=sh}}
const K0=UP-.02,Kb0=BR?BR.km-BR.len/2000:1e9,Kb1=BR?BR.km+BR.len/2000:1e9;
sweep(PROF,conc,K0,Math.min(Kb0,K1));if(BR){sweep(PROF,conc,Kb1,K1);sweep([[-7,0],[-7,1.15],[-6.8,1.15],[-6.8,.05],[6.8,.05],[6.8,1.15],[7,1.15],[7,-.9],[-7,-.9],[-7,0]],white,Kb0,Kb1)}
for(const c of[-2.5,2.5]){sweep([[c-1.35,.05],[c-1.35,.3],[c+1.35,.3],[c+1.35,.05]],slab,K0,K1,.03,false);for(const r of[-.75,.75])sweep([[c+r-.05,.3],[c+r-.05,.5],[c+r+.05,.5],[c+r+.05,.3]],railM,K0,K1,.03,false);
sweep([[c,5.85],[c,5.92]],wire,K0,K1,.05,false);sweep([[c,7.15],[c,7.22]],wire,K0,K1,.05,false)}
const O=new T.Object3D(),M4=()=>{O.updateMatrix();return O.matrix.clone()};
function inst(g,m,L,gr=G,sh=true){const q=new T.InstancedMesh(g,m,L.length);L.forEach((a,i)=>q.setMatrixAt(i,a));q.castShadow=sh;q.receiveShadow=true;q.frustumCulled=false;gr.add(q);return q}
// theo khúc 3 km cho cột trụ
function instK(g,m,L,sh=true){const B={};for(const[k,a]of L)(B[Math.floor(k/3)]??=[]).push(a);for(const i in B){const q=inst(g,m,B[i],G,sh);q.frustumCulled=true;q.computeBoundingSphere()}}
const box=new T.BoxGeometry(1,1,1),cyl=new T.CylinderGeometry(1,1,1,16);
const put=(x,y,z,ry=0,a=1,b=1,c=1,rx=0,rz=0)=>{O.position.set(x,y,z);O.rotation.set(rx,ry,rz);O.scale.set(a,b,c);return M4()};
const beam=(p,q,w,h=w)=>{O.position.copy(p).add(q).multiplyScalar(.5);O.scale.set(w,h,p.distanceTo(q));O.lookAt(q);return M4()};
const ang=k=>{const t=tan(k);return Math.atan2(t[0],t[1])};
{const S=[],H=[],F=[],SP=.0326;for(let k=UP+.24;k<K1;k+=SP){if(BR&&k>Kb0+.004&&k<Kb1-.004)continue;const p=at(k),a=ang(k),h=dk(k)-3.1,f=1+cl((h-12)/60)*.75;if(h<1.5)continue;const m=(...z)=>[k,put(p[0],z[0],p[1],a,z[1]*f,z[2],z[3]*f)];S.push(m((h-1.6)/2,4.6,h-1.6,2.5));H.push(m(h-.9,6.2,1.8,3.1));F.push(m(.7,9.5,2,7))}
instK(box,conc,S);instK(box,conc2,H);instK(box,conc2,F)}
{const P=[],A=[];for(let k=UP+.05;k<K1;k+=.05)for(const s of[-1,1]){const p=off(k,s*5.75,.06),q=off(k,s*4.1,.06),a=ang(k),y=dk(k);P.push([k,put(p[0],y+3.9,p[1],a,.28,7.8,.28)]);A.push([k,put(q[0],y+6.5,q[1],a,3.4,.14,.14)])}instK(box,mast,P,false);instK(box,mast,A,false)}
// ---- cầu dây văng dầm giàn thép, hai tháp chữ A ----
if(BR){const s=[],c=[],t=[],f=[],hm=BR.main/2000,st=.01,X=6.7,TD=9;
for(let k=Kb0;k<Kb1-1e-6;k+=st){const e=Math.min(k+st,Kb1);for(const x of[-X,X]){s.push(beam(W(k,x,-TD),W(e,x,-TD),.8,.9),beam(W(k,x,-1.2),W(e,x,-1.2),.7,.8),beam(W(k,x,-TD),W(k,x,-1),.5));s.push(beam(W(k,x,-TD),W(k+st/2,x,-1),.45),beam(W(k+st/2,x,-1),W(e,x,-TD),.45))}s.push(beam(W(k,-X,-TD),W(k,X,-TD),.45),beam(W(k,-X,-TD),W(e,X,-TD),.3))}
for(const g of[-1,1]){const k=BR.km+g*hm,H=BR.top-dk(k),y0=-dk(k),hw=y=>lerp(15.5,1.6,(y-y0)/(H-y0));
const pt=(x,y)=>W(k,x,y);for(const x of[-1,1]){t.push(beam(pt(x*hw(y0),y0),pt(x*hw(0),0),5.2,4.4),beam(pt(x*hw(0),0),pt(x*hw(H*.62),H*.62),4.6,3.9),beam(pt(x*hw(H*.62),H*.62),pt(x*hw(H),H),4,3.4))}
t.push(beam(pt(-hw(-13),-13),pt(hw(-13),-13),4,3.4),beam(pt(-hw(H*.6),H*.6),pt(hw(H*.6),H*.6),3.4,3),beam(pt(0,H*.72),pt(0,H+3),4.4,5));f.push(beam(pt(-24,y0+2.5),pt(24,y0+2.5),26,6));
const N=9;for(let i=1;i<=N;i++)for(const d of[-1,1]){const inn=d===-g,R=inn?hm*.965:Math.min(BR.len/2000-hm,hm*1.45),kk=k+d*R*i/N;for(const x of[-X,X])c.push(beam(pt(Math.sign(x)*1.2,H*(.66+.32*i/N)),W(kk,x,.4),.3))}}
for(const k of[Kb0,Kb1]){f.push(beam(W(k,-8,-dk(k)+2),W(k,8,-dk(k)+2),12,5));t.push(beam(W(k,-5.5,-dk(k)),W(k,-5.5,-TD-.4),3,4),beam(W(k,5.5,-dk(k)),W(k,5.5,-TD-.4),3,4),beam(W(k,-7.5,-TD-1.2),W(k,7.5,-TD-1.2),3.4,2))}
inst(box,steel,s);inst(box,tower,t);inst(box,conc2,f);inst(box,cable,c,G,false)}
// ---- đoàn tàu 7 toa, dài khoảng 200 m; màu theo phối cảnh nhà đầu tư: thân trắng kem, mũi đỏ, sọc vàng, cửa đỏ ----
const CL=28.3,GAP=.45,NC=7,NL=9.2,HW=1.55;const NS=t=>({b:.32+.45*t**4,t:.95+3.05*Math.pow(Math.max(0,1-t**2.15),.78),w:HW*Math.pow(Math.max(0,1-t**2.7),.52),n:lerp(4.6,2.3,ss(t*1.4))});
function carGeo(nose){const M=40,V=[],I=[],Z=[];const L=CL/2;for(let i=0;i<=10;i++)Z.push([lerp(-L,nose?L-NL:L,i/10),0]);if(nose)for(let i=1;i<=34;i++){const t=1-Math.pow(1-i/34,1.8);Z.push([L-NL+NL*t,t])}
Z.forEach(([z,t])=>{const s=NS(t),m=(s.t+s.b)/2,h=(s.t-s.b)/2;for(let j=0;j<=M;j++){const a=j/M*Math.PI*2,c=Math.cos(a),q=Math.sin(a),e=2/s.n;V.push(Math.sign(c)*Math.pow(Math.abs(c),e)*Math.max(s.w,.01),m+Math.sign(q)*Math.pow(Math.abs(q),e)*Math.max(h,.01),z)}});
const w=M+1;for(let i=0;i<Z.length-1;i++)for(let j=0;j<M;j++){const a=i*w+j,b=a+1,c=a+w,d=c+1;I.push(a,b,c,b,d,c)}const caps=nose?[0]:[0,Z.length-1];for(const r of caps){const c=V.length/3;V.push(0,2.1,Z[r][0]);for(let j=0;j<M;j++)r?I.push(c,r*w+j,r*w+j+1):I.push(c,r*w+j+1,r*w+j)}
const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(V,3));g.setIndex(I);g.computeVertexNormals();
// khâu mép vòng cho mặt bóng liền
const nn=g.attributes.normal;for(let i=0;i<Z.length;i++){const a=i*w,b=a+M;const x=nn.getX(a)+nn.getX(b),y=nn.getY(a)+nn.getY(b),z=nn.getZ(a)+nn.getZ(b),d=Math.hypot(x,y,z)||1;nn.setXYZ(a,x/d,y/d,z/d);nn.setXYZ(b,x/d,y/d,z/d)}return g}
function carMat(nose){const m=new T.MeshPhongMaterial({color:0xffffff,shininess:85,specular:0x555555,side:T.DoubleSide});m.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 lp;').replace('#include <begin_vertex>','#include <begin_vertex>\nlp=position;');q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 lp;float bx(float v,float a,float b){float w=max(fwidth(v),.004);return smoothstep(a-w,a+w,v)*(1.-smoothstep(b-w,b+w,v));}').replace('#include <color_fragment>',`#include <color_fragment>
{float y=lp.y,z=lp.z,ax=abs(lp.x),L=${(CL/2).toFixed(2)},ns=L-${NL.toFixed(1)},t=${nose?'clamp((z-ns)/'+NL.toFixed(1)+',0.,1.)':'0.'};
vec3 cream=vec3(.86,.83,.76),rd=vec3(.62,.012,.03),gd=vec3(.83,.50,.03),gl=vec3(.018,.028,.042);vec3 c=cream;
c=mix(c,vec3(.62,.62,.60),smoothstep(3.80,3.92,y)*(1.-step(.02,t)));
float side=step(.9,ax/1.55+t*.6);
float zE=${nose?'ns+3.6-(y-2.0)*1.6':'L-.9'};float band=bx(y,1.98,2.95)*bx(z,-L+.9,zE);float wn=bx(fract((z+1.1)/2.25),.05,.95)*bx(y,2.08,2.86);
c=mix(c,mix(vec3(.05,.055,.065),gl+.16*vec3(.5,.7,.9)*smoothstep(2.1,2.9,y),wn),band);
c=mix(c,gd,bx(y,1.62,1.76)*bx(z,-L,${nose?'ns+4.6':'L'}));
c=mix(c,rd,bx(y,.0,.52));
float d1=bx(z,${nose?'ns-1.5':'L-2.6'},${nose?'ns-.35':'L-1.45'})+bx(z,-L+1.45,-L+2.6);c=mix(c,rd,clamp(d1,0.,1.)*bx(y,.62,3.25));c=mix(c,gl,clamp(${nose?'bx(z,ns-1.2,ns-.65)':'bx(z,L-2.3,L-1.75)'}+bx(z,-L+1.75,-L+2.3),0.,1.)*bx(y,2.05,2.9));
${nose?`float hw=1.55*pow(max(0.,1.-pow(t,2.7)),.52)+.001,w=ax/hw;float ws=bx(t,.17,.60)*(1.-smoothstep(.61,.625,w+max(0.,.30-t)*1.1))*step(1.9,y);float rim=bx(t,.12,1.)*(1.-smoothstep(.715,.73,w+max(0.,.30-t)*1.1))*step(1.9,y);
c=mix(c,rd,max(rim,smoothstep(.585,.592,t)*smoothstep(1.30,1.33,y+.25*(1.-t))));c=mix(c,gl+vec3(.02,.05,.08),ws);
float hl=bx(t,.70,.80)*bx(w,.50,.80)*step(1.4,y);c=mix(c,vec3(1.6,1.6,1.45),hl);`:''}
diffuseColor.rgb=c;}`)};m.customProgramCacheKey=()=>'car'+nose;return m}
const gA=carGeo(true),gM=carGeo(false),mA=carMat(true),mM=carMat(false);
function mkTrain(par){const L=[];for(let i=0;i<NC;i++){const c=new T.Group(),e=i===0||i===NC-1,b=new T.Mesh(e?gA:gM,e?mA:mM);b.castShadow=b.receiveShadow=true;if(i===NC-1)b.rotation.y=Math.PI;c.add(b);
const add=(w,h,d,x,y,z,m)=>{const q=new T.Mesh(box,m);q.scale.set(w,h,d);q.position.set(x,y,z);c.add(q)};for(const z of[-9.4,9.4])if(!(i===0&&z>0)&&!(i===NC-1&&z<0)||1)add(2.5,.62,3.6,0,.32,z*(e?.86:1),dark);add(2.7,.3,12,0,.3,0,dark);if(i<NC-1)add(2.5,3,GAP+.3,0,2.1,-CL/2-GAP/2,dark);
if(i===1||i===5){add(1.6,.25,3,0,4.1,2,mast);const q=new T.Mesh(box,mast);q.scale.set(.1,.1,2.6);q.position.set(0,4.9,2.6);q.rotation.x=-.75;c.add(q);add(1.7,.08,.3,0,5.78,3.5,dark)}par.add(c);L.push(c)}return L}
const T1=mkTrain(near3),T2=mkTrain(near3);
function setTrain(tr,km,o,vis,flip){const s=flip?-1:1;tr.forEach((c,i)=>{const k=km-s*(i*(CL+GAP)+CL/2)/1000;c.visible=vis&&k>K0+.01&&k<K1-.01;if(!c.visible)return;const h=CL/3000,a=off(k-h,o,.06),b=off(k+h,o,.06),A=new T.Vector3(a[0],dk(k-h),a[1]),B=new T.Vector3(b[0],dk(k+h),b[1]);c.position.copy(A).add(B).multiplyScalar(.5);c.position.y+=.5;c.up.set(0,1,0);const tg=(flip?A:B).clone();tg.y+=.5;c.lookAt(tg)})}
// ---- ga Cần Giờ: mái vòm dài, dải chữ V đỏ trắng (theo phối cảnh nhà đầu tư) ----
if(C.station){const S=C.station,k=S.km,g=new T.Group(),p=at(k);g.position.set(p[0],0,p[1]);g.rotation.y=ang(k);G.add(g);const L=S.len||250,Rr=S.r||27,y0=dk(k);const V=[],U=[],N=40,Mz=60;const P=(i,j)=>{const a=lerp(-1.42,1.42,i/N),z=lerp(-L/2,L/2,j/Mz),r=Rr*(1+.05*Math.cos(z/L*Math.PI*2));const cut=Math.pow(Math.abs(Math.sin(a)),2);return[Math.sin(a)*r,Math.cos(a)*r*.86+y0-3,z+(z>0?1:-1)*cut*-9*Math.pow(Math.abs(z)/(L/2),6)]};
for(let i=0;i<N;i++)for(let j=0;j<Mz;j++){const q=[[i,j],[i+1,j],[i+1,j+1],[i,j],[i+1,j+1],[i,j+1]];for(const[a,b]of q){V.push(...P(a,b));U.push(a/N,b/Mz)}}
const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(V,3));bg.setAttribute('uv',new T.Float32BufferAttribute(U,2));bg.computeVertexNormals();const m=new T.MeshPhongMaterial({color:0xffffff,side:T.DoubleSide,shininess:40,specular:0x333333});m.defines={USE_UV:''};m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{float s=abs(vUv.x-.5)*2.,z=(vUv.y-.40)*${L.toFixed(1)};float fw=fwidth(z)+.05;vec3 c=vec3(.66,.60,.52);c*=.93+.07*step(.08,fract(z/3.2))*step(.06,fract(s*9.));
float sk=1.-smoothstep(.36,.40,s);c=mix(c,vec3(.10,.20,.36)*(.8+.4*step(.1,fract(z/4.))*step(.1,fract(s*10.))),sk*step(-52.,z)*step(z,28.));
float v=abs(z)-(6.+30.*pow(1.-s,1.35));
for(int i=0;i<3;i++){float d=v-float(i)*7.5;float w=1.-smoothstep(1.7,1.7+fw,abs(d));vec3 k=i==1?vec3(.66,.05,.03):vec3(.9,.88,.84);c=mix(c,k,w);}
float d2=abs(z-58.-14.*(1.-s));c=mix(c,vec3(.9,.88,.84),1.-smoothstep(1.6,1.6+fw,d2));float d3=abs(z-72.-14.*(1.-s));c=mix(c,vec3(.9,.88,.84),1.-smoothstep(1.6,1.6+fw,d3));
diffuseColor.rgb=c;}`)};const sh=new T.Mesh(bg,m);sh.castShadow=sh.receiveShadow=true;g.add(sh);
const col=[],pl=[],fl=[];for(let z=-L/2+8;z<=L/2-8;z+=9)for(const x of[-1,1])col.push(put(x*(Rr-1),y0/2-.5,z,0,1,y0+3,1.6));for(const x of[-1,1]){pl.push(put(x*11.2,y0+.65,0,0,8.6,1.1,L-26))}fl.push(put(0,y0-1.6,0,0,Rr*2-6,1,L-14),put(0,.35,0,0,Rr*2+10,.7,L+16));inst(box,white,col,g);inst(box,lam(0xcfcac0),pl,g);inst(box,conc2,fl,g);
const gw=new T.Mesh(box,new T.MeshPhongMaterial({color:0x7fa6c4,transparent:true,opacity:.45,shininess:100}));gw.scale.set(Rr*2-9,y0-3,L-20);gw.position.set(0,(y0-2)/2,0);g.add(gw);
// bãi đỗ xe và cây
const sx=S.side||1,ca=[],tr=[],cs=[0xf2f2f2,0xc9252c,0x2b2f36,0xd9b23a,0x9aa3ab];const pa=new T.Mesh(box,lam(0x55585d));pa.scale.set(190,.3,250);pa.position.set(sx*(Rr+115),.25,0);pa.receiveShadow=true;g.add(pa);
for(let r=0;r<9;r++)for(let i=0;i<34;i++){const x=sx*(Rr+32+r*20),z=-116+i*7;if(rnd()<.72)ca.push(put(x+4,1.05,z,Math.PI/2+.05,1.9,1.35,4.4));if(i%2)tr.push(put(x-3.5,3.4,z,rnd()*6,3.1,3.3,3.1))}
const cm=inst(box,lam(0xffffff),ca,g);ca.forEach((_,i)=>cm.setColorAt(i,new T.Color(cs[Math.floor(rnd()*5)])));const ic=new T.IcosahedronGeometry(1,1);inst(ic,lam(0x3f7a33),tr,g);g.userData.k=k;
if(C.depot){const D=C.depot,q=new T.Group(),e=at(D.km);q.position.set(e[0],0,e[1]);q.rotation.y=ang(D.km);G.add(q);const x0=D.off,rl=[],sh=[],rf=[],tk=[];const b=new T.Mesh(box,lam(0xa9a79e));b.scale.set(D.w,.4,D.d);b.position.set(x0,.3,0);b.receiveShadow=true;q.add(b);
for(let i=0;i<16;i++){const x=x0-D.w*.44+i*9;tk.push(put(x,.62,0,0,3,.2,D.d*.92));for(const r of[-.75,.75])rl.push(put(x+r,.85,0,0,.14,.25,D.d*.92))}inst(box,slab,tk,q,false);inst(box,railM,rl,q,false);
for(let i=0;i<3;i++){sh.push(put(x0+D.w*.24,8,-D.d*.31+i*D.d*.31,0,D.w*.4,15,D.d*.25));rf.push(put(x0+D.w*.24,16,-D.d*.31+i*D.d*.31,0,D.w*.41,1.4,D.d*.26))}inst(box,white,sh,q);inst(box,red,rf,q);const oc=new T.Mesh(box,glass);oc.scale.set(46,26,30);oc.position.set(x0-D.w*.44+16*9+22,13,D.d*.40);oc.castShadow=true;q.add(oc);
for(const[a,z]of[[1,-40],[4,30],[8,-10]]){const tt=mkTrain(q);tt.forEach((c,i)=>c.position.set(x0-D.w*.44+a*9,1,z+90-i*(CL+GAP)))}}}
// ================= SÂN KHẤU =================
const SET={},root=new T.Group();root.visible=false;scene.add(root);const stage=n=>{const g=new T.Group();g.visible=false;root.add(g);return SET[n]={g,up:null}};
const add=(g,geo,m,x,y,z,sx=1,sy=1,sz=1,rx=0,ry=0,rz=0)=>{const q=new T.Mesh(geo,m);q.position.set(x,y,z);q.scale.set(sx,sy,sz);q.rotation.set(rx,ry,rz);q.castShadow=q.receiveShadow=true;g.add(q);return q};
const V3=(x,y,z)=>new T.Vector3(x,y,z);
function straight(prof,len,mat,cap=true){const V=[],h=len/2;for(let j=0;j<prof.length-1;j++){const[a,b]=prof[j],[c,d]=prof[j+1];V.push(a,b,-h,c,d,-h,c,d,h,a,b,-h,c,d,h,a,b,h)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(V,3));g.computeVertexNormals();const o=new T.Group(),m=new T.Mesh(g,mat);m.castShadow=m.receiveShadow=true;o.add(m);if(cap){const s=new T.Shape(prof.slice(0,-1).map(p=>new T.Vector2(...p))),hl=new T.Path([[-2.7,-.75],[2.7,-.75],[2.25,-2.75],[-2.25,-2.75]].map(p=>new T.Vector2(...p)));s.holes.push(hl);for(const z of[-h,h]){const c=new T.Mesh(new T.ShapeGeometry(s),mat);c.position.z=z;c.receiveShadow=true;o.add(c)}const iv=[[-2.7,-.75],[2.7,-.75],[2.25,-2.75],[-2.25,-2.75],[-2.7,-.75]];o.add(straight(iv,len,conc2,false))}return o}
const GP=PROF.map(([x,y])=>[x,y>0?.06*(y>1):y]);GP[1][1]=GP[2][1]=.04;
const soilM=(()=>{const m=lam(0xffffff);m.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wq;').replace('#include <begin_vertex>','#include <begin_vertex>\nwq=(modelMatrix*vec4(position,1.)).xyz;');q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wq;float hs(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.54);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}').replace('#include <color_fragment>',`#include <color_fragment>
{vec2 p=vec2(wq.z+wq.x,wq.y);float w=ns(vec2(p.x*.02,3.))*5.+ns(p*.12)*1.2,d=-p.y+w-3.;vec3 c=vec3(.40,.27,.15);c=mix(c,vec3(.29,.27,.24),smoothstep(3.6,4.,d));c=mix(c,vec3(.34,.30,.22),smoothstep(15.6,16.,d));c=mix(c,vec3(.52,.39,.21),smoothstep(26.6,27.,d));c=mix(c,vec3(.42,.32,.24),smoothstep(39.6,40.,d));c*=.80+.25*ns(p*1.7)+.18*ns(p*.35);diffuseColor.rgb=c;}`)};return m})();
const grass=lam(0x7c9a5a),pave=lam(0xb9b4a8),ico=new T.IcosahedronGeometry(1,1),leaf=lam(0x3d7431);
function forest(g,n,f,s0=2.2){const L=[],c=[];for(let i=0;i<n;i++){const p=f();if(!p)continue;const s=s0*(.75+rnd()*.7);L.push(put(p[0],(p[2]||0)+s*.95,p[1],rnd()*6,s,s*1.1,s))}const q=inst(ico,lam(0xffffff),L,g);L.forEach((_,i)=>q.setColorAt(i,new T.Color().setHSL(.27+rnd()*.05,.42,.17+rnd()*.10)));return q}
function trainAt(tr,z,x,y){tr.forEach((c,i)=>c.position.set(x,y,z-CL/2-i*(CL+GAP)))}
function person(g,x,z,y=0){add(g,box,yel,x,y+1.1,z,.45,.75,.3);add(g,box,lam(0x2b4f86),x,y+.4,z,.4,.8,.28);add(g,ico,white,x,y+1.68,z,.17,.17,.17)}
// --- máy đào hầm: mặt cắt dọc qua tim hầm (mặt phẳng x=0) ---
function mkTbm(){const s=stage('tbm'),g=s.g,R=6.5,Y=-23,Z0=-190,Z1=260;const B=-230;
const top=add(g,box,soilM,0,(Y+R)/2,(Z0+Z1)/2,.02,-(Y+R),Z1-Z0),bot=add(g,box,soilM,0,(B+Y-R)/2,(Z0+Z1)/2,.02,Y-R-B,Z1-Z0),fr=add(g,box,soilM,0,Y,0,.02,2*R,1);
add(g,box,pave,-60,-.25,10,120,.5,Z1-Z0);const bd=[];for(let i=0;i<46;i++){const x=-14-rnd()*95,z=Z0+rnd()*(Z1-Z0),h=6+rnd()*(rnd()<.2?46:13);bd.push(put(x,h/2,z,0,9+rnd()*10,h,9+rnd()*10))}const bm=inst(box,lam(0xffffff),bd,g);bd.forEach((_,i)=>bm.setColorAt(i,new T.Color([0xd8d2c6,0xc2b8a6,0xb8c4ce,0xa86a55,0xe6e0d4][i%5])));
forest(g,60,()=>[-3-rnd()*9,Z0+rnd()*(Z1-Z0)],2);const cc=[0xb5342c,0x2b5fa8,0xd68a23,0x2f7f56];for(let i=0;i<34;i++)add(g,box,lam(cc[i%4]),-12-(i%5)*3,1.35+(i%3)*2.7,60+Math.floor(i/5)*13,2.5,2.6,12);
// vành vỏ hầm: nửa trong thấy được
const ringG=(()=>{const V=[],n=22,r0=R-.05,r1=R-.6,w=1.92;for(let i=0;i<n;i++){const a=Math.PI/2+Math.PI*i/n,b=Math.PI/2+Math.PI*(i+1)/n,p=(q,r,z)=>[Math.cos(q)*r,Math.sin(q)*r,z];V.push(...p(a,r1,0),...p(b,r1,0),...p(b,r1,w),...p(a,r1,0),...p(b,r1,w),...p(a,r1,w));for(const z of[0,w])V.push(...p(a,r0,z),...p(b,r0,z),...p(b,r1,z),...p(a,r0,z),...p(b,r1,z),...p(a,r1,z))}for(const y of[-1,1])V.push(0,y*r0,0,0,y*r1,0,0,y*r1,w,0,y*r0,0,0,y*r1,w,0,y*r0,w);const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(V,3));q.computeVertexNormals();return q})();
const nR=170,rg=new T.InstancedMesh(ringG,lam(0xffffff),nR);rg.frustumCulled=false;for(let i=0;i<nR;i++){rg.setMatrixAt(i,put(0,Y,Z0+i*2));rg.setColorAt(i,new T.Color(i%2?0xc9c6bd:0xb9b6ad))}rg.receiveShadow=true;g.add(rg);
const deck=add(g,box,conc2,-2.5,Y-4.4,Z0+60,5,.5,120),rl=add(g,box,railM,-1,Y-4,Z0+60,.15,.25,120);
// máy
const M=new T.Group();M.position.y=Y;g.add(M);const sh=new T.Mesh(new T.CylinderGeometry(R+.05,R+.05,11,48,1,true).rotateX(Math.PI/2),pho(0xe9edf0,{shininess:80}));sh.position.z=-6;sh.castShadow=true;M.add(sh);for(const z of[-1.2,-5,-9])add(M,new T.TorusGeometry(R+.08,.16,8,60),blueS,0,0,z);
const hd=new T.Group();M.add(hd);add(hd,new T.CylinderGeometry(R+.1,R+.1,1.4,48).rotateX(Math.PI/2),pho(0x2b6cb0),0,0,.2);for(let i=0;i<8;i++){const a=i*Math.PI/4;add(hd,box,i%2?red:white,Math.cos(a)*R*.5,Math.sin(a)*R*.5,1.05,R*.98,1.15,.5,0,0,a);add(hd,box,dark,Math.cos(a+.39)*R*.62,Math.sin(a+.39)*R*.62,.95,R*.55,1.1,.1,0,0,a+.39);for(let j=1;j<6;j++)add(hd,cyl,steel,Math.cos(a)*R*j/6,Math.sin(a)*R*j/6,1.45,.34,.3,.34,0,0,a)}add(hd,new T.SphereGeometry(1.25,20,12),yel,0,0,.95);
const bk=new T.Group();M.add(bk);for(let i=0;i<4;i++){const z=-20-i*14;add(bk,box,yel,-2.4,-3.6,z,4.6,.3,12.5);add(bk,box,yel,-2.4,.6,z,4.6,.3,12.5);for(const q of[-5.5,5.5])add(bk,box,yel,-.3,-1.5,z+q,.3,4.2,.3);add(bk,box,[blueS,white,red,steel][i],-3,-2.2,z,2.6,2.2,8);add(bk,cyl,steel,-1,1.6,z,.35,13.5,.35,Math.PI/2)}add(M,new T.CylinderGeometry(.7,.7,16,14),steel,-1.5,-1.8,-9,1,1,1,1.15);
const tr=mkTrain(g);s.up=(u,E)=>{const z=lerp(E.z0??-10,E.z1??55,u);M.position.z=z;hd.rotation.z=(E.t||0)*.9;const f=z+1;fr.position.z=(f+Z1)/2;fr.scale.z=Z1-f;for(let i=0;i<nR;i++);rg.count=Math.max(0,Math.floor((z-11-Z0)/2));const dl=z-85-Z0;deck.visible=rl.visible=dl>4;if(dl>4){deck.scale.z=rl.scale.z=dl;deck.position.z=rl.position.z=Z0+dl/2}tr.forEach(c=>c.visible=!!E.tr);if(E.tr){trainAt(tr,Z0+E.tr*u,-1.6,Y-3.9)}}}
// --- ga ngầm Bến Thành: mặt cắt dọc ---
function mkSta(){const s=stage('ga'),g=s.g,L=565.85,D=34,Z=L/2;const B=-260;
add(g,box,soilM,0,(B-D)/2,0,.02,-B-D,L+420);for(const q of[-1,1])add(g,box,soilM,0,-D/2-.1,q*(Z+105),.02,D-.2,210);add(g,box,pave,-75,-.3,0,150,.6,L+420);
const wall=lam(0xe9dfc8,{emissive:0x5a4c30}),fl=lam(0xe2ddd2,{emissive:0x3a3830});add(g,box,wall,-32,-D/2,0,1,D,L);for(const q of[-1,1])add(g,box,conc2,-16,-D/2,q*Z,32,D,1.2);const lv=[0,-7.5,-15.5,-24,-D];lv.forEach((y,i)=>{const q=add(g,box,i===4?conc2:fl,-16,y-.5,0,32,1.1,L);if(!i)q.position.y=-1});
const c=[],lt=[];for(let i=0;i<4;i++)for(let z=-Z+9;z<Z;z+=9.5){const a=lv[i],b=lv[i+1];c.push(put(-9,(a+b)/2,z,0,.95,a-b-1,.95),put(-22,(a+b)/2,z,0,.95,a-b-1,.95));if(Math.round(z)%2)lt.push(put(-14,a-1.25,z,0,14,.12,.7))}inst(box,white,c,g);inst(box,new T.MeshBasicMaterial({color:0xfff6dc}),lt,g,false);
// ke ga, đường ray
add(g,box,lam(0xbfb9ad),-14.8,-D+1.6,0,9,1.5,L-40);for(const x of[-6,-23.5]){add(g,box,slab,x,-D+.35,0,3,.5,L+20);for(const r of[-.75,.75])add(g,box,railM,x+r,-D+.7,0,.14,.22,L+20)}add(g,box,yel,-10.6,-D+2.4,0,.35,.08,L-40);
// thang cuốn
for(let i=0;i<4;i++)for(let k=-2;k<=2;k++){const a=lv[i],b=lv[i+1],h=a-b,z=k*105+(i%2?22:-22);add(g,box,steel,-15.5,(a+b)/2+.1,z,2.6,.7,Math.hypot(h,h*1.75),Math.atan2(h,h*1.75)*(i%2?1:-1))}
// quầy, cổng soát vé, người
for(let k=0;k<60;k++){const l=1+Math.floor(rnd()*3);add(g,box,[red,yel,blueS,white][k%4],-26-rnd()*4,lv[l]+1.6,(rnd()-.5)*(L-40),2.5,3,7)}for(let k=0;k<150;k++){const l=Math.floor(rnd()*4)+1,x=-4-rnd()*18;const y=lv[l]+(l===4?2.4:.1);if(l===4&&(x>-10.6||x<-19))continue;person(g,x,(rnd()-.5)*(L-50),y)}
// mặt đất: công viên và phố
forest(g,170,()=>{const z=(rnd()-.5)*(L+300);return[-2-rnd()*40,z]},3);const bd=[];for(let i=0;i<70;i++){const h=10+rnd()*(rnd()<.35?90:22);bd.push(put(-60-rnd()*80,h/2,(rnd()-.5)*(L+400),0,14+rnd()*14,h,14+rnd()*14))}const bm=inst(box,lam(0xffffff),bd,g);bd.forEach((_,i)=>bm.setColorAt(i,new T.Color([0xd9d4ca,0xb9c6d2,0xc7b7a0,0x9fb2c4,0xe9e4da][i%5])));
// ga metro số 1 kề bên
const m1=new T.Group();g.add(m1);m1.position.set(3,0,Z*.62);add(m1,box,lam(0xe9c27a),-20,-13,30,50,.8,46);add(m1,box,lam(0xe9c27a),-20,-20,30,50,.8,46);
const tr=mkTrain(g);const t2=mkTrain(g);s.up=(u,E)=>{trainAt(tr,lerp(-90,110,eo(u*1.15)),-6,-D+.8);t2.forEach((c,i)=>c.position.set(-23.5,-D+.8,60-i*(CL+GAP)))}}
// --- bãi đúc dầm ---
function crane(g,z,h=26,w=30){const c=new T.Group();g.add(c);c.position.z=z;const L=[];for(const x of[-w/2,w/2]){for(const d of[-6,6])L.push(beam(V3(x,0,d),V3(x*.97,h,d*.25),.8));L.push(beam(V3(x,h*.42,-3.8),V3(x,h*.42,3.8),.5),beam(V3(x,.6,-8),V3(x,.6,8),1.2))}for(const d of[-1.4,1.4]){L.push(beam(V3(-w/2-5,h,d),V3(w/2+5,h,d),.5),beam(V3(-w/2-5,h+2.8,d),V3(w/2+5,h+2.8,d),.5));for(let x=-w/2-5;x<w/2+4;x+=2.5)L.push(beam(V3(x,h,d),V3(x+1.25,h+2.8,d),.22),beam(V3(x+1.25,h+2.8,d),V3(x+2.5,h,d),.22))}inst(box,red,L,c);const hk=add(c,box,yel,0,h+3.6,0,3.4,1.8,4);return{c,h,hk}}
function mkYard(){const s=stage('dam'),g=s.g,LB=32.6;add(g,box,lam(0xc9c3b6),0,-.3,0,420,.6,420);forest(g,2600,()=>{const a=rnd()*6.283,r=150+rnd()*170;return[Math.cos(a)*r,Math.sin(a)*r]},4);
const blue=pho(0x2466b8),form=new T.Group();g.add(form);const fb=[],Y=5.2;for(const x of[-1,1]){for(let z=-LB/2;z<=LB/2+.1;z+=LB/12){fb.push(beam(V3(x*6.6,0,z),V3(x*6.6,Y,z),.3),beam(V3(x*3.2,0,z),V3(x*6.6,Y-.5,z),.26),beam(V3(x*2.9,Y-3.2,z),V3(x*3.4,Y-.8,z),.28),beam(V3(x*2.9,.2,z),V3(x*6.6,.2,z),.25))}fb.push(beam(V3(x*6.6,Y,-LB/2),V3(x*6.6,Y,LB/2),.35),beam(V3(x*6.6,.2,-LB/2),V3(x*6.6,.2,LB/2),.3),beam(V3(x*2.9,Y-3.3,-LB/2),V3(x*2.9,Y-3.3,LB/2),.35))}
const fL=new T.Group(),fR=new T.Group();form.add(fL,fR);inst(box,blue,fb.slice(0,fb.length/2),fL);inst(box,blue,fb.slice(fb.length/2),fR);for(const[q,x]of[[fL,-1],[fR,1]]){add(q,box,yel,x*8,Y-.6,0,1.8,.15,LB+2);for(let z=-LB/2;z<=LB/2;z+=2.7)add(q,box,yel,x*8.8,Y,z,.08,1.2,.08);add(q,box,yel,x*8.8,Y+.6,0,.1,.1,LB+2);const p=[[x*2.75,-3.15],[x*3.3,-.82],[x*6.45,-.36]];const m=new T.Group();m.add(straight(p,LB,blue,false));m.position.y=Y;q.add(m)}
// lồng thép
const bar=lam(0x4a4038),L=[];for(let z=-LB/2;z<=LB/2;z+=.55)for(let j=3;j<PROF.length-1;j++){const a=GP[j],b=GP[j+1];if(Math.hypot(a[0]-b[0],a[1]-b[1])>.4)L.push(beam(V3(a[0]*.98,a[1]-.05,z),V3(b[0]*.98,b[1]-.05,z),.07))}for(let j=0;j<PROF.length-1;j++){const a=GP[j],b=GP[j+1],n=Math.max(1,Math.round(Math.hypot(a[0]-b[0],a[1]-b[1])/.6));for(let i=0;i<n;i++){const x=lerp(a[0],b[0],i/n)*.98,y=lerp(a[1],b[1],i/n)-.05;L.push(beam(V3(x,y,-LB/2),V3(x,y,LB/2),.06))}}const cage=new T.Group();g.add(cage);inst(box,bar,L,cage);
// bê tông dâng dần: cắt theo cao độ
const wet=lam(0x9d9c96);const cp=new T.Plane(new T.Vector3(0,-1,0),0);wet.clippingPlanes=[cp];const G1=straight(GP,LB,wet);g.add(G1);const G2=straight(GP,LB,conc);g.add(G2);
const c1=crane(g,-9),c2=crane(g,9);const rp=[];for(const c of[c1,c2])for(const x of[-3,3]){rp.push(add(c.c,box,dark,x,10,0,.12,1,.12))}const spr=add(g,box,yel,0,0,0,9,.8,1.6),sp2=add(g,box,yel,0,0,0,9,.8,1.6);
// kho dầm đã đúc
for(const x of[-46,-28,30,48])for(const z of[-42,0,42]){if(Math.abs(x)<30&&z===0&&0)continue;const q=straight(GP,LB,conc);q.position.set(x,4.6,z);g.add(q);for(const d of[-13,13])add(g,box,conc2,x,.75,z+d,6,1.5,1.6)}
// xe bơm bê tông
for(const[x,z,r]of[[-20,-14,.5],[20,13,3.6]]){const p=new T.Group();g.add(p);p.position.set(x,0,z);p.rotation.y=r;add(p,box,red,0,1.9,0,2.6,1.7,9);add(p,box,white,0,2.2,5.5,2.5,2.6,2.4);p.updateMatrixWorld()}
const boom=new T.Group();g.add(boom);const bl=[];for(const[x,z,d]of[[-20,-14,-1],[20,13,1]])bl.push(beam(V3(x,3,z),V3(x*.95,21,z*.8),.55),beam(V3(x*.95,21,z*.8),V3(x*.3,26,z*.6),.45),beam(V3(x*.3,26,z*.6),V3(x*.08,16,z*.5),.35),beam(V3(x*.08,16,z*.5),V3(x*.08,7,z*.5),.24));inst(box,red,bl,boom);
for(let i=0;i<34;i++){const a=i%2?1:-1;person(g,a*(8+rnd()*.6),-15+rnd()*30,Y-.5)}for(let i=0;i<22;i++)person(g,(rnd()-.5)*30+(rnd()<.5?-16:16),-30+rnd()*60);
s.up=(u,E,sec)=>{const S=E.stage||[0,3,8,11],a=eo((sec-S[0])/(S[1]-S[0])),b=cl((sec-S[1])/(S[2]-S[1])),c=ss((sec-S[2])/(S[3]-S[2]));cage.visible=b<1&&!E.done;cage.position.y=lerp(Y+15,Y,a);G1.visible=b>0&&b<1&&!E.done;G1.position.y=Y;cp.constant=Y-3.2+3.35*b;boom.visible=b>0&&b<1&&!E.done;const op=E.done?1:c;fL.position.x=-op*5;fR.position.x=op*5;G2.visible=b>=1||!!E.done;const lift=E.done?eo(sec/6)*6:Math.max(0,c-.3)*5;G2.position.y=Y+lift;const hy=G2.visible?G2.position.y:cage.position.y;spr.position.set(0,hy+1.2,-9);sp2.position.set(0,hy+1.2,9);const sh=a<1||c>.05||E.done;spr.visible=sp2.visible=sh;rp.forEach(r=>{r.visible=sh;r.position.y=(hy+1+26)/2;r.scale.y=26-hy-1})}}
// --- khoan cọc, dựng trụ, lao dầm (mặt cắt đất phía trước) ---
function mkLaunch(){const s=stage('lao'),g=s.g,SP=32.6,N=7,H=11.5,D=H+3.1;add(g,box,lam(0x74705a),-101,-.4,0,200,.8,900);add(g,box,soilM,-100.5,-121,0,200,240,900);
const road=add(g,box,lam(0xb7a27c),-11,.1,0,9,.3,520);forest(g,5200,()=>{const x=-19-Math.pow(rnd(),1.5)*150;return[x,(rnd()-.5)*510]},3.6);
const zp=i=>(i-3)*SP,pile=[],cap=[],sh=[],hd=[],gd=[];for(let i=0;i<=N;i++){const z=zp(i);const pg=new T.Group();g.add(pg);for(const x of[-5.2,-.4])for(const d of[-2.6,2.6])add(pg,cyl,conc,x,-24,z+d,.95,48,.95);pile.push(pg);cap.push(add(g,box,conc2,-2.8,.9,z,9.5,2.2,8.4));sh.push(add(g,box,conc,-2.8,H/2+1,z,4.6,H-2,2.5));hd.push(add(g,box,conc2,-2.8,H-.9+.6,z,6.2,2,3.1))}
for(let i=0;i<N;i++){const q=straight(GP,SP-.12,conc);q.position.set(-2.8,D+.6,zp(i)+SP/2);g.add(q);gd.push(q)}
// máy khoan cọc
const rig=new T.Group();g.add(rig);add(rig,box,dark,0,.7,0,4.4,1.3,6);add(rig,box,yel,0,2.7,-.6,3.6,2.6,5);add(rig,box,red,0,13,3.4,1,24,1);const kel=add(rig,cyl,steel,0,8,4.4,.35,26,.35);add(rig,cyl,dark,0,1.4,4.4,.95,2.4,.95);
// giàn lao dầm
const LG=new T.Group();g.add(LG);const b=[],gl=72;for(const x of[-5,5]){for(const y of[7,10.5])b.push(beam(V3(x,y,-gl/2),V3(x,y,gl/2),.75));for(let z=-gl/2;z<gl/2-1;z+=4)b.push(beam(V3(x,7,z),V3(x,10.5,z+2),.35),beam(V3(x,10.5,z+2),V3(x,7,z+4),.35))}for(const z of[-gl/2,0,gl/2-.5])b.push(beam(V3(-5,10.5,z),V3(5,10.5,z),.7));inst(box,yel,b,LG);const lg=[];for(const z of[-gl/2+3,-1.6,gl/2-3])for(const x of[-5,5])lg.push(beam(V3(x,.4,z),V3(x,7,z),1));inst(box,red,lg,LG);const cr=[add(LG,box,red,0,11.6,0,11,1.4,3),add(LG,box,red,0,11.6,0,11,1.4,3)];const rp=[];for(let i=0;i<4;i++)rp.push(add(LG,box,dark,i%2?3.4:-3.4,8,0,.14,1,.14));
for(let i=0;i<10;i++)person(g,-9-rnd()*5,-90+rnd()*180,.2);
s.up=(u,E,sec)=>{const S=E.stage||[0,4,7,16];const a=cl((sec-S[0])/(S[1]-S[0])),c=cl((sec-S[1])/(S[2]-S[1])),d=cl((sec-S[2])/(S[3]-S[2]));for(let i=0;i<=N;i++){const q=E.all?1:eo((a*(N+2)-i)/2);pile[i].visible=q>0;pile[i].scale.y=Math.max(.01,q);const w=E.all?1:eo((c*(N+3)-i)/3);cap[i].visible=sh[i].visible=hd[i].visible=w>0;cap[i].scale.y=2.2*cl(w*3);sh[i].scale.y=Math.max(.01,(H-2)*w);sh[i].position.y=1+(H-2)*w/2;hd[i].position.y=1+(H-2)*w+.7;hd[i].visible=w>.85}
const ri=cl(a*(N+1),0,N);rig.visible=!E.all&&a<1;rig.position.set(-2.8,.2,zp(ri)-4.4);kel.position.y=8-4*Math.abs(Math.sin(sec*2.2));
// lao từng phiến
const n=E.all?(E.n??3)+d*(E.cnt||2):d*(E.cnt||3),k=Math.floor(n),f=n-k;LG.visible=E.all||c>.95;gd.forEach((q,i)=>{q.visible=i<k||(i===k&&d>0&&d<1);q.position.set(-2.8,D+.6,zp(i)+SP/2)});const mv=ss((f-.80)/.20);LG.position.set(-2.8,D+.6,zp(Math.min(k,N-1)+(d>=1?-1:0)+(k?0:0)+mv)+SP/2);const q=gd[k];let qz=0,qy=0;if(q&&d<1){const e1=ss(f/.45),e2=ss((f-.45)/.33);qz=lerp(-SP*1.0,0,e1);qy=lerp(4.2,0,e2);q.position.z+=qz;q.position.y+=qy;if(d<=0)q.visible=false}const act=q&&q.visible&&f<.8;cr.forEach((m,i)=>m.position.z=(act?qz:0)+(i?11:-11));rp.forEach((r,i)=>{r.visible=!!act;const y=qy+.1;r.position.set(i%2?3.4:-3.4,(y+11)/2,qz+(i<2?-11:11));r.scale.y=11-y})}}
// chỉ dựng sân khấu nào được dùng
const mk={tbm:mkTbm,ga:mkSta,dam:mkYard,lao:mkLaunch};for(const n of C.sets||[])mk[n]();
const cur={km:0};
return{dk,W,SET,T1,T2,cur,setTrain,
 // chạy mỗi khung: tàu trên bản đồ hoặc sân khấu
 update(E,u,dur,is3,tkm,bk){const s=E.set;root.visible=!!s;for(const n in SET)SET[n].g.visible=n===s?.n;if(s){const S=SET[s.n];s.t=u;S.up(cl(u/dur),s,u);return}cur.km=tkm;if(is3){setTrain(T1,tkm,2.5,!!E.train);setTrain(T2,(E.train2??bk+1.2)-u*.097*(E.v2??1),-2.5,!!E.train&&E.train2!==0,true)}},
 // vị trí gắn nhãn theo tàu: [ngang, cao trên ray, mét sau mũi tàu]
 tr:(x,y,b)=>{const k=cur.km-b/1000,p=off(k,2.5+x,.06);return new T.Vector3(p[0],dk(k)+.5+y,p[1])}}}
