s=open('scene.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
r("S.frame_end=300","S.frame_end=424")
r("W+'/bottle2x.png'","W+'/../v2/bottle3x.png'")
r("key(em.inputs[1],[(1,.004),(48,.012),(66,.12),(78,1.0)])","""lvl=N(t,'ShaderNodeValue');key(lvl.outputs[0],[(1,.03),(10,.08),(34,1.0)])
dimv=N(t,'ShaderNodeValue');key(dimv.outputs[0],[(146,1.0),(158,.10),(308,.10),(320,1.0)])
def img(nm):
    q=N(t,'ShaderNodeTexImage');q.image=bpy.data.images.load(W+'/../v2/'+nm);q.image.colorspace_settings.name='Non-Color';q.extension='CLIP'
    c=N(t,'ShaderNodeSeparateColor');t.links.new(q.outputs[0],c.inputs[0]);return c.outputs
mA,mB,mC=img('mA.png'),img('mB.png'),img('mC.png')
SEG=[(152,190),(190,228),(228,266),(266,311)];foc=dimv.outputs[0];ks=[]
for (f0,f1),mk in zip(SEG,(mA[0],mA[1],mA[2],mB[0])):
    k=N(t,'ShaderNodeValue');key(k.outputs[0],[(f0-5,0),(f0+4,1),(f1-5,1),(f1+4,0)]);ks.append(k.outputs[0])
    foc=M(t,'MAXIMUM',foc,M(t,'MULTIPLY',mk,k.outputs[0]))
t.links.new(M(t,'MULTIPLY',lvl.outputs[0],foc),em.inputs[1])""")
cut("pos=N(t,'ShaderNodeValue');key(","def band(","pos=N(t,'ShaderNodeValue');key(pos.outputs[0],[(1,2.3),(12,2.2),(62,.6),(63,2.0),(92,1.9),(140,-.2),(141,-.9),(330,-.9),(372,2.8)])\n")
r("[(1,.05),(30,.22),(66,.5),(90,.07),(300,.07)]","[(1,.35),(20,.6),(44,.07),(146,.07),(158,.02),(308,.02),(320,.07)]")
r("[(1,.02),(60,.03),(84,.16),(300,.16)]","[(1,.35),(60,.35),(92,.42),(141,.42),(330,.2)]")
r("tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader')\nt.links.new(tex","""cur_sh=a2.outputs[0]
for k,rg,c in zip(ks,(mC[0],mC[1],mC[2],mB[1]),((1,.03,.35,1),(1,.42,.02,1),(.02,.85,.70,1),(.15,.60,1,1))):
    q=N(t,'ShaderNodeEmission');q.inputs[0].default_value=c;t.links.new(M(t,'MULTIPLY',rg,M(t,'MULTIPLY',k,1.1)),q.inputs[1])
    ad=N(t,'ShaderNodeAddShader');t.links.new(cur_sh,ad.inputs[0]);t.links.new(q.outputs[0],ad.inputs[1]);cur_sh=ad.outputs[0]
tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader')
t.links.new(tex""")
r("t.links.new(a2.outputs[0],mx.inputs[2])","t.links.new(cur_sh,mx.inputs[2])")
# backdrop halo follows the shot
r("z=M(t,'SUBTRACT',sp.outputs[2],1.75)","hz=N(t,'ShaderNodeValue');key(hz.outputs[0],[(1,2.6),(88,2.2),(150,1.6),(308,1.4),(322,1.9)]);z=M(t,'SUBTRACT',sp.outputs[2],hz.outputs[0])")
r(".62,M(t,'MULTIPLY',nz.outputs[0],.76)","-.05,M(t,'MULTIPLY',nz.outputs[0],2.1)")
r("[(1,0),(300,.55)]","[(1,0),(424,.9)]")
r("[(1,.10),(45,.22),(66,.45),(82,1.45),(105,1.0),(300,1.05)]","[(1,.25),(14,.35),(32,1.2),(60,1.0),(146,1.0),(158,.16),(308,.16),(318,1.5),(340,1.15)]")
r("((1,.10),(50,.25),(82,1.25),(110,1))","((1,.4),(30,1),(146,1),(158,.25),(308,.25),(318,1.5),(340,1.1))")
r("T0=66","T0=313")
# bubbles: rim + two soft highlights instead of reflecting the light rig
cut("gl=N(t,'ShaderNodeBsdfAnisotropic')","random.seed(11)","""cr=N(t,'ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=(.25,.65,1,1);e[1].color=(.55,.85,1,1)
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
""")
r("range(120)","range(190)");r("range(-1,303,4)","range(-1,427,4)")
# splash: merged liquid sheets/ligaments (iso-surface) + free droplets
cut("for i in range(900):","def upd(f):","""G=2.7
from skimage.measure import marching_cubes
JR=np.random.default_rng(5);balls=[]   # x,y,vx,vy,vz,r,birth
def crown(birth,k,nj):
    th0=np.linspace(0,2*np.pi,nj,endpoint=False)+JR.uniform(-.08,.08,nj)
    for th in th0:
        x0,y0=.50*np.cos(th),.25*np.sin(th);front=y0<.06 and abs(x0)<.44
        vz=(JR.uniform(1.0,2.15) if not front else JR.uniform(.35,.6))*k;ou=JR.uniform(.25,.6)*k;tw=JR.uniform(-.12,.12);rr=JR.uniform(.7,1.25)
        for q in np.linspace(.05,1,46):
            w=ou*(.25+.75*q);wob=.03*np.sin(9*q+th*5)
            balls.append((x0,y0,w*np.cos(th)+tw*q+wob,w*.8*np.sin(th)+wob,vz*q,rr*(.026*(1-q)**.8+.0085+(.010 if q>.97 else 0)),birth))
    for th in np.linspace(0,2*np.pi,230,endpoint=False):
        x0,y0=.50*np.cos(th),.25*np.sin(th);front=y0<.06 and abs(x0)<.44
        top=(.45+.13*np.sin(5*th+1)+.1*np.sin(11*th))*(.5 if front else 1)*k*1.5
        for q in np.linspace(0,1,9):balls.append((x0,y0,.32*k*(.3+.7*q)*np.cos(th),.26*k*(.3+.7*q)*np.sin(th),top*q,.017-.006*q,birth))
crown(0,1.0,30);crown(1.0,.62,24);balls=np.array(balls)
sm_=bpy.data.meshes.new('spl');spl=link(bpy.data.objects.new('spl',sm_))
m,t,out=mat('liq');liqm=m
p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.62,.86,1,1);p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.33;p.inputs['Roughness'].default_value=0
p.inputs['Emission Color'].default_value=(.05,.35,1,1);p.inputs['Emission Strength'].default_value=.05
t.links.new(p.outputs[0],out.inputs[0])
HV=.0085;LO=np.array([-1.15,-.75,-.03]);SH=(271,177,120)
def splash(f):
    global spl
    fld=np.zeros(SH,np.float32);t_=(f-T0)/30.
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
    o=link(bpy.data.objects.new('dr',dm));drops.append((o,x,y,sp*math.cos(th),sp*.7*math.sin(th),vz,.003+.013*random.random()**3,random.choice((0,0,1.0))+random.uniform(0,.08)))
""")
r("def upd(f):\n","def upd(f):\n    splash(f)\n")
r("range(T0-1,T0+36)","range(T0-1,425)");r(".5*6.2*s*s",".5*G*s*s");r("vz-6.2*s","vz-G*s")
cut("K=[(1,","from scipy.interpolate","""zb=(.669,.573,.470,.377);xb=(-.187,-.175,-.140,-.073);VB=.66
K=[(1,-.16,1.50,.92,-.10,1.53),(80,-.05,1.42,1.12,-.07,1.40),(102,-.02,1.05,1.22,-.06,1.00),(142,.02,.92,1.08,-.09,.90)]
for (f0,f1),z_,x_ in zip(((152,190),(190,228),(228,266),(266,311)),zb,xb):
    K+=[(f0+7,x_+.03,z_+.05,VB+.02,x_,z_+.055),(f1-6,x_-.02,z_+.05,VB-.03,x_+.004,z_+.048)]
K+=[(321,-.06,.55,3.12,0,.86),(424,.05,.50,3.00,0,.835)]
""")
r("np.arange(-20,340)","np.arange(-20,460)");r("np.clip(F,1,300)","np.clip(F,1,424)");r("),5,axis=0)","),2.6,axis=0)")
r("range(0,302)","range(0,426)");r("=.45*0+1.2","=2.4")
r("C.max_bounces=6","C.max_bounces=10");r("C.transmission_bounces=6","C.transmission_bounces=10")
open('scene2.py','w').write(s)
