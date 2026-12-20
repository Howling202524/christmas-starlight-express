from geo import *
def radius(y):
 return .03+2.09*np.maximum((6.34-np.asarray(y))/5.35,0)**.94
def wood(m,lite=False):
 rng=np.random.default_rng(917)
 rnd=rng.uniform
 m.cyl(Y*2.96,.19,5.9,'472116',WOOD,22)
 m.cyl(Y*.46,.295,.67,'49221a',WOOD,30)
 stems=[];tips=[];tints=[]
 for layer,y in enumerate(np.linspace(1.065,6.135,14)):
  rad=radius(y)
  nb=int(6+7.6*rad)
  offset=layer*2.39
  for j in range(nb):
   a=(j+rnd(-.155,.155))*tau/nb+offset
   r=rad*rnd(.875,1.007)
   endY=y+rnd(-.095,.095)
   w=radial(a);side=tangent(a)
   def near(t):
    return w*r*t+Y*(endY+.51*r**.66*(1-t)**1.6-.16*np.sin(t*pi)+.07*t**5)+side*(.082*t*sin(a*3.3))
   stem=np.stack([near(t) for t in np.linspace(0,1,9)])
   m.tube(stem,np.linspace(.031,.006,len(stem)),'3e2317',WOOD,5,side)
   scale=.56+.44*min(1.,r)
   for ix in range(max(3,int(r*6.7)+2)):
    t=.12+.87*ix/(max(3,int(r*6.7)+2))
    for s in (-1,1):
     dt=min(.99,t+rnd(-.038,.04))
     p=near(dt)
     across=scale*(.13+.31*(1-dt)**.55)*rnd(.73,1.09)
     reach=min(r*(1-dt)+.095,scale*rnd(.26,.49))
     q=near(min(.998,dt+reach/r))+side*across*s+Y*rnd(-.118,.152)*scale
     q+=w*max(0,reach-r*(1-dt))*.88
     stems.append(p);tips.append(q)
     tints.append(rnd(.56,1.33))
   for ix in range(max(2,int(r*4.8))):
    t=rnd(.33,.96)
    p=near(t)
    stems.append(p)
    tips.append(p+Y*rnd(.15,.354)*scale+w*rnd(.07,.275)*scale+side*rnd(-.13,.13))
    tints.append(rnd(.55,1.4))
 for i in range(35):
  stems.append(Y*(5.82+i*.012))
  tips.append(Y*(6.08+i*.011)+radial(i*2.4)*(.215-.005*i))
  tints.append(1.0)
 stems=np.stack(stems);tips=np.stack(tips);tints=np.array(tints)
 u=unit(tips-stems);s=unit(np.cross(u,Y));b=unit(np.cross(s,u))
 # Main feathery sprigs, thin dark silken cores.
 n=7;t=np.linspace(0,1,n)
 sprig=stems[:,None,:]*(1.-t[None,:,None])+tips[:,None,:]*t[None,:,None]-.046*Y*np.sin(pi*t)[None,:,None]
 sprig+=rnd(-.009,.009,sprig.shape)
 color=np.array([rgb('0c5f4e'),rgb('12856a'),rgb('074632'),rgb('156358'),rgb('126455'),rgb('24806d')])[rng.integers(0,6,len(stems))]*tints[:,None]
 for f in [s,b]:
  leaf= f[:,None,:]*np.array([.024,.05,.052,.043,.036,.025,0])[None,:,None]
  pts=np.stack([sprig+leaf,sprig-leaf],axis=2)
  ns=unit(np.cross(f,u))
  ns=np.stack([ns+f*.5,ns-f*.5],axis=1)
  offset=np.arange(len(stems))[:,None]*2*n
  m.put(pts,np.tile(ns[:,None],(1,n,1,1)),np.tile((color*.5)[:,None,:],(1,n*2,1)),PINE,None,offset+faces(n,2))
 # Each needle is a tapered curved highlight along the branchlet.
 for start in range(0,len(stems),450):
  k=38 if lite else 67
  I=np.repeat(np.arange(start,min(start+450,len(stems))),k)
  count=len(I)
  t=(np.tile(np.arange(k),len(I)//k)[:,None]+rnd(0,1,(count,1)))/k
  p=stems[I]*(1.-t)+tips[I]*t-.046*Y*np.sin(pi*t)
  a=np.arange(count)[:,None]*2.39996+rnd(-.24,.24,(count,1))
  fan=s[I]*np.cos(a)+b[I]*np.sin(a)
  length=(.55+.45*np.minimum(1,np.linalg.norm(tips[I]-stems[I],axis=1,keepdims=True)*2.65))*rnd(.076,.155,(count,1))
  along=unit(u[I]*(.62+.83*t+rnd(-.16,.43,(count,1)))+fan*(1.01-.5*t)+.12*Y)
  end=p+along*length
  strip=unit(np.cross(fan,u[I]))
  wd=rnd(.007,.017,(count,1))*(1.24 if lite else 1.)
  normal=unit(fan*.97-u[I]*.33+Y*rnd(.0,.72,(count,1))+.6*strip)
  root=p+(.011*fan)
  pts=np.stack([root-wd*strip,root+wd*strip,end+.01*Y],axis=1)
  ns=np.stack([normal-.22*strip,normal+.22*strip,normal+.45*Y+.35*u[I]],axis=1)
  c=color[I]*rnd(.6,1.25,(count,1))
  final_col=c*1.35+rgb('6f9774')*.07
  frost=(rnd(0,1,(count,1))<.1)*np.maximum(0,fan[:,1:2])*np.clip((t-.47)*2.,0,1)
  final_col=final_col*(1-frost)+frost*rgb('bbd9dc')
  colors=np.stack([c*.48,c*.55,final_col],axis=1)
  m.put(pts,ns,colors,PINE)

def bow(m,p,size,ori,col=RED,bright=True):
 # Two folded satin loops, with stitched gilded selvedges.
 for sign in [-1,1]:
  a=np.linspace(0,1,32)[:,None]
  b=np.linspace(-1,1,9)[None]
  x=sign*(.049+.485*np.sin(a*pi)**.66+.055*b*np.sin(a*pi))
  y=.095+.16*np.sin(a*pi)-.156*a+.194*b*(.34+.8*np.sin(a*pi)**.65)+.046*np.sin(2*pi*a)
  z=.235*np.sin(tau*a)-.049*a-.041*b*b+.039*np.cos(2*pi*b)*np.cos(pi*a)**4
  def fabric(x,y,z):
   vs=np.stack(np.broadcast_arrays(x,y,z),-1)@ori.T*size+p
   m.surface(vs,col,SATIN)
   if bright:
    for i in (0,-1):m.tube(vs[:,i],.008*size,PALE,METAL,5,ori@Y)
  fabric(x,y,z)
  x=sign*(.032+.32*a+.077*np.sin(1.72*pi*a)+.131*b*(.55+.58*a))
  y=-.015-.56*a+.139*(1.-abs(b))*a**7+.036*b*a
  z=-.068+.235*a-.101*np.sin(1.74*pi*a)+.036*b*np.sin(5*a)
  fabric(x,y,z)
 m.ball(p+ori@Z*.11*size,np.array([.136,.146,.11])*size,col,SATIN,ori,n=18)
 for i in [-1,1]:
  m.ring(p+ori@(Z*.11+X*.08*i)*size,.109*size,.009*size,GOLD,METAL,28,5,ori@rz(pi/2))
def candy(m,p,size,ori):
 th=np.linspace(0,pi,26)
 path=np.vstack([np.stack([np.full(30,-.25),np.linspace(-.71,.36,30),np.zeros(30)],1),np.stack([-.25*np.cos(th),.36+.25*np.sin(th),th*0],1)[1:],np.stack([np.full(5,.25),np.linspace(.36,.255,5),np.zeros(5)],1)[1:]])
 ps=path@ori.T*size+p
 m.tube(ps,.082*size,'fff6df',CANDY,12,ori@Z)
 for q in [ps[0],ps[-1]]:m.ball(q,.082*size,'ffe5c1',ENAMEL,n=10)
def bell(m,p,size,ori):
 m.lathe(p,np.array([[.32,-.34],[.51,-.33],[.51,-.278],[.4,-.25],[.333,-.10],[.315,.15],[.303,.23],[.254,.32],[.162,.39],[.0,.416]])*size,GOLD,METAL,26,ori)
 m.ring(p+ori@Y*(-.171*size),.378*size,.026*size,MERLOT,ENAMEL,26,6,ori)
 m.ball(p+ori@Y*(-.332*size),.151*size,BRASS,METAL,n=14)
def globe(m,p,r,ori,col,k):
 m.ball(p,r,col,(BAUBLE,k,.0),ori,n=32,m=21)
 m.cyl(p+Y*r*1.02,.209*r,.209*r,GOLD,METAL,16,b=.024*r)
 m.ring(p+Y*r*1.20,.112*r,.021*r,PALE,METAL,14,5,ori@rx(pi*.5))
def gar_y(a):return 1.365+(a-.1)*.20+np.sin(a*4.0+.45)*.078
def garments(m):
 rnd=random.Random(49)
 for kind in (0,1):
  a=np.linspace(-1.45,22.7,1050)
  y=gar_y(a)+kind*.052
  rad=radius(y)+.098+.011*np.cos(16*a)+.006*kind
  rad-=.57*(1.-smooth(-1.45,-.77,a))+.36*smooth(21.38,22.7,a)
  coords=radial(a)*rad[:,None]+y[:,None]*Y
  width=(.51+.49*np.minimum(rad,1))*.078
  if kind==0:
   ws=np.linspace(-1,1,7)
   u=radial(a)
   ang=-.37+.29*np.sin(a*4.+.47)+.191*np.sin(a*2.-.38)
   strip=(np.cos(ang[:,None])*Y+np.sin(ang[:,None])*u)[:,None,:]*ws[None,:,None]*width[:,None,None]
   points=coords[:,None,:]+strip-u[:,None,:]*(.11*ws**2)[None,:,None]*width[:,None,None]
   m.surface(points,'aa051c',SATIN)
   for j in (0,-1):m.tube(points[:,j],.010,GOLD,METAL,6,radial(a))
  else:
   m.tube(coords+.008*radial(a),.0035,PALE,METAL,4,radial(a))
 a=np.linspace(-1.985,24.18,950)
 y=gar_y(a)+.431-.107*np.cos(a*4+.1)
 r=radius(y)+.075
 path=radial(a)*r[:,None]+y[:,None]*Y
 m.tube(path,.006,GOLD,METAL,5,radial(a))
 dist=np.cumsum(np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1)])
 i=np.searchsorted(dist,np.arange(0,dist[-1],.066))
 m.balls(path[i],np.where(np.arange(len(i))%3==0,.032,.019),PALE,METAL,10,6)
def decor(m):
 rnd=random.Random(865)
 R=rnd.uniform
 placed=[]
 # Designed interval of ornaments independent of the fine scattered bubbles.
 def attach(a,y,r,kind=0,k=0,col=RED):
  ori=ry(a)@rz(R(-.34,.34))
  center=Y*y+radial(a)*(radius(y)+.04+r*.57)
  placed.append((center,r))
  if kind==0:
   globe(m,center,r,ry(a+R(-1,1))@rz(R(-.26,.26)),col,k)
  elif kind==1:
   bow(m,center,r*1.96,ori,col)
  elif kind==2:
   star(m,center,r*1.2,.41*r,PALE,(JEWEL,1.,.3),ori)
   m.tube(staroutline(center,1.21*r,ori),.0095,GOLD,METAL,5,ori@Z)
  elif kind==3:
   candy(m,center,r*1.83,ry(a)@rz(rnd.choice([1,-1])*R(.35,.64)))
  elif kind==4:
   bell(m,center,1.98*r,ori)
  if kind in (0,2,4):
   m.line(center+Y*r,center+Y*(r+.185)-radial(a)*.156,.0058,PALE,METAL,6)
 for y,a,r in [(1.335,-.31,.316),(1.5,1.02,.32),(2.33,-1.13,.308),(2.59,.35,.315),(3.52,-.36,.263),(3.81,1.03,.28),(4.58,-1.035,.234),(4.86,.405,.226),(5.75,-.52,.155)]:
  attach(a,y,r,1,col='d80926')
 def fits(a,y,r):
  p=Y*y+radial(a)*(radius(y)+.04+r*.57)
  return all((p-q)@(p-q)>(r+s+.027)**2 for q,s in placed)
 # Fill each concentric band with hanging jewels that clear the ribbon.
 palette=['e00322','bf0725','ffbf49','ffe8b4','c90d2c','e6982b','0eada2','b50116','e9ede5']
 for target in range(115):
  for tries in range(64):
   a=R(-pi,pi);y=R(1.065,6.04);r=R(.137,.222)*min(1,.59+.45*radius(y))
   if not fits(a,y,r):continue
   ya=gar_y(a)
   if abs((y-ya+pi*.2)%(pi*.4)-pi*.2)<r*.78+.074:continue
   knd=rnd.choices([0,2,3,4],weights=[62,16,10,12])[0]
   if y>5.25 and knd==3:knd=0
   attach(a,y,r,knd,rnd.choice([0,0,0,1,2,3,4]),rnd.choice(palette));break
 for target in range(175):
  a=R(-pi,pi);y=R(1.01,6.145);r=R(.04,.111)
  if not fits(a,y,r):continue
  p=Y*y+radial(a)*(radius(y)+R(-.045,.076))
  m.ball(p,r,rnd.choice(palette),(BAUBLE,0,0),n=14)
def lights(m):
 rng=np.random.default_rng(1021)
 rnd=rng.uniform
 lamps=[]
 for j in range(2):
  a=np.linspace(-.1,tau*7.28,440)
  y=1.058+.106*a+.123*np.sin(4.*a)+j*.312+.11*np.sin(3.*a+j*2.3)
  r=radius(y)+.073+np.sin(6.1*a)*.041
  points=radial(a)*r[:,None]+y[:,None]*Y
  m.tube(points,.0062,'72562a',METAL,5,radial(a))
  dist=np.cumsum(np.r_[0,np.linalg.norm(np.diff(points,axis=0),axis=1)])
  ii=np.searchsorted(dist,np.arange(.026,dist[-1],.168))
  for p in points[ii]:
   if not 1.<p[1]<6.27:continue
   lamps.append([*p,rnd(.018,.035),rnd(0,.65),rnd(0,6.28)])
 for i in range(600):
  a=rnd(0,tau);y=rnd(1.,6.31)
  rr=radius(y)*rnd(.70,1.01)+rnd(.0,.095)
  p=radial(a)*rr+Y*y
  lamps.append([*p,rnd(.009,.024),rnd(0,1),rnd(0,6.28)])
 lamps=np.array(lamps,dtype=f32)
 colors=np.array([v(1,.39,.039)*(1-l)+v(1,.83,.36)*l for l in lamps[:,4]])
 m.balls(lamps[:,:3],lamps[:,3],colors,np.stack([lamps[:,5]*0+BULB,lamps[:,5],lamps[:,3]*32],-1),9,5)
 return lamps
TOP=6.744
def topper(m):
 # A faceted champagne star, floating within a double hand-beaded frame.
 p=O
 star(m,p,.472,.181,'ffc33e',(STAR,0.,.0),None,.462)
 for r,w in [(.486,.013),(.560,.007)]:
  m.tube(staroutline(p,r,inner=.462),w,PALE,(JEWEL,2.),8,Z)
 line=staroutline(p,.525,inner=.462)
 for i in range(10):
  for t in np.linspace(.0,.857,7):
   q=line[i]*(1.-t)+line[i+1]*t
   m.ball(q,.030 if t==0. else .012,'ffeeac',(JEWEL,2),n=10)
 for i in range(5):
  a=rz(tau*i/5)
  m.line(Z*.174,a@Y*.47,.007,'ffe4a1',(JEWEL,1.),7)
  m.ball(a@Y*.492,.023,'fff6af',(JEWEL,1.),n=12)
 star(m,Z*.191,.138,.048,'fff8be',(STAR,1),None,.50)
 for i in range(5):
  a=rz((i+.5)*tau/5)
  m.ball(a@Y*.336,(.022,.073,.018),'ffd353',(JEWEL,1),a,n=10)
def generate(lite=False):
 m=Mesh()
 t0=time.time()
 wood(m,lite)
 print('needles',m.count,time.time()-t0,flush=True)
 garments(m);decor(m)
 lamp=lights(m)
 print('decor',m.count,time.time()-t0,flush=True)
 a,i=m.arrays()
 mask=a[:,11]==PINE
 pos=a[mask,:3].astype(float)
 phi=np.arctan2(pos[:,0],pos[:,2])
 d=pos[:,1]-gar_y(phi)
 turns=np.round(d/(tau*.20))
 band=np.abs(d-turns*tau*.20)
 f=(1.-smooth(.084,.192,band))*smooth(-1.42,-.97,phi+turns*tau)
 R=np.hypot(pos[:,0],pos[:,2])
 rd=np.maximum(0.,R-(radius(pos[:,1])-.002))
 factor=(1.-f*rd/np.maximum(.001,R))
 pos[:,0]*=factor
 pos[:,2]*=factor
 a[mask,:3]=pos
 for obj in (a,lamp):
  obj[:,1]+=.127*(1.-smooth(1.031,3.43,obj[:,1]))
 np.savez('tree.npz',a=a,i=i,lamps=lamp)
 m=Mesh();topper(m);a,i=m.arrays()
 np.savez('topper.npz',a=a,i=i)
 print('done',time.time()-t0,flush=True)
if __name__=='__main__':
 import sys
 generate('--lite' in sys.argv)

