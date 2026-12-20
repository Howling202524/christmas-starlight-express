from orbital import *
from tree import radius
# Groups of shells fired to the rhythm of the celesta.
schedule=[
 (14.82,.18,.395,.94,0,.59,'shell'),(14.974,.827,.325,1.49,0,.72,'shell'),
 (15.535,.147,.318,1.421,2,.75,'shell'),(15.921,.822,.398,1.138,1,.73,'shell'),
 (16.97,.227,.307,1.383,0,.786,'shell'),(17.425,.803,.33,1.45,2,.756,'shell'),
 (18.56,.209,.31,1.197,1,.958,'heart'),(18.963,.799,.328,1.203,2,.992,'snow'),
 (19.931,.22,.414,1.07,0,.662,'shell'),(20.141,.855,.392,.928,1,.68,'shell'),
 (21.294,.184,.316,1.325,0,1.,'shell'),(21.681,.816,.305,1.376,2,1.1,'shell'),
 (21.909,.163,.427,.733,1,.69,'shell'),(22.093,.874,.432,.581,0,.77,'shell')]
def filmPoint(t,x,y,depthOff=4.8,asp=9/16):
 e,tar,vp,ang,foc,z=camera(t,asp)
 d=np.linalg.norm(tar-e)+depthOff
 F=unit(tar-e)
 if asp>1.:
  _,sx,sy=wideFraming(t)
  x-=sx;y+=sy
  R=unit(vp[0,:3]-vp[3,:3]*2.*sx)
  U=unit(vp[1,:3]-vp[3,:3]*2.*sy)
 else:
  R=unit(vp[0,:3]); U=unit(vp[1,:3])
 p=e+d*(F+((x-.5)*R*asp+(.5-y)*U)*2./z)
 return p,R,U,F,d*2*asp/z
def lineArt(form,rng):
 count=246;curve=np.arange(count)/count*tau
 if form=='heart':
  path=np.stack([np.sin(curve)**3,(13*np.cos(curve)-5*np.cos(2*curve)-2*np.cos(3*curve)-np.cos(4*curve)+2.1)/16.],1)
  return path
 if form=='snow':
  ll=[]
  for j in range(6):
   x=v(cos(j*tau/6+.524),sin(j*tau/6+.524));y=v(x[1],-x[0])
   ll+=[q*x for q in np.linspace(.08,1,19)]
   for k,h in [(.33,.219),(.575,.288),(.754,.181)]:
    for s in (-1.,1.):
     ll+=[(k+q*.86)*x+s*y*q for q in np.linspace(.016,h,5)]
  return np.asarray(ll)
class Finale(Spectacle):
 def shapeShell(self,t,index,p,r,tint,power,dt,kind,right,up,forward):
  rng=self.fire[index]
  if dt<0:
   self.firework(t,index,p,r,tint,power,dt)
   return
  shape=lineArt(kind,rng)
  L=len(shape)
  if dt>2.7:return
  c=champ*.74+v(1.,.091,.211) if kind=='heart' else pearl*.39+v(.194,.818,1.)
  rand=rng[:L]
  direction=col(shape[:,0])*right+col(shape[:,1])*up+forward*col((rand[:,2]-.5)*.124)
  d=dt-rand[:,6]*.067
  def line(age):
   s=np.maximum(age,0.)
   return p+direction*r*col((1.-np.exp(-s*4.941))*(.956+rand[:,3]*.071)+.062*s)-Y*r*col(.171*s**2)+np.asarray(rand[:,2:5]-.5)*col(.051+s**4*.098)
  q=line(d)
  alpha=smooth(.0,.088,d)*(1.-smooth(.526,1.74+.378*rand[:,3],d))*power
  shine=.536+.472*np.sin(t*(11.223+rand[:,3]*4.418)+rand[:,1]*26.)**2
  self.add(q,.019+.021*rand[:,2],c*col(shine*alpha)*6.123,1)
  self.add(q,.131+.064*rand[:,4],c*col(shine*alpha)*.524)
  self.add(q[::13],.121,c*col(shine[::13]*alpha[::13])*2.63,3,rot=.032)
  self.add(p,r*.594,sugar*np.exp(-dt*6.894)*2.66)
  if kind=='heart':
   self.line(np.vstack([q,q[0]]),.0142,c*1.17,smooth(.033,.456,dt)*(1.-smooth(.682,1.341,dt)))
  for j in range(9):
   s=d-.039*(j+1)
   light=smooth(.0,.091,s)*(1.-j*.096)*alpha
   self.add(line(s),.008+.008*rand[:,7],(c+gold*.142)*col(light*1.944),1)
  g=self.fire[index,-151:]
  a=g[:,0]*tau
  vel=(right*col(np.cos(a))+up*col(np.sin(a)))*col((1.04+g[:,1]*.194)*r)
  q=p+vel*(1.-np.exp(-dt*2.64))-Y*.18*dt**2
  self.add(q,.017,(c+gold)*col(g[:,4])*smooth(0.,.253,dt)*(1.-smooth(.216,1.171,dt)),1)
 def rockets(self,t,aspect):
  if t<13.9:return
  for j,(start,x,y,rad,tint,intensity,kind) in enumerate(schedule):
   dt=t-start
   if not -.938<dt<2.64:continue
   if aspect>1.:
    x,y,rad=[(.231,.275,1.17),(.817,.275,1.566),(.486,.165,1.218),(.892,.416,1.515),(.087,.227,1.348),(.891,.306,1.768),(.505,.254,1.45),(.887,.245,1.387),(.555,.196,1.192),(.868,.408,1.042),(.513,.267,1.63),(.889,.243,1.707),(.075,.206,1.271),(.838,.417,.813)][j]
   p,right,up,forward,w=filmPoint(start+.552,x,y,5.497,aspect)
   if kind=='shell':self.firework(t,j+1,p,rad,tint,intensity,dt)
   else:self.shapeShell(t,j+1,p,rad,tint,intensity,dt,kind,right,up,forward)
 def pirouette(self,t,eye,a):
  if t<14.366:return
  # Cascading comets spool off the top after the camera has pulled away.
  born=14.279
  flag=smooth(born,14.963,t)*(1.-smooth(18.226,19.57,t))
  if flag>0:
   for i in range(2):
    seed=[gold,v(1.,.716,.363)][i]
    def path(start):
     s0=sat((start-born)/(3.58+i*.376))
     f=(1.-np.cos(np.pi*s0))*.5
     h=6.633-5.635*f
     ang=(tau*2.677*f+t*.636+pi*i-1.03)
     rad0=radius(h)+.537*np.sin(f*pi)**.709+.231
     return radial(ang)*col(rad0)+Y*col(h+.192*np.sin(ang*1.836+t*1.321)*np.sin(f*pi))
    age=np.linspace(.0,1.902,355)
    start=t-age
    q=path(start)
    order=smooth(born,14.981,start)*(1.-smooth(.012,1.882,age))*(1.-smooth(17.69+i*.31,17.966+i*.37,start))
    self.line(q,.023-.0081*age,(seed*1.18+sugar*.51),order*2.146)
    self.line(q+Y*col(.087*np.sin(age*5.7)),.008,seed,order*1.7)
    self.add(q,.134,seed*col(order)*.141)
    q0=q[0]
    self.shimmer(q0,.369,order[0]*1.53,sugar,-.069)
    self.add(q0,.354,seed*.82*order[0])
    rng=self.dust[i*2048:i*2048+2048]
    lag=(rng[:,0]*2.29+t)%2.29; age=t-lag
    progress=smooth(born,14.75,age)*(1.-smooth(.08,2.116,lag))*(1.-smooth(17.693+i*.36,17.983+i*.363,age))
    pos=path(age)+(rng[:,4:7]-.5)*col(lag*.336+.035)-Y*col(.135*lag**2)
    self.add(pos,.009+.019*rng[:,2],(seed+sugar)*col((.327+.77*np.sin(rng[:,4]*6.23+t*5.76)**4)*progress*1.746),1)
  rng=self.tw
  h=1.06+((rng[:,0]+(t-14.)*(.044+rng[:,1]*.05))%1.)*5.573
  ang=.46*t+4.12*h+rng[:,3]*5.91
  r=radius(h)+.103+rng[:,4]**1.95*.658
  q=radial(ang)*col(r)+Y*col(h)
  gain=(.118+.886*np.sin(rng[:,4]*9.626+t*(2.61+rng[:,2]))**10)*smooth(14.16,15.34,t)*smooth(1.02,1.748,h)*(1.-smooth(5.847,6.578,h))
  self.add(q,.0067+.0172*rng[:,8],sugar*col(gain)*3.51,1)
  self.add(q[::19],.052+.13*rng[::19,6],sugar*col(gain[::19])*2.424,3,rot=.09)
 def meteor(self,t,aspect):
  if t<14.288:return
  for idx,(start,side,y0,y1) in enumerate([(14.525,1,.027,.243),(15.15,-1,.138,.279),(16.379,1,.156,.298),(18.867,-1,.019,.347),(20.548,1,.064,.298),(21.76,-1,.02,.335)]):
   dt=t-start
   if dt<0 or dt>1.572:continue
   age=np.linspace(0,.336,81)
   u=(dt-age)/1.316
   x=.5+.635*(2.*u-1.)*side
   y=y0+(y1-y0)*u
   anchor,R,U,F,width=filmPoint(start+.47,.5,.5,8.7,aspect)
   q=anchor+R*col((x-.5)*width)-U*col((y-.5)*width/aspect)
   g=smooth(0.,.169,u)*(1.-smooth(.771,1.,u))*(1.-age/.337)**1.56
   self.line(q,.015+(1.-age/.336)*.0081,champ,g*1.342)
   self.add(q,.068,champ*col(.068*g))
   self.shimmer(q[0],.162,g[0]*1.453,sugar,.12)
 def show(self,t,eye,target,vp,a,aspect):
  super().show(t,eye,target,vp,a,aspect)
  self.pirouette(t,eye,a)
  self.meteor(t,aspect)
  self.rockets(t,aspect)
  if aspect>1. and t>13.833:
   # Golden bokeh in the valley, reflected glints over the wintry snow.
   u=self.dust[:962];phi=(u[:,0]-.5)*2.312
   p=-radial(phi)*col(8.1+u[:,2]*5.44)+Y*col(.021+.626*np.sin(phi*7.8)+1.034*u[:,3]**2)
   intensity=(.097+.129*abs(np.sin(2.246*t+phi*7.514)))*smooth(13.968,15.136,t)*(.31+.694*u[:,4]**3)*(.073+.927*np.sin(14.81*phi)**6)
   c=(champ+(blue-champ)*col(u[:,7]**4))*col(intensity)
   self.add(p,.035+.157*u[:,6]**3,c*.768,8)
   self.add(p,.15+.283*u[:,6]**3,c*.225)
   u=self.dust[965:2167];phi=(u[:,0]-.5)*2.802
   p=radial(phi)*col(3.1+u[:,7]**2*5.65)+Y*col(-.48+u[:,5]**6*.377)
   g=np.maximum(.0,np.sin(t*(2.387+u[:,7])+22.736*u[:,3]))**14*smooth(14.52,15.74,t)
   self.add(p,.0087+.029*u[:,6],(champ+(pearl-champ)*col(u[:,4]))*col(g*.991),1)

