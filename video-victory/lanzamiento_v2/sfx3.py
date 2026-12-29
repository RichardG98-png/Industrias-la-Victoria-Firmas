import sys;G0_=sys.argv[1];src=open('music2.py').read().split('def wr(')[0];exec(src)
fx,wet=np.zeros((2,N)),np.zeros((2,N))
def air(s,e,lo,hi,g,p0=0,p1=0,shape=lambda u:np.sin(np.pi*u)**1.3,wd=.6,trem=0):
    d=e-s;y=T(d);u=y/d;n=R.normal(size=len(y));o=np.zeros(len(y))
    for f in np.geomspace(lo*.7,min(hi*1.3,15000),14):o+=bp(n,f*.86,f*1.16,1)*np.exp(-(np.log2(lo*(hi/lo)**u/f)/wd)**2)
    o=o/np.abs(o).max()*shape(u)*(1-trem*.5*(1+np.sin(2*np.pi*3.1*y)));p=p0+(p1-p0)*u if not trem else .75*np.sin(2*np.pi*.95*y);i=int(s*SR);m=min(len(o),N-i)
    fx[0,i:i+m]+=(o*np.cos((p+1)*np.pi/4))[:m]*g*1.4;fx[1,i:i+m]+=(o*np.sin((p+1)*np.pi/4))[:m]*g*1.4
hit=lambda u:np.where(u<.62,(u/.62)**2.6,((1-u)/.38)**1.7)
def bloop(f,d=.09):y=T(d);return np.sin(2*np.pi*(f*y+f*2.6*y*y))*np.exp(-y*36)*np.clip(y/.002,0,1)
def bell(m,L=1.5):y=T(L);f=hz(m);return sum(a*np.sin(2*np.pi*f*r*y)*np.exp(-y*k) for r,a,k in((1,1,4),(2.01,.45,6),(2.99,.25,9),(5.4,.12,14)))*np.clip(y/.002,0,1)
def shimmer(at,ns,g,st=.045):
    for i,m in enumerate(ns):add(wet,bell(m),at+i*st,g,(-.6,.6,-.3,.3,0)[i%5])
def thump(at,f,g):y=T(.6);add(fx,np.sin(2*np.pi*(f*y+f*1.5*(1-np.exp(-y*30))/30))*np.exp(-y*8)*np.clip(y/.002,0,1),at,g)
# 1-2
air(.35,1.75,300,7000,.20,-.6,.3,lambda u:u**2.4*np.clip((1-u)*9,0,1));shimmer(1.55,(88,95,100,103),.060);air(2.3,3.25,250,2600,.22,.5,-.5,hit)
for a,f,p in((1.9,900,-.4),(2.2,1300,.5),(2.75,650,.1),(4.85,1000,.4)):add(wet,bloop(f),a,.20,p)
for k,m in enumerate((81,84,88,93)):add(wet,bell(m),3.60+.2*k,.10,-.5+.33*k)
air(4.75,5.35,400,4500,.20,-.5,.5,hit)
# 3 air: rising, circling; mist turning into light
air(6.3,10.7,350,3000,.26,trem=.45,wd=.9)
for i in range(44):add(wet,bell(R.choice([93,95,96,100,103,105]),.5),R.uniform(7.4,10.6),R.uniform(.010,.030),R.uniform(-.9,.9))
shimmer(10.05,(88,93,96,100,105),.045)
# 4 cloth: flaps + friction; shield tones
def flap(s,g,p):
    y=T(.34);e=np.sin(np.pi*np.clip(y/.34,0,1))**2*(.6+.4*np.sin(2*np.pi*23*y));add(fx,bp(R.normal(size=len(y)),260,2600,1)*e,s,g,p)
for i,s in enumerate(np.arange(10.95,15.6,.31)):flap(s+R.uniform(-.05,.05),.17 if s<12.2 else .085,.8*(-1)**i)
for i in range(26):add(wet,bloop(R.uniform(350,800),.07),R.uniform(12.1,13.8),R.uniform(.05,.11),R.uniform(-.8,.8))
for k in range(3):air(13.6+.35*k,14.85+.35*k,600+200*k,5200,.10,-.6+.5*k,.1+.4*k);shimmer(13.7+.35*k,(79+3*k,86+3*k,91+3*k),.055,.07)
air(15.55,16.55,220,1800,.36,.9,-.9,hit)
for s in(15.7,15.9,16.12):flap(s,.24,.5-1*(s-15.7))
# 5 zoom, energy pulse
air(17.05,17.95,200,8000,.26,0,0,lambda u:np.where(u<.77,(u/.77)**3,((1-u)/.23)**2));thump(17.74,42,.45)
y=T(1.9);pl=np.sin(2*np.pi*(70*y+60*y*y))*np.sin(np.pi*np.clip(y/1.9,0,1))**1.5*(1+.6*np.sin(2*np.pi*9*y));add(fx,lp(np.tanh(2*pl),900),18.5,.17);air(18.45,20.05,500,5000,.17,-.3,.3);thump(18.58,50,.42)
for i in range(30):add(wet,bloop(R.uniform(1200,3200),.05),R.uniform(18.9,19.9),R.uniform(.03,.08),R.uniform(-.8,.8))
shimmer(19.8,(86,93,98,102),.045);air(19.55,20.5,300,6500,.24,.3,-.3,hit)
# 6 three soft impacts, fizz
air(20.95,22.15,200,8000,.26,0,0,lambda u:np.where(u<.83,(u/.83)**3,((1-u)/.17)**2));thump(21.95,42,.45);shimmer(21.25,(84,88,91),.045,.08)
for i,s in enumerate((22.0,22.25,22.6,23.35,24.1)):flap(s,.06,(-.4,.4)[i%2])
for k in range(3):air(22.0+.12*k,22.85+.12*k,900,3800,.07,-.5+.5*k,.5-.5*k)
for k,(s,f) in enumerate(((23.1,55),(23.9,62),(24.7,73))):thump(s,f,.55);air(s-.02,s+.5,3500,700,.15,0,0,lambda u:np.exp(-u*5)*np.clip(u*60,0,1));shimmer(s+.02,(81+5*k,88+5*k),.055)
for i in range(120):s=24.75+2.1*R.random()**.8;add(wet,bloop(R.uniform(500,2400),.07),s,R.uniform(.02,.085),R.uniform(-.95,.95))
# 7 water
air(25.2,26.1,220,6500,.32,-.4,.4,hit)
y=T(2.2);sp=(bp(R.normal(size=len(y)),450,2500)*np.exp(-y*3.2)+.8*hp(R.normal(size=len(y)),2800)*np.exp(-y*4.2))*np.clip(y/.03,0,1);add(wet,sp,25.85,.17,-.4);add(wet,sp*.9,25.90,.15,.45)
for a,f,p in((27.3,1000,-.5),(27.9,1400,.4),(28.9,850,-.2),(29.3,1300,.3)):add(wet,bloop(f),a,.15,p)
shimmer(28.35,(84,91,96,100,103),.055)
FX=(fx+rev(wet,.4))*np.clip((D-t)/.4,0,1)*db(-1.5)*db(-2.5*duck)
mix=voice[None]+mus*db(-5.5*duck)+FX
def wr(x,p):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',p],input=x.T.astype(np.float32).tobytes())
def lufs(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1];return [float(re.search(k+r':\s+(-?[\d.]+)',o).group(1)) for k in('I','Peak')]
import re
wr(mix*db(-6),'fin/v3.wav');I,_=lufs('fin/v3.wav');g=-6+(-14-I);wr(mix*db(g),'fin/v3.wav');print('mix',lufs('fin/v3.wav'),'gain',g);wr(FX*db(g),'fin/v3fx.wav');print('fx',lufs('fin/v3fx.wav'))
