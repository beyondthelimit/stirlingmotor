from video import *
import video
import subprocess as sp, imageio_ffmpeg as ff, concurrent.futures
ffmpeg=ff.get_ffmpeg_exe()
def render(i):
 start=time.time()
 a,b=[round(x*FPS) for x in T[i:i+2]]
 dest=folder/f'clip{i:02d}.mp4'
 cmd=[ffmpeg,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r',str(FPS),'-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-threads','3','-crf','15','-g','60','-bf','2',str(dest)]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 prev=frame(T[i]-.0001) if i not in (0,3,4) else None
 for n in range(a,b):
  t=max(n/FPS,T[i])
  im=frame(t)
  if prev is not None and n-a<8:
   setup(im)
   p=pen(white,1-ease((n-a+1)/9))
   video.c.drawImage(sk.Image.fromarray(prev,colorType=sk.ColorType.kBGRA_8888_ColorType),0,0,sk.SamplingOptions(),p)
  proc.stdin.write(im)
 proc.stdin.close()
 if proc.wait():raise ValueError(i)
 print(f'Scene {i}: {b-a} frames in {round(time.time()-start,1)}s',flush=True)
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=5) as pool:
  list(pool.map(render, list(map(int,sys.argv[1:])) or [0,1,5,6,8,9,10,12,13,2,3,4,7,11]))
 (folder/'clips.txt').write_text(''.join(f"file 'clip{i:02d}.mp4'\n" for i in range(14)))
