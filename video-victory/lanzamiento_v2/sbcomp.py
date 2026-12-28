from comp import *
import textwrap
GOLD=(255,236,190)
def star(x,cx,cy,k,R=300):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=np.abs(xx-cx),np.abs(yy-cy)
    g=np.exp(-dx/R*3.2-(dy/(2.2+4.5*np.exp(-dx/60)))**2)+np.exp(-dy/R*2.6-(dx/(2.2+4.5*np.exp(-dy/60)))**2)+.9*np.exp(-np.hypot(dx,dy)/26)+.28*np.exp(-np.hypot(dx,dy)/150)
    return 1-(1-x)*(1-np.clip(g[...,None]*k*np.array((.88,.96,1.),np.float32),0,1))
def finish(im,title=None,legal=None,bloom=.7,shade=.6):
    x=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    sm=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA);mx=sm.max(2,keepdims=True);hl=sm*np.clip((mx-.72)/.28,0,1)
    x=1-(1-x)*(1-np.clip(cv2.resize(cv2.GaussianBlur(hl,(0,0),3)*.45+cv2.GaussianBlur(hl,(0,0),14)*.6,(W,H),interpolation=cv2.INTER_CUBIC)*bloom,0,1))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r2=((xx-W/2)/(W*.78))**2+((yy-H/2)/(H*.70))**2;x*=(1-.38*np.clip(r2,0,1.3)**1.5)[...,None]
    lc,la=np.zeros((H,W,3),np.float32),np.zeros((H,W,1),np.float32);lay=(lc,la)
    if title:
        t1,t2,sup,col=title;x*=1-(np.exp(-((yy-370)/125)**4-((xx-300)/560)**4)*shade)[...,None]
        line(lay,(65,316),t1,font('300Light',48),1,1);w=line(lay,(62,400),t2,font(BD,80),1,1,sup=sup or None);g=np.zeros((H,W),np.float32);cv2.rectangle(g,(65,430),(65+int(w),435),1,-1)
        c=np.array(col[::-1],np.float32)/255;x=1-(1-x)*(1-np.clip(cv2.GaussianBlur(g,(0,0),12)[...,None]*c,0,1));x=x*(1-g[...,None])+c*g[...,None]
    if legal:
        n=len(legal);x*=1-(np.exp(-((yy-(1572-n*17))/(34+20*n))**4)*.62)[...,None]
        for i,l in enumerate(legal):line(lay,(W/2,1572-(n-1-i)*35),l,font('500Medium',27),1,1,anchor='ms')
    return x,lay
def out(x,lay):lc,la=lay;return (np.clip(x*(1-la)+lc,0,1)*255+.5).astype(np.uint8)
C3,C4,C5,C6=(255,45,150),(255,176,32),(38,224,196),(120,205,255)
TT={'3':('Control de','Olores','*',C3),'4':('Protección','Color','**',C4),'5':('Poder','Antibacterial','***',C5),'6':('Poder enzimático','Triple acción','',C6)}
LG={'3':['*Fragancia con tecnología que neutraliza','el olor a ropa húmeda y sudor.'],'4':['**Contiene polímero que inhibe transferencia de','color de las prendas en el proceso de lavado.'],
'5':['***Testeado sobre S. aureus, E. coli, P. aeruginosa y S. choleraesuis.','Para efecto antibacterial: 20 mL por litro de agua,','remojo de 45 minutos.']}
if __name__=='__main__':
    for n in sys.argv[1:]:
        im=cv2.imread(f'sb/{n}.png');x,lay=finish(im,TT.get(n[0]),LG.get(n[0]))
        if n=='1b':x=star(x,.565*W,.235*H,1.0)
        if n=='7c':
            yy=np.arange(H,dtype=np.float32)[:,None,None];x*=1-np.exp(-((yy-1500)/120)**4)*.5
            sc=430/logo.shape[1];l=cv2.resize(logo,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);h_,w_=l.shape[:2];x0,y0=(W-w_)//2+6,252;a=l[...,3:];s=(slice(y0,y0+h_),slice(x0,x0+w_));x[s]=x[s]*(1-a)+l[...,:3]*a
            line(lay,(W/2,1470),'Detergente líquido 3000 ml',font('300Light',48),1,1,anchor='ms');line(lay,(W/2,1562),'Tu estilo, en otro nivel',font(BD,72),1,1,anchor='ms');x=star(x,.515*W,.262*H,.7,170)
        cv2.imwrite(f'sb/c_{n}.png',out(x,lay))
