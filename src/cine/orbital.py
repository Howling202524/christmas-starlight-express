from aurum import *
from cinema import *
class Spectacle(Starlight):
 def pathmagic(self,t,eye):
  if t>15.34:return
  age=np.linspace(.0,2.113,374)
  past=t-age
  Q=cometpos(past)
  w=(1.-smooth(.028,2.114,age))*smooth(7.545,8.081,past)*(1.-smooth(13.596,13.796,past))
  s=1.-.55*smooth(11.284,13.145,t)
  amp=smooth(7.54,7.821,t)*(1.-smooth(13.48,13.785,t))
  arm=1+sin(t*4.12)*.13
  q=Q[0]
  self.add(q,1.384*s,gold*.303*amp)
  self.add(q,.581*s,gold*amp*1.26)
  self.add(q,.228*s,sugar*amp*4.63)
  self.add(q,.557*s,champ*amp*3.69,4,rot=t*.327)
  self.add(q,.922*s,sugar*amp*2.11,3,ry=.113*s,rot=-.074)
  for i in range(5):
   f=age*8.882+i*1.571+t*3.76
   off=np.stack([np.cos(f),np.sin(f),np.sin(.8*f)],1)*col((.04+i*.0404)*np.sin(age*2.06))
   p=Q+off*(.0 if i==0 else s)
   radius=(.027 if i==0 else .009)*s*(1.-age*.34)
   c=champ*4.26+sugar*1.78 if i==0 else (gold*2.75 if i!=3 else v(.613,1.,.896)*1.093)
   self.line(p,radius,c,w)
  self.add(Q,.126*s,gold*col(w)*.194)
  rng=self.dust[:6584]
  age=(rng[:,0]*2.33+t)%2.33
  past=t-age
  q=cometpos(past)
  stars=(rng[:,2:5]-.5)*col(.078+age*(.128+1.183*rng[:,7]**2))-.242*Y*col(age**2)
  q+=s*stars
  glow=smooth(7.517,7.743,past)*(1.-smooth(13.73,13.89,past))*(1.-smooth(.04,1.,age/(.628+1.68*rng[:,6])))*(.29+.716*np.cos(t*(8.73+4.443*rng[:,3])+rng[:,7]*9.14)**2)
  c=gold*(1.-rng[:,4:5])+sugar*rng[:,4:5]
  self.add(q,s*(.006+.025*rng[:,5]),c*col(glow)*6.793,1)
  self.add(q[::18],s*(.014+.127*rng[::18,8]),sugar*col(glow[::18])*2.272,3,rot=t*.53)
 def starclock(self,t,eye):
  if t>11.241:return
  # 3 golden hands race along the dial, releasing short trails of embers.
  delta=t-7.5;rise=smooth(7.524,8.105,t);fall=1.-smooth(9.904,11.207,t)
  s=rise*fall
  for arc in range(3):
   age=np.linspace(.0,1.298,174)
   a=arc*tau/3.+1.247+(delta-age)*3.58
   r=3.176+.121*np.sin(a*6.+1.339)+.382*np.sin(age*2.44)
   f=smooth(.095,.63,delta-age)*(1.-smooth(.011,1.299,age))*fall
   q=radial(a)*col(r)+Y*col(.052+.118*np.cos(a*6.+1.36)+.56*age**1.6)
   shade=[champ,sugar,v(.29,.823,1.)][arc]
   self.line(q,.023*(1.-.55*age),shade*3.98,f)
   self.line(q+Y*.033,.012,shade*1.43,f)
   self.add(q,.192,shade*col(f*.116))
   self.shimmer(q[0],.457,1.74*s,shade,.17)
   self.add(q[0],.699,shade*(.634*s))
  # A beaded arc, short radial traces and tiny descending sparks.
  rng=self.dust[:6320];a=tau*rng[:,1]
  r=3.24+rng[:,3]**1.44*3.07
  pp=radial(a)*col(r)+Y*col(-.22+rng[:,0]*.06+np.sin(a*6.)*.023)
  wave=gauss(r-2.9-(delta-.204)*3.21,.171)
  g=(.04+.63*wave+.54*np.maximum(0,np.cos(a*3.-t*4.63+rng[:,7]*.91))**12)*s
  c=champ+(aqua-champ)*smooth(3.33,5.11,col(r))
  self.add(pp,.0139+rng[:,8]*.032,c*col(g*3.256),1)
  self.add(pp[::49],.124,c[::49]*col(g[::49]*1.958),3,ry=.182,rot=.261)
  progress=smooth(7.524,8.425,t)
  if progress<1:
   m=self.dust[:2412]
   a=tau*m[:,0]+progress*2.94
   angle=np.round(a*12/tau)*tau/12
   angle+=.439*progress
   r=(.6+3.23*progress)*(.72+.26*m[:,3])
   rot=angle+.047*(m[:,5]-.5)
   field=radial(rot)*col(r)+Y*col(6.661-4.63*progress+.62*m[:,4])
   power=.61*smooth(7.508,7.674,t)*(1.-smooth(.22,1.,progress))
   self.add(field,.006+.019*m[:,2],sugar*col(.11+.64*m[:,3])*power*2.88,1)
 def coronation(self,t,eye):
  if t<11.105 or t>14.992:return
  center=starpos(t)
  # Nested orbital planes sweep around the 3D topper like polished watch springs.
  emerge=smooth(11.337,12.47,t)
  burst=smooth(13.664,14.847,t)
  release=smooth(13.773,14.967,t)
  a=emerge*(1.-release)
  R=(1.82-.84*emerge)*(.97-.21*smooth(12.8,13.658,t))+burst*3.185
  vals=self.dust
  for i in range(3):
   angle=(t-12.)*(2.73+.33*i)+tau*i/3.
   orient=ry(.883*sin(t*1.68+i)+.417*i)@rz(.62*(i-1)+.672*sin(t*2.47+i*1.87))@rx(.631+.67*cos(t*1.26+i*1.938))
   def orbital(alpha,radius=1.):
    return (radial(alpha)*col(radius))@orient.T*R*(.934+.097*i)+center
   head=orbital(angle)[0]
   shade=[gold,sugar,v(.276,.86,1.)][i]
   u=np.linspace(0,tau,222)
   path=orbital(angle-u)
   intensity=a*(.153+.88*np.exp(-.596*u))*(.75 if i==2 else 1.)
   self.line(path,(.0082-.0045*u/tau)*(.962+burst),shade*2.925,intensity)
   path2=orbital(angle-u,.975)
   self.line(path2,.0028,shade*2.19,intensity)
   self.add(path[::2],.0361,shade*col(.14*intensity[::2]))
   self.add(head,.252,shade*.782*a)
   self.add(head,.225,shade*3.4*a,4,rot=.177)
   self.add(head,.058,sugar*6.2*a,1)
   rng=vals[i*976:(i+1)*976]
   k=rng[:,2]*tau
   f=a*(.13+.96*np.maximum(.0,np.cos(2.41*k-t*3.21))**12)
   points=orbital(angle-k,1.+.026*(rng[:,4]-.5))+(rng[:,5:8]-.5)*col(.135*np.sin(k*.5))
   self.add(points,.0059+.0115*rng[:,8],shade*col(f*3.759),1)
  # Converging stars in deep space.
  if t<13.74:
   pos=self.dust[:2254]
   rng=pos[:,2]
   d=pos[:,4]*2.-1.
   u=radial(tau*pos[:,5]+t*.519)*col(np.sqrt(1.-d*d))+Y*col(d)
   r=.596+(.78+pos[:,7]**1.29*3.26)*(1.-smooth(11.21+pos[:,3]*1.138,13.75,t))
   q=center+u*col(r)
   bright=(.081+.919*np.cos(rng*12.41+t*4.354)**10)*a*smooth(13.71,13.31,t)
   self.add(q,.0047+.0149*pos[:,0],(gold+(pearl-gold)*col(pos[:,1]))*col(bright)*2.18,1)
   self.add(q[::19],.039+.042*pos[::19,1],sugar*col(bright[::19])*1.754,3,rot=.16)
 def supernova(self,t,eye):
  if not 13.624<t<17.43:return
  dt=t-13.741
  if dt<0:return
  center=CROWN+Y*.128
  wave=1.-math.exp(-dt*2.04)
  # A pressure wave rolls through curved ribbons of stardust.
  alpha=smooth(0.,.138,dt)*(1.-smooth(.231,1.166,dt))
  A=ry(.411)
  for i in range(2):
   u=np.linspace(0,tau,360)
   radius=(2.63-.361*i)*wave+(.84-.343*i)*dt
   q=(radial(u)*col(radius*(1.+.016*np.sin(22*u+dt*2.3))))@rx(1.4-.23*i).T@A.T+center
   c=[champ,v(.218,.749,1.)][i]
   self.line(q,.0211*(1.+dt*.43),c*2.73,alpha*(.204+.414*np.cos(u*3.456+dt)**2))
   self.add(q,.177,c*alpha*.091)
  rng=self.dust[:4251]
  d=rng[:,4]*2.-1.
  direction=radial(tau*rng[:,5])*col(np.sqrt(1.-d*d))+Y*col(d)
  mag=1.031+rng[:,1]*4.73
  stamp=dt-.092*rng[:,0]
  def burst(s):
   c=np.maximum(s,0.)
   return center+direction*col(mag*((1.-np.exp(-2.54*c))+.273*c))-Y*col(.787*c**2)
  q=burst(stamp)
  G=smooth(0.,.067,stamp)*(1.-smooth(.216,1.107+rng[:,7]*1.66,stamp))*(.27+.739*np.cos(t*7.4+5.8*rng[:,8])**6)
  c=(champ+(pearl-champ)*col(rng[:,6]**2))*col(G)
  self.add(q,.009+.028*rng[:,3],c*4.59,1)
  self.add(q[::15],.104+.071*rng[::15,2],sugar*col(G[::15])*1.41,3,rot=t*.162)
  self.add(q[::5],.0141,c[::5]*2.48,5,ry=.0022,ex=burst(stamp-.129)[::5])
 def show(self,t,eye,target,vp,a,aspect):
  self.pathmagic(t,eye)
  self.starclock(t,eye)
  self.coronation(t,eye)
  self.supernova(t,eye)
def gauss(x,scale):return np.exp(-(x/scale)**2)

