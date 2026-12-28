s=open('anim.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
# --- timeline of the camera: wider for the shirts, through the 4th icon into the macro knit
r("(10.6,2.50,-.01,1.07,.88,.06),(15.6,2.6,-.01,1.10,.90,-.04)","(10.5,2.80,-.01,1.00,.86,.04),(11.9,3.05,0,1.06,.88,0),(15.4,2.97,0,1.05,.88,-.03)")
r("(20.62,1.30,-.06,.25,.50,0),(22.4,1.28,-.06,.25,.50,0),(24.9,1.15,-.03,.22,.50,0),(25.55,1.22,-.03,.24,.50,0)","(20.75,1.12,-.08,.46,.55,-.02),(21.35,.86,-.10,.41,.46,-.06),(21.95,.06,-.161,.377,.377,-.161),(23.2,.06,-.161,.377,.377,-.161),(24.9,1.35,-.02,.55,.6,0),(25.6,1.55,-.01,.62,.58,0)")
# --- pack keeps its own colour; the spoken claim gets extra light
r("bt_.links.new(M(bt_,'MAXIMUM',old,M(bt_,'MULTIPLY',REV,rv)),em.inputs[1])","""BST=M(bt_,'MAXIMUM',M(bt_,'MAXIMUM',M(bt_,'MULTIPLY',mA[0],ks[0]),M(bt_,'MULTIPLY',mA[1],ks[1])),M(bt_,'MAXIMUM',M(bt_,'MULTIPLY',mA[2],ks[2]),M(bt_,'MULTIPLY',mB[0],ks[3])))
ANY=clampm(bt_,M(bt_,'ADD',M(bt_,'ADD',ks[0],ks[1]),M(bt_,'ADD',ks[2],ks[3])));ALL=M(bt_,'MAXIMUM',M(bt_,'MAXIMUM',mA[0],mA[1]),M(bt_,'MAXIMUM',mA[2],mB[0]))
OFF=M(bt_,'SUBTRACT',1.,M(bt_,'MULTIPLY',M(bt_,'MULTIPLY',ANY,M(bt_,'SUBTRACT',ALL,M(bt_,'MINIMUM',ALL,BST))),.30))
bt_.links.new(M(bt_,'MULTIPLY',M(bt_,'ADD',M(bt_,'MAXIMUM',old,M(bt_,'MULTIPLY',REV,rv)),M(bt_,'MULTIPLY',BST,.30)),OFF),em.inputs[1])""")
r("1-.62*d2*(1-d3)-(1-DM)*d3","1.")
r("+.05*sm(1.3,1.8,t)-.04*d3","+.05*sm(1.3,1.8,t)")
r("-.20*d3*(1-win(12.2,13.0,13.6,15.0,t)*-.35)","+.04*d3")
r("-.45*d3+.05\n","-.20*d3+.05\n");r("-.45*d3+.45*win(10.9,11.3,15.8,16.2,t)","")
# --- schedule of icons / macros
r("mac=17.74<=t<20.0","mac=17.74<=t<20.0;knt=21.95<=t<25.6;mak=mac or knt")
r("for o in(bot,bd):o.hide_render=mac","for o in(bot,bd):o.hide_render=mak")
r("wat.hide_render=mac or 20.3<t<25.75 or 16.4<t<20.3","wat.hide_render=mak or 16.4<t<20.9")
r("for i,(e_,l) in enumerate(GER):\n        for o in l:o.hide_render=not mac","for i,(e_,l) in enumerate(GER):\n        for o in l:o.hide_render=not mac\n    for o in KNO:o.hide_render=not knt")
r("win(20.5,20.75,25.3,25.7,t)","win(20.45,20.7,21.95,22.05,t)");r("if t>20 and t<25.6 else 2.4","if 20<t<22 else 2.4")
r("    if not mac:\n        for q,(o,x,y","    if not mak:\n        for q,(o,x,y");r("20.0<t<25.7:o.hide_render=y<0","20.0<t<22:o.hide_render=y<0")
r("    if not mac:\n        for i,v_ in enumerate(focs)","    if not mak:\n        for i,v_ in enumerate(focs)")
# --- glow core that fades to a coloured rim, for spheres of light
r("TRL=[ribmat","""def orbmat():
    m,t,o=newmat('orbh');lw_=N(t,'ShaderNodeLayerWeight');lw_.inputs[0].default_value=.5;c=M(t,'SUBTRACT',1.,lw_.outputs[1]);a=clampm(t,M(t,'ADD',M(t,'MULTIPLY',M(t,'POWER',c,1.6),.45),M(t,'POWER',c,7.)));cr_=N(t,'ShaderNodeValToRGB');t.links.new(c,cr_.inputs[0]);E_=cr_.color_ramp.elements;E_[0].color=(.02,.20,1,1);E_[1].color=(1,1,1,1);E_[1].position=.97;q=E_.new(.80);q.color=(.10,.58,1,1)
    e=N(t,'ShaderNodeEmission');t.links.new(cr_.outputs[0],e.inputs[0]);t.links.new(M(t,'ADD',.55,M(t,'MULTIPLY',M(t,'POWER',c,16.),1.8)),e.inputs[1]);tr=N(t,'ShaderNodeBsdfTransparent');mx=N(t,'ShaderNodeMixShader');t.links.new(a,mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
ORH=orbmat()
TRL=[ribmat""")
# --- T-shirts replace the bands
i0=s.index("        cfg=((1.30,.34");i1=s.index("        if 12.0<t<14.6:");s=s[:i0]+"""        cfg=((-.46,.27,1.90,.74,13.65,-5.6),(.50,.30,1.40,.76,14.0,.9),(-.53,.17,.86,.74,14.35,-2.6))
        for i,(x0_,y0_,z0_,sc_,st,a0) in enumerate(cfg):
            dl=.13*i;q=eo(10.88+dl,12.2+dl,t);o_=sm(15.35,16.05,t);sg=-1 if x0_<0 else 1;an=(1-q)*2.4*sg+.10*math.sin(.8*(t-11)+2*i);c_,s_=math.cos(an),math.sin(an);X0,Y0=x0_*(1+1.1*(1-q)),y0_+.05
            qx=X0*c_-Y0*s_*1.2+sg*1.3*o_;qy=max(.17,abs(X0*s_*.8+Y0*c_));qz=z0_-.35*(1-q)*(1 if i else -1)+.022*math.sin(1.4*t+2*i)
            fr=-.12+1.3*sm(st,st+1.15,t);sset(CLO[i][1],front=fr,dull=sm(12.15+.15*i,13.2+.15*i,t),am=2.0*win(st-.05,st+.15,st+1.0,st+1.2,t));tee(i,(t-10.85)*30+35,(qx,qy,qz),sc_/.60,-.30*sg+(1-q)*2.2*sg+.16*math.sin(1.1*(t-11)+i),CLO[i][0])
            s0=st-.42
            if s0<t<st+.12:
                x0,z0=ipos(1);u=np.linspace(max(0,(t-s0)/.42-.6),min(1,(t-s0)/.42),40);u=u*u*(3-2*u);E_=np.array([qx,qy-.2,qz-.55*sc_]);A_=np.array([x0,-.15,z0]);Mi=(A_+E_)/2+np.array([-.12 if sg<0 else .10,-.35,-.05]);T_=((1-u)**2)[:,None]*A_+(2*u*(1-u))[:,None]*Mi+(u**2)[:,None]*E_;trail(T_,.018,TRL[3+i],off=t*3);cloud([T_[-1]],[.012],AMO[0],3)
"""+s[i1:]
r("ED=" if "ED=" in s else "# --- point clouds","# --- point clouds") if False else None
r("def band2(","""TE=[np.load(f'tee/t{k}.npz') for k in(1,2,3)];TE=[{k:z[k] for k in z.files} for z in TE]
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
def band2(""")
# --- the macro knit: real fibres
i0=s.index("# --- stained linen");i1=s.index("for o in bpy.data.objects:\n    if o.animation_data");s=s[:i0]+open('knit.py').read()+s[i1:]
i0=s.index("    # 6 — stain");i1=s.index("    # 6→7");s=s[:i0]+open('knit6.py').read()+s[i1:]
r("P_=np.stack([cx+(cd.shift_x+xs*.9)*dw,-D+bdp,cz+(cd.shift_y+ys)*dw],-1);keep=bdp<D*.97+9*(t>25.6)","P_=np.stack([cx+(cd.shift_x+xs*.9)*dw,-D+bdp,cz+(cd.shift_y+ys)*dw],-1) if not knt else np.array(cam.matrix_basis.translation)+np.stack([xs*.9*dw,ys*dw,-bdp],-1)@np.array(cam.rotation_euler.to_matrix()).T;keep=1.")
r("HX=dict(z0=.12,z1=1.72","HX=dict(z0=.12,z1=1.58")
r("M(t,'ADD',.60,M(t,'MULTIPLY',w,.44)),g.inputs['Saturation']","M(t,'ADD',.74,M(t,'MULTIPLY',w,.30)),g.inputs['Saturation']");r("M(t,'ADD',.30,M(t,'MULTIPLY',w,.75)),g.inputs['Value']","M(t,'ADD',.36,M(t,'MULTIPLY',w,.69)),g.inputs['Value']")
r("cloud(P_,bsz*dw*1.05","cloud(P_,bsz*dw*(1.7 if knt else 1.05)")
r("    # camera\n","    bl.outputs[0].default_value=max(bl.outputs[0].default_value,1.1*win(24.5,24.8,25.6,26.2,t))\n    # camera\n")
r("(5.85,2.6,-.01,1.10,.90,0)","(5.85,2.90,-.01,1.03,.88,0)")
r("M(t,'ADD',M(t,'MULTIPLY',wv,.25),M(t,'MULTIPLY',cr_,2.2))","M(t,'ADD',M(t,'MULTIPLY',noise(t,uv,420,420,2),.10),M(t,'MULTIPLY',cr_,1.6))")
open('anim2.py','w').write(s)
