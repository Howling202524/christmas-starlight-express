"""Render caption-free assets using the original landscape camera."""
import subprocess as sp
import imageio_ffmpeg
import sys
from film import Film
import giftvisuals as g

ff=imageio_ffmpeg.get_ffmpeg_exe()
def frames(name,start,end,width,height,rate,clock):
 f=Film(width,height)
 f.caption=0.
 p=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r',rate,'-i','pipe:0','-vf','vflip','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-threads','3',name],stdin=sp.PIPE)
 for i in range(start,end):
  g.S=i*0.08
  p.stdin.write(f.aa(clock(i),4,0.017 if rate=='30' else 0.))
  if i%20==0:print(name,i,flush=True)
 p.stdin.close()
 assert p.wait()==0

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='tail':
  frames('wide-tail.mp4',504,675,1280,720,'30',lambda i:i/30)
  sp.run([ff,'-v','error','-y','-i',sys.argv[2],'-i','wide-tail.mp4','-filter_complex','[0:v]trim=end_frame=504,scale=1280:720:flags=lanczos,setpts=PTS-STARTPTS,setsar=1[a];[1:v]setpts=PTS-STARTPTS,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]','-map','[v]','-map','0:a:0','-c:a','copy','-c:v','libx264','-preset','medium','-threads','4','-crf','20','-maxrate','4100k','-bufsize','6800k','-movflags','+faststart','widebase.mp4'],check=True)
 elif mode=='cover':
  g.override(g.phaseOffset)
  Film(2560,1440).still(19.386,8,'wideposter.jpg',0.)
 elif mode=='loop':
  g.override(g.orbitphase)
  g.render.camera=g.fixed
  g.fx.camera=g.fixed
  g.celebrate.Finale=g.Aurora
  frames('wideloop.mp4',0,80,960,540,'25/2',lambda i:g.timekey(g.S))

