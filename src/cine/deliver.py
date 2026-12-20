from film import *
import sys, time, os
def stream(path,W,H,fps,compression='main'):
 small=compression=='phone'
 level=('4.2' if fps==60 else '4.1')
 trim='vflip,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p'
 if small:trim='vflip,scale=720:1280:out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p'
 args=[iiof.get_ffmpeg_exe(),'-nostdin','-y','-hide_banner','-loglevel','error','-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb24','-r',str(fps),'-i','pipe:0','-an','-vf',trim,'-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-profile:v','high','-level',level,'-preset','medium','-threads','2' if small else '3','-crf','18.1' if small else '14.8','-g',str(fps*2),'-keyint_min',str(fps),'-x264-params','aq-mode=3:aq-strength=0.79:bframes=4:ref=4','-movflags','+faststart',path]
 return sp.Popen(args,stdin=sp.PIPE,bufsize=8*1024**2)
def final(mode='portrait',fps=60,n=6):
 W,H=(1080,1920) if mode=='portrait' else (1920,1080)
 f=Film(W,H)
 main=stream(mode+'-master.mp4',W,H,fps)
 small=stream(mode+'-blank.mp4',W,H,30,'phone') if mode=='portrait' else None
 start=time.time()
 count=round(fps*22.5)
 for j in range(count):
  t=j/fps
  extra=bool(small and (j%(fps//30)==0))
  depth=n
  if n>=6 and ((2.475<t<3.527) or 7.284<t<7.744 or 10.516<t<12.952 or 13.739<t<14.583):depth=8
  w=.572 if fps==30 else .719
  if t>16.57:w=.618
  result=f.aa(t,depth,w/fps,extra)
  if extra:
   main.stdin.write(result[0])
   small.stdin.write(result[1])
  else:main.stdin.write(result)
  if j%(fps//2)==0 or j+1==count:
   elapsed=time.time()-start
   print('Frame %04d/%d | %5.2f s | %.1f s elapsed | %.1f s remaining'%(j+1,count,t,elapsed,elapsed/(j+1)*(count-j-1)),flush=True)
 main.stdin.close()
 if small:small.stdin.close()
 assert main.wait()==0
 if small:assert small.wait()==0
 print('COMPLETE',mode,time.time()-start,flush=True)
if __name__=='__main__':final(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))

