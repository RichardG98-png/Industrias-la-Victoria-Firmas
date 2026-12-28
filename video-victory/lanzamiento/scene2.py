import bpy,numpy as np,math,random,sys,os,time
from mathutils import Vector
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'work')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.fps=30;S.frame_start=1;S.frame_end=424
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*t*(t*(6*t-15)+10)
def link(o):S.collection.objects.link(o);return o
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    return m,t,t.nodes.new('ShaderNodeOutputMaterial')
def N(t,k,**kw):
    n=t.nodes.new(k)
    for a,v in kw.items():setattr(n,a,v)
    return n
def M(t,op,a,b=None,c=None):
    n=N(t,'ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:t.links.new(v,n.inputs[i])
    return n.outputs[0]
def key(sock,pairs):
    for f,v in pairs:sock.default_value=v;sock.keyframe_insert('default_value',frame=f)

# ---------- bottle: photo pixels on a gently curved shell, unlit so colours stay exact
dep=np.load(W+'/depth.npy');H0,W0=dep.shape;PX=1/1000.;BASE=1886
nx,ny=200,334
u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
dz=dep[np.clip((v*(H0-1)).astype(int),0,H0-1),np.clip((u*(W0-1)).astype(int),0,W0-1)]
co=np.stack([(u*W0-585)*PX,-dz*.10,(BASE-v*H0)*PX],-1).reshape(-1,3)
idx=np.arange(nx*ny).reshape(ny,nx)
fc=np.stack([idx[1:,:-1],idx[1:,1:],idx[:-1,1:],idx[:-1,:-1]],-1).reshape(-1,4)
me=bpy.data.meshes.new('b');me.from_pydata(co.tolist(),[],fc.tolist())
uv=me.uv_layers.new();li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li)
uv.data.foreach_set('uv',np.stack([u.ravel()[li],1-v.ravel()[li]],-1).ravel().astype(np.float32))
me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
bot=link(bpy.data.objects.new('bottle',me));bot.location.z=-.012
m,t,out=mat('bottle');me.materials.append(m)
tex=N(t,'ShaderNodeTexImage');tex.image=bpy.data.images.load(W+'/../v2/bottle3x.png');tex.interpolation='Cubic';tex.extension='CLIP'
rim=N(t,'ShaderNodeTexImage');rim.image=bpy.data.images.load(W+'/rim.png');rim.image.colorspace_settings.name='Non-Color'
em=N(t,'ShaderNodeEmission');t.links.new(tex.outputs[0],em.inputs[0])
lvl=N(t,'ShaderNodeValue');key(lvl.outputs[0],[(1,.03),(10,.08),(34,1.0)])
dimv=N(t,'ShaderNodeValue');key(dimv.outputs[0],[(146,1.0),(158,.05),(308,.05),(320,1.0)])
def img(nm):
    q=N(t,'ShaderNodeTexImage');q.image=bpy.data.images.load(W+'/../v2/'+nm);q.image.colorspace_settings.name='Non-Color';q.extension='CLIP'
    c=N(t,'ShaderNodeSeparateColor');t.links.new(q.outputs[0],c.inputs[0]);return c.outputs
mA,mB,mC=img('mA.png'),img('mB.png'),img('mC.png')
SEG=[(152,190),(190,228),(228,266),(266,311)];foc=dimv.outputs[0];ks=[]
for (f0,f1),mk in zip(SEG,(mA[0],mA[1],mA[2],mB[0])):
    k=N(t,'ShaderNodeValue');key(k.outputs[0],[(f0-5,0),(f0+4,1),(f1-5,1),(f1+4,0)]);ks.append(k.outputs[0])
    foc=M(t,'MAXIMUM',foc,M(t,'MULTIPLY',mk,k.outputs[0]))
t.links.new(M(t,'MULTIPLY',lvl.outputs[0],foc),em.inputs[1])
sep=N(t,'ShaderNodeSeparateXYZ');tc=N(t,'ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],sep.inputs[0])
diag=M(t,'ADD',sep.outputs[2],M(t,'MULTIPLY',sep.outputs[0],.55))
pos=N(t,'ShaderNodeValue');key(pos.outputs[0],[(1,2.3),(12,2.2),(62,.6),(63,2.0),(92,1.9),(140,-.2),(141,-.9),(330,-.9),(372,2.8)])
def band(w):
    d=M(t,'DIVIDE',M(t,'SUBTRACT',diag,pos.outputs[0]),w)
    return M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'MULTIPLY',d,d),-1.))
re=N(t,'ShaderNodeEmission');re.inputs[0].default_value=(.16,.55,1,1)
rk=N(t,'ShaderNodeValue');key(rk.outputs[0],[(1,.35),(14,.35),(28,.02),(146,.05),(158,.01),(308,.01),(320,.05)])
rs=M(t,'MULTIPLY',rim.outputs[0],M(t,'ADD',rk.outputs[0],M(t,'MULTIPLY',band(.30),.55)))
t.links.new(rs,re.inputs[1])
ge=N(t,'ShaderNodeEmission');t.links.new(tex.outputs[0],ge.inputs[0])
gk=N(t,'ShaderNodeValue');key(gk.outputs[0],[(1,.55),(60,.55),(92,.75),(141,.75),(330,.35)])
t.links.new(M(t,'MULTIPLY',band(.10),gk.outputs[0]),ge.inputs[1])
a1=N(t,'ShaderNodeAddShader');a2=N(t,'ShaderNodeAddShader')
t.links.new(em.outputs[0],a1.inputs[0]);t.links.new(re.outputs[0],a1.inputs[1])
t.links.new(a1.outputs[0],a2.inputs[0]);t.links.new(ge.outputs[0],a2.inputs[1])
cur_sh=a2.outputs[0]
for k,rg,c in zip(ks,(mC[0],mC[1],mC[2],mB[1]),((1,.03,.35,1),(1,.42,.02,1),(.02,.85,.70,1),(.15,.60,1,1))):
    q=N(t,'ShaderNodeEmission');q.inputs[0].default_value=c;t.links.new(M(t,'MULTIPLY',rg,M(t,'MULTIPLY',k,1.1)),q.inputs[1])
    ad=N(t,'ShaderNodeAddShader');t.links.new(cur_sh,ad.inputs[0]);t.links.new(q.outputs[0],ad.inputs[1]);cur_sh=ad.outputs[0]
tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader')
t.links.new(tex.outputs[1],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(cur_sh,mx.inputs[2])
t.links.new(mx.outputs[0],out.inputs[0])

# ---------- backdrop: deep-blue studio cyc with a halo behind the product and soft rays
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,7,3),rotation=(math.pi/2,0,0));bd=bpy.context.object;bd.scale=(26,16,1)
m,t,out=mat('bd');bd.data.materials.append(m)
g=N(t,'ShaderNodeNewGeometry');sp=N(t,'ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],sp.inputs[0])
x=sp.outputs[0];hz=N(t,'ShaderNodeValue');key(hz.outputs[0],[(1,2.6),(88,2.2),(150,1.6),(308,1.4),(322,1.9)]);z=M(t,'SUBTRACT',sp.outputs[2],hz.outputs[0])
r2=M(t,'ADD',M(t,'MULTIPLY',x,x),M(t,'MULTIPLY',M(t,'MULTIPLY',z,z),.55))
halo=M(t,'ADD',M(t,'EXPONENT',M(t,'MULTIPLY',r2,-.62)),M(t,'MULTIPLY',M(t,'EXPONENT',M(t,'MULTIPLY',r2,-.10)),.20))
ang=M(t,'ARCTAN2',x,z)
nz=N(t,'ShaderNodeTexNoise',noise_dimensions='2D');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=3
cmb=N(t,'ShaderNodeCombineXYZ');t.links.new(ang,cmb.inputs[0]);ph=N(t,'ShaderNodeValue');key(ph.outputs[0],[(1,0),(424,.9)])
t.links.new(ph.outputs[0],cmb.inputs[1]);t.links.new(cmb.outputs[0],nz.inputs['Vector'])
ray=M(t,'ADD',-.05,M(t,'MULTIPLY',nz.outputs[0],2.1))
tot=M(t,'MULTIPLY',halo,ray)
ramp=N(t,'ShaderNodeValToRGB');e=ramp.color_ramp.elements
e[0].color=(.0006,.003,.018,1);e[1].position=1;e[1].color=(.035,.30,.88,1)
for p,c in((.16,(.0008,.007,.055,1)),(.48,(.002,.045,.27,1))):
    q=e.new(p);q.color=c
t.links.new(tot,ramp.inputs[0]);be=N(t,'ShaderNodeEmission');t.links.new(ramp.outputs[0],be.inputs[0])
key(be.inputs[1],[(1,.15),(14,.22),(32,.46),(60,.42),(146,.42),(158,.09),(308,.09),(318,1.1),(340,.68)])
t.links.new(be.outputs[0],out.inputs[0])
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.002,.012,.05,1)

# ---------- softboxes (reflected in water/bubbles, hidden from camera)
def area(loc,rot,sx,sy,p,c):
    l=bpy.data.lights.new('a','AREA');l.shape='ELLIPSE';l.size=sx;l.size_y=sy;l.energy=p;l.color=c
    o=link(bpy.data.objects.new('a',l));o.location=loc;o.visible_camera=False
    o.rotation_euler=(Vector(rot)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return l
L=[area((-3.2,-1,2.6),(0,0,.8),.7,3.4,150,(.65,.86,1)),area((3.2,-.4,2.6),(0,0,.8),.6,3.4,130,(.45,.75,1)),
   area((0,3.5,5),(0,0,0),4,.7,170,(.6,.85,1)),area((.6,-4,4.5),(0,0,.6),2.2,.8,70,(1,.92,.8))]
for l in L:
    p=l.energy
    for f,k in((1,.4),(30,1),(146,1),(158,.25),(308,.25),(318,1.5),(340,1.1)):l.energy=p*k;l.keyframe_insert('energy',frame=f)

# ---------- liquid surface: real displaced geometry, rebuilt every frame
gx=np.concatenate([np.linspace(-9,-1.9,90)[:-1],np.linspace(-1.9,1.9,520),np.linspace(1.9,9,90)[1:]])
gy=np.concatenate([np.linspace(-6,-1.7,110)[:-1],np.linspace(-1.7,1.5,440),np.linspace(1.5,7,110)[1:]])
X,Y=np.meshgrid(gx,gy);ny2,nx2=X.shape
ii=np.arange(nx2*ny2).reshape(ny2,nx2)
fc=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4)
wm=bpy.data.meshes.new('w');wm.from_pydata(np.stack([X,Y,X*0],-1).reshape(-1,3).tolist(),[],fc.tolist())
wm.polygons.foreach_set('use_smooth',[True]*len(wm.polygons));wat=link(bpy.data.objects.new('water',wm))
m,t,out=mat('water');wm.materials.append(m)
p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.002,.03,.16,1);p.inputs['Roughness'].default_value=.035;p.inputs['IOR'].default_value=1.5
p.inputs['Coat Weight'].default_value=.6;p.inputs['Coat Roughness'].default_value=.02
t.links.new(p.outputs[0],out.inputs[0])
rng=np.random.default_rng(7);wv=[]
for i in range(26):
    k=1.6*1.17**i;th=rng.uniform(0,2*np.pi);wv.append((k*np.cos(th),k*np.sin(th),.55*np.sqrt(9.8*k)*.5,rng.uniform(0,6.28),.0062/k**.75))
R=np.sqrt((X/1.35)**2+((Y+.02)/.62)**2);TH=np.arctan2(Y/.62,X/1.35)
T0=313
jet=sum(a*np.cos(k*TH+q) for k,q,a in((9,.4,.4),(14,2.1,.35),(23,4,.35),(31,1,.2)))
jet=np.clip(jet+.15,0,None)**1.2*1.1
def water(f):
    t=f/30.;h=np.zeros_like(X)
    far=1/(1+(np.hypot(X,Y)/5)**2)
    for kx,ky,w,q,a in wv:h+=a*np.sin(kx*X+ky*Y-w*t+q)
    h*=far
    h+=.0022*np.exp(-np.abs(R-.33)*3)*np.sin(34*R-9*t)
    s=(f-T0)/30.
    if s>0:
        r0=.36+1.05*s;amp=.022*(s/.13)*np.exp(1-s/.13) if s<2 else 0
        prof=np.exp(-((R-r0*.92)/(.022+.09*s))**2)
        h+=amp*prof*(.45+1.5*jet)
        h+=.03*np.exp(-s*1.1)*np.sin(26*(R-1.05*s))*np.exp(-((R-.85*s-.2)/(.18+.55*s))**2)*min(1,s*8)
    return h
# ---------- bubbles + droplets
def ico(sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=(0,0,-50));o=bpy.context.object
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));me=o.data;bpy.data.objects.remove(o);return me
bm=ico(5);m,t,out=mat('bub');bm.materials.append(m)
lw=N(t,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
fac=M(t,'ADD',.016,M(t,'MULTIPLY',M(t,'POWER',lw.outputs[1],3.6),.9))
cr=N(t,'ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(.25,.65,1,1);e[1].color=(.55,.85,1,1)
for pp,c in((.55,(.45,.65,1,1)),(.72,(.3,.95,1,1)),(.86,(.8,.6,1,1))):e.new(pp).color=c
t.links.new(lw.outputs[1],cr.inputs[0])
bg=N(t,'ShaderNodeNewGeometry')
def spot(v,p,k):
    d=N(t,'ShaderNodeVectorMath',operation='DOT_PRODUCT');vv=Vector(v).normalized();d.inputs[1].default_value=vv;t.links.new(bg.outputs['Normal'],d.inputs[0])
    return M(t,'MULTIPLY',M(t,'POWER',M(t,'MAXIMUM',d.outputs['Value'],0.),p),k)
hi=M(t,'ADD',spot((-.55,-.62,.62),160.,2.6),M(t,'ADD',spot((-.42,-.80,.42),14.,.16),spot((.6,-.6,-.55),50.,.45)))
bl=N(t,'ShaderNodeValue');key(bl.outputs[0],[(1,.5),(30,1),(146,1),(158,.3),(308,.3),(318,1.1)])
e1=N(t,'ShaderNodeEmission');t.links.new(cr.outputs[0],e1.inputs[0]);t.links.new(M(t,'MULTIPLY',M(t,'POWER',lw.outputs[1],4.2),M(t,'MULTIPLY',bl.outputs[0],.75)),e1.inputs[1])
e2=N(t,'ShaderNodeEmission');e2.inputs[0].default_value=(.85,.95,1,1);t.links.new(M(t,'MULTIPLY',hi,bl.outputs[0]),e2.inputs[1])
tr=N(t,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.95,.98,1,1);A1=N(t,'ShaderNodeAddShader');A2=N(t,'ShaderNodeAddShader')
bk=N(t,'ShaderNodeMixShader');T2=N(t,'ShaderNodeBsdfTransparent');t.links.new(bg.outputs['Backfacing'],bk.inputs[0])
t.links.new(tr.outputs[0],A1.inputs[0]);t.links.new(e1.outputs[0],A1.inputs[1]);t.links.new(A1.outputs[0],A2.inputs[0]);t.links.new(e2.outputs[0],A2.inputs[1])
t.links.new(A2.outputs[0],bk.inputs[1]);t.links.new(T2.outputs[0],bk.inputs[2]);t.links.new(bk.outputs[0],out.inputs[0])
random.seed(11);bub=[]
def addb(x,y,r,z0,sp):
    o=link(bpy.data.objects.new('bub',bm));o.scale=(r,)*3;o.visible_shadow=False;bub.append((o,x,y,z0,sp,random.uniform(0,6.28),r))
for i in range(135):
    y=random.uniform(.35,3.6);w=1.0+.33*y;addb(random.uniform(-w,w),y,.012+.085*random.random()**3.2,random.uniform(0,3.2),random.uniform(.12,.34))
for i in range(26):   # foreground, only to the sides of the pack
    sd=random.choice((-1,1));addb(sd*random.uniform(.56,.95),random.uniform(-1.3,-.2),.010+.05*random.random()**2.5,random.uniform(0,3.2),random.uniform(.15,.4))
dm=ico(4);m,t,out=mat('drop');dm.materials.append(m)
p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.55,.82,1,1);p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.33;p.inputs['Roughness'].default_value=.0
t.links.new(p.outputs[0],out.inputs[0]);drops=[]
G=2.7
def slow(s):return s if s<.36 else .36+.40*(1-math.exp(-(s-.36)*.115/.40*1.0))+.0*s if s<9 else s
from skimage.measure import marching_cubes
JR=np.random.default_rng(5);balls=[]   # x,y,vx,vy,vz,r,birth
def crown(birth,k,nj):
    def prof(th):
        side=np.abs(np.cos(th))**.7;front=np.clip((-np.sin(th)+.30)*2.2,0,1)*np.clip((.92-np.abs(np.cos(th)))*5,0,1)
        lob=.72+.16*np.sin(5*th+1.3*birth+.6)+.12*np.sin(13*th+2+birth)+.08*np.sin(23*th)
        return (1.0+.45*side)*lob*(1-front*.72)*k
    for th in np.linspace(0,2*np.pi,900,endpoint=False):      # thin continuous sheet
        x0,y0=.49*np.cos(th),.24*np.sin(th);v=prof(th);o=.62*k*(1+.12*np.sin(7*th))
        for q in np.linspace(0,1,40)+JR.uniform(-.012,.012,40):
            n_=.0135-.0045*q+.0022*np.sin(31*th+17*q)
            w=o*(.18+.82*q**1.6);balls.append((x0,y0,w*np.cos(th),w*.75*np.sin(th),1.22*v*q,max(n_,.006),birth))
        w=o*1.0;balls.append((x0,y0,w*np.cos(th),w*.75*np.sin(th),1.23*v,.017,birth))   # thicker rim
    for th in np.linspace(0,2*np.pi,nj,endpoint=False)+JR.uniform(-.07,.07,nj):   # fingers leaving the rim
        x0,y0=.49*np.cos(th),.24*np.sin(th);v=prof(th);o=.62*k;L_=JR.uniform(.12,.55);rr=JR.uniform(.8,1.3);sw=JR.uniform(-.1,.1)
        for q in np.linspace(0,1,34):
            w=o*(1+.55*q*L_*2);balls.append((x0,y0,w*np.cos(th)+sw*q,w*.75*np.sin(th)+sw*q,1.23*v*(1+L_*q),rr*(.017*(1-q)+.007+(.009 if q>.95 else 0)),birth))
crown(0,1.0,34);balls=np.array(balls)
sm_=bpy.data.meshes.new('spl');spl=link(bpy.data.objects.new('spl',sm_))
m,t,out=mat('liq');liqm=m
p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.86,.96,1,1);p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.33;p.inputs['Roughness'].default_value=0
p.inputs['Emission Color'].default_value=(.05,.35,1,1);p.inputs['Emission Strength'].default_value=.012
t.links.new(p.outputs[0],out.inputs[0])
HV=.0085;LO=np.array([-1.15,-.75,-.03]);SH=(271,177,120)
def splash(f):
    global spl
    fld=np.zeros(SH,np.float32);t_=slow((f-T0)/30.)
    if t_>0:
        s=t_-balls[:,6];b=balls[s>0];s=s[s>0]
        P_=np.stack([b[:,0]+b[:,2]*s,b[:,1]+b[:,3]*s,b[:,4]*s-.5*G*s*s],-1);ok=(P_[:,2]>-.03)
        for (x,y,z),rr in zip(P_[ok],b[ok,5]*np.minimum(1,s[ok]*7)*np.clip(1.25-.28*s[ok],.4,1)):
            c=(np.array([x,y,z])-LO)/HV;n=int(rr*2.2/HV)+1;a=np.maximum(np.floor(c).astype(int)-n,0);e_=np.minimum(np.floor(c).astype(int)+n+2,SH)
            if (e_<=a).any():continue
            gx_,gy_,gz_=[np.exp(-((np.arange(a[i],e_[i])-c[i])*HV/max(rr,.004))**2) for i in range(3)]
            fld[a[0]:e_[0],a[1]:e_[1],a[2]:e_[2]]+=gx_[:,None,None]*gy_[None,:,None]*gz_[None,None,:]
    me=bpy.data.meshes.new('spl')
    if fld.max()>.5:
        v,fc_,_,_=marching_cubes(fld,.45);v=v*HV+LO
        me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel())
        me.loops.add(fc_.size);me.loops.foreach_set('vertex_index',fc_[:,::-1].astype(np.int32).ravel())
        me.polygons.add(len(fc_));me.polygons.foreach_set('loop_start',np.arange(0,fc_.size,3,dtype=np.int32))
        me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',[True]*len(fc_))
    me.materials.append(liqm);old=spl.data;spl.data=me;bpy.data.meshes.remove(old)
dm.materials[0]=liqm
for i in range(420):
    th=random.uniform(0,2*math.pi);x=.52*math.cos(th);y=.27*math.sin(th)
    if y<.06 and abs(x)<.52:continue
    sp=random.uniform(.15,.75);vz=2.5*random.random()**.8+.3
    o=link(bpy.data.objects.new('dr',dm));drops.append((o,x,y,sp*math.cos(th),sp*.7*math.sin(th),vz,.003+.013*random.random()**3,random.uniform(-.02,.08)))
def upd(f):
    splash(f)
    h=water(f);wm.vertices.foreach_set('co',np.stack([X,Y,h],-1).astype(np.float32).ravel());wm.update()
def anim_objs():
    for o,x,y,z0,sp,q,r in bub:
        prev=None
        for f in range(-1,427,4):
            tt=f/30;z=(z0+sp*tt)%3.4;o.location=(x+.035*math.sin(1.7*tt+q),y+.03*math.cos(1.3*tt+q),z+.02)
            s=r*min(1,z/.12+.01)*min(1,(3.4-z)/.1);o.scale=(s,)*3
            o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
    for o,x,y,vx,vy,vz,r,dl in drops:
        for f in range(T0-1,425):
            s=slow((f-T0)/30)-dl;z=vz*s-.5*G*s*s
            vis=s>0 and z>-.02;o.location=(x+vx*s,y+vy*s,z if vis else -1)
            v=abs(vz-G*s);st=1+min(1.0,v*.22);o.scale=(r/st**.5,r/st**.5,r*st) if vis else (0,0,0)
            o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
anim_objs()

# ---------- camera: never tilts, reframes with lens shift => no keystone on the pack
cd=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',cd));S.camera=cam
cam.rotation_euler=(math.pi/2,0,0);cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=70
# frame, camx, camz, view height at bottle plane, view centre x, view centre z
zb=(.669,.573,.470,.377);xb=(-.187,-.175,-.140,-.073);VB=.66
K=[(1,-.16,1.50,.92,-.10,1.53),(80,-.05,1.42,1.12,-.07,1.40),(102,-.02,1.05,1.22,-.06,1.00),(142,.02,.92,1.08,-.09,.90)]
for (f0,f1),z_,x_ in zip(((152,190),(190,228),(228,266),(266,311)),zb,xb):
    K+=[(f0+7,x_+.03,z_+.05,VB+.02,x_,z_+.055),(f1-6,x_-.02,z_+.05,VB-.03,x_+.004,z_+.048)]
K+=[(326,-.06,.55,3.12,0,.86),(424,.05,.50,3.00,0,.835)]
from scipy.interpolate import PchipInterpolator
KA=np.array(K,float);cur=PchipInterpolator(KA[:,0],KA[:,1:])
from scipy.ndimage import gaussian_filter1d
F=np.arange(-20,460);P=gaussian_filter1d(cur(np.clip(F,1,424)),2.6,axis=0)
def camset(f):
    cx,cz,vh,tx,tz=P[int(np.where(F==f)[0][0])]
    D=vh*cd.lens/36+.09;cam.location=(cx,-D,cz);cd.shift_x=(tx-cx)/vh;cd.shift_y=(tz-cz)/vh
    cd.dof.focus_distance=D-.08
    for a in('shift_x','shift_y'):cd.keyframe_insert(a,frame=f)
    cam.keyframe_insert('location',frame=f);cd.dof.keyframe_insert('focus_distance',frame=f)
for f in range(0,426):camset(f)
cd.dof.use_dof=True;cd.dof.aperture_fstop=2.4

S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.use_adaptive_sampling=True;C.adaptive_threshold=.03
C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=10;C.transparent_max_bounces=24;C.glossy_bounces=4;C.transmission_bounces=10;C.caustics_reflective=False;C.caustics_refractive=False
C.sample_clamp_indirect=6;S.render.use_persistent_data=True;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.4
S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.render.resolution_x=1080;S.render.resolution_y=1920
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
def render(f,path,pct=100,spp=48):
    C.samples=spp;S.render.resolution_percentage=pct;S.frame_set(f);upd(f);S.render.filepath=path;t=time.time();bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
