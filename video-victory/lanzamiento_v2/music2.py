src=open('audio.py').read().split('# ---- music')[0].replace('424/30','900/30').replace('voz.mp3','voz2.mp3');exec(src)
B=60/113.2;PH=.37;bt=lambda n:PH+n*B
cuts=[-1,5,9,20,30,38,48,58]
def T(d):return np.arange(int(d*SR))/SR
def saw(f,d,det=10,v=5):
    x=T(d);return sum(2*((f*2**(k*det/1200)*x+R.random())%1)-1 for k in np.linspace(-1,1,v))/v
bus={k:np.zeros((2,N)) for k in('pad','stab','arp','bass','kick','top','lead','fx')}
Am,F_,C_,G_,Dm,Em=[57,60,64,67,71],[53,60,64,67,69],[55,60,64,67,74],[55,59,62,69,71],[53,57,62,64,69],[52,59,62,67,71]
RT={id(Am):33,id(F_):29,id(C_):36,id(G_):31,id(Dm):38,id(Em):28}
def pad(ch,s,d,g,cut):
    e=np.clip(T(d+.4)/.12,0,1)*np.clip((d+.4-T(d+.4))/.4,0,1)
    for m in ch:
        for p in(-.8,.8):add(bus['pad'],lp(saw(hz(m),d+.4,12),cut)*e,s,g,p)
def stab(ch,s,g,cut=3200,L=.30):
    y=T(L)
    for m in ch:
        for p in(-.6,.6):
            w=saw(hz(m+12),L,14);add(bus['stab'],(lp(w,cut)*np.exp(-y*9)+.35*hp(w,1800)*np.exp(-y*30))*np.clip(y/.003,0,1),s,g,p)
def bass(m,s,L,g):
    y=T(L);f=hz(m+12 if m<33 else m);w=np.sin(2*np.pi*f*y)+.55*lp(saw(f,L,6,3),520)+.2*np.sin(4*np.pi*f*y);add(bus['bass'],np.tanh(1.5*w)*np.clip(y/.004,0,1)*np.clip((L-y)/.03,0,1)*np.exp(-y*1.8),s,g)
KT=[]
def kick(s,g=.8):
    y=T(.32);add(bus['kick'],(np.sin(2*np.pi*(48*y+130*(1-np.exp(-y*45))/45))*np.exp(-y*10)+.12*hp(R.normal(size=len(y)),2500)*np.exp(-y*350)),s,g);KT.append(s)
def clap(s,g=.3):
    y=T(.26);n=bp(R.normal(size=len(y)),1000,5200);e=sum(np.where(y>=o,np.exp(-(y-o)*90),0) for o in(0,.011,.022))*.6+np.where(y>.025,np.exp(-(y-.025)*20),0);add(bus['top'],n*e,s,g,.05)
def hat(s,g,L=.03,p=.3):y=T(L*4);add(bus['top'],hp(R.normal(size=len(y)),8200)*np.exp(-y/L),s,g,p)
def arp(m,s,g,p):
    y=T(.45);f=hz(m);w=np.sin(2*np.pi*f*y+2.2*np.exp(-y*14)*np.sin(4*np.pi*f*y))*np.exp(-y*9)*np.clip(y/.002,0,1)
    for r_,q in((0,1),(1,.38),(2,.16)):add(bus['arp'],w,s+r_*B*.75,g*q,p*(-1)**r_)
def riser(s,e,g):
    d=e-s;y=T(d);u=y/d;n=R.normal(size=len(y));o=np.zeros(len(y))
    for f in np.geomspace(400,9000,12):o+=bp(n,f*.8,f*1.2,1)*np.exp(-(np.log2(400*22**u/f)/.6)**2)
    add(bus['fx'],o/np.abs(o).max()*u**2.2,s,g)
def crash(s,g):y=T(1.6);add(bus['fx'],hp(R.normal(size=len(y)),4500)*np.exp(-y*3.2),s,g,-.2);add(bus['fx'],hp(R.normal(size=len(y)),5200)*np.exp(-y*3.4),s,g,.3)
def boom(s,g):y=T(1.1);add(bus['fx'],np.sin(2*np.pi*(38*y+70*(1-np.exp(-y*16))/16))*np.exp(-y*4),s,g)
def groove(b0,b1,prog,lvl,dens=1,cut=3200):
    n=b1-b0
    for i in range(int(n*4)):
        q=i/4;b=b0+q;s=bt(b);ch=prog[int(q//4)%len(prog)];r=RT[id(ch)];last=q>=n-1
        if q%1==0 and not(last and n%4):kick(s,.78*lvl)
        if q%2==1:clap(s,.30*lvl)
        if q%1==.5:hat(s+.004,.16*lvl,.06,.25)
        elif dens>.6:hat(s+(.012 if i%2 else 0),(.05 if i%2 else .07)*lvl,.018,-.35)
        if i%16 in(0,3,6,8,11,14):bass(r+(12 if i%16 in(6,14) else 0),s,B*.23*(2 if i%16 in(0,8) else 1.2),.34*lvl)
        if i%16 in(0,3,6,10,13):stab(ch,s,.062*lvl,cut)
        if dens>.8:
            nt=[0,2,4,1,3,4,2,3][i%8];arp(ch[nt]+24-(12 if i%3==0 else 0),s,.055*lvl*(1.25 if i%4==0 else .8),.55*(-1)**i)
        if last and i%1==0 and n%4:clap(s,.10+.05*(i%4))
    for k in range(int(np.ceil(n/4))):pad(prog[k%len(prog)],bt(b0+4*k),min(4,n-4*k)*B,.035*lvl,1300)
# 1 intro: filtered pulse rising from black
for i in range(-1,20):
    s=PH+i*B/4;u=(i+1)/21
    if s>=0:stab(Am,s,.018+.05*u,500+3000*u**2,.2);bass(33,s,B*.2,.12+.16*u) if i%2==0 else 0;hat(s,.02+.07*u,.02)
pad(Am,0,bt(5),.03,900);riser(.4,bt(5),.20)
for b in(1,2,3,4):kick(bt(b),.45)
# 2 light groove, one ping per icon (every 6 frames)
crash(bt(5),.07);groove(5,9,[F_],.72,.7,2200);riser(bt(7),bt(9),.17)
# 3-4 full drops
crash(bt(9),.14);boom(bt(9),.5);groove(9,20,[Am,F_,G_],1,1);riser(bt(18),bt(20),.16)
crash(bt(20),.13);boom(bt(20),.4);groove(20,30,[C_,G_,Dm],1.02,1,3800)
# 5 macro breakdown: heartbeat + pulses, still moving
y=T(.8);add(bus['fx'],lp(R.normal(size=len(y)),900)*np.exp(-y*4),bt(30),.25);boom(bt(30),.6)
for i in range(32):
    s=bt(30+i/4);ch=Am if i<16 else F_
    if i%8 in(0,3):kick(s,.62)
    if i%2==0:arp(ch[(i//2)%5]+24,s,.075,.6*(-1)**(i//2))
    bass(RT[id(ch)],s,B*.2,.17*(1 if i%4 else 1.5));hat(s,.03+.0015*i,.02,-.3)
    if i>=16 and i%8==4:clap(s,.2)
pad(Am,bt(30),4*B,.05,1000);pad(F_,bt(34),4*B,.055,1500);riser(bt(35),bt(38),.17)
# 6 drive + snare build
crash(bt(38),.12);boom(bt(38),.4);groove(38,48,[Am,F_,G_],.98,1,3600)
for i in range(16):clap(bt(46)+i*B/8,.05+.012*i)
riser(bt(44),bt(48),.24)
# 7 hero drop, then a clean ending chord under the 1.5 s hold
crash(bt(48),.18);boom(bt(48),.75);groove(48,53,[C_,G_],1.12,1,5200);e0=bt(53)
kick(e0,.85);boom(e0,.6);crash(e0,.14);y=T(1.5)
for m in[36,48,55,60,64,67,74,79]:
    for p in(-.6,.6):add(bus['stab'],lp(saw(hz(m),1.5,12),2600)*np.exp(-y*1.9)*np.clip(y/.004,0,1),e0,.05,p)
for i,m in enumerate((84,88,91,96,98)):arp(m,e0+i*B/4,.07,.5*(-1)**i)
sc=np.ones(N)
for k in KT:z=t-k;sc=np.minimum(sc,np.where((z>=0)&(z<.5),1-.72*np.exp(-np.clip(z,0,9)*9.5),1))
y=T(1.5);ir=np.stack([lp(hp(R.normal(size=len(y))*np.exp(-y*4.6),300),7000) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
rev=lambda b,g:b+g*np.stack([fftconvolve(b[i],ir[i])[:N] for i in(0,1)])
M_=rev(bus['pad'],.4)*sc*1.1+rev(bus['stab'],.28)*(.25+.75*sc)+rev(bus['arp'],.4)*(.4+.6*sc)+bus['bass']*sc*.85+bus['kick']*.85+rev(bus['top'],.08)+rev(bus['fx'],.2)
M_=np.stack([hp(c,34) for c in M_])*np.clip((D-t)/.35,0,1)*np.clip(t/.03,0,1);M_/=np.sqrt((M_**2).mean());M_=np.tanh(M_*.33)/.33
env=np.sqrt(sosfiltfilt(butter(1,12,fs=SR,output='sos'),voice**2).clip(0));o=np.zeros(N//64+1);p=0;a1,a2=np.exp(-64/(.03*SR)),np.exp(-64/(.22*SR))
for i in range(len(o)):q=float(env[min(i*64,N-1)]>.02);p=q+(p-q)*(a1 if q>p else a2);o[i]=p
duck=np.interp(np.arange(N),np.arange(len(o))*64,o);db=lambda x:10**(x/20)
mus=M_*db(-15.5);mix=voice[None]+mus*db(-5.5*duck)
def wr(x,p):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',p],input=x.T.astype(np.float32).tobytes())
G=db(float(__import__('sys').argv[1]));wr(mix*G,'fin/demo_mix.wav');wr(mus*G,'fin/demo_mus.wav')
