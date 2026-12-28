import subprocess,sys;from comp import *
from multiprocessing import Pool
def j(f):
    im=cv2.imread(f'full/{f:03d}.png');assert im is not None and im.shape==(H,W,3),f
    return comp(f,im).tobytes()
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','fin/mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart','fin/victory_premium_lanzamiento.mp4'],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for b in P.imap(j,range(1,425),chunksize=2):p.stdin.write(b)
    p.stdin.close();sys.exit(p.wait())
