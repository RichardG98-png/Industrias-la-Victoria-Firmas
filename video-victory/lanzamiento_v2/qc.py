import subprocess,numpy as np,json
def rd(p,a=()):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,*a,'-ar','48000','-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
v=rd('v2/voz2.mp3');m=rd('fin/final2.mp4');n=min(len(v),len(m),48000*28)
# voz vs mezcla: alineacion y ganancia por tramos
from scipy.signal import fftconvolve
a=m[:n].mean(1);b=v[:n].mean(1);c=fftconvolve(a,b[::-1]);k=np.abs(c[n-1-4800:n+4800]).argmax()-4800
print('offset muestras',k)
fx=rd('fin/v3fx.wav')
for s in range(0,28,4):
    i=slice(s*48000,(s+4)*48000);x,y=a[i],b[i];g=(x@y)/(y@y);print(s,'ganancia dB %.2f corr %.3f'%(20*np.log10(abs(g)),np.corrcoef(x,y)[0,1]))
