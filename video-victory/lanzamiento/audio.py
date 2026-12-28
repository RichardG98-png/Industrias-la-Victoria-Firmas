import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000;D=424/30;N=int(round(D*SR));t=np.arange(N)/SR;R=np.random.default_rng(3)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','v2/voz.mp3','-ar','48000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
voice=np.zeros(N);voice[:min(N,len(v))]=v[:N]
lp=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x);hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
hz=lambda m:440*2**((m-69)/12)
def add(bus,s,at,g=1,pan=0):
    i=int(round(at*SR));j0=max(0,-i);i=max(i,0);n=min(len(s)-j0,N-i)
    if n>0:
        th=(pan+1)*np.pi/4;bus[0,i:i+n]+=s[j0:j0+n]*g*np.cos(th)*1.414;bus[1,i:i+n]+=s[j0:j0+n]*g*np.sin(th)*1.414
B=.638;G0=-.04;HERO=10.42
def T(d):return np.arange(int(d*SR))/SR
# ---- music
pad,plk,bas,drm=[np.zeros((2,N)) for _ in range(4)]
secs=[(G0,2.55,[45,57,60,64,67,71]),(G0+4*B,2.55,[41,57,60,64,67,72]),(G0+8*B,2.55,[45,57,60,64,67,71]),(G0+12*B,HERO-(G0+12*B),[43,55,59,62,66,69]),(HERO,2.55,[36,55,60,64,67,74]),(HERO+4*B,1.3,[36,55,60,64,71,76])]
def saw(f,d,det):
    x=T(d);o=0
    for k in(-1,0,1):
        ph=(f*2**(k*det/1200)*x+R.random())%1;o=o+2*ph-1
    return o/3
for q,(s,d,ch) in enumerate(secs):
    dd=d+.9;x=T(dd);e=np.clip(x/.35,0,1)*np.clip((dd-x)/.9,0,1)
    for i,m in enumerate(ch[1:]):
        for sd in(-1,1):add(pad,lp(saw(hz(m),dd,9+sd*2),700+300*(q>=4)+120*i)*e,s-(.1 if q else 0),.10,sd*.7)
    # bass: soft rounded, syncopated
    hits=[0,1.5,2.5,3] if q<4 else [0,1.5,2,3.5]
    for h in hits:
        if h*B<d-.05 and not(q==0 and h<1):
            L=.55;y=T(L);f=hz(ch[0] if ch[0]>=40 else ch[0]+0);w=np.sin(2*np.pi*f*y)+.35*np.sin(4*np.pi*f*y)+.12*np.sin(6*np.pi*f*y)
            add(bas,np.tanh(w*1.1)*np.clip(y/.008,0,1)*np.exp(-y*4.2),s+h*B,.42)
    # plucked arpeggio, 16ths
    pat=[1,3,5,4,2,5,3,4,1,4,5,3,2,4,5,3]
    for k in range(int(d/(B/4)+.01)):
        if q==0 and k<6:continue
        if (k%8) in(5,):continue
        m=ch[pat[k%16]]+12;y=T(.7);f=hz(m)
        w=np.sin(2*np.pi*f*y+1.6*np.exp(-y*16)*np.sin(2*np.pi*f*2*y))*np.exp(-y*8.5)*np.clip(y/.003,0,1)
        for r_,g_ in((0,1),(1,.36),(2,.15)):add(plk,w,s+k*B/4+r_*B*.75,(.13 if k%4 else .18)*g_,(-.5 if (k+r_)%2 else .5))
# drums
def kick():y=T(.42);return np.sin(2*np.pi*(46*y+95*(1-np.exp(-y*38))/38))*np.exp(-y*8.5)*np.clip(y/.001,0,1)
def snap():
    y=T(.24);n=R.normal(size=len(y));return (bp(n,1300,4200)*(np.exp(-y*30)+.5*np.exp(-((y-.012)/.004)**2)))*.9
def hat(d=.05):y=T(d*3);return hp(R.normal(size=len(y)),7500)*np.exp(-y/d)
kt=[]
for s,d,q in((G0+4*B,8*B,0),(G0+12*B,HERO-G0-12*B-.05,1),(HERO,6*B-.35,2)):
    for b in np.arange(0,d/B-.01,.25):
        at=s+b*B;p=b%4
        if p in(0,2.5) or (p==2 and q!=0) :add(drm,kick(),at,.62);kt.append(at)
        if p in(1,3):add(drm,snap(),at,.20,.1)
        if b%.5==.5 or b%.5==0 and b%1!=0:add(drm,hat(.045),at+.008,.055,-.35)
        elif b%.25==0 and b%.5:add(drm,hat(.02),at+.014,.03,.35)
sc=np.ones(N)
for k in kt:
    z=t-k;sc=np.minimum(sc,np.where(z>=0,1-.55*np.exp(-z*7),1))
y=T(2.2);ir=np.stack([R.normal(size=len(y))*np.exp(-y*3.1) for _ in(0,1)]);ir=np.stack([lp(hp(c,250),6500) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
def rev(b,g):return b+g*np.stack([fftconvolve(b[i],ir[i])[:N] for i in(0,1)])
music=rev(pad,.35)*sc*.9+rev(plk,.45)*(.4+.6*sc)+bas*sc+rev(drm,.05)
music=np.stack([hp(c,32) for c in music]);fade=np.clip((D-t)/.45,0,1)**1.2*np.clip(t/.05,0,1);music*=fade
# ---- sfx
fx=np.zeros((2,N))
def whoosh(c,L,lo,hi,g,dirn):
    n=int(L*SR);x=np.linspace(0,1,n);z=R.normal(size=n);nb=14;out=np.zeros(n)
    ctr=np.exp(np.log(lo)+(np.log(hi)-np.log(lo))*np.sin(np.pi*np.clip(x*.95,0,1))**1.4)
    for f in np.geomspace(lo*.8,hi*1.2,nb):out+=bp(z,f*.86,min(f*1.16,22000),1)*np.exp(-(np.log2(ctr/f)/.55)**2)
    out/=np.abs(out).max();pk=.62;e=np.where(x<pk,(x/pk)**2.6,((1-x)/(1-pk))**1.8);s=out*e;p=np.linspace(-.8,.8,n)*dirn;i=int((c-L*pk)*SR)
    for ch,gg in((0,np.cos((p+1)*np.pi/4)),(1,np.sin((p+1)*np.pi/4))):
        a=max(0,-i);m=min(n-a,N-max(i,0));fx[ch,max(i,0):max(i,0)+m]+=(s*gg)[a:a+m]*g
for k,(c,g) in enumerate(((2.93,.30),(5.03,.24),(6.32,.24),(7.58,.24),(8.86,.24))):whoosh(c,.62,350,5200,g,1 if k%2 else -1)
whoosh(10.40,1.05,220,7500,.42,1)
def bloop(f,d=.09):y=T(d);return np.sin(2*np.pi*(f*y+f*2.6*y*y))*np.exp(-y*38)*np.clip(y/.002,0,1)
wet=np.zeros((2,N))
for at,f,p in((.32,900,-.4),(.62,1350,.5),(1.55,1050,.2),(1.78,1600,-.6),(2.35,820,.4),(3.6,1200,-.3),(4.35,950,.5),(11.95,1100,-.5),(12.55,1500,.4),(13.25,900,-.2),(13.55,1400,.3)):add(wet,bloop(f),at,.17,p)
def bell(m,L=1.5):
    y=T(L);f=hz(m);return sum(a*np.sin(2*np.pi*f*r*y)*np.exp(-y*k) for r,a,k in((1,1,4),(2.01,.45,6),(2.99,.25,9),(5.4,.12,14)))*np.clip(y/.002,0,1)
def shimmer(at,ns,g):
    for i,m in enumerate(ns):add(wet,bell(m),at+i*.045,g*(.75+.08*i),(-.6,.6,-.3,.3,0)[i%5])
shimmer(.93,(88,91,95,100,103),.045)
for at,ns in((5.14,(88,91,95,96)),(6.43,(88,93,95,100)),(7.68,(86,90,93,98)),(8.96,(90,93,98,102))):shimmer(at,ns,.050)
shimmer(10.5,(84,88,91,96,100),.05)
# splash + impact
y=T(1.9);n=R.normal(size=len(y));spl=(bp(n,500,2600)*np.exp(-y*3.6)+.8*hp(R.normal(size=len(y)),2800)*np.exp(-y*4.6))*np.clip(y/.02,0,1)*(1+.5*lp(R.normal(size=len(y)),18)/.03*.02)
add(wet,spl,10.42,.15,-.35);add(wet,spl[::1]*.9,10.45,.13,.4)
for _ in range(46):add(wet,bloop(R.uniform(600,2600),.06),10.5+R.exponential(.42),R.uniform(.02,.07),R.uniform(-.9,.9))
y=T(1.3);add(fx,np.sin(2*np.pi*(36*y+60*(1-np.exp(-y*14))/14))*np.exp(-y*3.4)*np.clip(y/.003,0,1),HERO,.42)
fx+=rev(wet,.5);fx*=np.clip((D-t)/.5,0,1)
# ---- duck under the voice; the voice itself is only placed, never processed
env=np.sqrt(sosfiltfilt(butter(1,12,fs=SR,output='sos'),voice**2).clip(0));act=(env>.02).astype(float)
a1,a2=np.exp(-1/(.03*SR/64)),np.exp(-1/(.28*SR/64));o=np.zeros(N//64+1);p=0
for i in range(len(o)):
    q=act[min(i*64,N-1)];p=q+(p-q)*(a1 if q>p else a2);o[i]=p
duck=np.interp(np.arange(N),np.arange(len(o))*64,o)
db=lambda x:10**(x/20)
def norm(b,target):  # target RMS dBFS
    return b*db(target)/np.sqrt((b**2).mean())
music=norm(music,-16.5)*db(-7.5*duck);fx=fx*db(-1.8)*db(-3.*duck)
MG=db(-3.2);mix=(voice[None]+music+fx)*MG
def wr(x,p):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',p],input=x.T.astype(np.float32).tobytes())
wr(mix,'fin/mix.wav');wr(music*MG,'fin/music.wav');wr(fx*MG,'fin/fx.wav');wr(np.stack([voice,voice])*MG,'fin/voz.wav')
print('peak dB',20*np.log10(np.abs(mix).max()),'at',np.abs(mix).max(0).argmax()/SR)
