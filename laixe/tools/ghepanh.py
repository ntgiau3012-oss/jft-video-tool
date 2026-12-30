"""python3 tools/ghepanh.py ra.jpg cột rộng ảnh1 ảnh2 ... : ghép ảnh xem thử"""
import sys; from PIL import Image
c,w=int(sys.argv[2]),int(sys.argv[3]); L=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; L=[i.resize((w,int(w*i.height/i.width))) for i in L]; h=max(i.height for i in L); o=Image.new('RGB',(c*w,-(-len(L)//c)*h)); [o.paste(i,(k%c*w,k//c*h)) for k,i in enumerate(L)]; o.save(sys.argv[1])
