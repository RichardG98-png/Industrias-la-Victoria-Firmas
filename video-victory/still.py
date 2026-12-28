import sys;sys.path.insert(0,'.');from scene import *
pct,spp=int(sys.argv[1]),int(sys.argv[2])
for f in map(int,sys.argv[3:]):render(f,f'{W}/s{f:03d}.png',pct,spp)
