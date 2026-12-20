from film import *
from cinema import *
import transforms,fx,render,celebrate,aurum,optics,orbital,cinema
from math import pi,tau
DUR=6.4;S=0.
def phaseOffset(t):return .309+.296*(t-19.386)
def override(fn):
 for mod in (transforms,fx,render,celebrate,aurum,optics,orbital,cinema):mod.phase=fn
def timekey(s):return 19.412+.73*sin(tau*s/DUR)+.233*sin(2*tau*s/DUR)
def orbitphase(t):
 u=S+t-timekey(S)
 return .315+tau*u/DUR-.385*sin(tau*u/DUR)
def fixed(t,asp=9/16,static=False):return camera(19.381,asp)
class Aurora(celebrate.Finale):
 def snowfall(self,t,eye,target,vp,a):
  prev=self.motes
  self.motes=prev.copy()
  self.motes[:,1]=(prev[:,1]+(.37+.728*prev[:,2])*t/15.-S/DUR)%1.
  super().snowfall(t,eye,target,vp,a)
  self.motes=prev
 def rockets(self,t,aspect):
  event=[(-.73,.189,.297,1.175,1,1.,'heart'),(-.41,.796,.333,1.168,2,1.,'snow'),(1.64,.158,.393,1.07,0,.814,'shell'),(2.009,.822,.357,1.475,1,.78,'shell'),(3.436,.226,.342,1.556,2,.838,'shell'),(4.062,.827,.309,1.468,0,.78,'shell'),(4.898,.12,.418,1.041,0,.627,'shell')]
  for j,(start,x,y,rad,tint,intensity,kind) in enumerate(event):
   if aspect>1: x,y,rad=[(.51,.24,1.46),(.89,.25,1.38),(.52,.32,1.45),(.88,.29,1.58),(.52,.27,1.56),(.87,.25,1.56),(.11,.15,1.06)][j]
   dt=(S-start+1.012)%DUR-1.012
   if not -.939<dt<2.63:continue
   p,R,U,F,w=celebrate.filmPoint(19.381,x,y,5.497,aspect)
   if kind=='shell':self.firework(t,j+1,p,rad,tint,intensity,dt)
   else:self.shapeShell(t,j+1,p,rad,tint,intensity,dt,kind,R,U,F)
 def meteor(self,t,aspect):pass
def loop():
 global S
 override(orbitphase)
 render.camera=fixed
 fx.camera=fixed
 celebrate.Finale=Aurora
 f=Film(576,1024);f.caption=0.
 stream=sp.Popen([iiof.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','576x1024','-r','25/2','-i','pipe:0','-vf','vflip,scale=396:704:flags=lanczos','-c:v','ffv1','-level','3','-pix_fmt','gbrp','plainloop.mkv'],stdin=sp.PIPE)
 for j in range(80):
  S=j*DUR/80
  b=f.aa(timekey(S),4,0.)
  stream.stdin.write(b)
  if j%10==0:print(j,flush=True)
 stream.stdin.close()
 assert stream.wait()==0
def photo(mode):
 override(phaseOffset)
 if mode=='cover':
  f=Film(1440,2560)
  f.still(19.386,10,'poster.jpg',0.)
 elif mode=='wide':
  f=Film(3840,2160)
  f.still(19.386,10,'cinematicwide.jpg')
if __name__=='__main__':
 if sys.argv[1]=='loop':loop()
 else:photo(sys.argv[1])

