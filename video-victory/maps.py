import cv2,numpy as np
from scipy import ndimage as ni
b=cv2.imread('work/bottle.png',-1);a=b[...,3]/255.
d=ni.distance_transform_edt(a>.5)
rim=np.exp(-d/9.)*(a>.5)*.9+np.exp(-d/38.)*(a>.5)*.35
# directional: stronger on both sides, less at the bottom
cv2.imwrite('work/rim.png',(np.clip(cv2.GaussianBlur(rim,(0,0),1.5),0,1)*255).astype(np.uint8))
dd=np.sqrt(np.clip(d/110,0,1));dd=cv2.GaussianBlur(dd,(0,0),14)
np.save('work/depth.npy',dd.astype(np.float32))
up=cv2.resize(b,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(up,(0,0),2.0)
rgb=np.clip(up[...,:3].astype(float)*1.45-bl[...,:3].astype(float)*.45,0,255)
cv2.imwrite('work/bottle2x.png',np.dstack([rgb,up[...,3]]).astype(np.uint8))
