(()=>{render(1);const c=G;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
c.save();c.scale(1.92,1.92);burst(c,281,480,'#ffd84a','#ffe88a',.3);c.restore();
const L=IM._logo,w=300,h=w*L.height/L.width;c.fillStyle='#fff';rr(c,540-w/2-24,262,w+48,h+28,24);c.fill();c.drawImage(L,540-w/2,276,w,h);
const y0=262+h+28;
st(c,'ĐIỀU DƯỠNG?',540,y0+338,fitF(c,'ĐIỀU DƯỠNG?',140,880),PK);st(c,'HỘ LÝ HAY',540,y0+135,140,NV);
const T=y0+400,H0=1440-T,P=(x,k,f)=>{c.fillStyle='rgba(20,30,70,.2)';rr(c,x,T+12,480,H0,44);c.fill();c.fillStyle='#fff';rr(c,x,T,480,H0,44);c.fill();c.save();rr(c,x+10,T+10,460,H0-20,36);c.clip();c.save();c.translate(x-(k=='vien'?230:330),T-40);c.scale(.95,.95);bg(c,k,0);c.restore();f();c.restore()};
P(50,'vien',()=>{sticker(c,185,T+230,.78,0,q=>mai(q,{t:1,jk:['#2fc495','#24a37b','#c9f5e4'],L:'hip',R:'down',lx:.7}));sticker(c,385,T+330,.66,0,q=>ba(q,{t:1,vui:1}))});
P(550,'benhvien',()=>sticker(c,775,T+240,.86,0,q=>mai(q,{t:1,uni:1,steth:1,jk:['#f4f9ff','#cfe0f2','#fff'],L:'hip',R:'up'})));
tag(c,'Chăm người già',290,1440,46,MT,WH);tag(c,'Làm y tế',790,1440,46,BL,WH);
st(c,'VS',540,T+78,110,OR,{r:-.06});
tag(c,'Đi Nhật: chọn đúng nghề!',540,1552,50,NV,YL);
tag(c,'Anh Giàu: 0935 100 583',540,1640,38,PK,WH)})()
