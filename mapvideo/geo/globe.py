"""Texture qua dia cau (NASA Blue Marble) + may tu tao."""
import cv2,numpy as np
b=cv2.imread("geo/bm.jpg");b=cv2.resize(b,(4096,2048),interpolation=cv2.INTER_CUBIC);cv2.imwrite("tex/globe.jpg",b,[1,92])
H,W=1024,2048;la=np.radians(90-(np.arange(H)+.5)/H*180)[:,None];lo=np.radians((np.arange(W)+.5)/W*360-180)[None]
P=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.repeat(np.sin(la),W,1)],-1)
from scipy.ndimage import map_coordinates as mc
r=np.random.default_rng(5)
def n(P,f):
    v=r.random((32,32,32));return mc(v,[(P[...,i]*f+7.3*i)%32 for i in range(3)],order=1,mode="grid-wrap")
w=np.stack([n(P,3),n(P,3),n(P,3)],-1)-.5; Q=P*np.array([1,1,1.7])+w*.5
f=sum(n(Q,2.5*2**k)*.5**k for k in range(6))/1.97
f=np.clip((f-.52)/.2,0,1)**1.3
cv2.imwrite("tex/clouds.jpg",(f*255).astype(np.uint8));print(f.mean())
