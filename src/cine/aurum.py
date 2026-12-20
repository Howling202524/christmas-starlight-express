from fx import FX,gold,sugar,aqua,pink,sat
from cinema import *
import moderngl as gl
from train import TRACK
blue=v(.174,.449,1.)
peach=v(1.,.252,.045)
pearl=v(.791,.965,1.)
champ=v(1.,.595,.169)
def col(x):return np.asarray(x).reshape(-1,1)
def loc(q):return np.asarray(q).reshape(-1,3)
def rotpt(a,b):return np.sin(col(a))*b[0]+np.cos(col(a))*b[1]
def translate(t,q):
 return trainpoint(t,np.asarray(q))
def unitpow(x):return np.asarray(x)**2
class Starlight(FX):
 def __init__(self,c,lamps):
  super().__init__(c,lamps)
  r=np.random.default_rng(922541)
  self.dust=r.uniform(0.,1.,(13152,12))
  self.ash=r.normal(0.,1.,(7404,5))
  self.confetti=r.uniform(0.,1.,(2557,10))
  self.buf.orphan(6_000_000)
 def line(self,p,width,color,fade=1.,kind=5):
  n=len(p)-1
  if n<=0:return
  r=np.broadcast_to(np.asarray(width),(len(p),))
  q=np.broadcast_to(color,(len(p),3))*col(fade)
  self.add(p[:-1],r[:-1],(q[:-1]+q[1:])*.5,kind,ry=r[1:],ex=p[1:])
 def shimmer(self,p,r,brightness,c=sugar,angle=.0):
  self.add(p,r*.196,c*(brightness*1.79),0)
  self.add(p,r,c*(brightness*1.657),3,ry=r*1.19,rot=angle)
 def localSnow(self,t,eye,tar,vp,foc):
  if t>7.5:return
  # Snow blown towards the viewer near the train headlight, sharply focused at the plane of the subject.
  m=self.dust[:6105]
  d=tar-eye;l=np.linalg.norm(d)
  rng=5.35 if t<2.5 else 3.7
  p=radial(m[:,0]*tau)*col(1.959+1.78*m[:,1])+Y*col(((m[:,2]*3.76-t*(.152+.322*m[:,3]))%3.76)-.223)
  p+=X*col(.123*np.sin(t*1.71+m[:,6]*76.))+.127*Z*col(np.sin(2.17*t+m[:,1]*44.))
  pr=p@vp.T[:3]+vp[:,3]
  dep=pr[:,3]
  mask=(dep>.12)&(dep<rng)&(np.abs(pr[:,0])<1.12*dep)&(np.abs(pr[:,1])<1.13*dep)&(p[:,1]>.097)
  p=p[mask];dep=dep[mask]
  u=m[mask];n=len(u)
  coc=np.abs(dep-foc[0])/np.maximum(.174,dep)
  size=(.0019+.0101*u[:,5]**4)*(.445+.555*smooth(.15,1.28,dep))
  size+=dep*np.minimum(.039,coc*.0211)*u[:,8]
  factor=smooth(.11,.406,dep)*(1.-smooth(rng-.696,rng,dep))*(1.-smooth(.11,1.49,coc)*.733)
  intensity=(.39+.561*u[:,7])*(.726+.247*np.sin(t*4.21+tau*u[:,9]))*factor
  intensity*=1.-.72*smooth(4.56,6.28,t)
  if t<2.51:
   dist=np.linalg.norm(p-trainpoint(t,v(.624,.716,0)),axis=1)
   intensity*=1.+.792*np.exp(-dist*dist*4.)
  color=pearl+(sugar-pearl)*u[:,1:2]*.696
  self.add(p,size,color*col(intensity),np.where(coc<.216,np.where(u[:,5]>.86,2.,1.),8.),a=np.minimum(1.,intensity*.65),rot=u[:,4]*4.51+t*1.53)
 def ignition(self,t,eye):
  if t>5.35:return
  lamp=trainpoint(t,v(.624,.716,0))
  vcam=unit(eye-lamp)
  lit=max(.0,tangent(phase(t))@vcam)
  if t<2.5:
   self.add(lamp+.014*vcam,.381,sugar*(.242+.421*lit))
   self.add(lamp+.014*vcam,.143,gold*.384)
   self.add(lamp+.014*vcam,.512,champ*.912,3,ry=.322,rot=-.07)
   for k in [-1,1]:
    pos=trainpoint(t,v(.578,.355,.231*k))
    self.add(pos,.111,champ*.41)
   for i in range(5):
    theta=i*tau/5
    q=trainpoint(t,v(.598,.507+.104*cos(theta),.104*sin(theta)))
    self.shimmer(q,.084,max(.0,cos(t*4.1+i*1.213))**7*1.8,angle=.09)
   return
  # Hot brass sparks kick back from the wheel on the curve.
  if t>=4.73:return
  u=self.dust[:320]
  for j,x in enumerate([-.37,-.054,.329]):
   dt=(t+u[:,0]*.47)% .47
   vel=np.stack([-.77-u[:,2]*.476,.112+.841*u[:,3]**2,.036+.386*u[:,4]],axis=1)
   h=np.array([x,.031,.209])
   locp=h+vel*col(dt)-1.686*Y*col(dt**2)
   sv=h+vel*col(np.maximum(0.,dt-.015)) -1.686*Y*col(np.maximum(0.,dt-.015)**2)
   p=trainpoint(t,O)+locp@ry(phase(t)).T
   q=trainpoint(t,O)+sv@ry(phase(t)).T
   w=1.-smooth(.02,.33,dt)
   w*=smooth(.092,.141,p[:,1])*(.076+.915*np.maximum(.0,np.cos(28.33*(t-dt)+1.467*j))**12)
   w*=(1.-smooth(3.451,4.364,t))
   c=(champ*(.44+u[:,5:6]*.676)+peach*.676)*col(w)
   self.add(p,.00149+u[:,8]*.0012,c*4.31,5,ex=q)
   self.add(p,.0072+u[:,8]*.006,c*.694,0)
   self.shimmer(trainpoint(t,h+Z*.054),.052,float(np.max(w))*1.25,champ,.17)
 def sparkLift(self,t,eye):
  if t<4.232 or t>=7.50:return
  q=cometpos(t);off=unit(eye-q)
  w=smooth(4.258,4.59,t)*(1.-smooth(7.49,7.66,t))
  r=(.87+.228*smooth(6.71,7.47,t))*(1.0-.511*smooth(4.8,6.17,t))
  self.add(q,.381*r,gold*w*.733)
  self.add(q,.153*r,champ*w*1.68)
  self.add(q,.114*r,sugar*w*5.71,4,rot=.426*t)
  self.add(q,.242*r,sugar*w*1.872,3,ry=.076*r,rot=.143)
  # Threads of molten light and smaller drifts detached by the train's slipstream.
  age=np.linspace(0.,1.10,157)
  u=t-age;p=cometpos(u)
  f=smooth(4.336,4.642,u)*(1.-smooth(.015,1.1,age))
  for i in range(4):
   a=age*12.84+t*3.611+i*2.36
   x=(.007+.0087*i)*np.sin(age*4.15)
   strand=p if i==0 else p+col(x)*np.stack([np.cos(a),np.sin(a),.68*np.sin(a*.75)],1)
   radius=(.0098 if i==0 else .0039)*r*(1.-age*.626)
   self.line(strand,radius,champ*4.98+sugar*1.92 if i==0 else gold*2.481,f)
   if i==0:self.add(p,.038*r,gold*col(.18*f))
  rng=self.trail[:2146]
  age=(rng[:,0]*1.45+t)%1.45
  before=t-age
  p=cometpos(before)
  drift=(rng[:,2:5]-.5)*col(.011+(.021+rng[:,6]*.2)*age) - .061*Y*col(age**2)
  p+=drift
  bright=smooth(4.282,4.664,before)*(1.-smooth(.11,.84+.565*rng[:,6],age))*(.206+.81*np.cos(rng[:,1]*51.+t*(4.7+4.98*rng[:,2]))**6)
  self.add(p,r*(.0023+.0077*rng[:,8]**2),col(bright)*(sugar*.79+gold)*2.37,1)
  self.add(p[::17],.051*r,sugar*col(bright[::17])*1.89,3,ry=.074*r,rot=.1)
  if t>7.08:
   self.add(SEAL+.006*off,.217,sugar*smooth(7.081,7.425,t)*1.2,3,ry=.354)
   self.add(SEAL+.006*off,.125,gold*smooth(7.16,7.394,t)*.467)
 def crown(self,t,eye):
  if t<7.5:return
  p=starpos(t);orient=starori(t)
  w=unit(eye-p)
  normal=orient@Z
  k=smooth(.13,.615,abs(w@normal))
  q=p+w*.261
  flash=flare(t,13.784,.18)+.774*flare(t,7.517,.263)
  on=smooth(13.38,13.791,t)
  glow=.57+.21*sin(t*2.51)
  self.add(q,.232,gold*(.081+.675*on+flash*1.7))
  self.add(q,.596+.156*glow,gold*(.023+.206*on+.574*flash))
  self.add(p,1.181+.627*on,champ*(.36*on+flash))
  self.add(q,1.742+flash*1.15,gold*(.258*on+flash*.926),9,rot=t*.01)
  self.add(q,.778+.1*sin(t*2.6),sugar*(.103*k+.693*on+flash*2.1),3,ry=.935+.061*cos(t*2.61),rot=.048*cos(t*.7))
  self.add(q,1.885,sugar*(.195*on+.82*flash),3,ry=.113)
  for j in range(5):
   pos=p+orient@rz(j*tau/5)@Y*.536
   light=1.19*max(.0,cos(t*2.16+j*2.134))**8
   self.shimmer(pos+unit(eye-pos)*.039,.111+.103*on,.118+.152*on+light,angle=.239)
 def garland(self,t,eye,illum):
  if t<3.6:return
  lamps=self.lamps;P=lamps[:,:3];r=lamps[:,3];h=lamps[:,4];f=lamps[:,5];V=unit(eye-P)
  level=.117+.939*smooth(-.24,.28,illum[0]-P[:,1]+.043*np.sin(np.arctan2(P[:,0],P[:,2])*5.+t*1.8))
  intensity=(.68+.21*np.cos(f*5.+t*3.7)+.16*np.sin(f+2.3*t))*level
  shade=gold*(1.-h[:,None])+sugar*h[:,None]
  self.add(P+V*r[:,None]*1.3,r*5.125,shade*(intensity[:,None]*.447))
  spark=np.maximum(.0,np.cos(f*4.+t*(1.442+.78*h)))**23 *level
  ii=(spark>.117)&(np.arange(len(f))%2==0)
  pos=P[ii]+V[ii]*r[ii,None]*1.3
  self.add(pos,.065+r[ii]*4.26,sugar*spark[ii,None]*3.23,3,ry=r[ii]*6.7+.081,rot=f[ii]*.029+.17*sin(t*.64))
 def draw(self,t,eye,target,vp,a,illu,W,H,noise,zoom,foc):
  from render import assign
  c=self.c
  assign(self.pr,t=t,zoom=zoom,eye=eye,vp=vp,canvas=(W,H),grain=2)
  noise.use(2)
  c.enable_only(gl.DEPTH_TEST|gl.BLEND)
  c.depth_func='<='
  c.fbo.depth_mask=False
  self.parts=[]
  def submit():
   if self.parts:
    b=np.concatenate(self.parts)
    if b.nbytes>self.buf.size:self.buf.orphan(b.nbytes*2)
    self.buf.write(b);self.vao.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=len(b));self.parts.clear()
  c.blend_func=gl.ONE,gl.ONE
  self.ignition(t,eye)
  self.sparkLift(t,eye)
  self.garland(t,eye,illu)
  self.crown(t,eye)
  if t>=7.5:self.show(t,eye,target,vp,a,W/H)
  submit()
  c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
  if t<2.497 or t>3.689:self.steam(t,eye)
  if t<7.5:self.localSnow(t,eye,target,vp,foc)
  else:self.snowfall(t,eye,target,vp,a)
  submit()
  c.fbo.depth_mask=True;c.depth_func='<';c.enable_only(0)
 def show(self,t,eye,target,vp,a,aspect):
  pass

