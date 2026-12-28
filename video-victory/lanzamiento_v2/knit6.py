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
