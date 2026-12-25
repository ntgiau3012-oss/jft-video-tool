// Mỗi cảnh vẽ trong khung 1000×1000: fn(c, t, S) với t là giây trong cảnh.
const sg=(S,i,e)=>S.segs[i][e?'end':'start']-S.start,talk=(S,i,t)=>{const a=sg(S,i),b=sg(S,i,1);return t>a&&t<b?.35+.65*Math.abs(Math.sin(t*13)*Math.sin(t*5.3+1)):0};
const word=(S,i,k)=>S.segs[i].words.find(w=>w[0].toLowerCase().startsWith(k))[1]-S.start;
const zoom=(c,z,x,y,f)=>{c.save();c.translate(x,y);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
const SKY={night:['#0a1636','#1a3563','#3d6290'],dawn:['#3d5a94','#f0967a','#ffd99a']};
const bubble=(c,s,x,y,a,mine,fs=34,sub)=>{if(a<=0)return;c.save();c.font=F(700,fs);const w=c.measureText(s).width+56,h=fs*2;c.globalAlpha=cl(a*1.6);c.translate(mine?x-w/2:x+w/2,y);c.scale(back(cl(a)),back(cl(a)));c.fillStyle=mine?'#2f7df6':'#fff';rr(c,-w/2,-h/2,w,h,h*.42);c.fill();tx(c,s,0,fs*.35,F(700,fs),mine?'#fff':'#1b2438');if(sub)tx(c,sub,mine?w/2-4:-w/2+4,h/2+fs*.85,F(500,fs*.68),'rgba(220,232,250,.9)',mine?'right':'left');c.restore()};
// ô soạn tin
const BAR={hook:[130,660,740,96,42],me:[90,850,820,92,40],dawn:[90,850,820,92,42]};const barOf=S=>BAR[S.id]||[90,850,820,92,40];
const typed=(m,g)=>{if(g<m.a)return['',0];if(m.del&&g<m.c)return[m.del.slice(0,Math.round(m.del.length*pr(g,m.a,m.b))),1];if(m.del&&g<m.d)return[m.del.slice(0,Math.ceil(m.del.length*(1-pr(g,m.c,m.d)))),2];
 if(g<m.e)return['',0];return[m.send.slice(0,Math.round(m.send.length*pr(g,m.e,m.f))),3]};
function compose(c,t,S){for(const m of S.msg){const g=t+S.start,[x,y,w,h,fs]=barOf(S),inn=S.id=='hook'?1:back(pr(g,m.a-.4,m.a+.05)),out=S.id=='hook'?0:pr(g,m.g+.75,m.g+1.05);if(g<m.a-.4||out>=1)continue;const[s,st]=typed(m,g),sent=g>=m.g;
 c.save();c.globalAlpha=cl(inn)*(1-out);c.translate(0,(1-inn)*120+out*60);const red=st==2?1:st==1&&g>m.b+.2?pr(g,m.b+.35,m.c):0;
 c.shadowColor='rgba(0,0,0,.4)';c.shadowBlur=26;c.fillStyle='rgba(248,250,255,.96)';rr(c,x,y,w,h,h/2);c.fill();c.shadowColor='transparent';if(red){c.strokeStyle=`rgba(240,70,70,${red})`;c.lineWidth=5;c.stroke()}
 c.font=F(700,fs);c.textAlign='left';const tw=c.measureText(s).width,X=x+40,Y=y+h/2+fs*.35;
 if(!sent){if(red){c.fillStyle=`rgba(255,90,90,${.3*red})`;c.fillRect(X-6,y+18,tw+12,h-36)}if(!s&&st==0)tx(c,'Nhắn cho '+(m.who=='me'?'con':'mẹ')+'…',X,Y,F(500,fs),'#9aa5b8','left');tx(c,s,X,Y,F(700,fs),st==3?'#1b2438':'#d2353a','left');
  if((g*2.2%1)<.6||st)line(c,[[X+tw+6,y+22],[X+tw+6,y+h-22]],'#2f7df6',4)}else tx(c,'Nhắn cho '+(m.who=='me'?'con':'mẹ')+'…',X,Y,F(500,fs),'#9aa5b8','left');
 const pul=st==3?1+.12*Math.sin(g*14)*pr(g,m.f,m.f+.1)*(sent?0:1):1;c.fillStyle=st==3?'#2f7df6':'#b9c3d4';el(c,x+w-h/2,y+h/2,h*.36*pul);c.fill();poly(c,[[x+w-h*.66,y+h*.68],[x+w-h*.26,y+h/2],[x+w-h*.66,y+h*.32],[x+w-h*.58,y+h/2]],'#fff');
 if(sent)bubble(c,m.send,x+w-10,y-70,eo(pr(g,m.g,m.g+.3)),1,fs-2);c.restore()}}
// ---- nền dựng sẵn ----
const city=(w,h,sd,col,win,dens=.5,lo=.3)=>mk(w,h,c=>{let x=0,i=0;while(x<w){const bw=60+H(i+sd)*110,bh=h*(lo+(1-lo)*H(i*3+sd));c.fillStyle=col;c.fillRect(x,h-bh,bw+1,bh);if(H(i*9+sd)>.6)c.fillRect(x+bw*.4,h-bh-26,5,28);if(win)for(let a=14;a<bw-18;a+=24)for(let b=18;b<bh-16;b+=32)if(H(a*3.1+b*7.7+i*13+sd)<dens){c.fillStyle=win[Math.floor(H(a+b+i)*win.length)];c.fillRect(x+a,h-bh+b,11,15)}x+=bw;i++}});
const W1=['rgba(255,214,130,.9)','rgba(255,190,100,.65)','rgba(180,215,255,.5)'];
const cFar=city(2600,300,1,'#2a4672',['rgba(255,220,150,.4)'],.3),cMid=city(3000,360,5,'#1b3156',W1,.33),cDawn=city(1500,260,9,'#5d4a78',['rgba(255,226,160,.75)'],.3,.25),cDawn2=city(1500,170,12,'#3a3560',['rgba(255,220,150,.8)'],.24,.3);
const houses=mk(3200,460,c=>{for(let i=0;i<9;i++){const x=i*356,h=190+H(i)*120,col=['#2b4a74','#34507a','#264168'][i%3];c.fillStyle=col;c.fillRect(x,460-h,290,h);poly(c,[[x-24,460-h],[x+60,390-h],[x+230,390-h],[x+314,460-h]],'#e2ecf8');poly(c,[[x-24,460-h],[x+314,460-h],[x+300,474-h],[x-10,474-h]],'#142440');for(let k=0;k<3;k++){const on=H(i*7+k)>.45;c.fillStyle=on?'#ffd27e':'#16294a';c.fillRect(x+30+k*84,460-h+44,56,62);c.strokeStyle='#0f1d38';c.lineWidth=5;c.strokeRect(x+30+k*84,460-h+44,56,62);line(c,[[x+58+k*84,460-h+44],[x+58+k*84,460-h+106]],'#0f1d38',4)}c.fillStyle='#142440';c.fillRect(x+120,388,52,72)}});
const sky=(c,s,h=1000)=>{c.fillStyle=lg(c,0,0,0,h,...s);c.fillRect(0,0,1000,1000)};
const loop=(c,im,x,y,w)=>{x=((x%w)-w)%w;for(;x<1000;x+=w)c.drawImage(im,x,y)};
const nightNam={amb:'rgba(14,34,92,.42)',rim:'rgba(150,200,255,.75)'};
const phoneLight=(a=1)=>({amb:'rgba(20,44,110,.34)',key:'rgba(170,215,255,.6)',kx:-40,ky:230,kr:460,ka:a,rim:'rgba(120,175,255,.6)'});
const chat=(c,w,h,list)=>{c.fillStyle=lg(c,0,0,0,h,'#eaf1fb','#d8e4f5');c.fillRect(0,0,w,h)};
const SC={
hook(c,t,S){const m=S.msg[0],g=t+S.start,z=1.0+.06*t/7;sky(c,['#0a1430','#15294f','#0d1b38']);zoom(c,z,500,600,()=>{
  c.fillStyle='#223f6c';c.fillRect(640,40,300,330);c.save();c.beginPath();c.rect(652,52,276,306);c.clip();c.fillStyle=lg(c,0,50,0,360,'#19335f','#466a9a');c.fillRect(640,40,300,330);c.drawImage(cMid,-500,180);snow(c,t,40,30,1);c.restore();line(c,[[790,50],[790,360]],'#223f6c',10);line(c,[[650,205],[930,205]],'#223f6c',10);
  glow(c,330,640,620,'rgb(90,150,255)',.5);
  const after=pr(g,m.d-.3,m.d+.3);lit(c,300,330,1.12,phoneLight(1),q=>nam(q,{t,lx:.5,ly:.9,open:.72,brow:1.1*(1-after*.4),mouth:lerp(-.9,.35,pr(g,m.g,m.g+.4)),wet:1,tilt:.05,jk:['#33506f','#243a55','#4a6c90'],tear:g>m.c?g-m.c-.2:null}));
  // tấm kính điện thoại trước ống kính
  const sway=Math.sin(t*.9)*4;c.save();c.translate(sway,Math.cos(t*.8)*4);c.shadowColor='rgba(80,150,255,.55)';c.shadowBlur=60;c.fillStyle='rgba(225,236,252,.95)';rr(c,90,480,820,470,44);c.fill();c.shadowColor='transparent';
  c.fillStyle='#fff';c.beginPath();c.roundRect(90,480,820,84,[44,44,0,0]);c.fill();c.fillStyle='#e98a94';el(c,150,522,27);c.fill();tx(c,'M',150,534,F(900,32),'#fff');tx(c,'Mẹ',194,535,F(900,36),'#1b2438','left');c.fillStyle='#34c472';el(c,262,523,8);c.fill();
  bubble(c,'Con ăn cơm chưa?',122,612,1,0,31);compose(c,t,S);c.restore();
  if(g>m.g+.2)bubble(c,'✓ Đã gửi',892+sway,810,pr(g,m.g+.2,m.g+.5),1,34);c.fillStyle='rgba(190,205,228,.9)';if(g<m.g+.2||1)for(let r=0;r<2;r++)for(let k=0;k<10-r;k++){const X=132+k*75+r*37,Y=(g>m.g?858:782)+r*78,hit=(Math.floor(g*17)*7+3)%19==k+r*10&&typed(m,g)[1]&&g<m.f&&!(g>m.b&&g<m.c);if(Y>890)continue;c.fillStyle=hit?'#2f7df6':'#fff';rr(c,X,Y,64,64,12);c.fill();tx(c,'qwertyuiopasdfghjkl'[k+r*10],X+32,Y+43,F(500,32),hit?'#fff':'#3a4660')}
 })},
dorm(c,t,S){const z=1.12-.1*eo(pr(t,0,6.5));sky(c,['#132448','#1d3767','#17294d']);zoom(c,z,300,420,()=>{
  // cửa sổ tuyết
  c.save();c.beginPath();c.rect(560,110,360,420);c.clip();c.fillStyle=lg(c,0,110,0,530,'#2b4d85','#7fa2cf');c.fillRect(560,110,360,420);c.drawImage(cFar,-300,300);c.drawImage(cMid,-900,330);glow(c,820,420,150,'rgb(255,200,120)',.7);snow(c,t,80,40,1);c.fillStyle='rgba(235,244,255,.92)';c.beginPath();c.moveTo(560,530);c.quadraticCurveTo(740,470,920,530);c.fill();c.restore();
  c.strokeStyle='#38598a';c.lineWidth=20;c.strokeRect(550,100,380,440);line(c,[[740,100],[740,540]],'#38598a',12);line(c,[[550,320],[930,320]],'#38598a',12);
  poly(c,[[560,540],[930,540],[760,1000],[180,1000]],'rgba(150,195,255,.10)');
  c.fillStyle='#142545';c.fillRect(0,800,1000,200);
  // áo đồng phục treo
  line(c,[[90,170],[420,170]],'#4a6c9c',8);for(const[x,q]of[[160,'#e6eef6'],[300,'#3b5e86']])at(c,x,170,1,Math.sin(t*.8+x)*.02,c=>{line(c,[[0,0],[0,26]],'#90a8c8',5);poly(c,[[-20,26],[20,26],[70,60],[58,120],[42,108],[42,250],[-42,250],[-42,108],[-58,120],[-70,60]],q)});
  // giường, chăn thở, Nam
  c.fillStyle='#2b4672';rr(c,60,700,780,180,20);c.fill();c.fillStyle='#dfe9f6';rr(c,90,620,230,100,44);c.fill();
  const up=eo(pr(t,2.2,3.4));lit(c,lerp(230,330,up),lerp(640,470,up),.72,{...nightNam,rot:lerp(-1.35,-.08,up)},q=>nam(q,{t,open:up<.3?0:.62,mouth:-.4,brow:.7,ly:.6,lx:.7,jk:['#7d8795','#626c7c','#9aa5b4']}));
  const by=Math.sin(t*1.7)*5;c.fillStyle='#5b80b8';c.beginPath();c.moveTo(150,900);c.bezierCurveTo(170,lerp(640,690,up)+by,330,670+by,480,690+by);c.bezierCurveTo(660,650+by,820,680,850,900);c.fill();c.fillStyle='#24406b';rr(c,40,872,850,160,18);c.fill();c.fillStyle='#33558a';rr(c,40,872,850,22,11);c.fill();line(c,[[300,722+by],[460,732+by],[640,712+by]],'rgba(200,222,250,.35)',8);
  // hơi thở lạnh
  if(up>.6)for(let k=0;k<7;k++){const p=((t*.55+k/14)%1);const q=mk1;c.globalAlpha=(1-p)*.17*pr(t,3,3.5);c.fillStyle='#e6f0ff';el(c,400+p*170+k*7,520-p*40+N(k+t)*8,20+p*50);c.fill();c.globalAlpha=1}
  // đồng hồ báo thức
  const sh=t<2.4?Math.sin(t*70)*3:0;c.save();c.translate(sh,0);c.fillStyle='#0c1428';rr(c,600,650,330,150,26);c.fill();c.strokeStyle='#3d5b8b';c.lineWidth=5;c.stroke();tx(c,(t*2%1<.6||t>2.4)?'04:50':'04 50',765,752,F(900,94),'#ff6b57');glow(c,765,720,250,'rgb(255,90,70)',.35);c.restore();
  if(t<2.4)for(let k=0;k<3;k++){const p=(t*1.2+k/3)%1;c.strokeStyle=`rgba(255,140,120,${(1-p)*.6})`;c.lineWidth=5;c.beginPath();c.arc(765,725,190+p*120,-.5,.5);c.stroke();c.beginPath();c.arc(765,725,190+p*120,Math.PI-.5,Math.PI+.5);c.stroke()}
 });
 // ô "nhà": mẹ còn ngủ
 const p=back(pr(t,sg(S,1)-.25,sg(S,1)+.3));if(p>0)at(c,250,240,p,-.03,c=>{c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=30;c.fillStyle='#fff7e6';rr(c,-215,-165,430,340,22);c.fill();c.shadowColor='transparent';c.save();rr(c,-198,-148,396,250,12);c.clip();c.fillStyle=lg(c,0,-150,0,100,'#a96a3b','#e6ab63');c.fillRect(-200,-150,400,260);glow(c,120,-90,170,'rgb(255,220,140)',.8);
  c.fillStyle='#f4e4c8';rr(c,-170,0,150,60,28);c.fill();lit(c,-70,-6,.42,{rot:-1.2,amb:'rgba(120,60,10,.12)'},q=>mom(q,{t,open:0,mouth:.4}));c.fillStyle='#c55f52';c.beginPath();c.moveTo(-60,110);c.quadraticCurveTo(-40,16+Math.sin(t*1.5)*4,60,28+Math.sin(t*1.5)*4);c.quadraticCurveTo(170,20,200,110);c.fill();c.restore();tx(c,'Ở NHÀ · 02:50',0,150,F(900,32),'#7a4a20')});
},
bike(c,t,S){const v=430,X=t*v;sky(c,['#12264e','#345a8f','#a9c3df'],760);glow(c,800,190,130,'rgb(230,240,255)',.8);c.fillStyle='#f3f7ff';el(c,800,190,40);c.fill();
 loop(c,cFar,-X*.08,370,2600);c.fillStyle='rgba(150,185,225,.28)';c.fillRect(0,560,1000,120);loop(c,cMid,-X*.18,330,3000);loop(c,houses,-X*.45,250,3200);
 c.fillStyle='#d8e5f4';c.fillRect(0,700,1000,40);c.fillStyle=lg(c,0,735,0,1000,'#5b7da9','#38557f');c.fillRect(0,735,1000,265);for(let i=0;i<7;i++){const x=((i*230-X)%1610+1610)%1610-200;poly(c,[[x,850],[x+120,850],[x+104,866],[x-20,866]],'rgba(235,244,255,.75)')}
 // đèn đường + máy bán nước
 for(let i=0;i<3;i++){const x=((i*620-X*.86)%1860+1860)%1860-300;line(c,[[x,735],[x,330],[x+70,300]],'#1d3357',13);poly(c,[[x+50,306],[x+112,306],[x+250,760],[x-90,760]],'rgba(255,222,150,.17)');glow(c,x+82,308,150,'rgb(255,220,150)',.95)}
 {const x=((1500-X*.86)%2700+2700)%2700-400;c.fillStyle='#e4eefa';rr(c,x,520,150,215,8);c.fill();c.fillStyle='#4aa3ea';c.fillRect(x+12,532,126,96);for(let k=0;k<8;k++){c.fillStyle=['#ff6d5a','#ffd15c','#58d18c','#fff'][k%4];rr(c,x+20+(k%4)*29,540+Math.floor(k/4)*44,20,36,5);c.fill()}glow(c,x+75,600,210,'rgb(150,210,255)',.7)}
 const z=1+.05*Math.sin(t*.4),bob=Math.sin(t*9)*3,a=t*5.2;zoom(c,1.12*z,470,700,()=>{const wx=[330,620],wy=790,R=92;c.fillStyle='rgba(10,24,54,.35)';el(c,475,wy+R+4,250,16);c.fill();
  poly(c,[[690,640],[1100,700],[1100,900],[720,690]],'rgba(255,240,190,.24)');glow(c,694,650,90,'rgb(255,240,190)',1);
  wheel(c,wx[0],wy,R,t*v/R);wheel(c,wx[1],wy,R,t*v/R);const cr=[455,795],seat=[400,628+bob*.3],hd=[600,632];line(c,[wx.map(x=>x)[0]==330?[330,790]:0,cr,[575,665],[410,665],[330,790]],'#d8483f',13);line(c,[cr,[seat[0]+4,650]],'#d8483f',13);line(c,[[575,640],[620,790]],'#d8483f',13);line(c,[[575,665],[585,625],[622,618]],'#16233f',12);line(c,[[372,650],[430,650]],'#16233f',18);
  const leg=(ph,col,sh)=>{const f=[cr[0]+Math.cos(a+ph)*40,cr[1]+Math.sin(a+ph)*40],h=[408,640+bob*.3],L1=98,L2=100,dx=f[0]-h[0],dy=f[1]-12-h[1],d=Math.min(Math.hypot(dx,dy),L1+L2-1),b=Math.atan2(dy,dx),q=Math.acos((L1*L1+d*d-L2*L2)/(2*L1*d)),k=[h[0]+Math.cos(b-q)*L1,h[1]+Math.sin(b-q)*L1];line(c,[cr,f],'#93a5bf',9);line(c,[h,k,[f[0]-2,f[1]-12]],col,36);line(c,[[f[0]-12,f[1]-4],[f[0]+22,f[1]-2]],sh,18)};
  leg(Math.PI,'#152441','#0e1930');
  c.fillStyle='#22456b';c.beginPath();c.moveTo(376,650+bob);c.bezierCurveTo(360,560+bob,420,470+bob,490,452+bob);c.bezierCurveTo(545,470+bob,530,560+bob,455,655+bob);c.fill();line(c,[[388,640+bob],[384,575+bob],[430,500+bob]],'rgba(170,210,255,.7)',5);
  c.fillStyle='#8a5a3a';rr(c,352,500+bob,74,110,22);c.fill();leg(0,'#223a63','#f0f4fa');
  line(c,[[492,492+bob],[545,570+bob],[604,618]],'#2e5a88',36);c.fillStyle='#8b2f2b';el(c,608,614,17);c.fill();
  lit(c,520,400+bob,.46,{...nightNam,amb:'rgba(14,34,92,.26)',rot:.1},q=>{nam(q,{t,lx:1.5,ly:.2,beanie:1,cold:1,mouth:-.5,brow:.8,open:.7,scarf:0});q.clearRect(-350,150,700,700);q.fillStyle='#c8463f';rr(q,-84,104,168,56,28);q.fill()});
  const fl=[[470,470+bob]];for(let k=1;k<7;k++)fl.push([470-k*26,470+bob+Math.sin(t*9-k*.8)*k*3.4+k*3]);line(c,fl,'#c8463f',26);line(c,fl,'#e2685c',6);
  for(let k=0;k<4;k++){const p=(t*1.1+k/4)%1;c.fillStyle=`rgba(235,244,255,${(1-p)*.42})`;el(c,575-p*170,442+bob-p*30,9+p*34,7+p*24);c.fill()}
  // bụi tuyết sau bánh
  for(let k=0;k<16;k++){const p=(t*2+H(k))%1;c.fillStyle=`rgba(240,247,255,${1-p})`;el(c,330-p*170-H(k*3)*30,875-Math.sin(p*3)*50*H(k*5),3+4*H(k));c.fill()}});
 snow(c,t,150,-420,1);for(let i=0;i<14;i++){const y=H(i)*1000,x=1200-((t*1900+H(i*3)*2600)%2600);line(c,[[x,y],[x+150,y-14]],'rgba(240,247,255,.28)',3)}},
factory(c,t,S){const w=sg(S,1,1)-.62,hit=t>w?Math.exp(-(t-w)*3.2):0,sh=hit*22;c.save();c.translate(Math.sin(t*61)*sh,Math.cos(t*53)*sh);
 sky(c,['#b7cfe2','#dce9f2','#8fb0c9']);for(let i=0;i<6;i++){const x=i*200-(t*14)%200;line(c,[[x,0],[x,520]],'rgba(90,130,165,.3)',4)}for(let i=0;i<3;i++){const x=70+i*330;c.fillStyle='#fff';rr(c,x,58,230,20,8);c.fill();glow(c,x+115,68,200,'rgb(235,248,255)',.5+.06*Math.sin(t*47+i))}
 gear(c,900,330,150,t*1.4,'#7d9db8');gear(c,742,205,88,-t*2.39+.2,'#6a8cab');
 // đồng hồ + bảng số
 c.fillStyle='#17263c';rr(c,70,130,330,120,14);c.fill();tx(c,'SỐ HỘP',92,166,F(700,25),'#8fb0c9','left');tx(c,String(1200+Math.floor(t*31)).replace(/(\d)(\d{3})$/,'$1.$2'),92,232,F(900,62),'#7dffb0','left');
 // hai người làm cùng dây chuyền phía sau
 for(const[x,p]of[[175,0],[860,1.7]])lit(c,x,420,.52,{amb:'rgba(120,160,195,.45)'},q=>{nam(q,{t:t+p,ph:p,lx:0,ly:1,mask:1,cap:1,jk:['#dfe8f0','#c2d1de','#fff']})});
 const wrk=Math.sin(t*8);lit(c,500,430+Math.abs(wrk)*4,.98,{amb:hit?`rgba(150,20,30,${.35*hit})`:'rgba(120,160,195,.08)',rim:'rgba(255,255,255,.7)',rot:hit*.05},q=>nam(q,{t,lx:t>w?-.8:.1,ly:t>w?-.3:.9,open:t>w&&t<w+1.4?1.15:.85,brow:t>w?1.3:.3,mask:1,cap:1,wet:t>w+.8?1:0,jk:['#f3f7fb','#d3dfe9','#fff']}));
 // băng chuyền cơm hộp
 c.fillStyle='#8fa8bd';c.fillRect(0,700,1000,30);c.fillStyle='#33475c';c.fillRect(0,730,1000,130);c.fillStyle='#22313f';c.fillRect(0,860,1000,140);for(let i=0;i<9;i++)wheel(c,60+i*125,862,40,t*7,'#6f879c',6);const sp=t>sg(S,1)?1.7:1,bx=t<sg(S,1)?t*230:sg(S,1)*230+(t-sg(S,1))*400;
 for(let i=0;i<6;i++){const x=((i*230+bx)%1380)-190,f=x>400?1:0;c.fillStyle='#141c28';rr(c,x,664,186,92,12);c.fill();c.fillStyle='#fafafa';rr(c,x+10,674,84,72,8);c.fill();c.fillStyle='#d8323a';el(c,x+52,710,10);c.fill();if(f){c.fillStyle='#e9964a';rr(c,x+102,674,74,38,8);c.fill();c.fillStyle='#5fb760';rr(c,x+102,718,34,28,7);c.fill();c.fillStyle='#f6d254';rr(c,x+142,718,34,28,7);c.fill()}}
 arm(c,[[330,650],[355+wrk*20,690],[430+wrk*34,684]],'#e6eef5','#a9d3f2',58);arm(c,[[670,650],[640-wrk*20,690],[562-wrk*34,684]],'#e6eef5','#a9d3f2',58);
 for(let i=0;i<3;i++){const p=(t*.8+i/3)%1;c.fillStyle=`rgba(255,255,255,${(1-p)*.26})`;el(c,120+i*380+p*50,650-p*190,30+p*70);c.fill()}
 // bóng quản lý ập tới + chữ Nhật đập vào màn hình
 const b=eo(pr(t,w-.45,w));if(b>0){const o=1-pr(t,w+1.5,w+2.1);c.globalAlpha=.88*b*o;c.fillStyle='#101a33';at(c,lerp(1260,900,b),420,1.5,0,c=>{el(c,0,-70,74,88);c.fill();c.beginPath();c.moveTo(-230,560);c.bezierCurveTo(-230,120,-130,50,0,30);c.bezierCurveTo(130,50,230,120,230,560);c.fill();line(c,[[-140,180],[-235,250],[-285,195]],'#101a33',62)});c.globalAlpha=1;
  c.globalAlpha=o;[['早く！',270,330,180,-.12,0],['違う！',250,590,120,.09,.32],['何してるんだ！',590,170,86,.05,.55]].forEach(([s,x,y,f,r,d])=>{const p=pr(t,w+d,w+d+.16);if(p>0)at(c,x+Math.sin(t*50+x)*hit*8,y,lerp(3.2,1,eo(p)),r,c=>{c.globalAlpha=o*p;c.font=F(900,f,'JP');c.textAlign='center';c.lineJoin='round';c.strokeStyle='#fff';c.lineWidth=f*.16;c.strokeText(s,0,0);c.fillStyle='#e02535';c.fillText(s,0,0)})});c.globalAlpha=1}
 c.restore();if(hit>.02){c.fillStyle=`rgba(220,20,40,${hit*.32})`;c.fillRect(0,0,1000,1000)}},
pay(c,t,S){const P=PAYT(S),R=[['Thuế',4000],['Bảo hiểm',32000],['Nhà ở, điện nước',31000],['Trả nợ chi phí đi',45000],['Gửi về cho bố mẹ',80000]];let tot=215000;const e=sg(S,3);
 c.fillStyle=lg(c,0,0,1000,1000,'#c98f58','#9c6237');c.fillRect(0,0,1000,1000);for(let i=0;i<14;i++)line(c,[[0,i*78+N(i)*8],[500,i*78+20+N(i+3)*9],[1000,i*78+N(i+5)*8]],'rgba(90,48,20,.16)',5);glow(c,180,60,760,'rgb(255,226,170)',.55);
 const pull=eo(pr(t,.45,1.25)),end=io(pr(t,e-.35,e+.35));zoom(c,1+.03*Math.sin(t*.5),500,500,()=>{
 c.save();c.translate(0,-end*70);c.globalAlpha=1-end*.82;at(c,500,505,1,-.025,c=>{c.save();const hh=870*pull;c.shadowColor='rgba(50,20,0,.5)';c.shadowBlur=40;c.shadowOffsetY=18;c.fillStyle='#fffdf6';c.fillRect(-380,-435,760,hh);c.shadowColor='transparent';c.beginPath();c.rect(-1400,-1400,2800,1400-435+hh+(pull>=1?2000:0));c.clip();
  tx(c,'給与明細',-340,-362,F(900,44,'JP'),'#24324a','left');tx(c,'PHIẾU LƯƠNG',340,-366,F(900,34),'#8a94a6','right');line(c,[[-340,-332],[340,-332]],'#24324a',4);
  tx(c,'Tổng lương tháng',-340,-270,F(700,36),'#24324a','left');tx(c,'215.000 円',340,-270,F(900,44)+', JP','#24324a','right');
  R.forEach((r,i)=>{const y=-190+i*84,q=t-P[i];if(q<0){c.fillStyle=i%2?'#f5efe0':'#fbf6ea';c.fillRect(-352,y-50,704,76);tx(c,r[0],-336,y,F(700,34),'#3a4660','left');tx(c,(r[1]/1000)+'.000',336,y,F(900,38),'#3a4660','right')}else{line(c,[[-340,y+24],[340,y+24]],'rgba(200,60,60,.25)',3);
   if(q<1.5){const s=i%2?1:-1,p=ei(cl(q/1.3));at(c,s*(q*60+p*900),y-14+p*260-Math.sin(q*3)*60,1,s*q*.5,c=>{c.fillStyle=i<3?'#ffdcd4':i==3?'#ffd9a8':'#ffe9a0';c.beginPath();for(let k=0;k<=20;k++)c.lineTo(-352+k*35.2,-38+(k%2)*8);for(let k=20;k>=0;k--)c.lineTo(-352+k*35.2,38-(k%2)*8);c.fill();tx(c,r[0],-320,13,F(700,34),'#7c2a22','left');tx(c,'−'+(r[1]/1000)+'.000',320,13,F(900,40),'#d2353a','right')})}}});
  c.restore()});c.restore();
  for(let i=0;i<5;i++){const q=eo(pr(t,P[i],P[i]+.5));tot-=R[i][1]*q}
  // số còn lại nhảy
  const k=1+.12*R.reduce((a,_,i)=>a+(t>P[i]?Math.exp(-(t-P[i])*7):0),0);at(c,500,lerp(820,520,end),lerp(1,1.42,end)*k,0,c=>{c.globalAlpha=pr(t,1.1,1.5);c.shadowColor='rgba(40,15,0,.5)';c.shadowBlur=30;c.fillStyle=end>.5?'#1d2b44':'#24324a';rr(c,-300,-72,600,144,28);c.fill();c.shadowColor='transparent';tx(c,end>.5?'CÒN LẠI CHO CẢ THÁNG':'CÒN LẠI',0,-30,F(700,27),'#ffd98a');tx(c,Math.round(tot/100)/10%1?Math.round(tot).toString().replace(/(\d{3})$/,'.$1')+' 円':Math.round(tot/1000)+'.000 円',0,48,F(900,76)+', JP',end>.5?'#ff8a78':'#fff')});
  // mì gói + đồng xu
  if(end>0){const x=lerp(-300,250,eo(end));at(c,x,790,1.05,-.05,c=>{c.fillStyle='rgba(60,25,5,.35)';el(c,6,96,120,22);c.fill();poly(c,[[-104,-70],[104,-70],[78,92],[-78,92]],'#fff6ea');poly(c,[[-99,-40],[99,-40],[88,30],[-88,30]],'#e2483d');tx(c,'MÌ LY',0,14,F(900,44),'#fff');c.fillStyle='#fffdf8';el(c,0,-70,106,26);c.fill();c.fillStyle='#f0c25c';el(c,0,-68,88,17);c.fill();for(let k=0;k<5;k++){const p=(t*.5+k/5)%1;c.fillStyle=`rgba(255,255,255,${(1-p)*.4})`;el(c,N(k*2+t)*16,-90-p*190,12+p*30);c.fill()}});
   const q=pr(t,e,e+.7),bx=760,by=790-Math.abs(Math.cos(q*Math.PI*2.5))*(1-q)*420;t<S.end-S.start-.33&&coin(c,bx,by,82,t*7*(1-q*.75),q)}})},
tet(c,t,S){const e=sg(S,2,1)+.5,on=t<e?1:0,off=pr(t,e,e+.15),fl=on?fwGlow(t):0;const dk=1-off*.35;
 sky(c,['#101f45','#1c3465','#132448']);zoom(c,1+.07*io(pr(t,sg(S,1)-.3,sg(S,2)))+.07*io(pr(t,e,e+2.6)),620,440,()=>{
  c.save();c.beginPath();c.rect(40,90,300,360);c.clip();c.fillStyle=lg(c,0,90,0,450,'#203d72','#5878a8');c.fillRect(40,90,300,360);c.drawImage(cMid,-1200,220);snow(c,t,50,20,1);c.restore();c.strokeStyle='#38598a';c.lineWidth=16;c.strokeRect(40,90,300,360);line(c,[[190,90],[190,450]],'#38598a',10);
  // lịch: ngày mai vẫn ca sáng
  at(c,890,170,1,.03,c=>{c.fillStyle='#e8eefa';rr(c,-80,-80,160,170,8);c.fill();c.fillStyle='#d8483f';c.fillRect(-80,-80,160,40);tx(c,'NGÀY MAI',0,-51,F(900,23),'#fff');tx(c,'CA',0,8,F(900,42),'#24324a');tx(c,'SÁNG',0,56,F(900,42),'#24324a')});
  if(on){glow(c,560,650,620,'rgb(255,190,120)',.35+fl*.5)}
  const sm=S.segs[2].start-S.start,crack=pr(t,e+.35,e+1);
  lit(c,680,375,1.22,{amb:`rgba(8,20,66,${on?.2:.46})`,key:on?`rgba(255,${200-fl*30|0},140,.62)`:'rgba(120,165,235,.3)',kx:-250,ky:210,kr:470,ka:on?.55+fl*.45:1,rim:on?'rgba(255,205,140,.7)':'rgba(130,180,255,.7)'},q=>nam(q,{t,lx:-.95,ly:on?.45:lerp(.45,1,crack),open:on?.9:lerp(.9,.5,crack),brow:on?(t>sg(S,1)?.9:.2):1.4,mouth:on?.95:lerp(.9,-1.1,crack),wet:t>sg(S,1)+.4?1:0,talk:talk(S,2,t),tilt:on?-.05:lerp(-.05,-.13,crack),tremble:crack,tear:on?null:t-e-.9,jk:['#5b6f8f','#43546f','#7a8fb0']}));
  phone(c,255,650,330,560,-.07,(c,w,h)=>{if(on){c.fillStyle=lg(c,0,0,0,h,'#3a1530','#a8433d','#f0a45a');c.fillRect(0,0,w,h);show(c,t,w,h*1.1,64);peach(c,w*.98,h*.62,.62,-.35);lit(c,w*.46,h*.55,.62,{amb:'rgba(140,60,10,.1)',key:'rgba(255,220,140,.5)',kx:0,ky:-150,kr:380,ka:.4+fl*.6},q=>mom(q,{t,mouth:.8,talk:talk(S,1,t),brow:t>sg(S,1)?.9:.2,wet:.7}));tx(c,'MẸ',w/2,52,F(900,30),'#fff');c.fillStyle='#e5383b';el(c,w/2,h-46,30);c.fill();line(c,[[w/2-13,h-44],[w/2,h-49],[w/2+13,h-44]],'#fff',8)}
   else{c.fillStyle='#05070f';c.fillRect(0,0,w,h);const p=1-off;if(p>0){c.fillStyle='#fff';c.fillRect(0,h/2-2-p*30,w,4+p*60)}poly(c,[[0,0],[w*.5,0],[w*.1,h],[0,h]],'rgba(120,160,230,.10)');tx(c,'02:04',w/2,h*.3,F(900,72),'rgba(190,210,245,.55)');tx(c,'Cuộc gọi đã kết thúc',w/2,h*.4,F(500,24),'rgba(190,210,245,.55)')}});
  arm(c,[[560,1010],[470,940],[395,800]],on?'#566a8c':'#2d3c5b',on?'#eab790':'#7f86a5',92);
 });
 if(on)bubble(c,'Giao thừa ở quê',72,350,back(pr(t,1,1.4)),0,29);
 // ba năm: ba cái Tết trôi qua
 const y=sg(S,3);for(let i=0;i<3;i++){const p=pr(t,y+.35+i*.38,y+.75+i*.38);if(p>0)at(c,190+i*190,205+i%2*16,back(p),-.06+i*.06,c=>{c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=18;c.fillStyle='#fff7e8';rr(c,-80,-82,160,164,12);c.fill();c.shadowColor='transparent';tx(c,'TẾT '+(i+1),0,-24,F(900,36),'#c8342f');tx(c,'“Sang năm”',0,18,F(700,24),'#5d4a3c');line(c,[[-52,58],[52,34]],'#d2353a',7);line(c,[[-52,34],[52,58]],'#d2353a',7)})}},
me(c,t,S){const h=sg(S,2)-.75,q=pr(t,h-.3,h+.25);if(q<1){// bay qua biển
  const p=pr(t,-.2,h);sky(c,['#0b1a45','#2b4c8c','#7fa0cc'],560);for(let i=0;i<70;i++){c.fillStyle=`rgba(255,255,255,${.4+.6*Math.abs(Math.sin(t*2+i))})`;el(c,H(i)*1000,H(i*5)*430,1+H(i*9)*2.4);c.fill()}
  const HZ=480,warm=eo(p);glow(c,500,HZ,lerp(150,620,warm),'rgb(255,176,90)',lerp(.2,1,warm));c.fillStyle=lg(c,0,HZ,0,1000,'#5a7fb5','#17346b','#0c1f48');c.fillRect(0,HZ,1000,520);
  for(let i=0;i<90;i++){const z=((H(i)-t*.85)%1+1)%1,d=1/(z*3.2+.12),y=HZ+58*d,x=500+(H(i*3)-.5)*900*d;if(y<1010)line(c,[[x-22*d,y],[x+22*d,y]],`rgba(200,225,255,${cl(.5-z*.4)})`,1+d*.7)}
  // dải sáng nối hai bờ
  for(let k=0;k<3;k++){c.beginPath();for(let i=0;i<=40;i++){const u=i/40,y=lerp(1000,HZ+4,1-(1-u)**2.2),a=(1-u)**1.5;c.lineTo(500+Math.sin(u*7-t*2.2+k*.7)*120*a,y)}c.strokeStyle=`rgba(255,214,130,${[.16,.35,.95][k]})`;c.lineWidth=[36,15,4][k];c.stroke()}for(let i=0;i<16;i++){const u=(i/16+t*.4)%1,a=(1-u)**1.5;glow(c,500+Math.sin(u*7-t*2.2+1.4)*120*a,lerp(1000,HZ+4,1-(1-u)**2.2),8+46*a,'rgb(255,232,170)',1)}
  // bờ quê nhà sáng dần
  const s=lerp(.2,1.5,ei(p));at(c,500,HZ+2,s,0,c=>{c.fillStyle='#4a2f3c';c.beginPath();c.moveTo(-420,0);c.quadraticCurveTo(-220,-60,-60,-18);c.quadraticCurveTo(140,-90,420,0);c.fill();poly(c,[[-70,0],[-70,-52],[70,-52],[70,0]],'#8c4b32');poly(c,[[-92,-50],[0,-104],[92,-50]],'#5c2c26');c.fillStyle='#ffd987';c.fillRect(-46,-38,26,38);c.fillRect(20,-38,26,26);glow(c,0,-30,130,'rgb(255,200,110)',.9);for(const x of[-190,190])for(let k=0;k<6;k++){line(c,[[x,0],[x+8,-90]],'#3a2430',6);line(c,[[x+8,-90],[x+8+Math.cos(k-.2)*52,-96+Math.sin(k*1.05)*28]],'#2f4a3a',7)}});
  snow(c,t,70,-90,1-pr(p,.2,.7));const n=Math.round(3600*io(pr(t,sg(S,1)-1,sg(S,1)+.7)));if(n>0)at(c,500,220,1,0,c=>{c.globalAlpha=1-pr(q,0,.6);tx(c,(n>999?Math.floor(n/1000)+'.'+String(n%1000).padStart(3,'0'):n)+' km',0,0,F(900,120),'#fff');tx(c,'Nhật Bản → quê nhà (khoảng cách ước chừng)',0,52,F(500,28),'#ffe2ad')})}
 if(q>0){c.save();c.globalAlpha=q;const T=t-h,l=sg(S,3)-.25,look=io(pr(t,l-.2,l+1.1));zoom(c,1.06-.05*eo(pr(T,0,2))+.0*T,500,500,()=>{c.save();c.translate(-look*120,-look*150);c.fillStyle=lg(c,0,0,0,1150,'#d88f4d','#f2bd73','#c97f45');c.fillRect(-100,-60,1300,1300);
  glow(c,560,60,560,'rgb(255,232,170)',.9);line(c,[[560,-80],[560,70]],'#6b3d22',6);c.fillStyle='#fff3c4';el(c,560+Math.sin(t)*3,88,28,34);c.fill();
  // tường: ảnh Nam, lịch
  at(c,860,250,1,.02,c=>{c.fillStyle='#7a4526';rr(c,-105,-125,210,250,8);c.fill();c.fillStyle='#bcd6ea';c.fillRect(-88,-108,176,216);c.save();c.beginPath();c.rect(-88,-108,176,216);c.clip();lit(c,0,-14,.5,{},q=>nam(q,{t:1,mouth:1,jk:['#f4f7fb','#d8e0ea','#fff']}));c.restore()});peach(c,150,560,1.25,.12);c.fillStyle='#b8433c';c.beginPath();c.moveTo(96,540);c.quadraticCurveTo(70,680,120,700);c.lineTo(190,700);c.quadraticCurveTo(235,680,205,540);c.fill();c.fillStyle='#8d5230';c.fillRect(-100,700,1300,26);
  const g=t+S.start,m=S.msg[0];lit(c,500,400,1.16,{amb:'rgba(120,60,10,.12)',key:'rgba(255,238,190,.55)',kx:60,ky:-260,kr:480,rim:'rgba(255,240,200,.75)'},q=>mom(q,{t,ly:look>.5?.5:1,lx:look>.4?.9:-.1,open:.7,brow:g>m.a?1.2:.4,mouth:g>m.g?.5:-.6,wet:1,tilt:.03,tear:t>l+1.3?t-l-1.3:null}));
  // mẹ đỡ lưng khi gõ câu thật
  if(g<m.d+.2){const p=Math.sin(t*5)*.5+.5;c.strokeStyle=`rgba(229,56,59,${.75*pr(g,m.a,m.a+.4)*p})`;c.lineWidth=7;for(let k=0;k<2;k++){c.beginPath();c.arc(710,640,40+k*26,-.9,.9);c.stroke()}}
  if(look<1){arm(c,[[330,790],[360,860],[450,770]],'#8a3d38','#dda680',74);phone(c,470,745,150,240,-.12,(c,w,h)=>{c.fillStyle='#eaf2ff';c.fillRect(0,0,w,h)});glow(c,470,740,220,'rgb(210,230,255)',.3)}
  // mâm cơm tất niên, một bát thừa
  c.fillStyle='#6b3a20';el(c,560,1080,620,170);c.fill();c.fillStyle='#8e5230';el(c,560,1062,600,155);c.fill();const dish=(x,y,r,col,f)=>{c.fillStyle='#fff';el(c,x,y,r,r*.36);c.fill();c.fillStyle=col;el(c,x,y-5,r*.78,r*.25);c.fill();f&&f()};
  dish(420,1020,90,'#d9a04a');dish(590,985,80,'#6fae57');dish(730,1055,86,'#c9553d');at(c,560,1080,1,0,c=>{c.fillStyle='#4f8a45';rr(c,-62,-40,124,64,10);c.fill();line(c,[[0,-40],[0,24]],'#f0e2b0',6);line(c,[[-62,-8],[62,-8]],'#f0e2b0',6)});
  const bowl=(x,y,full)=>{c.fillStyle='#f4f8ff';c.beginPath();c.moveTo(x-58,y);c.quadraticCurveTo(x-44,y+58,x,y+58);c.quadraticCurveTo(x+44,y+58,x+58,y);c.fill();c.fillStyle=full?'#fff':'#c4d3e6';el(c,x,y,58,18);c.fill();if(full){c.fillStyle='#fffef8';el(c,x,y-9,48,22);c.fill()}line(c,[[x-34,y+30],[x+34,y+30]],'#4a86c7',5);line(c,[[x+72,y+46],[x+112,y-30]],'#7a4526',7);line(c,[[x+84,y+50],[x+124,y-26]],'#7a4526',7)};bowl(270,1050,1);
  if(look>0){const a=.5+.5*Math.sin(t*3);glow(c,890,1010,260,'rgb(255,250,225)',look*(.55+.25*a))}bowl(880,1000,0);if(look>.7){at(c,880,1000,1,0,c=>{c.globalAlpha*=pr(look,.7,1);c.setLineDash([16,12]);c.lineDashOffset=-t*30;c.strokeStyle='#fff';c.lineWidth=5;el(c,18,14,140,86);c.stroke();c.setLineDash([]);tx(c,'phần của Nam',10,-104,F(900,36),'#fff')})}c.restore()});
  c.restore()}},
two(c,t,S){const f=sg(S,1,1)-.1,mg=io(pr(t,f+.1,f+1.6)),half=(x,w,fn)=>{c.save();c.beginPath();c.rect(x,0,w,1000);c.clip();fn();c.restore()};
 half(0,500,()=>{c.fillStyle=lg(c,0,0,0,1000,'#14294f','#2c5088','#1a3260');c.fillRect(0,0,500,1000);c.drawImage(cMid,-600,360);snow(c,t,60,30,1,500);glow(c,260,760,420,'rgb(120,180,255)',.45);lit(c,235,400+mg*110,1.02,{...phoneLight(1),kx:60},q=>nam(q,{t,lx:.8,ly:lerp(.9,-.5,mg),open:.75,brow:1.1,mouth:lerp(-.7,.5,mg),wet:1,tear:t-1,jk:['#5b6f8f','#43546f','#7a8fb0']}))});
 half(500,500,()=>{c.fillStyle=lg(c,0,0,0,1000,'#c97a42','#f3bf78','#c0743f');c.fillRect(500,0,500,1000);peach(c,960,520,1.1,-.25);petals(c,t,14,1);glow(c,740,120,420,'rgb(255,232,170)',.8);lit(c,765,400+mg*110,1.02,{amb:'rgba(120,60,10,.12)',key:'rgba(255,238,190,.5)',kx:-60,ky:240,kr:450,rim:'rgba(255,240,200,.75)'},q=>mom(q,{t,ph:.9,lx:-.8,ly:lerp(.9,-.5,mg),open:.75,brow:1.1,mouth:lerp(-.5,.6,mg),wet:1,tear:t-1.6}))});
 // đường ngăn tan dần
 c.globalAlpha=1-mg;line(c,[[500,0],[500,1000]],'#fff',7);c.globalAlpha=1;c.fillStyle=lg(c,400,0,600,0,'rgba(120,86,96,0)',`rgba(120,86,96,${mg*.9})`,'rgba(120,86,96,0)');c.fillRect(400,0,200,1000);c.fillStyle=lg(c,0,0,0,560,`rgba(30,14,52,${.93*mg})`,`rgba(30,14,52,${.86*mg})`,'rgba(30,14,52,0)');c.fillRect(0,0,1000,560);
 c.globalAlpha=(1-mg)*pr(t,.6,1);bubble(c,'Con vẫn khỏe',60,860,back(pr(t,sg(S,1)-.3,sg(S,1)+.1)),0,38);bubble(c,'Mẹ khỏe',940,860,back(pr(t,sg(S,1),sg(S,1)+.4)),1,38);c.globalAlpha=1;
 // những lời đã xóa quay về, tan thành hạt rồi xếp thành "NHỚ"
 const DD=TL.scenes.flatMap(s=>s.msg.filter(m=>m.del).map(m=>[m.del,m.who]));DD.forEach(([s,w],i)=>{const a=pr(t,f-.5+i*.12,f+i*.12)*(1-pr(t,f+1.1,f+1.6));if(a<=0)return;const lf=w=='nam',k=lf?i:0,x=lerp(lf?250:750,500,ei(pr(t,f+.6,f+1.6))),y=lf?690+k*78:730;c.globalAlpha=a;c.shadowColor='#ff7a5a';c.shadowBlur=22;tx(c,s,x,y-pr(t,f,f+1.6)*180,F(700,30),'#fff');c.shadowColor='transparent';c.globalAlpha=1});
 if(t>f+.9)for(let i=0;i<PT.length;i++){const q=PT[i],p=io(pr(t,f+.9+H(i)*.7,f+2.1+H(i*3)*.5)),sx=(H(i*5)<.6?120:620)+H(i*7)*300,sy=480+H(i*9)*320,x=lerp(sx,q[0],p)+Math.sin(p*3+i)*60*(1-p),y=lerp(sy,q[1],p)+N(t*2+i)*(1.5+20*(1-p)),a=pr(p,0,.2)*(.75+.25*Math.sin(t*6+i));c.fillStyle=i%4?`rgba(255,238,190,${a})`:`rgba(255,255,255,${a})`;el(c,x,y,2.6+H(i*2)*2.2);c.fill();if(i%14==0)glow(c,x,y,26,'rgb(255,200,120)',a)}},
dawn(c,t,S){const m=S.msg[0],g=t+S.start,w=eo(pr(g,m.g-.1,m.g+2.2)),day=.35+.65*w;c.fillStyle=lg(c,0,0,0,720,'#33508c','#c98aa0','#ffc48a');c.fillRect(0,0,1000,1000);c.globalAlpha=w;c.fillStyle=lg(c,0,0,0,720,'#6db3ea','#ffc9a0','#fff0c4');c.fillRect(0,0,1000,1000);c.globalAlpha=1;
 const sy=lerp(640,400,w);c.save();c.translate(500,sy);c.rotate(t*.05);for(let i=0;i<16;i++){c.rotate(TAU/16);c.globalAlpha=w*.24;poly(c,[[0,0],[-60,-950],[60,-950]],'#fff3c8')}c.restore();c.globalAlpha=1;glow(c,500,sy,520,'rgb(255,214,140)',day);c.fillStyle='#fff6dc';el(c,500,sy,74);c.fill();
 poly(c,[[60,650],[330,372],[372,350],[430,350],[472,372],[760,650]],'#7d86b8');poly(c,[[268,436],[330,372],[372,350],[430,350],[472,372],[536,436],[500,424],[470,452],[430,420],[395,456],[360,420],[320,450]],'#fff');
 for(let i=0;i<4;i++){c.fillStyle=`rgba(255,240,225,${.3+.2*w})`;el(c,((H(i)*1300+t*14*(1+i*.3))%1300)-150,190+i*62,170,20);c.fill()}
 c.drawImage(cDawn,-120-t*3,400);c.drawImage(cDawn2,-260-t*6,520);c.fillStyle=lg(c,0,690,0,1000,'#8d7aa8','#5b5f92');c.fillRect(0,688,1000,320);for(let i=0;i<34;i++){const y=695+H(i)*140,x=500+(H(i*3)-.5)*lerp(120,500,w)+Math.sin(t*2+i)*10;line(c,[[x-24,y],[x+24,y]],`rgba(255,236,190,${.7*day})`,4)}
 c.fillStyle='#39305a';c.beginPath();c.moveTo(0,1000);c.lineTo(0,830);c.quadraticCurveTo(500,770,1000,840);c.lineTo(1000,1000);c.fill();c.fillStyle='rgba(255,246,238,.88)';c.beginPath();c.moveTo(0,838);c.quadraticCurveTo(500,778,1000,848);c.lineTo(1000,866);c.quadraticCurveTo(500,806,0,858);c.fill();
 zoom(c,1+.05*t/15,300,500,()=>{const sm=pr(g,m.g+.8,m.g+2.4);lit(c,250,440,.98,{amb:`rgba(60,30,80,${.22-.16*w})`,key:'rgba(255,214,150,.7)',kx:240,ky:-60,kr:430,ka:day,rim:'rgba(255,232,180,.95)',rx:-8,ry:5},q=>nam(q,{t,lx:.8,ly:g<m.g+.6?.75:lerp(.75,-.25,sm),open:g<m.g?.75:.9,brow:g<m.g?1.2:lerp(1,.1,sm),mouth:lerp(-.5,1.25,sm),wet:1,tear:g>m.g+.9?g-m.g-.9:null,scarf:1,cold:.6}))});
 // nút gửi: ngón tay ngập ngừng
 if(g>m.f&&g<m.g+.25){const p=Math.sin((g-m.f)*5)*10*(1-pr(g,m.g-.3,m.g));at(c,864,915-20-Math.abs(p)+(g>m.g-.1?18:0),1,-.35,c=>{c.fillStyle='#efbf99';rr(c,-26,0,52,190,26);c.fill();c.fillStyle='#fbdcc4';rr(c,-16,6,32,34,14);c.fill()})}
 if(g>m.g){const p=(g-m.g)/1.1;if(p<1)for(let k=0;k<3;k++){const q=cl(p*1.3-k*.15);c.strokeStyle=`rgba(255,255,255,${(1-q)*.8})`;c.lineWidth=10*(1-q)+1;el(c,864,896,q*900);c.stroke()}
  bubble(c,'Mẹ ơi, con nhớ nhà.',930,560,pr(g,m.g+.9,m.g+1.3),1,38,'✓✓ Đã xem');const r=sg(S,1);bubble(c,'Mẹ cũng nhớ con.',500,700,pr(t,r-.15,r+.25),0,38)}
 petals(c,t,30,w);snow(c,t,40,30,.7*(1-w))},
end(c,t,S){c.fillStyle=lg(c,0,0,1000,1000,'#8cc6f0','#ffd8b8','#ffb7a8');c.fillRect(0,0,1000,1000);glow(c,500,300,700,'rgb(255,244,214)',.8);peach(c,-40,-40,.85,2.45);peach(c,1040,-40,.85,-2.5);
 const L=['Tin nhắn nào','bạn đã gõ,','rồi xóa?'];L.forEach((s,i)=>{const p=back(pr(t,.5+i*.3,.95+i*.3));if(p>0)at(c,500,230+i*122,p,0,c=>{c.font=F(900,i==2?122:94);c.textAlign='center';c.lineJoin='round';c.lineWidth=16;c.strokeStyle='#fff';c.strokeText(s,0,0);c.fillStyle=i==2?'#d8343c':'#1f3560';c.fillText(s,0,0)})});
 const p=back(pr(t,sg(S,1)-.5,sg(S,1)));if(p>0)at(c,500,690,p,0,c=>{c.shadowColor='rgba(120,50,30,.35)';c.shadowBlur=36;c.fillStyle='#fff';rr(c,-400,-62,800,124,62);c.fill();c.shadowColor='transparent';const s='Mẹ ơi, thật ra con… ',n=Math.floor(s.length*pr(t,sg(S,1),sg(S,1)+1.6));c.font=F(700,44);const w=c.measureText(s.slice(0,n)).width;tx(c,n?s.slice(0,n):'Viết bình luận…',-350,16,F(n?700:500,44),n?'#1b2438':'#9aa5b8','left');if(t*2%1<.6)line(c,[[-346+(n?w:0),-28],[-346+(n?w:0),28]],'#2f7df6',5);const k=1+.08*Math.sin(t*7);c.fillStyle='#2f7df6';el(c,338,0,44*k);c.fill();poly(c,[[320,20],[364,0],[320,-20],[330,0]],'#fff')});
 const q=back(pr(t,sg(S,1)+1.1,sg(S,1)+1.6));if(q>0)at(c,500,850,q,0,c=>{c.fillStyle='#1f3560';rr(c,-290,-44,580,88,44);c.fill();tx(c,TL.series+' · Theo dõi',0,14,F(900,38),'#fff')});petals(c,t,34,1)}};
let mk1;const coin=(c,x,y,r,a,q=1)=>{const s=Math.cos(a);c.fillStyle='rgba(60,25,5,.3)';if(q!=null)el(c,x,790+r+4,r*.9,12),c.fill();at(c,x,y,1,0,c=>{c.fillStyle='#a9741c';el(c,s>0?5:-5,0,Math.max(6,Math.abs(s)*r),r);c.fill();c.scale(Math.max(.05,Math.abs(s)),1);c.fillStyle=lg(c,-r,-r,r,r,'#fff0b0','#f0b93c','#c98a1f');el(c,0,0,r);c.fill();c.strokeStyle='#fff3c2';c.lineWidth=r*.06;el(c,0,0,r*.82);c.stroke();tx(c,'¥',0,r*.36,F(900,r),'#8f5d10')})};
const PAYT=S=>{const w=(i,k)=>word(S,i,k);return[w(1,'thuế'),w(1,'bảo'),w(1,'tiền'),w(2,'nợ'),w(2,'gửi')]};
let PT=[];const initPT=()=>{const m=mk(1000,420,c=>{tx(c,'NHỚ',500,300,F(900,270),'#fff')}).getContext('2d').getImageData(0,0,1000,420).data;for(let y=4;y<420;y+=9)for(let x=4;x<1000;x+=9)if(m[(y*1000+x)*4+3]>120)PT.push([x,y+18])};
