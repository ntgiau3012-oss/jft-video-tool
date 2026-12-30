(()=>{render(1);const c=G;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
c.save();c.scale(1.92,1.92);burst(c,281,520,'#ffd84a','#ffe88a',.3);c.restore();
const L=IM._logo,w=300,h=w*L.height/L.width;c.fillStyle='#fff';rr(c,540-w/2-24,262,w+48,h+28,24);c.fill();c.drawImage(L,540-w/2,276,w,h);
const y0=262+h+28;st(c,'IKUSEI SHURO',540,y0+130,122,NV);st(c,'18 NGÀNH TUYỂN',540,y0+280,108,PK);
const T=y0+340,H0=1450-T;c.fillStyle='rgba(20,30,70,.2)';rr(c,50,T+12,980,H0,44);c.fill();c.fillStyle='#fff';rr(c,50,T,980,H0,44);c.fill();
c.save();rr(c,60,T+10,960,H0-20,36);c.clip();c.save();c.translate(40,T-60);bg(c,'sky',0);c.restore();
sticker(c,250,T+430,.82,0,q=>mai(q,{t:1,L:'hip',R:'hip',uni:1,jk:['#1fae7a','#178a60','#fff']}));
sticker(c,830,T+430,.82,0,q=>huy(q,{t:1,L:'hip',R:'up',grin:1}));
sticker(c,540,T+390,.98,0,q=>mai(q,{t:1,L:'cheer',R:'up',cap:1,capc:YL,capl:OR,joy:1,open:0}));c.restore();
[['XÂY DỰNG',215,T+80,OR,-.05],['NHÀ MÁY',540,T+80,BL,0],['HỘ LÝ',860,T+80,PK,.05],['THỰC PHẨM',230,T+190,MT,.04],['NÔNG NGHIỆP',830,T+190,'#8d6bff',-.04]].forEach(([s,x,y,k,r])=>tag(c,s,x,y,42,k,WH,1,r));
tag(c,'Bạn hợp ngành nào?',540,1556,52,NV,YL);tag(c,'Anh Giàu: 0935 100 583',540,1642,38,PK,WH)})()
