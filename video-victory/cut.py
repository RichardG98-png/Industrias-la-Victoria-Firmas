import cv2,numpy as np
from scipy import ndimage as ni
im=cv2.imread('work/src.jpg');h,w=im.shape[:2]
f=im.astype(np.float32);chroma=f.max(2)-f.min(2)
m=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
m[chroma>40]=cv2.GC_PR_FGD
sure=ni.binary_erosion(ni.binary_opening(chroma>70,iterations=2),iterations=4)
m[sure]=cv2.GC_FGD
m[(chroma<12)&(f.min(2)>225)]=cv2.GC_BGD
# label interior: fill holes but keep handle hole
lab,n=ni.label(~(chroma>40)); 
filled=ni.binary_fill_holes(chroma>40)
holes,n=ni.label(filled&~(chroma>40))
sz=ni.sum(np.ones_like(holes),holes,range(1,n+1))
big=int(np.argmax(sz))+1; print('hole',ni.center_of_mass(holes==big),sz.max())
m[filled&(holes!=big)&ni.binary_erosion(filled,iterations=3)]=cv2.GC_FGD
m[ni.binary_erosion(holes==big,iterations=4)]=cv2.GC_BGD
m[1895:]=cv2.GC_BGD
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
fg=((m==1)|(m==3))
l,n=ni.label(fg);s=ni.sum(fg,l,range(1,n+1));fg=l==(np.argmax(s)+1)
hh=ni.binary_fill_holes(fg)&~fg;hl,n=ni.label(hh)
for i in range(1,n+1):
    if (hl==i).sum()<5000: fg[hl==i]=1
core=ni.binary_erosion(fg,iterations=2)
a=np.clip(cv2.GaussianBlur(ni.binary_erosion(fg,iterations=1).astype(np.float32),(0,0),1.0),0,1)
# edge colour decontamination: only outside core use nearest core colour
idx=ni.distance_transform_edt(~ni.binary_erosion(core,iterations=1),return_distances=False,return_indices=True)
rgb=im[idx[0],idx[1]]; 
cv2.imwrite('work/bottle.png',np.dstack([rgb,(a*255).astype(np.uint8)]))
ys,xs=np.where(fg);print(xs.min(),xs.max(),ys.min(),ys.max(),w,h)
bg=np.zeros_like(im);bg[:]=(60,20,200)
bg[:, w//2:]=(90,40,5)
v=rgb*a[...,None]+bg*(1-a[...,None]);cv2.imwrite('work/chk.png',v)
