import sys;sys.path.insert(0,'.');from scene2 import *
MATS={m.name:m for m in bpy.data.materials}
for m in bpy.data.materials:m.node_tree.animation_data_clear()
for o in list(bpy.data.objects):
    if o.name.startswith('dr'):o.hide_render=True
for l in L:l.animation_data_clear()
cam.animation_data_clear();cd.animation_data_clear()
T3=1/2.2
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple((x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
e=ramp.color_ramp.elements
for q,c in zip(sorted(e,key=lambda q:q.position),(lin('#020A1C'),lin('#04122E'),lin('#0D3F86'),lin('#1F6FD0'))):q.color=c
EN=[150,130,170,70]
MAG,AMB,TUR,CEL=(1,.03,.35,1),(1,.42,.02,1),(.02,.85,.70,1),(.15,.60,1,1)
extra=[]
def newmat(n):
    m,t,o=mat(n);return m,t,o
def obj(co,fc,uvs,mt,n='x'):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,c)) for c in co],[],[tuple(map(int,f)) for f in fc])
    if uvs is not None:
        u=me.uv_layers.new();li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);u.data.foreach_set('uv',np.asarray(uvs,np.float32)[li].ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(mt);o=link(bpy.data.objects.new(n,me));extra.append(o);return o
def grid(P):
    ny_,nx_=P.shape[:2];i=np.arange(ny_*nx_).reshape(ny_,nx_)
    f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);v,u=np.mgrid[0:1:ny_*1j,0:1:nx_*1j];return P.reshape(-1,3),f,np.stack([u,v],-1).reshape(-1,2)
def ball(x,y,z,r,mt):
    o=link(bpy.data.objects.new('sp',ico4));o.location=(x,y,z);o.scale=(r,)*3;o.material_slots[0].link='OBJECT';o.material_slots[0].material=mt;extra.append(o);return o
ico4=ico(4);ico4.materials.append(None)
def glow(col,k,name='g'):
    m,t,o=newmat(name);e=N(t,'ShaderNodeEmission');e.inputs[0].default_value=col;e.inputs[1].default_value=k;t.links.new(e.outputs[0],o.inputs[0]);return m
def uvsep(t):
    a=N(t,'ShaderNodeUVMap');b=N(t,'ShaderNodeSeparateXYZ');t.links.new(a.outputs[0],b.inputs[0]);return a.outputs[0],b.outputs[0],b.outputs[1]
def noise(t,vec,sx,sy,det=5,off=0,dist=.6):
    m=N(t,'ShaderNodeMapping');m.inputs['Scale'].default_value=(sx,sy,1);m.inputs['Location'].default_value=(off,off*.7,0);t.links.new(vec,m.inputs[0])
    n=N(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=det;n.inputs['Distortion'].default_value=dist;t.links.new(m.outputs[0],n.inputs['Vector']);return n.outputs[0]
def clampm(t,x):n=N(t,'ShaderNodeClamp');t.links.new(x,n.inputs[0]);return n.outputs[0]
def helix(z0,z1,turns,ph,rx,ry,w,n=360,nv=14,tilt=0,wob=0):
    u=np.linspace(0,1,n);a=ph+2*np.pi*turns*u;v=np.linspace(-.5,.5,nv)[:,None]
    rr=1+wob*np.sin(5*a+ph*3);x=rx*rr*np.cos(a);y=ry*rr*np.sin(a);z=z0+(z1-z0)*u+wob*.2*np.sin(3*a)
    return np.stack([x+v*tilt*np.cos(a)*w,y+v*tilt*np.sin(a)*w,z+v*w],-1)
def soft(name,col,k,edge=False,off=0,dens=1.):
    m,t,o=newmat(name);uv,u,v=uvsep(t)
    ev=M(t,'SINE',M(t,'MULTIPLY',v,math.pi));eu=clampm(t,M(t,'MULTIPLY',M(t,'SINE',M(t,'MULTIPLY',u,math.pi)),2.6))
    n=noise(t,uv,9,1.3,7,off,1.2)
    if edge:
        b=M(t,'POWER',M(t,'ABSOLUTE',M(t,'SUBTRACT',M(t,'MULTIPLY',v,2.),1.)),7.);st=noise(t,uv,5,16,4,off,.3)
        a=clampm(t,M(t,'MULTIPLY',M(t,'ADD',M(t,'MULTIPLY',b,1.0),M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',st,.47),3.)),.35)),eu))
    else:a=clampm(t,M(t,'MULTIPLY',M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',n,.46),3.6)),M(t,'POWER',ev,1.5)),M(t,'MULTIPLY',eu,dens)));fw=N(t,'ShaderNodeLayerWeight');fw.inputs[0].default_value=.5;a=M(t,'MULTIPLY',a,clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',1.,fw.outputs[1]),1.8)))
    e=N(t,'ShaderNodeEmission');e.inputs[0].default_value=col;e.inputs[1].default_value=k;tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader')
    t.links.new(a,mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
BI=[(319,1206,38),(320,1301,39),(353,1405,42),(424,1497,46)]
def ipos(i):cx,cy,R=BI[i];return (cx-585)/1000,(1886-cy)/1000-.012
def pop(i,s=1.10):   # active icon lifted to 110 %, pixels taken from the official art
    cx,cy,R=BI[i];x0,z0=ipos(i);a=np.linspace(0,2*np.pi,97)[:-1];R_=R+.5
    co=[(x0,-.128,z0)]+[(x0+s*R_/1000*np.cos(q),-.128,z0+s*R_/1000*np.sin(q)) for q in a]
    uv=[(cx/1194,1-cy/2000)]+[((cx+R_*np.cos(q))/1194,1-(cy-R_*np.sin(q))/2000) for q in a]
    m,t,o=newmat('pop');x=N(t,'ShaderNodeTexImage');x.image=tex.image;x.interpolation='Cubic';e=N(t,'ShaderNodeEmission');t.links.new(x.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    obj(co,[(0,1+j,1+(j+1)%96) for j in range(96)],uv,m)
def base(vh,tx,tz,cz=None,cx=0,lv=1,dim=1,foc=(),bg=.6,rim_=.05,sw=(-9,.4),li=1,f=30,bub=.8,fst=2.4):
    for o in extra:bpy.data.objects.remove(o)
    extra.clear();S.frame_set(f);RS.bit_generator.state=RS0;bot.hide_render=False;wat.hide_render=False;bd.hide_render=False
    cz=tz if cz is None else cz;D=vh*cd.lens/36+.09;cam.location=(cx,-D,cz);cam.rotation_euler=(math.pi/2,0,0);cd.shift_x=(tx-cx)/vh;cd.shift_y=(tz-cz)/vh;cd.dof.focus_distance=D-.09;cd.dof.aperture_fstop=fst
    lvl.outputs[0].default_value=lv;dimv.outputs[0].default_value=dim
    for i,q in enumerate(ks):q.default_value=1 if i in foc else 0
    rk.outputs[0].default_value=rim_;pos.outputs[0].default_value=sw[0];gk.outputs[0].default_value=sw[1];be.inputs[1].default_value=bg;hz.outputs[0].default_value=tz*1.15+.55;bl.outputs[0].default_value=bub
    for l,p in zip(L,EN):l.energy=p*li
    wm.vertices.foreach_set('co',np.stack([X,Y,water(f if f>300 else 100)],-1).astype(np.float32).ravel());wm.update();splash(f)
    for o in bpy.data.objects:
        if o.name.startswith('bub'):o.hide_render=False
        if o.name.startswith('dr'):o.hide_render=f<313
def shoot(n,pct=60,spp=32):
    C.samples=spp;S.render.resolution_percentage=pct;S.render.use_motion_blur=False;S.render.filepath=f'{W}/../sb/{n}.png';t0=time.time();bpy.ops.render.render(write_still=True);print('FRAME',n,round(time.time()-t0,1),flush=True)
RS=np.random.default_rng(4);RS0=RS.bit_generator.state
# ---------- cloth
def clothmat(col,front=.5,dull=False,shield=True):
    m,t,o=newmat('cloth');uv,u,v=uvsep(t);p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.62;p.inputs['Sheen Weight'].default_value=.10;p.inputs['Sheen Roughness'].default_value=.4
    g=N(t,'ShaderNodeHueSaturation');g.inputs['Color'].default_value=col;edge=M(t,'SUBTRACT',u,front);w=clampm(t,M(t,'ADD',M(t,'MULTIPLY',edge,-14.),.5))
    t.links.new(M(t,'ADD',.66,M(t,'MULTIPLY',w,.40)),g.inputs['Saturation']);t.links.new(M(t,'ADD',.34,M(t,'MULTIPLY',w,.76)),g.inputs['Value']);t.links.new(g.outputs[0],p.inputs['Base Color'])
    wv=M(t,'MULTIPLY',M(t,'SINE',M(t,'MULTIPLY',u,1500.)),M(t,'SINE',M(t,'MULTIPLY',v,420.)));b=N(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.002;t.links.new(wv,b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    p.inputs['Emission Color'].default_value=(1,.40,.03,1)
    if shield:
        z=M(t,'DIVIDE',edge,.012);t.links.new(M(t,'MULTIPLY',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'MULTIPLY',z,z),-1.)),2.4),p.inputs['Emission Strength'])
    t.links.new(p.outputs[0],o.inputs[0]);return m
def band(z,h,a0,a1,rx,ry,ph,rise,mt):
    n,nv=420,60;u=np.linspace(0,1,n)[None];v=np.linspace(-.5,.5,nv)[:,None];a=a0+(a1-a0)*u
    w=.085*np.sin(10*u+ph+1.8*v)+.045*np.sin(23*u-ph+3.4*v)+.022*np.sin(47*u+6*v+ph)
    tp=np.sin(np.pi*np.clip(u,.0,1))**.35;r=1+w*(.6+.8*np.abs(v))
    P=np.stack([rx*r*np.cos(a),ry*r*np.sin(a),z+rise*u+v*h*(.55+.45*tp)+.075*np.sin(6*u+ph)+.02*np.sin(17*u+ph)+.5*w*v],-1);obj(*grid(P),mt,'cl')
# ---------- woven fibres (macro)
def threads(ring=None,fade=1):
    m,t,o=newmat('fib');g_=N(t,'ShaderNodeNewGeometry');s=N(t,'ShaderNodeSeparateXYZ');t.links.new(g_.outputs['Position'],s.inputs[0]);uv,u,v=uvsep(t)
    p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.16,.30,.58,1);p.inputs['Roughness'].default_value=.55;p.inputs['Sheen Weight'].default_value=.8;p.inputs['Subsurface Weight'].default_value=0
    tw=M(t,'SINE',M(t,'ADD',M(t,'MULTIPLY',u,420.),M(t,'MULTIPLY',v,12*math.pi)));fine=noise(t,uv,60,30,4)
    b=N(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.75;b.inputs['Distance'].default_value=.012;t.links.new(M(t,'ADD',tw,M(t,'MULTIPLY',fine,1.4)),b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    p.inputs['Emission Color'].default_value=(.02,.85,.68,1)
    if ring:
        r=M(t,'SQRT',M(t,'ADD',M(t,'POWER',M(t,'ABSOLUTE',s.outputs[0]),2.),M(t,'POWER',M(t,'ABSOLUTE',s.outputs[1]),2.)));z=M(t,'SUBTRACT',r,ring)
        k=M(t,'ADD',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'POWER',M(t,'ABSOLUTE',M(t,'DIVIDE',z,.055)),2.),-1.)),M(t,'MULTIPLY',M(t,'MULTIPLY',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'ABSOLUTE',z),-2.6)),M(t,'LESS_THAN',z,0.)),.28));t.links.new(M(t,'MULTIPLY',k,.75),p.inputs['Emission Strength'])
    t.links.new(p.outputs[0],o.inputs[0]);sp,R=.30,.125
    for ax in(0,1):
        for i in range(-9,10):
            n=360;s_=np.linspace(-2.9,2.9,n);h=.072*np.cos(np.pi*s_/sp)*(1 if (i%2==0) else -1)*(1 if ax==0 else -1);an=np.linspace(0,2*np.pi,19)[:,None]
            wob=.012*np.sin(2.3*s_+i*1.7);c=i*sp+wob
            A,B_=c+R*np.cos(an),h+R*.82*np.sin(an);P=np.stack([np.broadcast_to(s_,A.shape),A,B_] if ax==0 else [A,np.broadcast_to(s_,A.shape),B_],-1);obj(*grid(P),m,'th')
def germ(x,y,z,r,col,al=1):
    m,t,o=newmat('germ');p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=.35;p.inputs['Subsurface Weight'].default_value=.0;p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=.12;p.inputs['Alpha'].default_value=al;t.links.new(p.outputs[0],o.inputs[0])
    ball(x,y,z,r,m)
    for i in range(26):
        ph=math.acos(1-2*(i+.5)/26);th=i*2.39996;d=(math.sin(ph)*math.cos(th),math.sin(ph)*math.sin(th),math.cos(ph));ball(x+d[0]*r*1.16,y+d[1]*r*1.16,z+d[2]*r*1.16,r*.17,m)
def macrocam(h,ty,fst=1.4):
    bot.hide_render=True;wat.hide_render=True
    for o in bpy.data.objects:
        if o.name.startswith('bub'):o.hide_render=True
    loc=Vector((.25,ty-2.3,h));cam.location=loc;tg=Vector((0,ty,0));cam.rotation_euler=(tg-loc).to_track_quat('-Z','Y').to_euler();cd.shift_x=cd.shift_y=0;cd.dof.focus_distance=(tg-loc).length;cd.dof.aperture_fstop=fst*.35
# ---------- stained cloth
def stain(cut=0,sz=1.,z0=.02):
    m,t,o=newmat('lino');uv,u,v=uvsep(t);p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.75;p.inputs['Sheen Weight'].default_value=.4
    dx=M(t,'MULTIPLY',M(t,'SUBTRACT',u,.5),2.1);dy=M(t,'MULTIPLY',M(t,'SUBTRACT',v,.45),1.35);r=M(t,'SQRT',M(t,'ADD',M(t,'POWER',M(t,'ABSOLUTE',dx),2.),M(t,'POWER',M(t,'ABSOLUTE',dy),2.)))
    n=noise(t,uv,7,4.5,6,3,.2);n2=noise(t,uv,26,17,3,8,0);sh=M(t,'SUBTRACT',.30,M(t,'ADD',r,M(t,'MULTIPLY',M(t,'SUBTRACT',n,.5),.42)))
    if cut:sh=M(t,'SUBTRACT',sh,M(t,'MULTIPLY',M(t,'GREATER_THAN',n2,.5),cut))
    a=clampm(t,M(t,'MULTIPLY',sh,16.));mx=N(t,'ShaderNodeMix',data_type='RGBA');mx.inputs[6].default_value=(.62,.68,.74,1);mx.inputs[7].default_value=(.16,.045,.010,1);t.links.new(M(t,'MULTIPLY',a,.93),mx.inputs[0]);t.links.new(mx.outputs[2],p.inputs['Base Color'])
    wv=M(t,'MULTIPLY',M(t,'SINE',M(t,'MULTIPLY',u,900.)),M(t,'SINE',M(t,'MULTIPLY',v,560.)));b=N(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.3;b.inputs['Distance'].default_value=.003;t.links.new(wv,b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal']);t.links.new(p.outputs[0],o.inputs[0])
    V,U=np.mgrid[0:1:150j,0:1:260j];x=(U-.5)*1.9*sz;y=-.95+V*.50;z=z0-.07+V*.36+.022*np.sin(7*U+3*V)+.012*np.sin(17*U-5*V)+.03*np.exp(-((U-.5)/.5)**2)-.10*np.clip(np.abs(U-.5)*2-.75,0,1)
    obj(*grid(np.stack([x,y,z],-1)),m,'lino')
def orb(x,y,z,r,tr=None):
    ball(x,y,z,r,glow((.75,.93,1,1),5));
    if tr is not None:
        P=np.array(tr);n=len(P);w=np.linspace(0,1,n)**1.4*r*.9;V=np.linspace(-1,1,6)[:,None];Q=P[None]+np.stack([np.zeros((6,n)),np.zeros((6,n)),V*w],-1);obj(*grid(Q),soft('tr',(.25,.7,1,1),2.2,dens=1.6),'tr')
def bigb(x,y,z,r):
    o=link(bpy.data.objects.new('xb',bm));o.location=(x,y,z);o.scale=(r,)*3;extra.append(o)
DM=.4**2.2
def P(n):
    if n=='1a':base(2.35,0,.92,lv=.004,rim_=.95,bg=.05,li=.15,bub=.35)
    if n=='1b':base(1.05,-.07,1.42,lv=.9,rim_=.10,sw=(1.72,.8),bg=.42)
    if n=='1c':base(1.35,-.03,1.22,bg=.45);bigb(.02,-1.55,1.13,.165);bigb(-.22,-1.2,1.52,.05);bigb(.25,-1.0,.86,.035)
    if n=='2a':base(1.35,-.07,1.02,bg=.42,sw=(1.05,.75))
    if n=='2b':base(1.02,-.10,.62,foc=(0,1,2,3),dim=.33,bg=.2)
    if n in('3a','3b'):
        base(2.6,-.01,1.10,cz=.9,dim=DM,foc=(0,),bg=.22,bub=.4,li=.5);pop(0)
        for i in range(9):obj(*grid(helix(-.05+.06*i,.75+.14*i,.75+.1*(i%3),i*1.37,.50+.03*(i%4),.36,.26+.05*(i%3),wob=.09)),soft('mist',(.27,.31,.25,1),.42,off=i*3.1,dens=.62))
        if n=='3b':obj(*grid(helix(.12,1.72,2.35,-2.2,.54,.36,.115,wob=.02)),soft('spi',(1,.05,.42,1),1.7,edge=True))
    if n=='3c':
        base(2.6,-.01,1.10,cz=.9,dim=DM,foc=(0,),bg=.28,bub=.3,li=.5);pop(0);obj(*grid(helix(.35,1.85,2.2,-1.2,.54,.36,.10,wob=.03)),soft('spi',(1,.05,.42,1),1.1,edge=True))
        w=glow((.95,.98,1,1),3.2)
        for i in range(420):
            u=RS.random();a=2*np.pi*(2.2*u)+RS.normal(0,.25)-1.2;q=1+.3*u*RS.random();yy_=.36*q*math.sin(a);xx_=.54*q*math.cos(a)
            if yy_<0 and abs(xx_)<.38 and .3<.35+1.5*u<.95:continue
            ball(xx_,yy_,.35+1.6*u+RS.normal(0,.06),.0022+.0075*RS.random()**3,w)
    if n in('4a','4b'):
        fr=-.2 if n=='4a' else .52
        base(2.6,-.01,1.10,cz=.9,dim=DM,foc=(1,),bg=.26,bub=.25,li=1.0);pop(1)
        band(1.28,.34,-2.75,-5.4,.60,.42,.4,.22,clothmat((.75,.012,.02,1),fr if fr<0 else .60));band(.92,.30,-.55,2.1,.62,.42,2.1,.20,clothmat((.95,.58,.01,1),fr if fr<0 else .50));band(.10,.30,-2.9,-.05,.64,.44,4.0,-.02,clothmat((.85,.01,.28,1),fr if fr<0 else .56))
        if n=='4a':
            m,t,o=newmat('dro');p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.55,.62,.68,1);p.inputs['Roughness'].default_value=.05;p.inputs['Transmission Weight'].default_value=.8;p.inputs['IOR'].default_value=1.33;t.links.new(p.outputs[0],o.inputs[0])
            for i in range(90):
                x_=RS.uniform(-.62,.62);y_=RS.uniform(-.6,.4)
                if abs(x_)<.42:y_=RS.uniform(.1,.4)
                b_=ball(x_,y_,RS.uniform(.1,1.85),.004+.009*RS.random()**2,m);b_.scale[2]*=1.7
    if n in('5b','5c'):
        base(2,0,1,bg=.0,li=0);macrocam(1.75,0);
        for l,k_ in zip(L,(.30,.10,.42,.05)):l.energy=150*k_
        threads(.74 if n=='5c' else None)
        for i,(x_,y_,q) in enumerate([(-.42,.55,.10),(.40,.62,.085),(.02,.28,.12),(-.45,-.02,.09),(.42,-.02,.11),(-.12,-.38,.10),(.28,-.52,.08),(-.40,-.62,.085),(.05,.95,.10),(-.55,1.25,.10),(.62,1.3,.12)]):
            if n=='5c' and i in(1,2,3,4,5,7):continue
            germ(x_,y_,.25,q*.8,(.42,.55,.10,1) if i%3 else (.45,.14,.50,1))
        if n=='5c':
            w=glow(TUR,1.8)
            for i in range(150):
                a=RS.uniform(0,6.28);r_=.72*math.sqrt(RS.random());ball(r_*math.cos(a),r_*math.sin(a),.2+.5*RS.random()**2,.004+.008*RS.random()**2,w)
    if n=='6a':
        base(1.30,-.06,.25,cz=.5,dim=DM,foc=(3,),bg=.22,bub=.2,li=.55,fst=4);pop(3);wat.hide_render=True;stain();x0,z0=ipos(3)
        for k_ in range(3):
            a=k_*2.094+.5;tr=[(-.05+.21*math.cos(a-q),-.84+.08*math.sin(a-q),.20+.07*math.sin(a-q)) for q in np.linspace(1.35,0,40)];orb(*tr[-1],.017,tr)
    if n=='6c':
        base(1.15,-.03,.22,cz=.5,dim=DM,foc=(3,),bg=.22,bub=.2,li=.6,fst=4);pop(3);wat.hide_render=True;stain(cut=.42)
        orb(.03,-.80,.15,.018)
        th_=np.linspace(0,2*np.pi,161);v_=np.linspace(-1,1,6)[:,None];P_=np.stack([(.17+.018*v_)*np.cos(th_),-.76+(.07+.008*v_)*np.sin(th_),.125+(.07+.007*v_)*np.sin(th_)],-1);obj(*grid(P_),glow((.2,.65,1,1),1.6))
        for i in range(85):
            a=RS.uniform(0,6.28);r_=.42*RS.random()**.6;h_=RS.random()**1.6;bigb(r_*math.cos(a)*(1+h_*.4),-.80+.12*r_*math.sin(a),.13+.25*r_*math.sin(a)+.36*h_*h_,.005+.030*RS.random()**2.4)
        w=glow((.10,.03,.012,1),.6)
        for i in range(60):a=RS.uniform(0,6.28);r_=.08+.28*RS.random();ball(r_*math.cos(a),-.80,.14+.35*r_*math.sin(a),.002+.005*RS.random(),w)
    if n=='7c':base(3.55,0,.86+.03,cz=.55,f=372,bg=.68)
    shoot(n)
for a in sys.argv[1:]:P(a)
