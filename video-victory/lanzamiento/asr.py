import sherpa_onnx,glob,wave,numpy as np
d=glob.glob('asr/sherpa*/')[0];m=glob.glob(d+'*.onnx')[0]
r=sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=m,tokens=d+'tokens.txt',num_threads=4)
w=wave.open('asr/v16.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
s=r.create_stream();s.accept_waveform(16000,x);r.decode_stream(s);print(s.result.text)
print(' '.join(f'{t}@{a:.2f}' for t,a in zip(s.result.tokens,s.result.timestamps)))
n=320;e=np.sqrt([np.mean(x[i:i+n]**2) for i in range(0,len(x)-n,n)]);db=20*np.log10(e+1e-6)
# local minima
sm=np.convolve(db,np.ones(3)/3,'same')
print('dips',[(round(i*.02,2),int(sm[i])) for i in range(3,len(sm)-3) if sm[i]==sm[i-3:i+4].min() and sm[i]<-30])
print('start/end >-35dB',np.where(db>-35)[0][[0,-1]]*.02)
