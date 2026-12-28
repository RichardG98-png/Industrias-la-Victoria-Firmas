s=open('scene2.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
r("ge=N(t,'ShaderNodeEmission');ge.inputs[0].default_value=(.7,.88,1,1)","ge=N(t,'ShaderNodeEmission');t.links.new(tex.outputs[0],ge.inputs[0])")
r("[(1,.35),(60,.35),(92,.42),(141,.42),(330,.2)]","[(1,1.3),(60,1.3),(92,.75),(141,.75),(330,.7)]")
r("[(1,.35),(20,.6),(44,.07),(146,.07),(158,.02),(308,.02),(320,.07)]","[(1,.35),(14,.35),(28,.02),(146,.05),(158,.01),(308,.01),(320,.05)]")
r("(146,1.0),(158,.10),(308,.10),(320,1.0)]","(146,1.0),(158,.05),(308,.05),(320,1.0)]")
r("[(1,.25),(14,.35),(32,1.2),(60,1.0),(146,1.0),(158,.16),(308,.16),(318,1.5),(340,1.15)]","[(1,.15),(14,.22),(32,.46),(60,.42),(146,.42),(158,.09),(308,.09),(318,1.1),(340,.68)]")
i=s.index("    th0=np.linspace(0,2*np.pi,nj");j=s.index("crown(0,1.0,30)")
s=s[:i]+"""    def prof(th):
        side=np.abs(np.cos(th))**.7;front=np.clip((-np.sin(th)+.30)*2.2,0,1)*np.clip((.92-np.abs(np.cos(th)))*5,0,1)
        lob=.72+.16*np.sin(5*th+1.3*birth+.6)+.12*np.sin(13*th+2+birth)+.08*np.sin(23*th)
        return (1.0+.45*side)*lob*(1-front*.72)*k
    for th in np.linspace(0,2*np.pi,560,endpoint=False):      # thin continuous sheet
        x0,y0=.49*np.cos(th),.24*np.sin(th);v=prof(th);o=.62*k*(1+.12*np.sin(7*th))
        for q in np.linspace(0,1,24):
            n_=.0135-.0045*q+.0022*np.sin(31*th+17*q)
            w=o*(.18+.82*q**1.6);balls.append((x0,y0,w*np.cos(th),w*.75*np.sin(th),1.22*v*q,max(n_,.006),birth))
        w=o*1.0;balls.append((x0,y0,w*np.cos(th),w*.75*np.sin(th),1.23*v,.017,birth))   # thicker rim
    for th in np.linspace(0,2*np.pi,nj,endpoint=False)+JR.uniform(-.07,.07,nj):   # fingers leaving the rim
        x0,y0=.49*np.cos(th),.24*np.sin(th);v=prof(th);o=.62*k;L_=JR.uniform(.12,.55);rr=JR.uniform(.8,1.3);sw=JR.uniform(-.1,.1)
        for q in np.linspace(0,1,34):
            w=o*(1+.55*q*L_*2);balls.append((x0,y0,w*np.cos(th)+sw*q,w*.75*np.sin(th)+sw*q,1.23*v*(1+L_*q),rr*(.017*(1-q)+.007+(.009 if q>.95 else 0)),birth))
"""+s[j:]
r("crown(0,1.0,30);crown(1.0,.62,24)","crown(0,1.0,34);crown(1.05,.6,26)")
r("(.62,.86,1,1);p.inputs['Transmission","(.86,.96,1,1);p.inputs['Transmission")
r("p.inputs['Emission Strength'].default_value=.05","p.inputs['Emission Strength'].default_value=.012")
open('scene2.py','w').write(s)
