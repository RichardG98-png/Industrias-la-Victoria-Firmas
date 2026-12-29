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
