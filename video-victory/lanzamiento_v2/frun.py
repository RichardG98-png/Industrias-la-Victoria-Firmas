import sys,os,resource
K=sys.argv[1]=='knit'
if not K:os.environ['NOKNIT']='1'
from anim2 import *
S.render.threads_mode='FIXED';S.render.threads=2;C.adaptive_threshold=.03
FR=[f for f in range(900) if (21.95<=f/30<25.6)==K]
for f in FR:
    p=f'{W}/../fr/{f:03d}.png';lk=p+'.lock'
    if os.path.exists(p):continue
    try:os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
    except FileExistsError:continue
    q=p[:-4]+f'_tmp.png';out(f,q,100,20 if K else 28);os.replace(q,p);os.remove(lk)
    print('MEM',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
