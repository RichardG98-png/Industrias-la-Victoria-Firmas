s=open('scene2.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
r("G=2.7\n","G=2.7\ndef slow(s):return s if s<.36 else .36+.40*(1-math.exp(-(s-.36)*.115/.40*1.0))+.0*s if s<9 else s\n")
r("t_=(f-T0)/30.","t_=slow((f-T0)/30.)")
r("s=(f-T0)/30-dl","s=slow((f-T0)/30)-dl")
r(";crown(1.05,.6,26)","")
r("random.choice((0,0,1.0))+random.uniform(0,.08)","random.uniform(-.02,.08)")
r("2*np.pi,560,","2*np.pi,900,");r("np.linspace(0,1,24)","np.linspace(0,1,40)+JR.uniform(-.012,.012,40)")
r("[(1,1.3),(60,1.3),","[(1,.55),(60,.55),");r("(330,.7)]","(330,.35)]");r("M(t,'MULTIPLY',band(.30),1.5)","M(t,'MULTIPLY',band(.30),.55)")
r("range(190)","range(135)")
open('scene2.py','w').write(s)
