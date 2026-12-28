import sys,os
A=int(sys.argv[1]);from anim import *
S.render.threads_mode='FIXED';S.render.threads=2;C.adaptive_threshold=.06
for f in range(A,900,2):
    p=f'{W}/../pv/{f:03d}.png'
    if os.path.exists(p):continue
    out(f,p[:-4]+'_tmp.png',40,14);os.replace(p[:-4]+'_tmp.png',p)
