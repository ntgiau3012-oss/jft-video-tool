// Cảnh mẫu dùng chung: tập mới chỉ cần khai báo "shots" trong tệp json, mỗi câu thoại một shot. Cú pháp: references/kich-ban.md
const PAL=[['#ffd84a','#ffe88a'],['#7fd3ff','#b4e6ff'],['#8fe3c0','#bdf1da'],['#ffb199','#ffd0bf'],['#c3b4ff','#ddd4ff'],['#ffb3cf','#ffd3e3']],
PNAME={vang:0,xanh:1,luc:2,cam:3,tim:4,hong:5},CN={hong:PK,vang:YL,luc:MT,xanh:BL,cam:OR,den:NV},
colOf=S=>S.color in PNAME?PAL[PNAME[S.color]]:S.shots||!COL[S.id]?PAL[TL.scenes.indexOf(S)%6]:COL[S.id];
function fitF(c,s,f,w){c.font=F(900,f);return Math.min(f,f*w/c.measureText(s).width)}
const POSE={cheer:{L:'cheer',R:'cheer'},joy:{L:'cheer',R:'up',joy:1,open:0},up:{L:'hip',R:'up'},point:{L:'hip',R:'point',lx:.5},left:{L:'point',R:'hip',lx:-.5},wave:{L:'hip',R:'wave'},hip:{L:'hip',R:'hip'},worry:{L:'cheer',R:'cheer',brow:.9,mouth:-.2,grin:0},oops:{L:'cheer',R:'cheer',brow:.9,mouth:-.2,grin:0,sweat:1}};
const key=(S,i,k,d)=>{const w=k&&S.segs[i].words.find(w=>w[0].toLowerCase().startsWith(String(k).toLowerCase()));return w?w[1]-S.start-.06:sg(S,i)+d};
// bà cụ ngồi xe lăn, dùng với "ba":1
function ba(c,o){const t=o.t,g='#e3e6ee',J='#b58ad6';
 c.fillStyle='#4a5a78';rr(c,-170,150,340,330,40);c.fill();c.fillStyle='#6f83a8';rr(c,-150,170,300,300,30);c.fill();for(const s of[-1,1])line(c,[[s*168,180],[s*215,150]],'#39465f',20);
 c.fillStyle=J;c.beginPath();c.moveTo(-150,470);c.bezierCurveTo(-170,220,-130,150,-50,128);c.lineTo(50,128);c.bezierCurveTo(130,150,170,220,150,470);c.fill();poly(c,[[-46,128],[0,236],[46,128]],'#fff3e2');line(c,[[0,236],[0,460]],'#9a6fbe',6);for(let i=0;i<3;i++){c.fillStyle='#ffe9a8';el(c,14,276+i*62,8);c.fill()}
 c.fillStyle='#ffb3a0';rr(c,-172,400,344,210,44);c.fill();for(let i=0;i<4;i++)line(c,[[-150,440+i*44],[150,440+i*44]],i%2?'#fff':'#ff8f86',9);
 c.fillStyle=g;el(c,0,-150,50,44);c.fill();el(c,0,-34,112,122);c.fill();
 c.save();c.rotate(Math.sin(t*2)*.03);face(c,{sk:'#fbd3b2',sh:'#e6ab8b',t:t+.7,ph:1.3,grin:1,open:o.vui?0:1,lx:-.5});c.fillStyle=g;c.beginPath();c.moveTo(-94,10);c.bezierCurveTo(-116,-120,-50,-146,0,-144);c.bezierCurveTo(50,-146,116,-120,94,10);c.bezierCurveTo(80,-50,40,-88,0,-94);c.bezierCurveTo(-40,-88,-80,-50,-94,10);c.fill();for(const s of[-1,1]){c.strokeStyle='#8a5a3a';c.lineWidth=5;el(c,s*38,6,30,27);c.stroke();c.strokeStyle='rgba(200,130,100,.6)';c.lineWidth=3;line(c,[[s*74,30],[s*82,42]],'rgba(200,130,100,.6)',3)}line(c,[[-8,4],[8,4]],'#8a5a3a',5);c.restore();
 for(const s of[-1,1])hand(c,[[s*125,215],[s*150,350],[s*28,392]],'#a678c8','#fbd3b2','',52);
 for(const s of[-1,1]){c.strokeStyle='#39465f';c.lineWidth=16;el(c,s*176,560,42,104);c.stroke();c.strokeStyle='#a9b8d0';c.lineWidth=6;el(c,s*176,560,28,88);c.stroke()}}
const Ba=(c,S,t,x,y,s,a,vui)=>{const p=pop(t,a,.32);if(p>0)sticker(c,x+700*(1-p),y-hop(t+BT/2)*6,s,0,q=>ba(q,{t:t+S.start,vui}))};
function shots(c,t,S){
 let i=0;while(i+1<S.segs.length&&t>=sg(S,i+1))i++;
 const o={...((S.shots||[])[i]||{})},a=i?sg(S,i):0,C=colOf(S),who=o.who||S.segs[i].v,low=!!(o.items||o.num||o.vs),few=low&&(o.items?o.items.length<3:!0),lx=few?660:765,ly=few?790:860,ls=few?.92:.72,P=POSE[o.pose]||POSE[S.segs[i].v=='huy'?'worry':'point'];
 if(o.bg&&(IM[o.bg]))bg(c,o.bg,t-a,{dz:.04});else burst(c,500,560,C[0],C[1],t);
 const wear=o.wear=='xuong'?{uni:1,cap:1}:o.wear=='dong'?{jk:['#2fc495','#24a37b','#c9f5e4'],beanie:1,scarf:PK}:o.wear=='holy'?{uni:1,jk:['#2fc495','#24a37b','#c9f5e4']}:o.wear=='yta'?{uni:1,steth:1,jk:['#f4f9ff','#cfe0f2','#fff']}:{};
 if(who=='both'){Hy(c,S,t,low?235:285,low?870:640,low?.68:.9,{...POSE[o.pose]||{L:'cheer'},R:'down',grin:1},a-.05,'l');M(c,S,t,low?765:700,low?860:620,low?.7:.95,{...P,...wear,L:'down',R:P.R=='hip'?'cheer':P.R},a-.05,'r')}
 else if(who=='huy')Hy(c,S,t,low?1000-lx:o.bubble?350:500,low?ly+10:600,low?ls:1.05,P,a-.05);
 else if(who=='mai'&&o.ba){Ba(c,S,t,690,o.big?640:560,.95,a+.05,o.bubble||o.vui);M(c,S,t,285,o.big?560:500,.98,{...P,...wear,R:'down',lx:.7},a-.05,'l')}
 else if(who=='mai')M(c,S,t,low?lx:o.bubble?340:500,low?ly:590,low?ls:1.05,{...P,...wear},a-.05);
 let y=130;
 if(o.big){const L=o.big.split('|'),q=key(S,i,o.key,.02);L.forEach((s,k)=>{const f=fitF(c,s,L.length>1?96:112,800);y+=k?f*1.3:0;st(c,s,500,y,f,k%2?PK:CN[o.color]||(L.length>1?NV:PK),{p:pop(t,q+k*.12)*(1+.03*beat(t)),r:k%2?.02:-.025})});y+=92}
 if(o.num){const n=o.num,q=key(S,i,n.key,.15),v=Math.round(n.to*eo(pr(t,q,q+.7))/(n.step||1))*(n.step||1),z=(n.pre||'')+(n.plain?v:money(v)),full=(n.pre||'')+(n.plain?n.to:money(n.to)),f=fitF(c,full,210,800);if(t>q)st(c,z,500,y+f*.72,f,CN[n.color]||PK,{p:pop(t,q)*(1+.04*beat(t)),r:-.02});y+=f*.95+44;if(n.unit){tag(c,n.unit,500,y,fitF(c,n.unit,46,760),NV,WH,pop(t,q+.35));y+=92}}
 if(o.items)o.items.slice(0,4).forEach((it,k)=>{it=typeof it=='string'?{t:it}:it;const q=key(S,i,it.key,.1+k*.35),p=pop(t,q);if(p<=0)return;const n=Math.min(4,o.items.length),h=n>3?112:130,Y=y+k*(h+(n>3?14:22))+20;at(c,500+(k%2?1:-1)*1000*(1-cl(p)),Y,1,0,c=>{c.fillStyle='rgba(20,30,70,.16)';rr(c,-440,-h/2+8,880,h,32);c.fill();c.fillStyle=WH;rr(c,-440,-h/2,880,h,32);c.fill();c.fillStyle=[PK,BL,OR,MT][k%4];rr(c,-440,-h/2,120,h,[32,0,0,32]);c.fill();tx(c,String(k+1),-380,28,F(900,80),WH);tx(c,it.t,-290,it.s?-4:18,F(900,fitF(c,it.t,50,690)),NV,'left');if(it.s)tx(c,it.s,-290,40,F(700,fitF(c,it.s,29,690)),'#5a6b95','left')})});
 // so sánh cũ - mới: {"h":"CHỦ ĐỀ","l":["CHỮ LỚN","ghi chú"],"r":[...],"lk":"từ","rk":"từ","hot":"r"}
 if(o.vs){const v=o.vs;if(v.h)st(c,v.h,500,130,fitF(c,v.h,84,800),NV,{p:i&&S.shots[i-1].vs?1:pop(t,a),r:-.015});[['l','THỰC TẬP SINH','#7d8bab'],['r','IKUSEI SHURO',MT]].forEach(([k,name,col],n)=>{const d=v[k],old=i&&S.shots[i-1].vs&&S.shots[i-1].vs[k],q=old?-1:key(S,i,v[k+'k'],.1+n*.3),p=pop(t,q),x=n?735:265,hot=v.hot==k;at(c,x,410,(d?1:.94)*(hot?1.03+.02*beat(t):1),n?.012:-.012,c=>{c.globalAlpha=v.hot&&!hot?.82:1;c.fillStyle='rgba(20,30,70,.18)';rr(c,-222,-190,444,392,36);c.fill();c.fillStyle=WH;rr(c,-222,-202,444,392,36);c.fill();c.fillStyle=col;rr(c,-222,-202,444,92,[36,36,0,0]);c.fill();tx(c,name,0,-140,F(900,fitF(c,name,46,400)),WH);if(d&&p>0){const L=d[0].split('|');c.save();c.scale(p,p);L.forEach((s,j)=>{const f=fitF(c,s,L.length>1?62:80,396);tx(c,s,0,(L.length>1?-28:14)+j*72,F(900,f),n?PK:NV)});if(d[1])d[1].split('|').forEach((s,j,A)=>tx(c,s,0,(A.length>1?112:126)+j*38,F(700,fitF(c,s,31,396)),'#5a6b95'));c.restore()}else tx(c,'?',0,90,F(900,170),'#dfe5f0');c.globalAlpha=1})})}
 if(o.bubble){const b=o.bubble,p=pop(t,key(S,i,b.key,.15));if(p>0)at(c,o.ba?690:720,o.ba?(o.big?330:210):390,p,.02,c=>{c.font=F(900,60,'JP');const f=Math.min(60,60*400/c.measureText(b.jp).width);c.fillStyle='rgba(20,30,70,.2)';rr(c,-235,-92,470,196,36);c.fill();c.fillStyle=WH;poly(c,[[-150,70],[-215,150],[-70,80]],WH);rr(c,-235,-104,470,196,36);c.fill();tx(c,b.jp,0,-14,F(900,f,'JP'),NV);tx(c,b.vn,0,54,F(900,fitF(c,b.vn,38,410)),PK)})}
 if(o.tag)tag(c,o.tag,500,low?y+20:y+10,fitF(c,o.tag,42,760),CN[o.tagc]||NV,o.tagc=='vang'?NV:WH,pop(t,key(S,i,o.tagkey,.3)),.01);
 if(o.src)tag(c,'Nguồn: '+o.src,500,950,fitF(c,'Nguồn: '+o.src,25,820),WH,NV);
 if(o.pose=='joy'||o.fx=='giay')confetti(c,t-a-.1,500,450,80,720)}
