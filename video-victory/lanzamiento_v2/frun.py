import sys,os
if sys.argv[1]!='knit':os.environ['NOKNIT']='1'
from anim2 import *
KN_=sys.argv[1]=='knit';S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH','2'));C.adaptive_threshold=.06
if KN_:C.max_bounces=4;C.diffuse_bounces=2
FR_=[f for f in range(900) if (21.95<=f/30<25.6)==KN_]
SH_=range(326,490)
if sys.argv[1]=='tee':FR_=[f for f in FR_ if f in SH_]
if sys.argv[1]=='rest':FR_=[f for f in FR_ if f not in SH_]
print('PENDING',len(FR_),flush=True)
for f_ in FR_:
    p_=f'{W}/../fr/{f_:03d}.png';lk_=p_+'.lock'
    if os.path.exists(p_):continue
    try:os.close(os.open(lk_,os.O_CREAT|os.O_EXCL))
    except FileExistsError:continue
    q_=p_[:-4]+'_tmp.png';out(f_,q_,67 if 17.74<=f_/30<20 else 100,8);os.replace(q_,p_);os.remove(lk_)
