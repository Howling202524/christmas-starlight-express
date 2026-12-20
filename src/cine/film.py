from render import *
import imageio_ffmpeg as iiof
import subprocess as sp
from pathlib import Path
import math,time
from PIL import Image
class Film(Renderer):
 def __init__(self,W,H):
  super().__init__(W,H)
  c=self.c
  pr=c.program(vertex_shader=vert,fragment_shader='''#version 430
  in vec2 uv; uniform sampler2D frame; uniform float gain;
  out vec4 color;
  void main(){color=texelFetch(frame,ivec2(gl_FragCoord.xy),0)*gain;}
  ''')
  self.accum=c.vertex_array(pr,[])
  self.hq=self.fbo(W,H)
  self.hq2=self.fbo(W,H)
  self.final=self.fbo(W,H,dtype='f1')
 def avg(self,fbo,n):
  c=self.c
  fbo.use()
  c.enable_only(gl.BLEND)
  c.blend_func=gl.ONE,gl.ONE
  self.out.color_attachments[0].use(0)
  assign(self.accum.program,gain=1./n,frame=0)
  self.accum.render(vertices=3)
  c.enable_only(0)
 def finish(self,fb):
  self.c.copy_framebuffer(self.final,fb)
  return self.final.read(components=3,alignment=1)
 def aa(self,t,n=6,shutter=0.,second=False):
  if n==1:samples=[(0.,0.)]
  else:
   samples=[((j+.5)/n-.5,((j*int({4:3,5:2,6:5,7:3,8:3,9:4,10:3,11:4,12:5,16:7}.get(n,5)))%n+.5)/n-.5) for j in range(n)]
   if n==4:samples=[(.125,.375),(-.375,.125),(-.125,-.375),(.375,-.125)]
   elif n==6:samples=[(-.17,-.426),(.328,.258),(-.352,.054),(.395,-.195),(-.226,.387),(.089,-.031)]
   else:samples=np.array(samples)[np.random.default_rng(33).permutation(n)]
  self.hq.clear();self.hq2.clear()
  for i,(dx,dy) in enumerate(samples):
   now=t+shutter*((i+.5)/n-.5)
   self.render(now,dx,dy,False)
   self.avg(self.hq,n)
   if second and t>=16.18:
    self.caption=0.
    self.process(now)
    self.caption=1.
    self.avg(self.hq2,n)
  raw=self.finish(self.hq)
  if second:return raw,(self.finish(self.hq2) if t>=16.18 else raw)
  return raw
 def still(self,t,n,path,caption=1.):
  self.caption=caption
  start=time.time()
  raw=self.aa(t,n,0.)
  pic=Image.frombytes("RGB",(self.W,self.H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  print('Still',t,self.W,self.H,round(time.time()-start,2),flush=True)
  pic.save(path,quality=96,subsampling=0,optimize=True)
def ff(*args):return sp.run([iiof.get_ffmpeg_exe(),'-hide_banner','-y','-loglevel','error',*args],check=True)
def sink(path,W,H,fps,small=False):
 filters='vflip,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p'
 if small:filters='vflip,scale=720:1280:out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p'
 args=[iiof.get_ffmpeg_exe(),'-y','-hide_banner','-loglevel','error','-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb24','-r',str(fps),'-i','pipe:0','-an','-vf',filters,
  '-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-profile:v','high','-level',('4.2' if fps==60 else '4.1'),'-preset','medium' if not small else 'slow','-threads','3' if not small else '2','-crf','14.8' if not small else '20.4','-g','60','-keyint_min','30','-x264-params','aq-mode=3:aq-strength=0.76:bframes=4:ref=4','-movflags','+faststart',path]
 return sp.Popen(args,stdin=sp.PIPE,bufsize=10**7)
def full(n=6,fps=30,W=1080,H=1920):
 sh=.515/fps
 f=Film(W,H)
 s0=sink('master.mp4',W,H,fps)
 s1=sink('customraw.mp4',W,H,fps,True)
 start=time.time()
 for i in range(fps*16):
  t=i/fps
  frame,custom=f.aa(t,n,sh,True)
  s0.stdin.write(frame)
  s1.stdin.write(custom)
  if i%15==0:
   print('Frame',i,'of',fps*16,'elapsed',round(time.time()-start,1),'estimate remain',round((time.time()-start)/(i+1)*(16*fps-i-1),1),flush=True)
 for s in [s0,s1]:s.stdin.close()
 for s in [s0,s1]:assert s.wait()==0
 print('Complete',round(time.time()-start,1),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='master':full(*map(int,sys.argv[2:]))
 else:
  W=int(sys.argv[1]);f=Film(W,round(W*16/9));n=int(sys.argv[2])
  for t in sys.argv[3:]:f.still(float(t),n,'aa'+t+'.jpg')

