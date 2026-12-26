// Dong co ban do 3D: 1 luoi dia hinh bam theo camera + nhieu lop anh ve tinh (tho -> net) tron trong shader.
import * as THREE from './three.module.js';
export const LAYERS={asia:[97,5,146,46],L1:[128.5,30.5,146,45.6],L2:[134.3,33.4,141.1,36.4],tokyo:[139.5,35.1,140.3,35.9],osaka:[134.9,34.25,135.7,34.95],ise:[136.4,34.5,137.4,35.4],hiro:[131.9,33.9,133.5,35.1]};
const K=Math.cos(36*Math.PI/180), D=Math.PI/180, EX=1.9;
export const W=1080,H=1920;
export const world=(lo,la,km=0)=>new THREE.Vector3((lo-137)*K,la-35,km/111*EX);
export async function createEngine(canvas,LAYERS_=LAYERS){ // LAYERS_: doi bo lop anh, vd {asia,L1,L2,spot_x:[...]}
  const LAYERS=LAYERS_;
  const R=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true});
  R.setSize(W,H,false);R.autoClear=false;R.outputColorSpace=THREE.LinearSRGBColorSpace;
  const TL=new THREE.TextureLoader();
  const tex=async(f,mip=true)=>{const t=await TL.loadAsync('tex/'+f);t.colorSpace=THREE.NoColorSpace;t.anisotropy=mip?4:1;t.generateMipmaps=mip;t.minFilter=mip?THREE.LinearMipmapLinearFilter:THREE.LinearFilter;return t};
  const meta=await (await fetch('tex/heights.json')).json();
  const htex=async n=>{const b=await (await fetch(`tex/${n}_h.bin`)).arrayBuffer();const [w,h]=meta[n];
    const t=new THREE.DataTexture(new Uint16Array(b),w,h,THREE.RedFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.flipY=false;t.needsUpdate=true;return t};
  const bb=n=>{const[a,b,c,d]=LAYERS[n];return new THREE.Vector4((a-137)*K,b-35,(c-137)*K,d-35)};
  const U={fogC:{value:new THREE.Color(.035,.12,.25)},eye:{value:new THREE.Vector3()},tgt:{value:new THREE.Vector2()},Rr:{value:1},dist:{value:1},
    bay:{value:new THREE.Vector3()},pref:{value:new THREE.Vector3()},pref1:{value:new THREE.Vector3()},dim:{value:0},pulse:{value:0}};
  const names=Object.keys(LAYERS);
  await Promise.all([...names.map(async n=>{U['t_'+n]={value:await tex(n+'.jpg')};U['b_'+n]={value:bb(n)}}),
    ...['L1','L2'].map(async n=>{U['h_'+n]={value:await htex(n)}}),
    ...['bfill','bglow','pfill','pline','p1fill','p1line'].map(async n=>{U['m_'+n]={value:await tex(n+'.png')}})]);
  const mat=new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,vertexShader:`
    uniform sampler2D h_L1,h_L2;uniform vec4 b_L1,b_L2;uniform vec2 tgt;uniform float Rr;varying vec3 vP;
    float ins(vec2 u,float f){vec2 a=smoothstep(0.,f,u)*smoothstep(0.,f,1.-u);return a.x*a.y;}
    void main(){vec2 q=position.xy;vec2 p=tgt+sign(q)*pow(abs(q),vec2(2.2))*Rr;
      vec2 u1=(p-b_L1.xy)/(b_L1.zw-b_L1.xy),u2=(p-b_L2.xy)/(b_L2.zw-b_L2.xy);
      float h=texture2D(h_L1,vec2(u1.x,1.-u1.y)).r*ins(u1,.02);h=mix(h,texture2D(h_L2,vec2(u2.x,1.-u2.y)).r,ins(u2,.02));
      vP=vec3(p,h/111.*${EX.toFixed(2)});gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`,
   fragmentShader:`varying vec3 vP;uniform vec3 fogC,eye,bay,pref,pref1;uniform float dist,dim,pulse;
    ${names.map(n=>`uniform sampler2D t_${n};uniform vec4 b_${n};`).join('')}
    uniform sampler2D m_bfill,m_bglow,m_pfill,m_pline,m_p1fill,m_p1line;
    float ins(vec2 u,float f){vec2 a=smoothstep(0.,f,u)*smoothstep(0.,f,1.-u);return a.x*a.y;}
    vec2 uvb(vec4 b){return (vP.xy-b.xy)/(b.zw-b.xy);}
    void main(){vec2 u;vec3 c=vec3(.012,.09,.27);
     ${names.map(n=>`u=uvb(b_${n});c=mix(c,texture2D(t_${n},u).rgb,ins(u,.06));`).join('\n')}
     c=pow(c,vec3(1.08))*1.04;
     vec2 u1=uvb(b_L1),u2=uvb(b_L2);float i1=step(0.,min(min(u1.x,u1.y),min(1.-u1.x,1.-u1.y))),i2=step(0.,min(min(u2.x,u2.y),min(1.-u2.x,1.-u2.y)));
     vec3 bf=texture2D(m_bfill,u2).rgb*i2,bg=texture2D(m_bglow,u2).rgb*i2,pf=texture2D(m_pfill,u2).rgb*i2,pl=texture2D(m_pline,u2).rgb*i2,p1f=texture2D(m_p1fill,u1).rgb*i1,p1l=texture2D(m_p1line,u1).rgb*i1;
     float focus=clamp(dot(bf,bay)+dot(pf,pref)+dot(p1f,pref1),0.,1.);
     c*=1.-dim*(1.-focus);
     c=mix(c,vec3(.03,.53,.62),dot(bf,bay)*.62);
     float gb=pow(clamp(dot(bg,bay),0.,1.),1.+1.6*(1.-smoothstep(.5,2.2,dist)))*(.85+.15*pulse);float gp=clamp(dot(pl,pref)+pow(clamp(dot(p1l,pref1),0.,1.),1.+3.*(1.-smoothstep(1.,5.,dist))),0.,1.)*(1.-smoothstep(.0,.35,gb));
     c=mix(c,vec3(.35,.98,1.),gb*.92);
     float pfv=dot(pf,pref)+dot(p1f,pref1);c=mix(c,c*1.25+vec3(.10,.09,.02),pfv*.55);
     c=mix(c,vec3(1.,.86,.36),gp*.95);
     float d=distance(eye,vP)/dist;c=mix(c,fogC,smoothstep(2.6,7.5,d)*.93);
     gl_FragColor=vec4(c,1.);}`});
  const g=new THREE.PlaneGeometry(2,2,380,460);const mesh=new THREE.Mesh(g,mat);mesh.frustumCulled=false;
  const scene=new THREE.Scene();scene.background=null;scene.add(mesh);
  // ---- qua dia cau
  const gs=new THREE.Scene();const GU={t:{value:await tex('globe.jpg')},cl:{value:await tex('clouds.jpg')},a:U.t_asia,ct:{value:0},eye:{value:new THREE.Vector3()},cloud:{value:1}};
  const globe=new THREE.Mesh(new THREE.SphereGeometry(1,160,120),new THREE.ShaderMaterial({uniforms:GU,vertexShader:`varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
   fragmentShader:`varying vec3 p;uniform sampler2D t,cl,a;uniform float ct,cloud;uniform vec3 eye;
   void main(){vec3 n=normalize(p);float la=asin(n.y)*57.29578,lo=atan(-n.z,n.x)*57.29578;vec2 u=vec2((lo+180.)/360.,(la+90.)/180.);
    vec3 c=textureLod(t,u,0.).rgb;vec2 q=vec2((lo-97.)/49.,(la-5.)/41.);vec2 s=smoothstep(0.,.12,q)*smoothstep(0.,.12,1.-q);
    c=mix(c*vec3(.9,1.,1.05),textureLod(a,clamp(q,0.,1.),0.).rgb,s.x*s.y);
    float k=textureLod(cl,vec2(fract(u.x+ct),u.y),0.).r;c=mix(c,vec3(1.),smoothstep(.25,1.,k)*.6*cloud);
    float f=1.-max(dot(n,normalize(eye-p)),0.);c=mix(c*(1.05-.35*f),vec3(.25,.62,1.),pow(f,3.2)*.85);gl_FragColor=vec4(c,1.);}`}));
  gs.add(globe);
  const atm=new THREE.Mesh(new THREE.SphereGeometry(1.09,96,64),new THREE.ShaderMaterial({side:THREE.BackSide,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,uniforms:{eye:GU.eye},
   vertexShader:`varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
   fragmentShader:`varying vec3 p;uniform vec3 eye;void main(){vec3 d=normalize(p-eye);float b=length(cross(eye,d));gl_FragColor=vec4(vec3(.2,.55,1.)*pow(clamp((1.09-b)/.09,0.,1.),2.2)*.9,1.);}`}));gs.add(atm);
  const cam=new THREE.PerspectiveCamera(38,W/H,.01,100);
  function place(c,asp){cam.aspect=asp/(c.ax||1); // ax: bu ti le ngang cho noi xa vi do 36 (TP.HCM: 1.21), chi dung khi bearing gan 0
    cam.fov=c.fov||38;const t=world(c.lon,c.lat),p=c.pitch*D,b=(c.bearing||0)*D;
    // pitch 0 = nhin thang xuong, 70 = nghieng sat chan troi
    const off=new THREE.Vector3(-Math.sin(b)*Math.sin(p),-Math.cos(b)*Math.sin(p),Math.cos(p)).multiplyScalar(c.dist);
    cam.position.copy(t).add(off);cam.up.set(Math.sin(b),Math.cos(b),.0001);cam.lookAt(t);cam.near=c.dist*.02;cam.far=c.dist*30;cam.updateProjectionMatrix();cam.updateMatrixWorld();}
  const gp=(lo,la,r=1)=>{lo*=D;la*=D;return new THREE.Vector3(Math.cos(la)*Math.cos(lo)*r,Math.sin(la)*r,-Math.cos(la)*Math.sin(lo)*r)};
  const scr=(v,vp)=>{const q=v.clone().project(cam);return{x:vp[0]+(q.x+1)/2*vp[2],y:vp[1]+(1-q.y)/2*vp[3],z:q.z,ok:q.z<1&&q.z>-1}};
  return{
    clear(){R.setScissorTest(false);R.setViewport(0,0,W,H);R.setClearColor(0x020817,1);R.clear()},
    map(c,s,vp=[0,0,W,H]){ // vp: x,y (goc tren trai), w,h
      place(c,vp[2]/vp[3]);U.eye.value.copy(cam.position);const t=world(c.lon,c.lat);
      U.tgt.value.set(t.x+Math.sin((c.bearing||0)*D)*c.dist*.3,t.y+Math.cos((c.bearing||0)*D)*c.dist*.3);U.Rr.value=c.dist*8;U.dist.value=c.dist;
      U.bay.value.set(...(s.bay||[0,0,0]));U.pref.value.set(...(s.pref||[0,0,0]));U.pref1.value.set(...(s.pref1||[0,0,0]));U.dim.value=s.dim||0;U.pulse.value=s.pulse||0;
      R.setViewport(vp[0],H-vp[1]-vp[3],vp[2],vp[3]);R.setScissor(vp[0],H-vp[1]-vp[3],vp[2],vp[3]);R.setScissorTest(true);
      R.setClearColor(U.fogC.value,1);R.clear();R.render(scene,cam);
      return(lo,la,km=0)=>scr(world(lo,la,km),vp)},
    globe(c,ct,cloud=1){cam.aspect=W/H;cam.fov=38;cam.position.copy(gp(c.lon,c.lat,c.r));cam.up.set(0,1,0);cam.lookAt(0,0,0);cam.near=.01;cam.far=20;cam.updateProjectionMatrix();cam.updateMatrixWorld();
      GU.eye.value.copy(cam.position);GU.ct.value=ct;GU.cloud.value=cloud;R.setScissorTest(false);R.setViewport(0,0,W,H);R.render(gs,cam);
      const e=cam.position.clone();return(lo,la,r=1)=>{const v=gp(lo,la,r);const s=scr(v,[0,0,W,H]);const dir=v.clone().sub(e),A=dir.dot(dir),B=2*e.dot(dir),C=e.dot(e)-.998,q=B*B-4*A*C;s.vis=!(q>0&&(-B-Math.sqrt(q))/(2*A)<.998);return s}}
  };
}
