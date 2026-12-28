import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;FD='font/package/'
def font(w,s):return ImageFont.truetype(f'{FD}{w}/Montserrat_{w}.ttf',s)
L=('300Light',);TH='400Regular';BD='800ExtraBold'
eo=lambda x:1-(1-np.clip(x,0,1))**4
logo=cv2.imread('v2/logo.png',-1).astype(np.float32)/255
T=[(152,190,'Control de','Olores','*',(255,45,150)),(190,228,'Protección','Color','**',(255,176,32)),(228,266,'Poder','Antibacterial','***',(38,224,196)),(266,311,'Poder enzimático','Triple acción','',(120,205,255))]
def line(lay,xy,txt,f,prog,alpha,col=(255,255,255),anchor='ls',ls=0,sup=None):
    """text rising out of its own baseline mask"""
    asc=int(f.size*1.05);desc=int(f.size*.32)
    im=Image.new('L',(W,asc+desc),0);d=ImageDraw.Draw(im)
    w=sum(d.textlength(c,font=f)+ls for c in txt)-ls if ls else d.textlength(txt,font=f)
    sw=0
    if sup:sf=font('600SemiBold',int(f.size*.62));sw=d.textlength(sup,font=sf)
    x=xy[0]-(w/2 if anchor=='ms' else 0);dy=(1-prog)*(asc+desc)
    if ls:
        q=x
        for c in txt:d.text((q,asc+dy),c,font=f,fill=255,anchor='ls');q+=d.textlength(c,font=f)+ls
    else:d.text((x,asc+dy),txt,font=f,fill=255,anchor='ls')
    if sup:d.text((x+w+6,asc-f.size*.24+dy),sup,font=sf,fill=255,anchor='ls')
    a=np.asarray(im,np.float32)/255*alpha;y=int(xy[1]-asc)
    lay_c,lay_a=lay;s=slice(max(y,0),y+a.shape[0]);a=a[:,:,None]
    lay_c[s]=lay_c[s]*(1-a)+np.array(col[::-1],np.float32)/255*a;lay_a[s]=1-(1-lay_a[s])*(1-a);return w+sw
def comp(f,im):
    x=im.astype(np.float32)/255
    # bloom from real highlights only
    sm=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA);hl=np.clip(sm-.80,0,1)*2.2
    bl=cv2.GaussianBlur(hl,(0,0),4)*.5+cv2.GaussianBlur(hl,(0,0),16)*.7
    foc=152<=f<=311
    x=1-(1-x)*(1-np.clip(cv2.resize(bl,(W,H),interpolation=cv2.INTER_CUBIC)*(.35 if foc else .55),0,1))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r2=((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2
    x*=(1-.38*np.clip(r2,0,1.3)**1.5)[...,None]
    # anamorphic glints: cap reveal, label sweep, hero hit
    for f0,cx,cy,k,col in ((30,.62,.33,.6,(1,.93,.80)),(122,.52,.52,.55,(1,.95,.9)),(316,.5,.52,.8,(1,.9,.75))):
        e=np.exp(-((f-f0)/(5. if f0!=30 else 7.))**2)*k
        if e>.01:
            dx,dy=xx-cx*W,yy-cy*H;g=np.exp(-np.abs(dx)/230-(dy/3.2)**2)+.8*np.exp(-np.abs(dy)/60-(dx/2.4)**2)+.55*np.exp(-np.hypot(dx,dy)/34)+.16*np.exp(-np.hypot(dx,dy)/190)
            x=1-(1-x)*(1-np.clip(g[...,None]*np.array(col,np.float32)*e,0,1))
    lc,la=np.zeros((H,W,3),np.float32),np.zeros((H,W,1),np.float32);lay=(lc,la)
    for a,b,t1,t2,sup,col in T:
        if a-2<=f<=b+3:
            out=np.clip((b-1-f)/5,0,1) if b<311 else np.clip((b+1-f)/5,0,1);sh=np.exp(-((yy-430)/230)**4)[...,None]*.86*min(1,(f-a+2)/5)*out;x*=1-sh
            y0=int(-26*(1-out));p1,p2,p3=eo((f-a+1)/11),eo((f-a-1)/13),eo((f-a-3)/16)
            size=126 if len(t2)<9 else 112
            line(lay,(90,372+y0),t1,font(TH,62),p1,out);w2=line(lay,(86,372+y0+size+4),t2,font(BD,size),p2,out,sup=sup or None)
            y=372+y0+size+46;ln=int(p3*w2)
            if ln>4:
                g=np.zeros((H,W),np.float32);cv2.rectangle(g,(90,y),(90+ln,y+7),1,-1);gl=cv2.GaussianBlur(g,(0,0),14)*.9
                tip=np.exp(-np.hypot(xx-90-ln,yy-y-3)/16)*(1-p3)*2.5
                c=np.array(col[::-1],np.float32)/255;x=1-(1-x)*(1-np.clip(((gl+tip)*out)[...,None]*c,0,1));aa=(g*out)[...,None];x=x*(1-aa)+c*aa
    if f>=313:
        x*=1-(np.exp(-((yy-1790)/190)**2)*.62*min(1,(f-313)/12))[...,None]
        p=eo((f-317)/15);sc=(1.18-.18*p)*470/logo.shape[1];l=cv2.resize(logo,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        h_,w_=l.shape[:2];x0=(W-w_)//2+6;y0=88+(248-h_)//2;a=l[...,3:]*np.clip((f-316)/5,0,1)
        lx=(np.arange(w_)[None,:]+.5*np.arange(h_)[:,None])/w_;sw=np.exp(-((lx-(f-338)/26*1.7)/.10)**2)[...,None]*.45
        pd=min(90,y0);halo=cv2.GaussianBlur(cv2.copyMakeBorder(a[...,0],pd,pd,pd,pd,cv2.BORDER_CONSTANT),(0,0),30)[...,None]
        s=(slice(y0-pd,y0+h_+pd),slice(x0-pd,x0+w_+pd));x[s]=x[s]*(1-.42*halo)
        s=(slice(y0,y0+h_),slice(x0,x0+w_));x[s]=x[s]*(1-a)+np.clip(l[...,:3]+sw,0,1)*a
        line(lay,(W/2,1662),'Detergente líquido 3000 ml',font('500Medium',44),eo((f-330)/16),1,anchor='ms')
        line(lay,(W/2,1748),'Tu estilo, en otro nivel',font(BD,72),eo((f-344)/18),1,anchor='ms')
    x=x*(1-la)+lc
    n=np.random.default_rng(f).normal(0,.006,(H,W,1)).astype(np.float32)
    return (np.clip(x+n,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    for f in map(int,sys.argv[1:]):
        im=cv2.imread(f'v2/f{f:03d}.png');im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC) if im.shape[1]!=W else im
        cv2.imwrite(f'v2/c{f:03d}.png',comp(f,im))
