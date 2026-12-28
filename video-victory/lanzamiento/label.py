import pymupdf as F,cv2,numpy as np
def layers(d,on):
    for x,i in d.get_ocgs().items(): pass
    d.set_layer(-1,on=[x for x,i in d.get_ocgs().items() if i['name'] in on],off=[x for x,i in d.get_ocgs().items() if i['name'] not in on])
d=F.open('v2/arte.pdf');layers(d,['arte']);p=d[0]
Z=300/72*1;K=3
def pix(z,clip=None,alpha=False):
    q=p.get_pixmap(matrix=F.Matrix(z,z),clip=clip,alpha=alpha);a=np.frombuffer(q.samples,np.uint8).reshape(q.h,q.w,q.n)
    return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA if alpha else cv2.COLOR_RGB2BGR)
lo=pix(300/72);b=cv2.imread('work/src.jpg')
s=cv2.SIFT_create(8000);k1,d1=s.detectAndCompute(lo[:2700],None);k2,d2=s.detectAndCompute(b,None)
g=[m for m,n in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<.75*n.distance]
H,i=cv2.findHomography(np.float32([k1[m.queryIdx].pt for m in g]),np.float32([k2[m.trainIdx].pt for m in g]),cv2.RANSAC,2)
hi=pix(600/72)
A=np.diag([K,K,1.])@H@np.diag([.5,.5,1])
W,Hh=1194*K,2000*K
art=cv2.warpPerspective(hi,A,(W,Hh),flags=cv2.INTER_AREA,borderValue=(255,255,255))
V=np.zeros((2000,1194),np.uint8)   # vector zones stay razor sharp; low-res raster background gets de-jagged
for x0,y0,x1,y1 in((340,970,615,1112),(390,888,592,958),(366,708,562,803),(440,1570,555,1625)):cv2.rectangle(V,(x0,y0),(x1,y1),255,-1)
for (cx,cy),R,y0,y1,xt,xb in [((319,1206),38,1184,1226,517,494),((320,1301),39,1277,1327,539,513),((353,1405),42,1376,1425,579,549),((424,1497),46,1474,1523,646,617)]:
    cv2.circle(V,(cx,cy),R+3,255,-1);cv2.fillPoly(V,[np.array([(cx,y0-3),(xt+6,y0-3),(xb+4,y1+3),(cx,y1+3)])],255)
V=cv2.GaussianBlur(cv2.resize(V,(W,Hh)),(0,0),4)[...,None]/255.
art=(art*V+cv2.GaussianBlur(art,(0,0),2.6)*(1-V)).astype(np.uint8)
cv2.imwrite('v2/art3x.png',art)
bot=cv2.imread('work/bottle.png',-1);up=cv2.resize(bot,(W,Hh),interpolation=cv2.INTER_LANCZOS4)
rgb=up[...,:3].astype(np.float32);bl=cv2.GaussianBlur(rgb,(0,0),3);rgb=np.clip(rgb*1.5-bl*.5,0,255)
# visible label area = where photo and art agree (inside art outline, minus what the pack edge covers)
ph1=b.astype(np.float32);a1=cv2.resize(art,(1194,2000),interpolation=cv2.INTER_AREA).astype(np.float32)
diff=cv2.GaussianBlur(np.abs(ph1-a1).max(2),(0,0),3)
notwhite=(cv2.erode((a1.min(2)<250).astype(np.uint8),np.ones((9,9)))>0)
ok=((diff<48)&notwhite).astype(np.uint8);ok[:600]=0;ok[1680:]=0
ok=cv2.morphologyEx(ok,cv2.MORPH_OPEN,np.ones((9,9)));n,l,st,_=cv2.connectedComponentsWithStats(ok);ok=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
ct,_=cv2.findContours(cv2.morphologyEx(ok,cv2.MORPH_CLOSE,np.ones((61,61))),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
m=np.zeros_like(ok);cv2.drawContours(m,ct,-1,1,-1);m=cv2.erode(m,np.ones((13,13)))*(notwhite)
cv2.imwrite('v2/lmask.png',m*255)
M=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(W,Hh)),(0,0),9)[...,None]
# colour/shading from the photo (low freq), detail from the official vector art (high freq)
def lp(x,sg):  # normalised blur inside label
    w=cv2.GaussianBlur(m.astype(np.float32),(0,0),sg)[...,None]+1e-3
    return cv2.GaussianBlur(x*m[...,None],(0,0),sg).reshape(x.shape)/w
corr=cv2.resize(lp(ph1,9)-lp(a1,9),(W,Hh),interpolation=cv2.INTER_CUBIC)
lab=np.clip(art+corr,0,255);out=rgb*(1-M)+lab*M
cv2.imwrite('v2/bottle3x.png',np.dstack([out,up[...,3]]).astype(np.uint8))
c=lambda im,x0,y0,x1,y1:im[y0*K:y1*K,x0*K:x1*K]
o=out.astype(np.uint8);sv=cv2.resize(b,(W,Hh),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('v2/chk.png',np.hstack([c(sv,260,1150,640,1450),c(o,260,1150,640,1450)]))
cv2.imwrite('v2/chk2.png',cv2.resize(out.astype(np.uint8),(1194,2000),interpolation=cv2.INTER_AREA)[560:1700,150:800])
# logo: list drawing order around it
r=F.Rect(270,245,425,325)
for i,x in enumerate(p.get_drawings()):
    if x['rect'].intersects(r) and not r.contains(x['rect']) : print('big',i,x['type'],x['rect'],x.get('fill'))
print([ (i,x['type'],[round(v) for v in x['rect']],x.get('fill'),x.get('color')) for i,x in enumerate(p.get_drawings()) if r.contains(x['rect']) and x['rect'].width>8][:40])
for im in p.get_images():print(im[0],p.get_image_rects(im[0]))
