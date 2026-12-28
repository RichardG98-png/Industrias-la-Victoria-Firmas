import sys
from anim2 import *
S.render.threads_mode='FIXED';S.render.threads=2;C.adaptive_threshold=.03
for f in map(int,sys.argv[1:]):out(f,f'{W}/../hq/{f:03d}.png',100,28)
