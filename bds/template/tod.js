// Khu TOD giả định quanh ga (data/tod.json do tools/prep_tod.py đặt lên quỹ đất trống có thật). Tòa nhà có mặt đứng kính, sảnh thương mại, cây xanh; mọc dần từ ga ra ngoài.
export const FACADE=`
float h21(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453);}
// uv mét trên mặt tường -> x: kính, y: sáng/tối từng ô, z: gờ sàn
vec3 facade(vec2 q,float bay,float flr,float seed){vec2 g=q/vec2(bay,flr),f=fract(g),i=floor(g);vec2 w=fwidth(g);float far=clamp(max(w.x,w.y)*1.25-.12,0.,1.);
float a=smoothstep(.13,.13+w.x+.02,f.x)*smoothstep(.87,.87-w.x-.02,f.x)*smoothstep(.27,.27+w.y+.02,f.y)*smoothstep(.86,.86-w.y-.02,f.y);float s=smoothstep(.10+w.y,.10,f.y);
return vec3(mix(a,.43,far),mix(h21(i+seed),.5,far),mix(s,.12,far));}`;
export async function mkTod(T,{parent,url='data/tod.json'}){
const r=await fetch(url);if(!r.ok)return{hide(){},build(){}};const D=await r.json(),O=new T.Object3D(),G={};let seed=99;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const bmat=(kind)=>{const m=new T.MeshLambertMaterial({color:0xffffff});m.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 lp;varying vec3 ln;varying float sd;').replace('#include <begin_vertex>','#include <begin_vertex>\nvec3 sz=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));lp=position*sz;ln=normal;sd=fract(instanceMatrix[3].x*.137+instanceMatrix[3].z*.071)*97.;');
q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 lp;varying vec3 ln;varying float sd;'+FACADE).replace('#include <color_fragment>',`#include <color_fragment>
if(abs(ln.y)<.5){vec2 q=vec2(abs(ln.x)>.5?lp.z:lp.x,lp.y);${kind==='pod'?'vec3 f=facade(q,6.,5.2,sd);vec3 gl=mix(vec3(.10,.17,.23),vec3(.62,.50,.33),step(.62,f.y)*.8);':'vec3 f=facade(q,3.6,3.4,sd);vec3 gl=mix(vec3(.07,.13,.19),vec3(.30,.42,.52),f.y);'}
gl+=vec3(.10,.15,.19)*smoothstep(0.,90.,lp.y);diffuseColor.rgb=mix(diffuseColor.rgb*(1.-.16*step(.5,h21(vec2(floor(q.x/10.8),sd)))),gl,f.x);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86),f.z*.55);diffuseColor.rgb*=mix(.72,1.,smoothstep(0.,9.,lp.y));}
else if(ln.y>.5){vec2 e=fract(lp.xz/7.);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.55,.57,.58),.65)*(.93+.07*step(.06,min(e.x,e.y)));}`)};return m};
const M={bld:bmat('bld'),pod:bmat('pod'),flat:new T.MeshLambertMaterial({color:0xffffff}),tree:new T.MeshLambertMaterial()};
const unit=new T.BoxGeometry(1,1,1).translate(0,.5,0);const tg=(()=>{const P=[],N=[];for(const[x,y,z,s]of[[0,0,0,1],[.55,-.2,.3,.72],[-.5,-.12,-.35,.75],[.1,.5,-.2,.68]]){const g=new T.IcosahedronGeometry(s,1).translate(x,y,z).toNonIndexed();P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));return g})();
const WALL=[0xf2efe9,0xe6ddd0,0xdfe5ea,0xf6f4f0,0xd8cbbb,0xcfd8de,0xeadfce];
for(const[st,d]of Object.entries(D)){const L={bld:[],pod:[],flat:[],tree:[]},ca=Math.cos(d.ry),sa=Math.sin(d.ry);
for(const[cx,cz,k,f1,f2,rad,ord]of d.cells){const t0=rad/1000*.72+rnd()*.05;// x cục bộ: ngang tuyến, z: dọc tuyến
const put=(l,w,h,p,x,y,z,c,t=t0,grow=1)=>L[l].push({x:cx+x*ca+z*sa,y,z:cz-x*sa+z*ca,ry:d.ry,w,h,d:p,c,t,grow});const tree=(x,z,s=1)=>put('tree',(2.3+rnd()*1.3)*s,(2.6+rnd()*1.5)*s,(2.3+rnd()*1.3)*s,x,3.2*s,z,new T.Color().setHSL(.25+rnd()*.07,.40,.13+rnd()*.10).getHex(),t0+.05);
put('flat',74,.5,88,0,.1,0,0x54575c,t0-.03,0);const green=k==='park';put('flat',62,.35,76,0,.6,0,green?0x5c8a3e:0xb9b5aa,t0-.02,0);
if(green){put('flat',50,.1,5,0,.95,0,0xd8cfb8,t0,0);put('flat',5,.1,64,0,.95,0,0xd8cfb8,t0,0);put('flat',18,.12,24,-16,.97,18,0x4f93b5,t0,0);for(let i=0;i<34;i++){const x=(rnd()-.5)*58,z=(rnd()-.5)*72;if(Math.abs(x)>4&&Math.abs(z)>4&&!(x<-5&&z>4&&z<32))tree(x,z,1+rnd()*.5)}continue}
for(let i=0;i<8;i++){tree(-34,-36+i*10.3,.85);tree(34,-36+i*10.3,.85)}for(let i=0;i<4;i++){tree(-22+i*14,-41,.85);tree(-22+i*14,41,.85)}
const c=WALL[Math.floor(rnd()*7)],c2=WALL[Math.floor(rnd()*7)];const roof=(w,p,x,y,z,t)=>{put('flat',w*.45,3.6,p*.4,x,y,z,0xc9cdd0,t);put('flat',w+.5,1.2,.5,x,y,z+p/2,0xf1f1ee,t);put('flat',w+.5,1.2,.5,x,y,z-p/2,0xf1f1ee,t);put('flat',.5,1.2,p,x+w/2,y,z,0xf1f1ee,t);put('flat',.5,1.2,p,x-w/2,y,z,0xf1f1ee,t)};
if(k==='core'){put('pod',50,20.8,66,0,.9,0,0xe9e6df);put('flat',44,.3,60,0,21.7,0,0x5f8f45,t0+.05,0);for(let i=0;i<7;i++)tree((rnd()-.5)*36,(rnd()-.5)*52,.7).y;L.tree.slice(-7).forEach(q=>q.y=24);const h1=f1*3.4,h2=f2*3.4;put('bld',23,h1,25,-10,21.7,-18,c,t0+.06);put('bld',23,h2,25,10,21.7,18,c2,t0+.09);roof(23,25,-10,21.7+h1,-18,t0+.06);roof(23,25,10,21.7+h2,18,t0+.09)}
else if(k==='mid'){put('pod',48,10.4,64,0,.9,0,0xe2ddd3);const h1=f1*3.4,h2=f2*3.4;put('bld',17,h1,56,-14,11.3,0,c,t0+.06);put('bld',17,h2,36,14,11.3,-9,c2,t0+.08);roof(17,56,-14,11.3+h1,0,t0+.06);roof(17,36,14,11.3+h2,-9,t0+.08);for(let i=0;i<4;i++)tree(8+i*4,20+rnd()*8,.7);L.tree.slice(-4).forEach(q=>q.y=13.4)}
else if(k==='school'){const w=0xf0dfae;put('bld',13,13.6,62,-20,.9,0,w);put('bld',28,13.6,13,1,.9,-25,w);put('flat',30,.15,40,8,1,10,0x3f8f52,t0,0);put('flat',26,.1,1,8,1.2,10,0xffffff,t0,0);roof(13,62,-20,14.5,0,t0)}
else{for(let i=0;i<3;i++){const x=-21+i*21,f=i%2?f1:f2,h=f*3.4;put('bld',12,h,62,x,.9,0,i%2?c:c2);roof(12,62,x,.9+h,0,t0);if(i<2)for(let j=0;j<5;j++)tree(x+10.5,-26+j*13,.75)}}}
const g=new T.Group();g.visible=false;parent.add(g);const I={};for(const k in L){const m=new T.InstancedMesh(k==='tree'?tg:unit,M[k==='flat'?'flat':k],L[k].length);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;L[k].forEach((q,i)=>m.setColorAt(i,new T.Color(q.c)));g.add(m);I[k]=m}G[st]={g,L,I,last:-1}}
const eo=u=>1-Math.pow(1-Math.min(1,Math.max(0,u)),3);
// phần tháp gắn theo cao độ khối đế nên y cũng nhân theo tiến độ
return{G,hide(){for(const k in G)G[k].g.visible=false},build(st,p){const q=G[st];if(!q)throw Error('tod '+st);q.g.visible=p>0;if(q.last===p||p<=0)return;q.last=p;for(const k in q.L){q.L[k].forEach((e,i)=>{const u=eo((p*1.12-e.t)/.2),v=u<=.001?0:u;O.position.set(e.x,e.y*(e.grow?v:1),e.z);O.rotation.set(0,e.ry,0);if(e.grow)O.scale.set(v?e.w:0,e.h*v,v?e.d:0);else O.scale.set(e.w*v,e.h*(v?1:0),e.d*v);O.updateMatrix();q.I[k].setMatrixAt(i,O.matrix)});q.I[k].instanceMatrix.needsUpdate=true}}}}
