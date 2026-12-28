import bpy,numpy as np,math,random,sys,os,time
from mathutils import Vector
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'work')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.fps=30;S.frame_start=1;S.frame_end=300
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
tex=N(t,'ShaderNodeTexImage');tex.image=bpy.data.images.load(W+'/bottle2x.png');tex.interpolation='Cubic';tex.extension='CLIP'
rim=N(t,'ShaderNodeTexImage');rim.image=bpy.data.images.load(W+'/rim.png');rim.image.colorspace_settings.name='Non-Color'
em=N(t,'ShaderNodeEmission');t.links.new(tex.outputs[0],em.inputs[0])
key(em.inputs[1],[(1,.004),(48,.012),(66,.12),(78,1.0)])
sep=N(t,'ShaderNodeSeparateXYZ');tc=N(t,'ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],sep.inputs[0])
diag=M(t,'ADD',sep.outputs[2],M(t,'MULTIPLY',sep.outputs[0],.55))
pos=N(t,'ShaderNodeValue');key(pos.outputs[0],[(6,-.6),(60,2.5),(61,-.8),(84,-.8),(118,2.8),(238,2.8),(239,-.8),(246,-.8),(284,2.8)])
def band(w):
    d=M(t,'DIVIDE',M(t,'SUBTRACT',diag,pos.outputs[0]),w)
    return M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'MULTIPLY',d,d),-1.))
re=N(t,'ShaderNodeEmission');re.inputs[0].default_value=(.16,.55,1,1)
rk=N(t,'ShaderNodeValue');key(rk.outputs[0],[(1,.05),(30,.22),(66,.5),(90,.07),(300,.07)])
rs=M(t,'MULTIPLY',rim.outputs[0],M(t,'ADD',rk.outputs[0],M(t,'MULTIPLY',band(.30),1.5)))
t.links.new(rs,re.inputs[1])
ge=N(t,'ShaderNodeEmission');ge.inputs[0].default_value=(.7,.88,1,1)
gk=N(t,'ShaderNodeValue');key(gk.outputs[0],[(1,.02),(60,.03),(84,.16),(300,.16)])
t.links.new(M(t,'MULTIPLY',band(.10),gk.outputs[0]),ge.inputs[1])
a1=N(t,'ShaderNodeAddShader');a2=N(t,'ShaderNodeAddShader')
t.links.new(em.outputs[0],a1.inputs[0]);t.links.new(re.outputs[0],a1.inputs[1])
t.links.new(a1.outputs[0],a2.inputs[0]);t.links.new(ge.outputs[0],a2.inputs[1])
tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader')
t.links.new(tex.outputs[1],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(a2.outputs[0],mx.inputs[2])
t.links.new(mx.outputs[0],out.inputs[0])

# ---------- backdrop: deep-blue studio cyc with a halo behind the product and soft rays
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,7,3),rotation=(math.pi/2,0,0));bd=bpy.context.object;bd.scale=(26,16,1)
m,t,out=mat('bd');bd.data.materials.append(m)
g=N(t,'ShaderNodeNewGeometry');sp=N(t,'ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],sp.inputs[0])
x=sp.outputs[0];z=M(t,'SUBTRACT',sp.outputs[2],1.75)
r2=M(t,'ADD',M(t,'MULTIPLY',x,x),M(t,'MULTIPLY',M(t,'MULTIPLY',z,z),.55))
halo=M(t,'ADD',M(t,'EXPONENT',M(t,'MULTIPLY',r2,-.62)),M(t,'MULTIPLY',M(t,'EXPONENT',M(t,'MULTIPLY',r2,-.10)),.20))
ang=M(t,'ARCTAN2',x,z)
nz=N(t,'ShaderNodeTexNoise',noise_dimensions='2D');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=3
cmb=N(t,'ShaderNodeCombineXYZ');t.links.new(ang,cmb.inputs[0]);ph=N(t,'ShaderNodeValue');key(ph.outputs[0],[(1,0),(300,.55)])
t.links.new(ph.outputs[0],cmb.inputs[1]);t.links.new(cmb.outputs[0],nz.inputs['Vector'])
ray=M(t,'ADD',.62,M(t,'MULTIPLY',nz.outputs[0],.76))
tot=M(t,'MULTIPLY',halo,ray)
ramp=N(t,'ShaderNodeValToRGB');e=ramp.color_ramp.elements
e[0].color=(.0006,.003,.018,1);e[1].position=1;e[1].color=(.035,.30,.88,1)
for p,c in((.16,(.0008,.007,.055,1)),(.48,(.002,.045,.27,1))):
    q=e.new(p);q.color=c
t.links.new(tot,ramp.inputs[0]);be=N(t,'ShaderNodeEmission');t.links.new(ramp.outputs[0],be.inputs[0])
key(be.inputs[1],[(1,.10),(45,.22),(66,.45),(82,1.45),(105,1.0),(300,1.05)])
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
    for f,k in((1,.10),(50,.25),(82,1.25),(110,1)):l.energy=p*k;l.keyframe_insert('energy',frame=f)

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
T0=66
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
gl=N(t,'ShaderNodeBsdfAnisotropic') ;gl.inputs['Roughness'].default_value=.02
cr=N(t,'ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(.75,.92,1,1);e[1].color=(.45,.8,1,1)
for pp,c in((.45,(.8,.8,1,1)),(.7,(.45,.95,1,1)),(.85,(.85,.7,1,1))):e.new(pp).color=c
t.links.new(lw.outputs[1],cr.inputs[0]);t.links.new(cr.outputs[0],gl.inputs[0])
gw=N(t,'ShaderNodeEmission');gw.inputs[0].default_value=(.12,.5,1,1);t.links.new(M(t,'MULTIPLY',M(t,'POWER',lw.outputs[1],5),.6),gw.inputs[1])
ad=N(t,'ShaderNodeAddShader');t.links.new(gl.outputs[0],ad.inputs[0]);t.links.new(gw.outputs[0],ad.inputs[1])
tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader');t.links.new(fac,mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(ad.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
random.seed(11);bub=[]
def addb(x,y,r,z0,sp):
    o=link(bpy.data.objects.new('bub',bm));o.scale=(r,)*3;o.visible_shadow=False;bub.append((o,x,y,z0,sp,random.uniform(0,6.28),r))
for i in range(120):
    y=random.uniform(.35,3.6);w=1.0+.33*y;addb(random.uniform(-w,w),y,.012+.085*random.random()**3.2,random.uniform(0,3.2),random.uniform(.12,.34))
for i in range(26):   # foreground, only to the sides of the pack
    sd=random.choice((-1,1));addb(sd*random.uniform(.56,.95),random.uniform(-1.3,-.2),.010+.05*random.random()**2.5,random.uniform(0,3.2),random.uniform(.15,.4))
dm=ico(4);m,t,out=mat('drop');dm.materials.append(m)
p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.55,.82,1,1);p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.33;p.inputs['Roughness'].default_value=.0
t.links.new(p.outputs[0],out.inputs[0]);drops=[]
for i in range(900):
    th=random.uniform(0,2*math.pi);r=random.uniform(.9,1.1);x=.56*math.cos(th)*r;y=.26*math.sin(th)*r-.03
    if y<.05 and abs(x)<.5:continue  # never cover the label
    sp=random.uniform(.25,1.1);vz=3.6*random.random()**1.5+.35*(1 if abs(x)>.35 else .55)
    o=link(bpy.data.objects.new('dr',dm));drops.append((o,x,y,sp*math.cos(th),sp*.7*math.sin(th),vz,.0025+.017*random.random()**4,random.uniform(-.02,.07)))
def upd(f):
    h=water(f);wm.vertices.foreach_set('co',np.stack([X,Y,h],-1).astype(np.float32).ravel());wm.update()
def anim_objs():
    for o,x,y,z0,sp,q,r in bub:
        prev=None
        for f in range(-1,303,4):
            tt=f/30;z=(z0+sp*tt)%3.4;o.location=(x+.035*math.sin(1.7*tt+q),y+.03*math.cos(1.3*tt+q),z+.02)
            s=r*min(1,z/.12+.01)*min(1,(3.4-z)/.1);o.scale=(s,)*3
            o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
    for o,x,y,vx,vy,vz,r,dl in drops:
        for f in range(T0-1,T0+36):
            s=(f-T0)/30-dl;z=vz*s-.5*6.2*s*s
            vis=s>0 and z>-.02;o.location=(x+vx*s,y+vy*s,z if vis else -1)
            v=abs(vz-6.2*s);st=1+min(1.0,v*.22);o.scale=(r/st**.5,r/st**.5,r*st) if vis else (0,0,0)
            o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
anim_objs()

# ---------- camera: never tilts, reframes with lens shift => no keystone on the pack
cd=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',cd));S.camera=cam
cam.rotation_euler=(math.pi/2,0,0);cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=70
# frame, camx, camz, view height at bottle plane, view centre x, view centre z
K=[(1,-.10,.16,1.75,-.03,.62),(60,-.04,.20,2.15,-.01,.80),(105,.05,.42,2.75,0,.90),(135,.08,.62,2.55,0,.92),
   (168,.05,.90,1.42,-.10,.92),(186,.0,.86,1.28,-.12,.82),(228,-.05,.62,1.28,-.10,.52),(268,0,.48,2.62,0,.86),(300,0,.46,2.52,0,.86)]
from scipy.interpolate import PchipInterpolator
KA=np.array(K,float);cur=PchipInterpolator(KA[:,0],KA[:,1:])
from scipy.ndimage import gaussian_filter1d
F=np.arange(-20,340);P=gaussian_filter1d(cur(np.clip(F,1,300)),5,axis=0)
def camset(f):
    cx,cz,vh,tx,tz=P[int(np.where(F==f)[0][0])]
    D=vh*cd.lens/36+.09;cam.location=(cx,-D,cz);cd.shift_x=(tx-cx)/vh;cd.shift_y=(tz-cz)/vh
    cd.dof.focus_distance=D-.08
    for a in('shift_x','shift_y'):cd.keyframe_insert(a,frame=f)
    cam.keyframe_insert('location',frame=f);cd.dof.keyframe_insert('focus_distance',frame=f)
for f in range(0,302):camset(f)
cd.dof.use_dof=True;cd.dof.aperture_fstop=.45*0+1.2

S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.use_adaptive_sampling=True;C.adaptive_threshold=.03
C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=6;C.transparent_max_bounces=24;C.glossy_bounces=4;C.transmission_bounces=6;C.caustics_reflective=False;C.caustics_refractive=False
C.sample_clamp_indirect=6;S.render.use_persistent_data=True;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.4
S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.render.resolution_x=1080;S.render.resolution_y=1920
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
def render(f,path,pct=100,spp=48):
    C.samples=spp;S.render.resolution_percentage=pct;S.frame_set(f);upd(f);S.render.filepath=path;t=time.time();bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
