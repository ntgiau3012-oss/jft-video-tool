import numpy as np,cv2,json
m={}
for n in("L1","L2"):
    a=cv2.imread(f"tex/{n}_h.png").astype(np.float32);h=(a[...,2]*256+a[...,1])/65535*3.8
    h=cv2.GaussianBlur(h,(0,0),1.1); h.astype(np.float16).tofile(f"tex/{n}_h.bin"); m[n]=[h.shape[1],h.shape[0]]
    print(n,h.shape,h.max())
json.dump(m,open("tex/heights.json","w"))
