import sys;sys.path.insert(0,'.')
import scene2; from sbase import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
FPS=30;NF=900;cd.clip_start=.004;C.transparent_max_bounces=72;S.render.use_motion_blur=False
scene2.T0=25.80*30
eo=lambda a,b,t:1-(1-float(np.clip((t-a)/(b-a),0,1)))**3
sm=lambda a,b,t:float(ss(a,b,t))
win=lambda a,b,c,d,t:sm(a,b,t)*(1-sm(c,d,t))
KC=np.array([(0,2.5,0,.95,.95,-.10),(.5,2.3,0,.95,.95,-.08),(1.5,1.08,-.07,1.42,1.40,-.12),(2.7,1.22,-.06,1.32,1.30,-.04),(3.5,1.05,-.10,.64,.66,.02),(4.45,1.0,-.11,.62,.64,.0),(5.12,.62,-.19,.66,.66,-.12),
 (5.85,2.6,-.01,1.10,.90,0),(10.6,2.50,-.01,1.07,.88,.06),(15.6,2.6,-.01,1.10,.90,-.04),(16.15,.62,-.15,.47,.50,-.10),(17.2,.52,-.17,.475,.48,-.17),(17.74,.06,-.232,.469,.469,-.232),(20.0,.06,-.232,.469,.469,-.232),
 (20.62,1.30,-.06,.25,.50,0),(22.4,1.28,-.06,.25,.50,0),(24.9,1.15,-.03,.22,.50,0),(25.55,1.22,-.03,.24,.50,0),(26.5,3.62,0,.90,.55,0),(28.4,3.50,0,.885,.55,0),(30.0,3.49,0,.884,.55,0)])
G_=np.arange(-30,931);cv=PchipInterpolator(KC[:,0],np.column_stack([np.log(KC[:,1]),KC[:,2:]]));CP=gaussian_filter1d(cv(np.clip(G_/30,0,30)),2.2,axis=0)
def camstate(f):
    p=CP[f+30];return float(np.exp(p[0])),*map(float,p[1:])   # vh,tx,tz,cz,cx
def V(t,v=0):n=N(t,'ShaderNodeValue');n.outputs[0].default_value=v;return n.outputs[0]
# --- reveal follows the light sweep in scene 1
bt_=MATS['bottle'].node_tree;old=em.inputs[1].links[0].from_socket;REV=V(bt_);rv=clampm(bt_,M(bt_,'MULTIPLY',M(bt_,'SUBTRACT',pos.outputs[0],diag),2.2))
bt_.links.new(M(bt_,'MAXIMUM',old,M(bt_,'MULTIPLY',REV,rv)),em.inputs[1])
# --- parametric ribbons (mist, spiral)
def ribmat(col,k,edge,off):
    m,t,o=newmat('rib');uv,u,v=uvsep(t);H=dict(off=V(t,off),u0=V(t),u1=V(t,1),den=V(t,1),zc=V(t,-9))
    g=N(t,'ShaderNodeNewGeometry');s=N(t,'ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],s.inputs[0])
    wn=M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',u,H['u0']),14.)),clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',H['u1'],u),14.)))
    mp=N(t,'ShaderNodeCombineXYZ');t.links.new(M(t,'SUBTRACT',M(t,'MULTIPLY',u,5. if edge else 9.),H['off']),mp.inputs[0]);t.links.new(M(t,'MULTIPLY',v,16. if edge else 1.3),mp.inputs[1]);mp.inputs[2].default_value=off*1.7
    n=N(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=4 if edge else 7;n.inputs['Distortion'].default_value=.3 if edge else 1.2;t.links.new(mp.outputs[0],n.inputs['Vector']);n=n.outputs[0]
    if edge:
        b=M(t,'POWER',M(t,'ABSOLUTE',M(t,'SUBTRACT',M(t,'MULTIPLY',v,2.),1.)),7.);a=M(t,'ADD',b,M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',n,.47),3.)),.35))
    else:
        fw=N(t,'ShaderNodeLayerWeight');fw.inputs[0].default_value=.5;a=M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',n,.46),3.6)),M(t,'POWER',M(t,'SINE',M(t,'MULTIPLY',v,math.pi)),1.5))
        a=M(t,'MULTIPLY',a,clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',1.,fw.outputs[1]),1.8)));a=M(t,'MULTIPLY',a,clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',s.outputs[2],H['zc']),4.)))
    a=clampm(t,M(t,'MULTIPLY',M(t,'MULTIPLY',a,wn),H['den']));e=N(t,'ShaderNodeEmission');e.inputs[0].default_value=col;e.inputs[1].default_value=k;tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader')
    t.links.new(a,mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m,H
MIST=[ribmat((.27,.31,.25,1),.42,False,i*3.1) for i in range(9)];SPI=ribmat((1,.05,.42,1),1.7,True,0)
def sset(h,**k):
    for a,b in k.items():h[a].default_value=float(b)
# --- cloth
def cloth2(col):
    m,t,o=newmat('cl');uv,u,v=uvsep(t);H=dict(front=V(t,-.2),dull=V(t,0),am=V(t,0));p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.6;p.inputs['Sheen Weight'].default_value=.12
    ed=M(t,'SUBTRACT',u,H['front']);w=clampm(t,M(t,'ADD',M(t,'MULTIPLY',ed,-14.),.5));w=M(t,'MAXIMUM',w,M(t,'SUBTRACT',1.,H['dull']))
    g=N(t,'ShaderNodeHueSaturation');g.inputs['Color'].default_value=col;t.links.new(M(t,'ADD',.60,M(t,'MULTIPLY',w,.44)),g.inputs['Saturation']);t.links.new(M(t,'ADD',.30,M(t,'MULTIPLY',w,.75)),g.inputs['Value']);t.links.new(g.outputs[0],p.inputs['Base Color'])
    wv=M(t,'MULTIPLY',M(t,'SINE',M(t,'MULTIPLY',u,1100.)),M(t,'SINE',M(t,'MULTIPLY',v,330.)));cr_=noise(t,uv,14,3.5,4);b=N(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.006
    t.links.new(M(t,'ADD',M(t,'MULTIPLY',wv,.25),M(t,'MULTIPLY',cr_,2.2)),b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal']);p.inputs['Emission Color'].default_value=(1,.40,.03,1)
    z=M(t,'DIVIDE',ed,.012);tr_=M(t,'MULTIPLY',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'ABSOLUTE',ed),-16.)),M(t,'MULTIPLY',M(t,'LESS_THAN',ed,0.),.22))
    t.links.new(M(t,'MULTIPLY',M(t,'ADD',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'MULTIPLY',z,z),-1.)),tr_),H['am']),p.inputs['Emission Strength']);t.links.new(p.outputs[0],o.inputs[0]);return m,H
CLO=[cloth2((.78,.010,.018,1)),cloth2((.98,.60,.008,1)),cloth2((.88,.008,.30,1))];WIPE=cloth2((.88,.008,.30,1))
def band2(z,h,a0,a1,rx,ry,ph,rise,mt):
    n,nv=380,46;u=np.linspace(0,1,n)[None];v=np.linspace(-.5,.5,nv)[:,None];a=a0+(a1-a0)*u
    w=.075*np.sin(10*u-ph+1.8*v)+.040*np.sin(23*u-1.7*ph+3.4*v)+.018*np.sin(47*u-2.3*ph+6*v);tp=np.sin(np.pi*np.clip(u,0,1))**.3;r=1+w*(.6+.8*np.abs(v))
    P_=np.stack([rx*r*np.cos(a),ry*r*np.sin(a),z+rise*u+v*h*(.62+.38*tp)+.07*np.sin(6*u-.8*ph)+.02*np.sin(17*u-ph)+.45*w*v],-1);obj(*grid(P_),mt,'cl')
# --- point clouds as one mesh
import bmesh
def icov(s):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=s,radius=1);v=np.array([x.co[:] for x in b.verts]);q=np.array([[a.index for a in f.verts] for f in b.faces]);b.free();return v,q
IC={s:icov(s) for s in(2,3,5)}
def cloud(P_,r,mt,s=2,st=1.):
    P_=np.asarray(P_,float).reshape(-1,3);r=np.asarray(r,float);k=r>1e-5;P_,r=P_[k],r[k]
    if len(P_)==0:return
    v,q=IC[s];vv=(v[None]*np.stack([r,r,r*st],-1)[:,None]+P_[:,None]).reshape(-1,3).astype(np.float32);ff=(q[None]+np.arange(len(P_))[:,None,None]*len(v)).reshape(-1,3).astype(np.int32)
    me=bpy.data.meshes.new('cd');me.vertices.add(len(vv));me.vertices.foreach_set('co',vv.ravel());me.loops.add(ff.size);me.loops.foreach_set('vertex_index',ff.ravel());me.polygons.add(len(ff));me.polygons.foreach_set('loop_start',np.arange(0,ff.size,3,dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',[True]*len(ff));me.materials.append(mt);o=link(bpy.data.objects.new('cd',me));extra.append(o)
def glowv(col,k):
    m,t,o=newmat('gv');e=N(t,'ShaderNodeEmission');e.inputs[0].default_value=col;s=V(t,k);t.links.new(s,e.inputs[1]);t.links.new(e.outputs[0],o.inputs[0]);return m,s
WHT=glowv((.95,.98,1,1),3.2);TGL=glowv(TUR,1.8);ORB=glowv((.70,.92,1,1),4.5);AMO=glowv((1,.62,.15,1),4.5);CRU=glowv((.13,.040,.010,1),.8);RNG=[glowv((.2,.65,1,1),1.5) for _ in range(3)]
TRL=[ribmat(c,2.4,False,i*2.) for i,c in enumerate(((.25,.7,1,1),)*3+((1,.5,.05,1),)*3)]
m_,t_,o_=newmat('gota');p=N(t_,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.55,.60,.64,1);p.inputs['Roughness'].default_value=.05;p.inputs['Transmission Weight'].default_value=.8;p.inputs['IOR'].default_value=1.33;t_.links.new(p.outputs[0],o_.inputs[0]);GOT=m_
def trail(P_,r,hm,den=1.6,off=0):
    P_=np.asarray(P_);n=len(P_);w=np.linspace(0,1,n)**1.4*r*.9;v=np.linspace(-1,1,6)[:,None];Q=P_[None]+np.stack([0*v*w,0*v*w,v*w],-1);sset(hm[1],den=den,off=off,u0=-.1,u1=1.1);obj(*grid(Q),hm[0],'tr')
def ring(rx,rz,cy,cz_,w,hm,k):
    a=np.linspace(0,2*np.pi,161);v=np.linspace(-1,1,6)[:,None];hm[1].default_value=k;P_=np.stack([-.03+(rx+w*v)*np.cos(a),cy+(rz+.6*w*v)*np.sin(a)*.9,cz_+(rz+.6*w*v)*np.sin(a)*.62],-1);obj(*grid(P_),hm[0])
# --- macro fabric, built once
extra.clear();threads(.74);MAC=list(extra);extra.clear()
fm=MAC[0].data.materials[0].node_tree
SUBS=[n for n in fm.nodes if n.type=='MATH' and n.operation=='SUBTRACT' and abs(n.inputs[1].default_value-.74)<1e-5 and not n.inputs[1].is_linked];assert len(SUBS)==1
RR=V(fm,-1);fm.links.new(RR,SUBS[0].inputs[1])
es=[n for n in fm.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength'];RK=V(fm,0);fm.links.new(M(fm,'MULTIPLY',es.links[0].from_socket,RK),es)
GPOS=[(-.42,.55,.10),(.40,.62,.085),(.02,.28,.12),(-.45,-.02,.09),(.42,-.02,.11),(-.12,-.38,.10),(.28,-.52,.08),(-.40,-.62,.085),(.05,.95,.10),(-.55,1.25,.10),(.62,1.3,.12)];SURV={0,6,8,10}
GER=[]
for i,(x_,y_,q) in enumerate(GPOS):
    extra.clear();germ(0,0,0,q*.8,(.42,.55,.10,1) if i%3 else (.45,.14,.50,1));e_=bpy.data.objects.new('gE',None);link(e_)
    for o in extra:o.parent=e_
    GER.append((e_,list(extra)))
extra.clear()
# --- stained linen with live parameters
def linen():
    m,t,o=newmat('lino');uv,u,v=uvsep(t);H=dict(gr=V(t,0),cut=V(t,0),thr=V(t,.5));p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.78;p.inputs['Sheen Weight'].default_value=.15
    dx=M(t,'MULTIPLY',M(t,'SUBTRACT',u,.485),1.9);dy=M(t,'MULTIPLY',M(t,'SUBTRACT',v,.45),1.25);r=M(t,'SQRT',M(t,'ADD',M(t,'MULTIPLY',dx,dx),M(t,'MULTIPLY',dy,dy)))
    n=noise(t,uv,9,6,7,3,.4);n2=noise(t,uv,34,22,4,8,.3);sh=M(t,'SUBTRACT',H['gr'],M(t,'ADD',r,M(t,'MULTIPLY',M(t,'SUBTRACT',n,.5),.26)))
    sh=M(t,'SUBTRACT',sh,M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',n2,H['thr']),18.)),H['cut']));a=clampm(t,M(t,'MULTIPLY',sh,26.));rm=clampm(t,M(t,'MULTIPLY',sh,7.))
    c1=N(t,'ShaderNodeMix',data_type='RGBA');c1.inputs[6].default_value=(.15,.036,.003,1);c1.inputs[7].default_value=(.33,.115,.014,1);t.links.new(rm,c1.inputs[0])
    mx=N(t,'ShaderNodeMix',data_type='RGBA');mx.inputs[6].default_value=(.62,.68,.74,1);t.links.new(c1.outputs[2],mx.inputs[7]);t.links.new(M(t,'MULTIPLY',a,.97),mx.inputs[0]);t.links.new(mx.outputs[2],p.inputs['Base Color'])
    wv=M(t,'MULTIPLY',M(t,'SINE',M(t,'MULTIPLY',u,900.)),M(t,'SINE',M(t,'MULTIPLY',v,560.)));wr=noise(t,uv,5,3,4,1,.8);b=N(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.4;b.inputs['Distance'].default_value=.006;t.links.new(M(t,'ADD',M(t,'MULTIPLY',wv,.35),M(t,'MULTIPLY',wr,3.)),b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal']);t.links.new(p.outputs[0],o.inputs[0]);return m,H
LIN=linen()
def linobj(dz,t,kick):
    v,u=np.mgrid[0:1:110j,0:1:200j];x=(u-.5)*1.9;y=-.95+v*.50;rr=np.hypot((u-.485)*1.9,(v-.45)*1.25);z=-.05+dz+v*.36+.022*np.sin(7*u+3*v+1.1*t)+.010*np.sin(17*u-5*v+1.7*t)+.03*np.exp(-((u-.5)/.5)**2)-.10*np.clip(np.abs(u-.5)*2-.75,0,1)
    for t0 in(23.1,23.9,24.7):
        s=t-t0
        if 0<s<1.2:z=z+.028*np.exp(-s*4)*np.sin(38*(rr-.75*s))*np.exp(-((rr-.75*s)/.13)**2)*min(1,s*12)
    obj(*grid(np.stack([x,y,z],-1)),LIN[0],'lino')
for o in bpy.data.objects:
    if o.animation_data:o.animation_data_clear()
RP=np.random.default_rng(21);NP=520;pu=RP.random(NP);pa=RP.normal(0,.3,NP);pq=RP.random(NP);pr=.0022+.0072*RP.random(NP)**3;pz=RP.normal(0,.06,NP)
gx_=RP.uniform(-.85,.85,170);gy_=RP.uniform(-.55,.45,170);gp=RP.random(170);gr_=.004+.008*RP.random(170)**2
ca,cr2,ch,cs=RP.uniform(0,6.28,140),RP.random(140)**.6,RP.random(140),.0025+.005*RP.random(140)
BUBM=bm.materials[0];NB=150;bx,by_,bdp,bsz,bph=RP.uniform(-.62,.62,NB),RP.uniform(0,1.25,NB),RP.uniform(.45,1.7,NB),.012+.085*RP.random(NB)**2.2,RP.uniform(0,6.28,NB)
tq=[(RP.uniform(0,6.28,16),RP.random(16),RP.random(16)) for _ in GPOS]
HX=dict(z0=.12,z1=1.72,turns=2.35,rx=.54,ry=.36,w=.115)
def spiral(t):
    P_=helix(HX['z0'],HX['z1'],HX['turns'],-2.2-.75*(t-6.4),HX['rx'],HX['ry'],HX['w'],wob=.02);n=P_.shape[1];u=np.linspace(0,1,n);x0,z0=ipos(0);k=np.clip(1-u/.13,0,1)**1.6;k=(k*k*(3-2*k))[None,:,None];v=np.linspace(-.5,.5,P_.shape[0])[:,None]
    I=np.stack([np.full(P_.shape[:2],x0),np.full(P_.shape[:2],-.14),z0+v*.02*np.ones(n)],-1);return P_*(1-k)+I*k
def setframe(f):
    t=f/30.
    for o in extra:
        me=o.data;bpy.data.objects.remove(o)
        if me.users==0:bpy.data.meshes.remove(me)
    extra.clear();vh,tx,tz,cz,cx=camstate(f);D=vh*cd.lens/36+.09
    mac=17.74<=t<20.0
    for o in(bot,bd):o.hide_render=mac
    wat.hide_render=mac or 20.3<t<25.75 or 16.4<t<20.3
    for o in MAC:o.hide_render=not mac
    for i,(e_,l) in enumerate(GER):
        for o in l:o.hide_render=not mac
    cd.lens=70
    # look
    focs=[max(win(3.60,3.72,4.62,4.95,t),win(5.0,5.2,10.55,10.85,t)),max(win(3.80,3.92,4.62,4.95,t),win(10.8,11.05,15.9,16.15,t)),max(win(4.0,4.12,4.62,4.95,t),win(16.1,16.25,20.15,20.6,t)),max(win(4.2,4.32,4.62,4.95,t),win(20.5,20.75,25.3,25.7,t))]
    for q,v_ in zip(ks,focs):q.default_value=v_
    d2=win(3.35,3.6,4.7,5.0,t);d3=win(4.9,5.25,25.55,26.05,t);dimv.outputs[0].default_value=1-.62*d2*(1-d3)-(1-DM)*d3
    lvl.outputs[0].default_value=.004+.996*sm(1.35,1.75,t);REV.default_value=1-sm(1.6,1.8,t)
    sw=-.3+2.35*sm(.40,1.55,t)
    if t>=1.8:sw=-9
    if 3.0<t<3.7:sw=2.0-2.2*sm(3.0,3.7,t)
    if t>26.6:sw=-.8+3.6*sm(26.7,28.1,t)
    pos.outputs[0].default_value=sw;gk.outputs[0].default_value=.8 if t<2 else .55 if t<4 else .32
    rk.outputs[0].default_value=.95*sm(.03,.45,t)*(1-sm(1.3,1.8,t))+.05*sm(1.3,1.8,t)-.04*d3
    be.inputs[1].default_value=.05+.40*sm(1.25,1.7,t)-.20*d3*(1-win(12.2,13.0,13.6,15.0,t)*-.35)+.62*win(25.75,26.2,26.4,27.4,t)+.24*sm(26,27,t);hz.outputs[0].default_value=tz*1.15+.55;ph.outputs[0].default_value=t*.035
    be.inputs[1].default_value=max(.02,be.inputs[1].default_value)
    bl.outputs[0].default_value=.35+.45*sm(1.2,1.8,t)-.45*d3+.05
    li=.15+.85*sm(1.2,1.7,t)-.45*d3+.45*win(10.9,11.3,15.8,16.2,t)
    for l,e_ in zip(L,EN):l.energy=e_*li
    # camera
    cd.shift_x=(tx-cx)/vh;cd.shift_y=(tz-cz)/vh;cam.location=(cx,-D,cz);cam.rotation_euler=(math.pi/2,0,0);cd.dof.focus_distance=max(D-.09,.02);cd.dof.aperture_fstop=4 if t>20 and t<25.6 else 2.4
    if not mac:
        for q,(o,x,y,z0,sp,ph_,r) in enumerate(bub):
            z=(z0+sp*t)%3.4;o.location=(x+.035*math.sin(1.7*t+ph_),y+.03*math.cos(1.3*t+ph_),z+.02);o.scale=(r*min(1,z/.12+.01)*min(1,(3.4-z)/.1),)*3
            o.hide_render=(t<20.7 or t>25.4) and False
            if vh<.9 or 20.0<t<25.7:o.hide_render=y<0
    else:
        for b in bub:b[0].hide_render=True
    if not wat.hide_render:
        wm.vertices.foreach_set('co',np.stack([X,Y,water(f)],-1).astype(np.float32).ravel());wm.update()
    splash(f);vis=t*30>scene2.T0
    for o,x,y,vx,vy,vz,r,dl in drops:
        s=slow((f-scene2.T0)/30)-dl;z=vz*s-.5*G*s*s;o.hide_render=not(vis and s>0 and z>-.02)
        if not o.hide_render:o.location=(x+vx*s,y+vy*s,z);k_=1+min(1.,abs(vz-G*s)*.22);o.scale=(r/k_**.5,r/k_**.5,r*k_)
    # icons at 110 %
    if not mac:
        for i,v_ in enumerate(focs):
            if v_>.02:pop(i,1+.10*v_*(1+.05*math.sin(5*t)))
    # 1 — three bubble planes, one crosses the lens
    if 1.5<t<3.3:
        q=np.clip((t-1.7)/1.35,0,1);q2=q**2.2;p0=np.array([.30,-.45,1.05]);p1=np.array([cx-.01,-D+.10,tz+.01]);P_=p0*(1-q2)+p1*q2;bigb(*P_,.07+.075*q)
        for k,(a,b_,r) in enumerate(((-.27,.4,.035),(.20,.1,.022),(-.12,-.1,.028),(.31,.6,.045))):bigb(cx+a,-D*.62-.1*k,tz-.5+b_*.4+.42*(t-1.5),r*sm(1.5,1.8,t))
    # 3 — mist, spiral, luminous particles
    if 5.0<t<11.4:
        zc=-.6+2.9*sm(7.1,9.7,t)
        if t<9.8:
            for i,(m,H) in enumerate(MIST):
                sset(H,off=i*3.1+.85*(t-5),u0=-.1,u1=-.1+1.35*sm(5.1+.06*i,6.9+.06*i,t),den=.62*sm(5.1,6.0,t),zc=zc);obj(*grid(helix(-.05+.06*i,.75+.14*i,.75+.1*(i%3),i*1.37-.30*(t-5),.50+.03*(i%4),.36,.26+.05*(i%3),wob=.09)),m,'mist')
        if t>6.35:sset(SPI[1],off=1.6*(t-6),u0=-.1,u1=-.05+1.2*sm(6.4,8.7,t)*(1-sm(10.05,10.75,t)),den=1);obj(*grid(spiral(t)),SPI[0],'spi')
        tb=7.15+2.3*pu;age=t-tb;k=np.clip(age/.35,0,1);a=2*np.pi*2.2*pu+pa-1.2-.8*(t-6.4);R_=1+.32*pq+.10*np.clip(age,0,3);zz=.20+1.45*pu+pz+.10*np.clip(age,0,9)+.55*np.clip(t-9.4,0,9)**2*(.6+.8*pq);xx=.54*R_*np.cos(a);yy=.36*R_*np.sin(a)
        hide=(yy<0)&(np.abs(xx)<.40)&(zz<1.05)&(zz>.25);cloud(np.stack([xx,yy,zz],-1),pr*k*(1-.75*hide)*(1-sm(10.9,11.3,t))*(1+.35*np.sin(9*t+40*pq)),WHT[0])
    # 4 — cloths, dulling rain, amber shield
    if 10.85<t<16.3:
        cfg=((1.30,.34,-2.75,-5.35,.60,.42,.4,.20,0),(.92,.31,-.55,2.05,.62,.43,2.1,.18,.12),(.10,.30,-2.9,-.1,.64,.45,4.,-.02,.24))
        for i,(z,h,a0,a1,rx,ry,p_,ri,dl) in enumerate(cfg):
            q=eo(10.9+dl,12.1+dl,t);out=sm(15.45,16.2,t);R_=1+2.6*(1-q)+(2.4*out if i!=2 else 1.6*out);rot=(.20*math.sin(.55*(t-11)+i)+(1-q)*1.5)*(1 if i%2 else -1)
            H=CLO[i][1];st=13.65+.35*i;fr=-.12+1.3*sm(st,st+1.15,t);sset(H,front=fr,dull=sm(12.15+.15*i,13.2+.15*i,t),am=2.4*win(st-.05,st+.15,st+1.0,st+1.2,t));band2(z,h,a0+rot,a1+rot,rx*R_,ry*R_,p_+3.4*(t-11),ri,CLO[i][0])
            s0=13.25+.35*i
            if s0<t<st+.12:
                x0,z0=ipos(1);u=np.linspace(max(0,(t-s0)/.45-.55),min(1,(t-s0)/.45),30);u=u*u*(3-2*u);E_=np.array([rx*math.cos(a0+rot),ry*math.sin(a0+rot),z]);A_=np.array([x0,-.15,z0]);Mi=(A_+E_)/2+np.array([0,-.35,.12]);T_=((1-u)**2)[:,None]*A_+(2*u*(1-u))[:,None]*Mi+(u**2)[:,None]*E_;trail(T_,.016,TRL[3+i],off=t*3);cloud([T_[-1]],[.013],AMO[0],3)
        if 12.0<t<14.6:
            z=2.15-((gp*2.3+1.55*(t-12.0))%2.3);on=(t>12.0+.35*gp)&(np.abs(gx_)>.40)|(gy_>.12);cloud(np.stack([gx_,gy_,z],-1),gr_*on*win(12.0,12.4,13.9,14.5,t),GOT,2,1.9)
    if 15.55<t<16.75:
        sset(WIPE[1],front=2,dull=0,am=0);v,u=np.mgrid[-1:1:60j,-1:1:200j];xc=2.3-4.7*float(np.clip((t-15.55)/1.2,0,1));dd=.42;ww=vh*0+.19
        y=-D+dd+.030*np.sin(5*u+9*t+1.3*v)+.014*np.sin(13*u-7*t+3*v);w9=dd*36/70*9/16;x=cx+cd.shift_x*dd*36/70+(xc+u*1.5)*w9*.95;z=cz+cd.shift_y*dd*36/70+v*w9*2.25+.02*np.sin(4*u+6*t);obj(*grid(np.stack([x,y,z],-1)),WIPE[0],'wipe')
    # 5 — macro fibres
    if mac:
        s=t-17.74;h=.95+.85*eo(0,1.4,s)+.05*s+2.6*sm(1.85,2.35,s);loc=Vector((.25-.10*s,-2.3+.12*s-.0*h,h));tg=Vector((0,.02*s,0));cam.location=loc;cam.rotation_euler=(tg-loc).to_track_quat('-Z','Y').to_euler();cd.shift_x=cd.shift_y=0;cd.dof.focus_distance=(tg-loc).length;cd.dof.aperture_fstop=.49
        for l,k_ in zip(L,(.30,.10,.42,.05)):l.energy=150*k_
        rr=-.25+2.9*sm(18.55,20.0,t)*1.0;RR.default_value=rr;RK.default_value=.75*sm(18.5,18.75,t);TP=[];TR_=[]
        for i,((e_,l),(x_,y_,q)) in enumerate(zip(GER,GPOS)):
            d_=math.hypot(x_,y_);hit=(rr-d_)/.45;k=eo(17.80+.05*i,18.35+.05*i,t);wb=1+.05*math.sin(6*t+i*2)
            if i not in SURV:
                k*=1-float(np.clip(hit,0,1))**1.3
                if 0<hit<3.2:
                    A_,B1,B2=tq[i];gq=min(1,hit);TP+=[(x_+(.05+.16*b1*hit**.6)*math.cos(a_),y_+(.05+.16*b1*hit**.6)*math.sin(a_),.24+.24*hit*(.3+b2)) for a_,b1,b2 in zip(A_,B1,B2)];TR_+=[(.006+.012*b1)*gq*max(0,1-hit/3.2) for b1 in B1]
            e_.location=(x_+.015*math.sin(1.3*t+i),y_+.015*math.cos(1.1*t+i),.25+.02*math.sin(2*t+i));e_.scale=(max(k*wb,1e-4),)*3;e_.rotation_euler=(.4*t+i,.3*t,i)
        if TP:cloud(TP,TR_,TGL[0])
    # 6 — stain, three light spheres
    if 20.45<t<25.9:
        dz=-.62*(1-eo(20.5,21.25,t))-.6*sm(25.45,25.9,t)
        gr=.285*sm(21.15,22.1,t);c1=sm(23.1,23.35,t);c2=sm(23.9,24.3,t);c3=sm(24.7,25.1,t);sset(LIN[1],gr=gr-.06*c2-.36*c3,cut=.55*c1,thr=.60-.12*c1-.08*c2-.1*c3);linobj(dz,t,0)
        CT=np.array([-.04,-.80,.115]);x0,z0=ipos(3);IC0=np.array([x0,-.15,z0])
        for k in range(3):
            ti=23.1+.8*k;ts=21.95+.12*k
            def pt(tt):
                a=k*2.094+.5+2.6*(tt-22);O=np.array([-.05+.21*math.cos(a),-.84+.08*math.sin(a),.205+.07*math.sin(a)]);q=sm(ts,ts+.55,tt);P_=IC0*(1-q)+O*q+np.array([0,-.10,.06])*math.sin(math.pi*q);d_=float(np.clip((tt-(ti-.28))/.28,0,1))**2.2;return P_*(1-d_)+(CT+np.array([0,-.02,.012]))*d_
            if ts<t<ti:
                T_=[pt(max(ts,t-q)) for q in np.linspace(.42,0,36)];trail(T_,.017,TRL[k],off=t*4);cloud([T_[-1]],[.0145*sm(ts,ts+.15,t)],ORB[0],3)
            s=t-ti
            if 0<=s<.75:q=1-(1-s/.75)**2.5;ring(.03+.23*q,.02+.13*q,-.80,.125,.012*(1-q)+.002,RNG[k],1.7*(1-s/.75))
        s=t-23.1
        if s>0 and t<25.6:
            q=1-math.exp(-s*3.2);lift=sm(23.9,24.6,t);R_=(.05+.20*cr2)*q;cl=np.stack([-.04+R_*np.cos(ca),-.80+.25*R_*np.sin(ca)-.02,.125+.42*R_*np.sin(ca)+.012+.05*np.sin(np.clip(s*3.0*(.6+.6*ch),0,np.pi))+lift*(.03+.13*ch)+.006*np.sin(5*t+9*ca)],-1);cloud(cl,cs*(.4+.6*lift)*q*(1-np.clip((t-24.7-.35*ch)/.2,0,1)),CRU[0])
            b=np.clip((t-24.72-.3*ch)/.25,0,1);cl[:,2]+=.55*np.clip(t-24.8,0,2)**1.6*(.5+ch);cloud(cl,(.005+.022*cr2)*b,BUBM,3)
    # 6→7 — bubbles fill the frame, then part
    if 24.75<t<27.2:
        op=sm(25.62,26.9,t);u=np.clip((t-24.75-.35*bph/6.28)/.95,0,1);ys=-1.05+(by_*1.62)*(1-(1-u)**2)+.10*(t-25);xs=bx+.02*np.sin(3*t+bph);sx=np.sign(xs+1e-3);xs=xs+sx*op*(1.0+.5*np.abs(xs));dw=bdp*36/70
        P_=np.stack([cx+(cd.shift_x+xs*.9)*dw,-D+bdp,cz+(cd.shift_y+ys)*dw],-1);keep=bdp<D*.97+9*(t>25.6);cloud(P_,bsz*dw*1.05*np.clip(u*3,0,1)*keep*(1-sm(26.7,27.2,t)),BUBM,3)
def out(f,path,pct,spp):
    t0=time.time();setframe(f);C.samples=spp;S.render.resolution_percentage=pct;S.render.filepath=path;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)
