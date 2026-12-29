(()=>{render(1);const c=G;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
c.save();c.scale(1.92,1.92);burst(c,281,480,'#7fd3ff','#b4e6ff',.3);c.restore();
const L=IM._logo,w=300,h=w*L.height/L.width;c.fillStyle='#fff';rr(c,540-w/2-24,262,w+48,h+28,24);c.fill();c.drawImage(L,540-w/2,276,w,h);
const y0=262+h+28;st(c,'ĐI NHẬT 2027',540,y0+140,130,NV);st(c,'ĐỔI LUẬT RỒI!',540,y0+310,130,PK);
const T=y0+380,H0=1450-T,P=(x,col,name,k,f)=>{c.fillStyle='rgba(20,30,70,.2)';rr(c,x,T+12,480,H0,44);c.fill();c.fillStyle='#fff';rr(c,x,T,480,H0,44);c.fill();c.save();rr(c,x+10,T+10,460,H0-20,36);c.clip();c.save();c.translate(x-240,T+30);c.scale(.95,.95);bg(c,k,0);c.restore();c.fillStyle=col;c.fillRect(x,T,480,96);tx(c,name,x+240,T+70,F(900,52),WH);f();c.restore()};
P(50,'#7d8bab','THỰC TẬP SINH','factory',()=>sticker(c,290,T+310,.8,0,q=>huy(q,{t:1,L:'cheer',R:'cheer',brow:.9,mouth:-.2,grin:0})));
P(550,MT,'IKUSEI SHURO','fuji',()=>sticker(c,790,T+310,.8,0,q=>mai(q,{t:1,L:'hip',R:'up'})));
tag(c,'CŨ',290,1450,50,'#7d8bab',WH);tag(c,'MỚI',790,1450,50,MT,WH);st(c,'VS',540,T+250,110,OR);
tag(c,'Khác gì? Lợi gì cho bạn?',540,1556,48,NV,YL);tag(c,'Anh Giàu: 0935 100 583',540,1642,38,PK,WH)})()
