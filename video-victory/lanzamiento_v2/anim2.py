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
 (5.85,2.90,-.01,1.03,.88,0),(10.5,2.80,-.01,1.00,.86,.04),(11.9,3.05,0,1.06,.88,0),(15.4,2.97,0,1.05,.88,-.03),(16.15,.62,-.15,.47,.50,-.10),(17.2,.52,-.17,.475,.48,-.17),(17.74,.06,-.232,.469,.469,-.232),(20.0,.06,-.232,.469,.469,-.232),
 (20.75,1.12,-.08,.46,.55,-.02),(21.35,.86,-.10,.41,.46,-.06),(21.95,.06,-.161,.377,.377,-.161),(23.2,.06,-.161,.377,.377,-.161),(24.9,1.35,-.02,.55,.6,0),(25.6,1.55,-.01,.62,.58,0),(26.5,3.62,0,.90,.55,0),(28.4,3.50,0,.885,.55,0),(30.0,3.49,0,.884,.55,0)])
G_=np.arange(-30,931);cv=PchipInterpolator(KC[:,0],np.column_stack([np.log(KC[:,1]),KC[:,2:]]));CP=gaussian_filter1d(cv(np.clip(G_/30,0,30)),2.2,axis=0)
def camstate(f):
    p=CP[f+30];return float(np.exp(p[0])),*map(float,p[1:])   # vh,tx,tz,cz,cx
def V(t,v=0):n=N(t,'ShaderNodeValue');n.outputs[0].default_value=v;return n.outputs[0]
# --- reveal follows the light sweep in scene 1
bt_=MATS['bottle'].node_tree;old=em.inputs[1].links[0].from_socket;REV=V(bt_);rv=clampm(bt_,M(bt_,'MULTIPLY',M(bt_,'SUBTRACT',pos.outputs[0],diag),2.2))
BST=M(bt_,'MAXIMUM',M(bt_,'MAXIMUM',M(bt_,'MULTIPLY',mA[0],ks[0]),M(bt_,'MULTIPLY',mA[1],ks[1])),M(bt_,'MAXIMUM',M(bt_,'MULTIPLY',mA[2],ks[2]),M(bt_,'MULTIPLY',mB[0],ks[3])))
ANY=clampm(bt_,M(bt_,'ADD',M(bt_,'ADD',ks[0],ks[1]),M(bt_,'ADD',ks[2],ks[3])));ALL=M(bt_,'MAXIMUM',M(bt_,'MAXIMUM',mA[0],mA[1]),M(bt_,'MAXIMUM',mA[2],mB[0]))
OFF=M(bt_,'SUBTRACT',1.,M(bt_,'MULTIPLY',M(bt_,'MULTIPLY',ANY,M(bt_,'SUBTRACT',ALL,M(bt_,'MINIMUM',ALL,BST))),.30))
bt_.links.new(M(bt_,'MULTIPLY',M(bt_,'ADD',M(bt_,'MAXIMUM',old,M(bt_,'MULTIPLY',REV,rv)),M(bt_,'MULTIPLY',BST,.30)),OFF),em.inputs[1])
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
    g=N(t,'ShaderNodeHueSaturation');g.inputs['Color'].default_value=col;t.links.new(M(t,'ADD',.74,M(t,'MULTIPLY',w,.30)),g.inputs['Saturation']);t.links.new(M(t,'ADD',.36,M(t,'MULTIPLY',w,.69)),g.inputs['Value']);t.links.new(g.outputs[0],p.inputs['Base Color'])
    wv=M(t,'MULTIPLY',M(t,'SINE',M(t,'MULTIPLY',u,1100.)),M(t,'SINE',M(t,'MULTIPLY',v,330.)));cr_=noise(t,uv,14,3.5,4);b=N(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.006
    t.links.new(M(t,'ADD',M(t,'MULTIPLY',noise(t,uv,420,420,2),.10),M(t,'MULTIPLY',cr_,1.6)),b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal']);p.inputs['Emission Color'].default_value=(1,.40,.03,1)
    z=M(t,'DIVIDE',ed,.012);tr_=M(t,'MULTIPLY',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'ABSOLUTE',ed),-16.)),M(t,'MULTIPLY',M(t,'LESS_THAN',ed,0.),.22))
    t.links.new(M(t,'MULTIPLY',M(t,'ADD',M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'MULTIPLY',z,z),-1.)),tr_),H['am']),p.inputs['Emission Strength']);t.links.new(p.outputs[0],o.inputs[0]);return m,H
CLO=[cloth2((.78,.010,.018,1)),cloth2((.98,.60,.008,1)),cloth2((.88,.008,.30,1))];WIPE=cloth2((.88,.008,.30,1))
TE=[np.load(f'tee/t{k}.npz') for k in(1,2,3)];TE=[{k:z[k] for k in z.files} for z in TE]
import scipy.sparse as _sp
def _relax(z,it=7):   # removes vertex-scale buckling, keeps the folds
    T_=z['tri'];n=len(z['rest']);i=np.r_[T_[:,0],T_[:,1],T_[:,2]];j=np.r_[T_[:,1],T_[:,2],T_[:,0]];A_=_sp.coo_matrix((np.ones(len(i)),(i,j)),(n,n)).tocsr();A_=((A_+A_.T)>0).astype(float);A_=_sp.diags(1/np.asarray(A_.sum(1)).ravel())@A_;c=z['co'].transpose(1,0,2).reshape(n,-1)
    for _ in range(it):c=c+.55*(A_@c-c);c=c-.0*c
    z['co']=np.asarray(c).reshape(n,-1,3).transpose(1,0,2)
for z in TE:_relax(z)
def tee(i,f,at,sc_,yaw,mt):
    z=TE[i];n=len(z['co']);f=float(np.clip(f,0,n-1.001));a=int(f);P_=z['co'][a]*(1-(f-a))+z['co'][a+1]*(f-a);c_,s_=math.cos(yaw),math.sin(yaw);P_=np.stack([P_[:,0]*c_-P_[:,1]*s_,P_[:,0]*s_+P_[:,1]*c_,P_[:,2]*.86],1)*sc_+np.array(at)
    rs=z['rest'];o=obj(P_,z['tri'],np.stack([rs[:,1],rs[:,0]+.5],1),mt,'tee');sb=o.modifiers.new('s','SUBSURF');sb.levels=sb.render_levels=1;so=o.modifiers.new('k','SOLIDIFY');so.thickness=.0035
    for k_,rad,w in(('neck',.0062,1),('hem',.0030,0),('cL',.0030,0),('cR',.0030,0)):
        FB=[P_[z[k_+x]] for x in 'FB'];L_=np.vstack([FB[0],FB[1][::-1][1:-1]]) if np.linalg.norm(FB[0][-1]-FB[1][-1])<1e-6 else np.vstack([FB[0],FB[1][1:-1]])
        tube(L_,rad*sc_*(1 if w else 1),1.9 if w else 1.5,mt,.97 if w else .02)
def tube(L_,rad,fl,mt,uc):   # closed ribbed edge following the cloth
    n=len(L_);L_=(np.roll(L_,1,0)+2*L_+np.roll(L_,-1,0))/4;T_=np.roll(L_,-1,0)-np.roll(L_,1,0);T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9;ax=np.array([0,0,1.]) if abs(T_[:,2]).mean()<.6 else np.array([1.,0,0]);A_=ax-T_*(T_@ax)[:,None];A_/=np.linalg.norm(A_,axis=1)[:,None]+1e-9;B_=np.cross(T_,A_)
    a=np.linspace(0,2*np.pi,11)[:,None,None];Q=L_[None]+rad*(fl*np.cos(a)*A_[None]+np.sin(a)*B_[None]);Q=np.concatenate([Q,Q[:,:1]],1);c_,f_,u_=grid(Q);u_=u_*[0,1]+[uc,0];obj(c_,f_,u_,mt,'rib')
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
def orbmat():
    m,t,o=newmat('orbh');lw_=N(t,'ShaderNodeLayerWeight');lw_.inputs[0].default_value=.5;c=M(t,'SUBTRACT',1.,lw_.outputs[1]);a=clampm(t,M(t,'ADD',M(t,'MULTIPLY',M(t,'POWER',c,1.6),.45),M(t,'POWER',c,7.)));cr_=N(t,'ShaderNodeValToRGB');t.links.new(c,cr_.inputs[0]);E_=cr_.color_ramp.elements;E_[0].color=(.02,.20,1,1);E_[1].color=(1,1,1,1);E_[1].position=.97;q=E_.new(.80);q.color=(.10,.58,1,1)
    e=N(t,'ShaderNodeEmission');t.links.new(cr_.outputs[0],e.inputs[0]);t.links.new(M(t,'ADD',.55,M(t,'MULTIPLY',M(t,'POWER',c,16.),1.8)),e.inputs[1]);tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader');t.links.new(a,mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
ORH=orbmat()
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
# --- jersey knit built from individual fibres
def fibmat():
    m,t,o=newmat('fibra');g=N(t,'ShaderNodeNewGeometry');s_=N(t,'ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],s_.inputs[0]);x,y,z=s_.outputs;H=dict(gr=V(t,0),cut=V(t,0),thr=V(t,.5),w0=V(t,-9),w1=V(t,-9),w2=V(t,-9),wk=V(t,0))
    p=N(t,'ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.75;p.inputs['Specular IOR Level'].default_value=.18
    def n3(sc_,det,off):
        n=N(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=det;n.inputs['Distortion'].default_value=.5;mp=N(t,'ShaderNodeMapping');mp.inputs['Location'].default_value=(off,off*.3,0);mp.inputs['Scale'].default_value=(1,1,.35);t.links.new(g.outputs['Position'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    yy_=M(t,'MULTIPLY',M(t,'SUBTRACT',y,.02),.80);r_=M(t,'SQRT',M(t,'ADD',M(t,'MULTIPLY',x,x),M(t,'MULTIPLY',yy_,yy_)))
    sh=M(t,'SUBTRACT',H['gr'],M(t,'ADD',r_,M(t,'MULTIPLY',M(t,'SUBTRACT',n3(3.2,6,3),.5),.42)));sh=M(t,'SUBTRACT',sh,M(t,'MULTIPLY',clampm(t,M(t,'MULTIPLY',M(t,'SUBTRACT',n3(7.5,3,9),H['thr']),9.)),H['cut']))
    a=clampm(t,M(t,'MULTIPLY',sh,9.));core=clampm(t,M(t,'MULTIPLY',sh,2.6));c1=N(t,'ShaderNodeMix',data_type='RGBA');c1.inputs[6].default_value=(.30,.105,.018,1);c1.inputs[7].default_value=(.085,.022,.005,1);t.links.new(core,c1.inputs[0])
    ob=N(t,'ShaderNodeHairInfo');cl=N(t,'ShaderNodeMix',data_type='RGBA');cl.inputs[6].default_value=(.58,.66,.76,1);cl.inputs[7].default_value=(.80,.85,.90,1);t.links.new(ob.outputs['Random'],cl.inputs[0])
    mx=N(t,'ShaderNodeMix',data_type='RGBA');t.links.new(cl.outputs[2],mx.inputs[6]);t.links.new(c1.outputs[2],mx.inputs[7]);t.links.new(M(t,'MULTIPLY',a,.95),mx.inputs[0]);t.links.new(mx.outputs[2],p.inputs['Base Color'])
    r0=M(t,'SQRT',M(t,'ADD',M(t,'MULTIPLY',x,x),M(t,'MULTIPLY',y,y)));em_=None
    for w in('w0','w1','w2'):
        q=M(t,'DIVIDE',M(t,'SUBTRACT',r0,H[w]),.07);e_=M(t,'EXPONENT',M(t,'MULTIPLY',M(t,'MULTIPLY',q,q),-1.));em_=e_ if em_ is None else M(t,'ADD',em_,e_)
    p.inputs['Emission Color'].default_value=(.10,.55,1,1);t.links.new(M(t,'MULTIPLY',em_,H['wk']),p.inputs['Emission Strength']);t.links.new(p.outputs[0],o.inputs[0]);return m,H
KM,KH=fibmat();RK_=np.random.default_rng(9);KW,KR=.36,.215
def yarn(nst,row):
    n=nst*36+1;t_=np.linspace(0,2*np.pi*nst,n);x=KW*(t_/(2*np.pi)-nst/2)+.21*KW*np.sin(2*t_);y=row*KR-.0*t_-.80*KR*np.cos(t_)+.006*np.sin(.7*t_+row);z=-.050*np.cos(2*t_)+.010*np.sin(.9*t_+1.7*row);return np.stack([x,y,z],1)
def bundle(L_,R_,nf,ply=3,rnd=RK_):
    T_=np.gradient(L_,axis=0);ds=np.linalg.norm(T_,axis=1);T_/=ds[:,None];s_=np.cumsum(ds);up=np.array([0,0,1.]);A_=np.cross(T_,up);A_/=np.linalg.norm(A_,axis=1)[:,None]+1e-9;B_=np.cross(T_,A_);o=[];rp=R_*.52
    for k in range(nf):
        pl=k%ply;a1=2*np.pi*pl/ply+s_*17;rr=rp*.98*np.sqrt(rnd.random())*(1+.10*np.sin(s_*rnd.uniform(6,16)+rnd.uniform(0,6)));a2=rnd.uniform(0,2*np.pi)+s_*rnd.uniform(24,34);ca_=R_*.50*np.cos(a1)+rr*np.cos(a2);sa_=R_*.50*np.sin(a1)+rr*np.sin(a2);o.append(L_+ca_[:,None]*A_+sa_[:,None]*B_)
    for k in range(nf//5):   # loose fluff
        i=rnd.integers(5,len(L_)-14);m_=rnd.integers(8,13);u=np.linspace(0,1,len(L_))[:, None]*0;idx=np.linspace(i,i+m_,len(L_));j=idx.astype(int).clip(0,len(L_)-2);f_=(idx-j)[:,None];C_=L_[j]*(1-f_)+L_[j+1]*f_;a=rnd.uniform(0,6.28);h=np.sin(np.linspace(0,np.pi,len(L_)))[:,None]*rnd.uniform(.3,1.1)*R_+R_*.85;v_=np.linspace(0,rnd.uniform(1,3),len(L_))[:,None];o.append(gaussian_filter1d(C_+h*(np.cos(a+v_)*A_[j]+np.sin(a+v_)*B_[j]),len(L_)/18,axis=0,mode='nearest'))
    return o
def hairs(cur,rad,mt,name):
    n=len(cur);m_=len(cur[0]);h=bpy.data.hair_curves.new(name);h.add_curves([m_]*n);h.position_data.foreach_set('vector',np.asarray(cur,np.float32).ravel());at=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',np.full(n*m_,rad,np.float32));h.materials.append(mt);return link(bpy.data.objects.new(name,h))
KNO=[]
import os
if not os.environ.get('NOKNIT'):
    cu=[]
    for row in range(-9,16):cu+=bundle(yarn(8,row),.062,150)
    KNO=[hairs(cu,.00165,KM,'knit')]
    m_,t_,o_=newmat('nucleo');p=N(t_,'ShaderNodeBsdfDiffuse');p.inputs[0].default_value=(.05,.09,.16,1);t_.links.new(p.outputs[0],o_.inputs[0]);v_,u_=np.mgrid[-2.4:4:4j,-2.2:2.2:4j];KNO.append(obj(*grid(np.stack([u_,v_,0*u_-.17],-1)),m_,'fondo'));extra.clear()
for o in KNO:o.hide_render=True
# lumps of dirt with irregular shape
_v,_q=IC[3];_h=1+.30*np.sin(3.1*_v[:,0]+1.3)*np.cos(2.7*_v[:,1])+.22*np.sin(6.3*_v[:,1]+4*_v[:,2]);IC['g']=(_v*_h[:,None]*[1.15,.9,.8],_q)
from mathutils import noise as _mn
def _lump(sd):
    v=np.array([p*(1+.55*_mn.noise(Vector(p*1.3+sd))+.35*_mn.noise(Vector(p*3.1+sd))+.20*_mn.noise(Vector(p*7+sd))) for p in _v]);q,_=np.linalg.qr(np.random.default_rng(sd).normal(size=(3,3)));return v@q*[1.1,.95,.75]
for _i in range(12):IC[f'g{_i}']=(_lump(_i+1),_q)
def lumps(P_,r,mt):
    for i in range(12):cloud(P_[i::12],r[i::12],mt,f'g{i}')
gr0=RK_.random((150,6))
m_,t_,o_=newmat('barro');p=N(t_,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(.13,.042,.010,1);p.inputs['Roughness'].default_value=.7;t_.links.new(p.outputs[0],o_.inputs[0]);MUD=m_
for q in list(TRL):q[0].cycles.emission_sampling='NONE'
for q in(ORH,WHT[0],TGL[0]):q.cycles.emission_sampling='NONE'
for o in bpy.data.objects:
    if o.animation_data:o.animation_data_clear()
RP=np.random.default_rng(21);NP=520;pu=RP.random(NP);pa=RP.normal(0,.3,NP);pq=RP.random(NP);pr=.0022+.0072*RP.random(NP)**3;pz=RP.normal(0,.06,NP)
gx_=RP.uniform(-.85,.85,170);gy_=RP.uniform(-.55,.45,170);gp=RP.random(170);gr_=.004+.008*RP.random(170)**2
ca,cr2,ch,cs=RP.uniform(0,6.28,140),RP.random(140)**.6,RP.random(140),.0025+.005*RP.random(140)
BUBM=bm.materials[0];NB=150;bx,by_,bdp,bsz,bph=RP.uniform(-.62,.62,NB),RP.uniform(0,1.25,NB),RP.uniform(.45,1.7,NB),.012+.085*RP.random(NB)**2.2,RP.uniform(0,6.28,NB)
tq=[(RP.uniform(0,6.28,16),RP.random(16),RP.random(16)) for _ in GPOS]
HX=dict(z0=.12,z1=1.58,turns=2.35,rx=.54,ry=.36,w=.115)
def spiral(t):
    P_=helix(HX['z0'],HX['z1'],HX['turns'],-2.2-.75*(t-6.4),HX['rx'],HX['ry'],HX['w'],wob=.02);n=P_.shape[1];u=np.linspace(0,1,n);x0,z0=ipos(0);k=np.clip(1-u/.13,0,1)**1.6;k=(k*k*(3-2*k))[None,:,None];v=np.linspace(-.5,.5,P_.shape[0])[:,None]
    I=np.stack([np.full(P_.shape[:2],x0),np.full(P_.shape[:2],-.14),z0+v*.02*np.ones(n)],-1);return P_*(1-k)+I*k
def setframe(f):
    t=f/30.
    for o in extra:
        me=o.data;bpy.data.objects.remove(o)
        if me.users==0:bpy.data.meshes.remove(me)
    extra.clear();vh,tx,tz,cz,cx=camstate(f);D=vh*cd.lens/36+.09
    mac=17.74<=t<20.0;knt=21.95<=t<25.6;mak=mac or knt
    for o in(bot,bd):o.hide_render=mak
    wat.hide_render=mak or 16.4<t<20.9
    for o in MAC:o.hide_render=not mac
    for i,(e_,l) in enumerate(GER):
        for o in l:o.hide_render=not mac
    for o in KNO:o.hide_render=not knt
    cd.lens=70
    # look
    focs=[max(win(3.60,3.72,4.62,4.95,t),win(5.0,5.2,10.55,10.85,t)),max(win(3.80,3.92,4.62,4.95,t),win(10.8,11.05,15.9,16.15,t)),max(win(4.0,4.12,4.62,4.95,t),win(16.1,16.25,20.15,20.6,t)),max(win(4.2,4.32,4.62,4.95,t),win(20.45,20.7,21.95,22.05,t))]
    for q,v_ in zip(ks,focs):q.default_value=v_
    d2=win(3.35,3.6,4.7,5.0,t);d3=win(4.9,5.25,25.55,26.05,t);dimv.outputs[0].default_value=1.
    lvl.outputs[0].default_value=.004+.996*sm(1.35,1.75,t);REV.default_value=1-sm(1.6,1.8,t)
    sw=-.3+2.35*sm(.40,1.55,t)
    if t>=1.8:sw=-9
    if 3.0<t<3.7:sw=2.0-2.2*sm(3.0,3.7,t)
    if t>26.6:sw=-.8+3.6*sm(26.7,28.1,t)
    pos.outputs[0].default_value=sw;gk.outputs[0].default_value=.8 if t<2 else .55 if t<4 else .32
    rk.outputs[0].default_value=.95*sm(.03,.45,t)*(1-sm(1.3,1.8,t))+.05*sm(1.3,1.8,t)
    be.inputs[1].default_value=.05+.40*sm(1.25,1.7,t)+.04*d3+.62*win(25.75,26.2,26.4,27.4,t)+.24*sm(26,27,t);hz.outputs[0].default_value=tz*1.15+.55;ph.outputs[0].default_value=t*.035
    be.inputs[1].default_value=max(.02,be.inputs[1].default_value)
    bl.outputs[0].default_value=.35+.45*sm(1.2,1.8,t)-.20*d3+.05
    li=.15+.85*sm(1.2,1.7,t)
    for l,e_ in zip(L,EN):l.energy=e_*li
    bl.outputs[0].default_value=max(bl.outputs[0].default_value,1.1*win(24.5,24.8,25.6,26.2,t))
    # camera
    cd.shift_x=(tx-cx)/vh;cd.shift_y=(tz-cz)/vh;cam.location=(cx,-D,cz);cam.rotation_euler=(math.pi/2,0,0);cd.dof.focus_distance=max(D-.09,.02);cd.dof.aperture_fstop=4 if 20<t<22 else 2.4
    if not mak:
        for q,(o,x,y,z0,sp,ph_,r) in enumerate(bub):
            z=(z0+sp*t)%3.4;o.location=(x+.035*math.sin(1.7*t+ph_),y+.03*math.cos(1.3*t+ph_),z+.02);o.scale=(r*min(1,z/.12+.01)*min(1,(3.4-z)/.1),)*3
            o.hide_render=(t<20.7 or t>25.4) and False
            if vh<.9 or 20.0<t<22:o.hide_render=y<0
    else:
        for b in bub:b[0].hide_render=True
    if not wat.hide_render:
        wm.vertices.foreach_set('co',np.stack([X,Y,water(f)],-1).astype(np.float32).ravel());wm.update()
    splash(f);vis=t*30>scene2.T0
    for o,x,y,vx,vy,vz,r,dl in drops:
        s=slow((f-scene2.T0)/30)-dl;z=vz*s-.5*G*s*s;o.hide_render=not(vis and s>0 and z>-.02)
        if not o.hide_render:o.location=(x+vx*s,y+vy*s,z);k_=1+min(1.,abs(vz-G*s)*.22);o.scale=(r/k_**.5,r/k_**.5,r*k_)
    # icons at 110 %
    if not mak:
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
        cfg=((-.46,.27,1.90,.74,13.65,-5.6),(.50,.30,1.40,.76,14.0,.9),(-.53,.17,.86,.74,14.35,-2.6))
        for i,(x0_,y0_,z0_,sc_,st,a0) in enumerate(cfg):
            dl=.13*i;q=eo(10.88+dl,12.2+dl,t);o_=sm(15.35,16.05,t);sg=-1 if x0_<0 else 1;an=(1-q)*2.4*sg+.10*math.sin(.8*(t-11)+2*i);c_,s_=math.cos(an),math.sin(an);X0,Y0=x0_*(1+1.1*(1-q)),y0_+.05
            qx=X0*c_-Y0*s_*1.2+sg*1.3*o_;qy=max(.17,abs(X0*s_*.8+Y0*c_));qz=z0_-.35*(1-q)*(1 if i else -1)+.022*math.sin(1.4*t+2*i)
            fr=-.12+1.3*sm(st,st+1.15,t);sset(CLO[i][1],front=fr,dull=sm(12.15+.15*i,13.2+.15*i,t),am=2.0*win(st-.05,st+.15,st+1.0,st+1.2,t));tee(i,(t-10.85)*30+35,(qx,qy,qz),sc_/.60,-.30*sg+(1-q)*2.2*sg+.16*math.sin(1.1*(t-11)+i),CLO[i][0])
            s0=st-.42
            if s0<t<st+.12:
                x0,z0=ipos(1);u=np.linspace(max(0,(t-s0)/.42-.6),min(1,(t-s0)/.42),40);u=u*u*(3-2*u);E_=np.array([qx,qy-.2,qz-.55*sc_]);A_=np.array([x0,-.15,z0]);Mi=(A_+E_)/2+np.array([-.12 if sg<0 else .10,-.35,-.05]);T_=((1-u)**2)[:,None]*A_+(2*u*(1-u))[:,None]*Mi+(u**2)[:,None]*E_;trail(T_,.018,TRL[3+i],off=t*3);cloud([T_[-1]],[.012],AMO[0],3)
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
    # 6 — spheres leave the icon, then the super-macro of the knit
    if 21.2<t<21.95:
        x0,z0=ipos(3)
        for k in range(3):
            q=sm(21.2+.08*k,21.85+.05*k,t);a=k*2.094+4*(t-21.2);R_=.10*q*min(1,vh/.7);T_=[(x0+R_*u*math.cos(a-1.4*(1-u)),-.15-.12*q*u,z0+R_*u*math.sin(a-1.4*(1-u))) for u in np.linspace(.15,1,30)];trail(T_,.012*min(1,vh/.6),TRL[k],off=t*3);cloud([T_[-1]],[.020*q*min(1,vh/.6)],ORH,3)
    if knt:
        s=t-21.95;h=1.15+.75*eo(0,1.3,s)+.05*s;loc=Vector((.22-.09*s,-1.75+.10*s,h));tg=Vector((0,.03*s-.02,0));cam.location=loc;cam.rotation_euler=(tg-loc).to_track_quat('-Z','Y').to_euler();cd.shift_x=cd.shift_y=0;cd.dof.focus_distance=(tg-loc).length;cd.dof.aperture_fstop=.55
        for l,k_ in zip(L,(.95,.30,.80,.16)):l.energy=150*k_
        IT=(23.1,23.9,24.7);HP=np.array([(-.10,.16,.10),(.16,-.12,.10),(0,.04,.10)]);c1,c2,c3=(sm(a,a+b,t) for a,b in zip(IT,(.30,.45,.5)))
        sset(KH,gr=.47-.05*c2-.75*c3,cut=.75*c1,thr=.60-.12*c1-.14*c2,w0=-.05+1.5*eo(0,1,t-IT[0]) if t>IT[0] else -9,w1=-.05+1.5*eo(0,1,t-IT[1]) if t>IT[1] else -9,w2=-.05+1.5*eo(0,1,t-IT[2]) if t>IT[2] else -9,wk=.55*max([math.exp(-3.2*(t-a)) if t>a else 0 for a in IT]))
        for k in range(3):
            def pt(tt):
                a=k*2.094+.8+2.7*(tt-22);O=np.array([.30*math.cos(a),-.06+.25*math.sin(a),.26+.05*math.sin(2*a+k)]);q=sm(21.9,22.5+.1*k,tt);O=O*[1,1,1]+np.array([0,-.35,.75])*(1-q);d_=float(np.clip((tt-(IT[k]-.30))/.30,0,1))**2.1;return O*(1-d_)+HP[k]*d_
            if t<IT[k]:T_=[pt(t-q) for q in np.linspace(.26,0,40)];trail(T_,.020,TRL[k],off=t*4);cloud([T_[-1]],[.075],ORH,5)
        g_=gr0;q1=np.clip((t-IT[0])/.7,0,1);q2=np.clip((t-IT[1]-.25*g_[:,2])/.8,0,1);q3=np.clip((t-IT[2]-.35*g_[:,3])/.22,0,1);a=6.283*g_[:,0];R_=.42*np.sqrt(g_[:,1])*(1+.35*q1+.25*q2)
        P_=np.stack([R_*np.cos(a),.02+1.1*R_*np.sin(a),.055+.06*np.sin(np.pi*q1)*g_[:,4]+q2**.7*(.05+.42*g_[:,5])+.012*np.sin(4*t+20*g_[:,0])],-1);rs_=(.004+.016*g_[:,3]**3)*sm(IT[0],IT[0]+.25,t);lumps(P_,rs_*(1-q3),MUD)
        P_[:,2]+=.75*np.clip(t-IT[2]-.1,0,2)**1.5*(.4+g_[:,4]);cloud(P_,(.010+.045*g_[:,2]**2)*q3,BUBM,3)
    # 6→7 — bubbles fill the frame, then part
    if 24.75<t<27.2:
        op=sm(25.62,26.9,t);u=np.clip((t-24.75-.35*bph/6.28)/.95,0,1);ys=-1.05+(by_*1.62)*(1-(1-u)**2)+.10*(t-25);xs=bx+.02*np.sin(3*t+bph);sx=np.sign(xs+1e-3);xs=xs+sx*op*(1.0+.5*np.abs(xs));dw=bdp*36/70
        P_=np.stack([cx+(cd.shift_x+xs*.9)*dw,-D+bdp,cz+(cd.shift_y+ys)*dw],-1) if not knt else np.array(cam.matrix_basis.translation)+np.stack([xs*.9*dw,ys*dw,-bdp],-1)@np.array(cam.rotation_euler.to_matrix()).T;keep=1.;cloud(P_,bsz*dw*(1.7 if knt else 1.05)*np.clip(u*3,0,1)*keep*(1-sm(26.7,27.2,t)),BUBM,3)
def out(f,path,pct,spp):
    t0=time.time();setframe(f);C.samples=spp;S.render.resolution_percentage=pct;S.render.filepath=path;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)
