import sys,numpy as np,bpy,math,time
from scipy.spatial import Delaunay
import cv2
class Path:
    def __init__(s,p):s.p=np.float32(p).reshape(-1,1,2)
    def contains_points(s,q):return np.array([cv2.pointPolygonTest(s.p,(float(a),float(b)),False)>0 for a,b in q])
X2=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
seed=int(sys.argv[1]);NFR=int(sys.argv[2]) if len(sys.argv)>2 else 205
D=.0155;q=lambda *a:np.array(a,float)
def seg(a,b,n=None):
    n=n or max(2,int(round(np.linalg.norm(b-a)/D)));return a+(b-a)*np.linspace(0,1,n+1)[:,None]
NS,SH,CT,CB,AP,HM=q(.105,.985),q(.265,.935),q(.475,.735),q(.395,.635),q(.272,.735),q(.268,0)
def bez(a,c,b,n):t=np.linspace(0,1,n)[:,None];return (1-t)**2*a+2*t*(1-t)*c+t*t*b
top=np.vstack([seg(NS,SH)[:-1],seg(SH,CT)]);cuff=seg(CT,CB)[1:-1];under=np.vstack([seg(CB,AP)[:-1],bez(AP,q(.255,.70),q(.262,.60),7)[:-1],seg(q(.262,.60),HM)])
mir=lambda p:p*[-1,1]
def panel(depth):
    hem=seg(HM,mir(HM))[1:-1];nk=[];n=19;a=np.linspace(np.pi,2*np.pi,n)[1:-1];nk=np.stack([.105*np.cos(a),.985+depth*np.sin(a)],1)   # left->right
    R=np.vstack([top,cuff,under]);L=mir(R)[::-1];loop=np.vstack([R,hem,L,nk]);nR=len(R);seam=np.r_[np.arange(len(top)),len(top)+len(cuff)+np.arange(len(under))]
    seam=np.r_[seam,nR+len(hem)+(nR-1-seam[::-1])];pth=Path(loop)
    xs=np.arange(-.5,.5,D);ys=np.arange(0,1,D*.866);g=np.array([(x+(j%2)*D/2,y) for j,y in enumerate(ys) for x in xs]);g=g[pth.contains_points(g)]
    dd=np.min(np.linalg.norm(g[:,None]-loop[None],axis=2),1);g=g[dd>D*.62];P=np.vstack([loop,g]);T=Delaunay(P).simplices;T=T[pth.contains_points(P[T].mean(1))]
    ar=np.abs(X2(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]));T=T[ar>1e-6];s=P[seam];ds=np.min(np.linalg.norm(P[:,None]-s[None],axis=2),1);ds[seam]=0
    b=np.sqrt(np.clip(1-(1-np.clip(ds/.24,0,1))**2,0,1));return P,T,seam,b,dict(neck=np.r_[nR+len(hem)+nR-1,nR+len(hem)+nR+np.arange(len(nk)),0],hem=np.arange(nR-1,nR+len(hem)+1),cR=np.arange(len(top)-1,len(top)+len(cuff)+1),cL=nR+len(hem)+(nR-1-np.arange(len(top)-1,len(top)+len(cuff)+1)))
F,B=panel(.105),panel(.030)
def orient(P,T,s):
    c=X2(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);T=T.copy();f=(c*s)<0;T[f]=T[f][:,::-1];return T
nF=len(F[0]);mp=np.full(len(B[0]),-1);mp[B[2]]=F[2];new=np.where(mp<0)[0];mp[new]=nF+np.arange(len(new))
rest=np.vstack([F[0],B[0][new]]);y=np.r_[-.125*F[3],.125*B[3][new]];tri=np.vstack([orient(F[0],F[1],1),mp[orient(B[0],B[1],-1)]])
S=.60;co=np.stack([rest[:,0]*S,y*S,(rest[:,1]-1)*S],1)
bnd={k+'F':v for k,v in F[4].items()};bnd.update({k+'B':mp[v] for k,v in B[4].items()})
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;me=bpy.data.meshes.new('t');me.from_pydata(co.tolist(),[],tri.tolist());o=bpy.data.objects.new('t',me);sc.collection.objects.link(o)
vg=o.vertex_groups.new(name='pin');z,x=rest[:,1],np.abs(rest[:,0])
for i in range(len(co)):
    w=max(0,1-abs((.985-.31*max(0,x[i]-.105))-z[i])/.03)*(x[i]<.285)*(x[i]>.09)
    if w>0:vg.add([i],float(min(1,w)),'REPLACE')
m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=7;s.mass=.18;s.vertex_group_mass='pin';s.tension_stiffness=s.compression_stiffness=18;s.shear_stiffness=9;s.bending_stiffness=.08;s.air_damping=.6;s.use_pressure=True;s.uniform_pressure_force=.9;s.effector_weights.gravity=.55
m.collision_settings.use_self_collision=True;m.collision_settings.self_distance_min=.004;m.point_cache.frame_end=NFR;m.point_cache.frame_start=1;sc.frame_end=NFR;sc.render.fps=30
def fld(ty,st,rot,**k):
    bpy.ops.object.effector_add(type=ty);e=bpy.context.object;e.field.strength=st;e.rotation_euler=rot
    for a,b in k.items():setattr(e.field,a,b)
    return e
rr=np.random.default_rng(seed);d=(-1 if seed%2 else 1);w=fld('WIND',0,(math.radians(100),0,math.radians(65*d)),noise=1.5,seed=seed+3);tb=fld('TURBULENCE',1.7,(0,0,0),size=.45,noise=.6,seed=seed)
out=[];t0=time.time();ph=rr.uniform(0,6.28,4)
for f in range(1,NFR+1):
    t=f/30;w.field.strength=1.5+1.1*math.sin(2.1*t+ph[0])+.6*math.sin(4.7*t+ph[1]);w.keyframe_insert('field.strength',frame=f)
    r=np.clip(f/25,0,1);o.rotation_euler=(.10*r*math.sin(1.9*t+ph[2]),.16*r*math.sin(2.3*t+ph[3]),.40*r*math.sin(1.5*t+ph[0]));o.location=(.05*r*math.sin(2.6*t+ph[1]),.03*r*math.sin(1.7*t),.03*r*math.sin(3.1*t+ph[2]));o.keyframe_insert('rotation_euler',frame=f);o.keyframe_insert('location',frame=f);tb.location=(0,.3*t,.5*t);tb.keyframe_insert('location',frame=f)
for f in range(1,NFR+1):
    sc.frame_set(f);ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty(len(co)*3,np.float32);ev.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);M=np.array(o.matrix_world);out.append(a@M[:3,:3].T+M[:3,3])
out=np.array(out,np.float32);np.savez(f'tee/t{seed}.npz',co=out,tri=tri,rest=rest,nF=nF,**bnd);print('TEE',seed,len(co),len(tri),round(time.time()-t0,1),out[60:].reshape(-1,3).min(0),out[60:].reshape(-1,3).max(0),np.isnan(out).any())
