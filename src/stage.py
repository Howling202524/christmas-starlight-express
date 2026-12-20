from geo import *
from train import TRACK,IVORY,INK,EBONY,CYAN,CHERRY,gift,BRIGHT
from tree import bow
def base(m):
 # Crimson lacquer and turned brass music box on a small snowy hill
 m.lathe(O,[(0,-.588),(2.671,-.588),(2.847,-.575),(2.903,-.54),(2.911,-.492),(2.841,-.456),(2.841,-.167),(2.928,-.145),(2.95,-.105),(2.899,-.04),(0,-.035)],MERLOT,ENAMEL,180)
 for r,y,w,c in [(2.84,-.562,.054,BRASS),(2.873,-.531,.058,GOLD),(2.89,-.467,.021,GOLD),(2.844,-.414,.012,PALE),(2.85,-.184,.012,PALE),(2.909,-.139,.034,GOLD),(2.947,-.081,.033,PALE),(2.822,-.547,.054,BRASS)]:
  m.ring(Y*y,r,w,c,METAL,172,9)
 a=np.linspace(0,tau,1230)
 rr=radial(a)
 for k in [1,-1]:
  pp=2.85*rr+Y*(-.29+.097*np.sin(27*a[:,None])*k)
  m.tube(pp,.0106,GOLD,METAL,6,rr)
 for j in range(54):
  a=(j+.5)*tau/54
  p=radial(a)*2.85-Y*.29
  if j%2:
   star(m,p,.066,.017,PALE,JEWEL,ry(a),.45,4)
  else:
   m.ball(p,.046,PALE,METAL,n=10)
  p=radial(a-tau/108)*2.858-Y*.29
  m.ball(p,.023,'ffd47f',(BULB,j,-1.8),n=9)
 m.cyl(Y*(-.014),2.923,.082,'dcecff',SNOW,190,b=.035)
 # Scalloped edge of the sugar-like snow
 rng=np.random.default_rng(342)
 r=rng.uniform
 for j in range(148):
  a=j*tau/148
  p=radial(a)*2.865-Y*r(.009,.031)
  m.ball(p,(r(.098,.16),r(.036,.078),.105),'e3f1ff',SNOW,ry(a),n=12)
 for j in range(110):
  a=j*tau/110
  m.box(radial(a)*TRACK+Y*.057,(.073,.047,.56),'4c2c25',WOOD,ry(a),.006)
 for s in [-1,1]:
  m.ring(Y*.093,TRACK+s*.202,.024,BRASS,METAL,n=221,m=10)
  m.ring(Y*.112,TRACK+s*.202,.013,PALE,METAL,n=221,m=7)
 presents=[(RUBY,GOLD),(FIR,PALE),('f9dab0',RED),('e69c33',MERLOT),(MERLOT,PALE),(MINT,GOLD)]
 for k in range(14):
  a=k*2.39996;rad=.43+.85*(k/14)
  p=radial(a)*rad
  gift(m,p,(r(.37,.733),r(.335,.69),r(.42,.623)),*presents[k%6],a+r(-.33,.33),k%3)
 for k in range(17):
  a=tau*k/17+.051
  p=radial(a)*r(1.68,1.86)
  x,y,z=(r(.396,.623),r(.258,.623),r(.313,.522))
  if k%3==2:y=.277
  gift(m,p,(x,y,z),*presents[(k*5)%6],a+r(-.29,.31),k%3)
  if y<.311:gift(m,p+Y*(y+.009),(.308,r(.239,.343),.259),*presents[(k*5+1)%6],a+r(-.3,.32),1)
 for j in range(18):
  a=j*tau/18+.19
  m.ball(radial(a)*2.10+Y*.10,r(.064,.145),[GOLD,RED,PALE][j%3],(BAUBLE,j%3),n=17)
 # Gently undulating ground extends behind the set.
 n=124
 x,z=np.meshgrid(np.linspace(-46,46,n),np.linspace(-50,18,n));d=np.sqrt(x*x+z*z)
 y=-.56-.028*d+smooth(2.91,13.,d)*(.73*np.sin(x*.61+z*.126)+1.05*np.cos(z*.46+x*.23))
 m.surface(np.stack([x,y,z],-1),'94b7df',(SNOW,1))
def house(m,x,z,scale,a,idx):
 q=Mesh()
 wall=['4c2025','5c3329','2c455f','82242b','49405a'][idx%5]
 q.box(Y*.76,(1.4,1.52,1.47),wall,BACKGROUND)
 q.box(Y*1.47,(.992,.992,1.445),wall,BACKGROUND,rz(pi/4))
 for s in [-1,1]:
  q.box(v(s*.411,1.766,0),(1.245,.113,1.814),INK,BACKGROUND,rz(-s*.779))
  q.box(v(s*.411,1.845,0),(1.26,.13,1.88),'e7efff',(SNOW,1),rz(-s*.779),.056)
  for j in range(10):
   q.ball(v(s*j*.089,2.19-j*.089,.904),.053,'ffb45c',(BULB,idx+j,-1.52),n=7)
  for k in range(3):
   for j in range(2):
    q.box(v(s*.71,.629+j*.53,k*.42-.43),(.026,.276,.22),'ff9126',(BULB,k+j,-3.14),b=.01)
  for j in range(2):
   q.box(v(s*.385,.534+j*.617,.748),(.29,.312,.037),'ff901e',(BULB,idx+j,-3.8),b=.01)
   q.box(v(s*.385,.534+j*.617,.769),(.026,.319,.033),INK,BACKGROUND)
   q.box(v(s*.385,.584+j*.617,.769),(.296,.023,.037),INK,BACKGROUND)
  q.cyl(v(0,1.72,.756),.152,.043,'ffac38',(BULB,idx,-3.5),n=18,ori=rx(.5*pi))
 q.box(v(-.38,1.997,-.14),(.255,.755,.27),wall,BACKGROUND)
 q.box(v(-.38,2.383,-.14),(.302,.117,.347),'deefff',(SNOW,1),b=.038)
 m.join(q,v(x,-1.22,z),ry(a),scale)
def fir(m,p,h,seed):
 a=np.linspace(0,tau,29)
 u=radial(a);r=.196*h
 for i in range(5):
  y0=i*.15*h
  radius=r*(1.-i*.155)
  span=.386*h*(1.-.078*i)
  edge=(np.sin(a*7.+seed+i*2.)*.054+np.sin(a*13.-seed)*.051)*radius
  def layer(R,y,offset):
   return p+Y*(y0+span*y+offset*edge[:,None])+u*((radius+edge[:,None])*R)
  pts=np.stack([layer(1,0.,1),layer(.70,.23,.8),layer(.24,.68,.4),layer(.0,1.,0)])
  m.surface(pts,'143a47',BACKGROUND)
  pts=np.stack([layer(.887,.068,1.14),layer(.868,.191,.91),layer(.58,.378,.53),layer(.11,.945,.12),layer(0.,1.036,.0)])
  m.surface(pts,'b9d2f7',(SNOW,1))
def town(m):
 rng=np.random.default_rng(8912);r=rng.uniform
 for i in range(46):
  a=r(-1.34,1.59);rad=r(13.4,29.3);x=sin(a)*rad;z=-cos(a)*rad
  p=v(x,-1.6,z)
  fir(m,p,r(3.1,6.68),i*1.303)
 for i in range(18):
  a=-1.19+i*.153;rad=r(13.65,19.74)
  house(m,sin(a)*rad,-cos(a)*rad,r(.801,1.175),-a+r(-.29,.29),i)
 for j in range(18):
  a=r(-1.52,1.67);rad=r(5.6,9.3)
  fir(m,v(sin(a)*rad,-1.44,-cos(a)*rad),r(2.04,4.47),j*1.346)
 for a,h in [(-1.28,4.51),(-.706,3.42),(.73,4.41),(.97,3.11),(.542,2.86)]:
  fir(m,v(sin(a)*7.4,-1.44,-cos(a)*7.4),h,a)
def generate():
 for name,f in [('ground',base),('town',town)]:
  m=Mesh();f(m);a,i=m.arrays()
  np.savez(name+'.npz',a=a,i=i)
  print(name,m.count)
if __name__=='__main__':generate()

