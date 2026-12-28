import sys;sys.path.insert(0,'.');from scene import *
C.adaptive_threshold=.08
for i,f in enumerate(range(1,301,3)):render(f,f'{W}/../prev/{i:03d}.png',28,12)
