import sys,os;sys.path.insert(0,'.');from scene2 import *
S.render.threads_mode='FIXED';S.render.threads=2
for f in range(1+int(sys.argv[1]),425,int(sys.argv[2])):
    p=f'{W}/../full/{f:03d}.png'
    if os.path.exists(p):continue
    render(f,p[:-4]+'_tmp.png',100,36);os.replace(p[:-4]+'_tmp.png',p)
