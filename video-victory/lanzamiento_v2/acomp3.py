from sbcomp import *
import subprocess
from multiprocessing import Pool
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import re
src=open('anim2.py').read();KC=np.array(eval(re.search(r'KC=np.array\((\[.*?\])\)\nG_',src,re.S).group(1)),float)
G_=np.arange(-30,931);cv=PchipInterpolator(KC[:,0],np.column_stack([np.log(KC[:,1]),KC[:,2:]]));CP=gaussian_filter1d(cv(np.clip(G_/30,0,30)),2.2,axis=0)
def ss(a,b,x):
    t=min(max((x-a)/(b-a),0),1);return t*t*t*(t*(6*t-15)+10)
def proj(f,x,z):
    p=CP[f+30];vh=np.exp(p[0]);return W*(.5+(x-p[1])/(vh*9/16)),H*(.5-(z-p[2])/vh)
eo_=lambda x:1-(1-min(max(x,0),1))**3.2
YY,XX=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.38*np.clip(((XX-W/2)/(W*.78))**2+((YY-H/2)/(H*.70))**2,0,1.3)**1.5)[...,None]
SHT=np.exp(-((YY-370)/210)**2-((XX-230)/520)**2)[...,None]
WIN={'3':(5.12,10.65),'4':(10.88,15.72),'5':(16.28,20.12),'6':(20.60,25.20)}
def zoomblur(x,k,cx,cy,n=9):
    o=np.zeros_like(x)
    for i in range(n):
        s=1+k*i/(n-1);o+=cv2.warpAffine(x,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return o/n
def NB(t):return max(ss(16.2,16.6,t)*(1-ss(17.45,17.7,t)),ss(20.1,20.5,t)*(1-ss(21.7,21.95,t)),ss(3.0,3.4,t)*(1-ss(5.3,5.7,t)))   # acercamientos a la etiqueta: menos brillo
SH2=(np.exp(-(np.abs(YY-365)/150)**4)*(1-1/(1+np.exp(-(XX-820)/70))))[...,None]
def frame(f,im):
    t=f/30;x=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC if im.shape[0]<H else cv2.INTER_AREA).astype(np.float32)/255
    k=max(.35*ss(17.3,17.74,t) if t<17.75 else 0,.30*(1-ss(17.74,18.05,t)) if t>=17.74 else 0,.30*ss(19.75,20.0,t) if t<20 else 0,.35*(1-ss(20,20.4,t)) if t>=20 else 0,.35*ss(21.5,21.95,t) if t<21.95 else .30*(1-ss(21.95,22.3,t)),.25*ss(25.3,25.6,t) if t<25.6 else .25*(1-ss(25.6,25.9,t)))
    if k>.01:x=zoomblur(x,k,W/2,H/2)
    sm=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA);mx=sm.max(2,keepdims=True);hl=sm*np.clip((mx-.72)/.28,0,1);cl=21.95<=t<25.6
    x=1-(1-x)*(1-np.clip(cv2.resize(cv2.GaussianBlur(hl,(0,0),3)*.45+cv2.GaussianBlur(hl,(0,0),14)*.6,(W,H),interpolation=cv2.INTER_CUBIC)*((.7 if not cl else .4)*(1-.75*NB(t))),0,1));x*=VIG
    if t<.12:x*=t/.12
    for t0,c,g in((17.74,(.55,.95,.80),.85),(20.0,(.55,.95,.80),.85),(21.95,(.55,.95,.80),.85),(25.6,(.55,.95,.80),.75),(26.0,(1,.95,.85),.16),(23.1,(1,.9,.7),.08),(23.9,(1,.9,.7),.08),(24.7,(1,.9,.7),.09)):   # BGR-ish flashes on hits
        s=t-t0;e=g*(np.exp(-s*9) if s>=0 else np.exp(s*22)) 
        if e>.01:x=1-(1-x)*(1-np.array(c[::-1] if g<.5 else (.80,.95,.45),np.float32)*min(e,1))
    for t0,g,R,(px,pz) in((1.55,1.05,330,(-.002,1.705)),(28.35,.95,230,(-.002,1.705))):
        s=t-t0;e=g*(np.exp(-(s/.10)**2) if s<0 else np.exp(-s*(3.4 if t0<5 else 2.2)))
        if e>.02:cx,cy=proj(f,px,pz);x=star(x,cx,cy,e*(1+.08*np.sin(31*t)),R*(.55+.45*min(e,1)))
    for (bx_,by_),c,ab in zip(((-.12,.680),(-.10,.585),(-.075,.481),(0.0,.389)),(C3,C4,C5,C6),((5.0,10.6),(10.85,15.7),(16.2,17.5),(20.5,21.7))):
        g=ss(ab[0],ab[0]+.35,t)*(1-ss(ab[1]-.1,ab[1]+.2,t))*(.85+.15*np.sin(4.2*t))
        if g>.01:
            cx,cy=proj(f,bx_,by_-.0);u=H/np.exp(CP[f+30][0]);e=.40*np.exp(-(np.clip(np.abs(XX-cx)-.11*u,0,None)/(.07*u))**2-(np.clip(np.abs(YY-cy)-.02*u,0,None)/(.050*u))**2)*g;x=1-(1-x)*(1-e[...,None]*np.array(c[::-1],np.float32)/255*.75*(1-.72*NB(t)))
    lc,la=np.zeros((H,W,3),np.float32),np.zeros((H,W,1),np.float32);lay=(lc,la)
    for n,(a,b) in WIN.items():
        if not a-.03<=t<b+.28:continue
        t1,t2,sup,col=TT[n];q=(t-a)*30;o=1-ss(b,b+8/30,t);up=int(-22*(1-o));x*=1-SHT*(.66 if n!='4' else .60)*min(1,max(q,0)/8)*o
        cu=(1-ss(17.55,17.74,t) if n=='5' else 1-ss(21.75,21.95,t) if n=='6' else 0)*min(1,max(q,0)/8)*o
        if cu>.01:m_=SH2*cu;x=(x*(1-m_)+cv2.GaussianBlur(x,(0,0),16)*m_)*(1-.62*m_)
        if q>=0:
            line(lay,(65,316+up),t1,font('300Light',48),eo_((q+1)/12),o);w=line(lay,(62,400+up),t2,font(BD,80),eo_((q-2)/12),o,sup=sup or None)
            ln=int(eo_((q-6)/14)*w)
            if ln>3:
                g=np.zeros((H,W),np.float32);cv2.rectangle(g,(65,430+up),(65+ln,435+up),1,-1);c=np.array(col[::-1],np.float32)/255;x=1-(1-x)*(1-np.clip(cv2.GaussianBlur(g[380:480],(0,0),12)[...,None]*c*o,0,1).reshape(100,W,3)) if False else x
                s=slice(370,500);gb=cv2.GaussianBlur(g[s],(0,0),12)[...,None]*c*o;x[s]=1-(1-x[s])*(1-np.clip(gb,0,1));ga=(g*o)[...,None];x=x*(1-ga)+c*ga
        if n in LG:
            la_=ss(a+.25,a+.6,t)*o;L_=LG[n];m=len(L_);x*=1-(np.exp(-((YY-(1572-m*17))/(30+22*m))**2)*.62*la_)[...,None]
            for i,l in enumerate(L_):line(lay,(W/2,1572-(m-1-i)*35),l,font('500Medium',27),1,la_,anchor='ms')
    if t>=26.3:
        p=eo_((t-26.35)/.7);sc=(.90+.10*p)*430/logo.shape[1];l=cv2.resize(logo,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);h_,w_=l.shape[:2];x0,y0=(W-w_)//2+6,252+(227-h_)//2;a=l[...,3:]*ss(26.35,26.62,t)
        lx=(np.arange(w_)[None,:]+.5*np.arange(h_)[:,None])/w_;sw=np.exp(-((lx-(t-27.0)/.75*1.7)/.10)**2)[...,None]*.5;s=(slice(y0,y0+h_),slice(x0,x0+w_));x[s]=x[s]*(1-a)+np.clip(l[...,:3]+sw,0,1)*a
        x*=1-(np.exp(-((YY-1500)/150)**2)*.55*ss(26.4,26.9,t))[...,None]
        line(lay,(W/2,1470),'Detergente líquido 3000 ml',font('300Light',48),eo_((t-26.6)*30/14),1,anchor='ms');line(lay,(W/2,1568),'Tu estilo, en otro nivel',font(BD,80),eo_((t-26.95)*30/14),1,anchor='ms')
    x=x*(1-la)+lc;x+=np.random.default_rng(f).normal(0,.005,(H,W,1)).astype(np.float32);return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def job(a):
    d,f,sz=a;im=cv2.imread(f'{d}/{f:03d}.png');o=frame(f,im);return (o if sz==H else cv2.resize(o,(sz*9//16,sz),interpolation=cv2.INTER_AREA)).tobytes()
def encode(d,wav,dst,sz,crf):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{sz*9//16}x{sz}','-r','30','-i','-','-i',wav,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',str(crf),'-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000','-b:a','320k','-t','30','-movflags','+faststart',dst],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for b in P.imap(job,[(d,f,sz) for f in range(900)],chunksize=2):p.stdin.write(b)
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    if sys.argv[1]=='t':
        for f in map(int,sys.argv[2:]):cv2.imwrite(f'hq/c{f:03d}.png',frame(f,cv2.imread(f'hq/{f:03d}.png')))
    else:encode(*sys.argv[2:5],int(sys.argv[5]),float(sys.argv[6]))
