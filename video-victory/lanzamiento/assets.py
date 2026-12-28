import pymupdf as F,cv2,numpy as np
# --- logo straight from the vector art: colour = render, alpha = silhouette of its own outline paths
d=F.open('v2/arte.pdf');O=d.get_ocgs();d.set_layer(-1,on=[x for x in O if O[x]['name']=='arte'],off=[x for x in O if O[x]['name']!='arte']);p=d[0]
r=F.Rect(272,246,420,324);z=12
def arr(q):return np.frombuffer(q.samples,np.uint8).reshape(q.h,q.w,q.n)
rgb=arr(p.get_pixmap(matrix=F.Matrix(z,z),clip=r))[...,:3]
dr=p.get_drawings();n=F.open();pg=n.new_page(width=p.rect.width,height=p.rect.height);sh=pg.new_shape()
for i in [127,132,133,134,135,136]:
    last=None
    for it in dr[i]['items']:
        if it[0]=='l':sh.draw_line(it[1],it[2])
        elif it[0]=='c':sh.draw_bezier(*it[1:5])
        elif it[0]=='re':sh.draw_rect(it[1])
        elif it[0]=='qu':sh.draw_quad(it[1])
    sh.finish(fill=(0,0,0),color=None,even_odd=False,closePath=True)
sh.commit();a=255-arr(pg.get_pixmap(matrix=F.Matrix(z,z),clip=r))[...,0]
# fill counters of the plaque/letters outline
a=np.maximum(a,0);cv2.imwrite('v2/logo.png',np.dstack([rgb[...,::-1],a]))
bg=np.full(rgb.shape,(120,50,10),np.uint8);A=a[...,None]/255.;cv2.imwrite('v2/logochk.png',(rgb[...,::-1]*A+bg*(1-A)).astype(np.uint8))
# --- highlight masks in bottle-photo coordinates
B=[((319,1206),38,1184,1226,517,494),((320,1301),39,1277,1327,539,513),((353,1405),42,1376,1425,579,549),((424,1497),46,1474,1523,646,617)]
yy,xx=np.mgrid[0:2000,0:1194].astype(np.float32);ms,rs=[],[]
for (cx,cy),R,y0,y1,xt,xb in B:
    m=np.zeros((2000,1194),np.float32);cv2.circle(m,(cx,cy),R+1,1,-1,cv2.LINE_AA);cv2.fillPoly(m,[np.array([(cx,y0),(xt,y0),(xb,y1),(cx,y1)])],1,cv2.LINE_AA)
    soft=cv2.GaussianBlur(m,(0,0),30)*.55
    ms.append(np.clip(np.maximum(cv2.GaussianBlur(m,(0,0),1),soft),0,1))
    dd=np.hypot(xx-cx,yy-cy)-R+1.5;g=np.where(dd>0,np.exp(-dd/9)*.8*np.clip((70-dd)/70,0,1)+np.exp(-(dd/2.2)**2)*.9,0)
    g*=1-np.clip(cv2.GaussianBlur(m,(0,0),.8),0,1);rs.append(np.clip(g,0,1))
f=lambda l:(np.dstack(l)[...,::-1]*65535).astype(np.uint16)
Z=np.zeros_like(ms[0]);cv2.imwrite('v2/mA.png',f(ms[:3]));cv2.imwrite('v2/mB.png',f([ms[3],rs[3],Z]));cv2.imwrite('v2/mC.png',f(rs[:3]))
