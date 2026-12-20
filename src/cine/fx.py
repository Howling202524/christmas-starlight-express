from geo import *
from tree import TOP,radius
from transforms import trainpoint,phase
from cinema import camera,focus,cometpos
import moderngl as gl
gold=v(1.,.418,.055);sugar=v(1.,.795,.412);aqua=v(.156,.899,1.);pink=v(1.,.101,.174)
timings=[(7.455,.5,.288,2.98,0,1.32),(8.534,.818,.35,1.483,1,.7),(8.98,.196,.315,1.45,2,.66),
 (10.59,.222,.375,1.436,1,.67),(11.49,.789,.316,1.36,0,.67),
 (13.045,.185,.296,1.34,2,.69),(13.47,.817,.338,1.35,1,.75),
 (14.878,.176,.327,1.483,0,.926),(15.092,.832,.306,1.433,2,.835)]
class FX:
 def __init__(self,c,lamps):
  self.c=c
  self.pr=c.program(vertex_shader=Path('sprites.vert').read_text(),fragment_shader=Path('sprites.frag').read_text())
  self.buf=c.buffer(reserve=372*14*1024,dynamic=True)
  self.vao=c.vertex_array(self.pr,[(self.buf,'3f 3f 4f 4f /i','P','shape','glow','extra')])
  self.lamps=lamps
  rng=np.random.default_rng(23498)
  self.motes=rng.uniform(size=(6800,10))
  self.tw=rng.uniform(size=(1800,10))
  self.trail=rng.uniform(size=(4700,9))
  self.fire=rng.uniform(size=(16,386,9))
  self.cloud=rng.uniform(size=(320,8))
 def add(self,p,r,c,k=0,a=0.,ry=None,rot=0.,ex=None,pre=False):
  pos=np.asarray(p,dtype=f32).reshape(-1,3)
  n=len(pos)
  if n==0:return
  b=np.zeros((n,14),dtype=f32)
  b[:,:3]=pos
  b[:,3]=r;b[:,4]=r if ry is None else ry;b[:,5]=rot
  b[:,6:9]=c;b[:,9]=a
  if ex is not None:b[:,10:13]=ex
  b[:,13]=k
  self.parts.append(b)
 def firework(self,t,i,orig,rad,kind,strength,dt):
  burst=i==0
  raw=self.fire[i]
  def vec(x):return np.asarray(x).reshape(-1,1)
  colors=[gold,sugar,pink,aqua]
  shade=[v(1.,.58,.112),v(1.,.126,.18),v(.17,.79,1.)][kind]
  if not burst and -.93<=dt<0.:
   rise=dt+.93
   def route(s):return orig-Y*(.6*(1.-s/.93)**2+2.46*(1.-s/.93))+X*(sin(i*7.)*.56*(.93-s))
   p=route(rise)
   self.add(p,.071,gold*5.,1);self.add(p,.351,gold*.54,0)
   for j in range(9):
    age=j*.037
    self.add(route(rise-age),.013*(1.-.081*j),gold*(2.3*(1.-.11*j)),5,ex=route(rise-age-.04))
   return
  if dt<0. or dt>2.51:return
  sz=rad
  flash=math.exp(-dt*6.51)*strength
  self.add(orig,.57*sz,sugar*flash*3.1)
  if dt<.29:self.add(orig,1.45*sz,shade*.34*flash,4)
  cnt=197 if burst else 113
  rr=raw[:cnt]
  theta=np.arange(cnt)*2.39996+rr[:,0]*.36
  z=1.-2*(np.arange(cnt)+.5)/cnt
  # Initial shell velocities, then drag and gravity.
  unitdir=np.stack([np.cos(theta)*np.sqrt(1.-z*z),np.sin(theta)*np.sqrt(1.-z*z),z],1)
  unitdir[:,2]*=.48
  vecs=unitdir*sz*vec(.62+.44*rr[:,1])
  if burst:vecs[:,2]-=.233
  life=vec(1.24+.81*rr[:,2]+(.25 if burst else .0))
  def route(s):
   return orig+vecs*(1.-np.exp(-s*2.033))-.5*Y*sz*.455*s*s
  age=dt-vec(rr[:,4])*.051
  head=route(age)
  progress=smooth(.0,.12,age)*(1.-smooth(.50,1.,age/life))
  power=progress*(.69+.31*np.sin(age*22.+vec(rr[:,6])*12.)**2)*strength
  c=shade*vec(.58+.39*rr[:,7])+sugar*vec(.32+.38*rr[:,5])
  c=np.where(vec(rr[:,8])>.87,gold*1.15,c)
  if burst:c=.68*sugar+.49*gold
  power=np.maximum(.0,power)
  self.add(head,.018+rr[:,5]*.023,c*power*9.,1)
  self.add(head,.106+.045*rr[:,5],c*power*.627)
  # Tails are short incandescent streaks with detached, cooling points.
  q=head
  for j in range(10):
   delta=(.026*float(j+1))*(.628+vec(rr[:,3])*.997)
   s=np.maximum(.0,age-delta)
   tip=route(s)
   glow=power*sat(1.-j*.093)*smooth(.0,.06,s)
   w=(.007+.008*rr[:,6])*(1.06-.057*j)
   self.add(q,w,c*glow*3.51,5,ry=w*.96,ex=tip)
   if j%2==1:self.add(tip,.014+.012*rr[:,6],sugar*glow*(.63+2.*np.sin(51.3*age+j+vec(rr[:,5])*tau)**4),1)
   q=tip
  row=raw[132:]
  vel=vecs[np.arange(len(row))%len(vecs)]*vec(.35+.68*row[:,7])
  age=dt-vec(row[:,5])*.13
  p=orig+vel*(1.-np.exp(-age*2.33))-.5*Y*sz*(.17+.45*vec(row[:,0]))*age*age
  pulse=smooth(.018,.39,age)*(1.-smooth(1.,1.74+vec(row[:,1])*.72,age))*(.12+.88*np.sin(8.*row[:,4:5]+age*10.4)**4)
  self.add(p,.015+row[:,2]*.027,(sugar*.92+shade*.29)*strength*pulse*2.56,1)
 def lighting(self,t,eye,illu,a):
  lamps=self.lamps
  P=lamps[:,:3];r=lamps[:,3];h=lamps[:,4];f=lamps[:,5];V=unit(eye-P)
  power=.093+.948*smooth(-.24,.28,illu[0]-P[:,1]+.043*np.sin(np.arctan2(P[:,0],P[:,2])*5.+t*1.8))
  intensity=(.65+.21*np.cos(f*5.+t*3.7)+.16*np.sin(f+2.3*t))*power
  shade=gold*(1.-h[:,None])+sugar*h[:,None]
  self.add(P+V*r[:,None]*1.3,r*4.84,shade*(intensity[:,None]*.44))
  # Sparse anamorphic glints travel along the garland.
  spark=(np.maximum(.0,np.cos(f*4.+t*(1.442+.78*h))))**27 *power
  ii=(spark>.097)&(np.arange(len(f))%3==0)
  pos=P[ii]+V[ii]*r[ii,None]*1.3
  self.add(pos,.065+r[ii]*4.26,sugar*spark[ii,None]*3.26,3,ry=r[ii]*6.7+.081,rot=f[ii]*.029+.17*sin(t*.64))
  star=v(0,TOP,0)
  on=illu[1]
  flash=math.exp(-((t-13.75)/.229)**2)
  near=star+unit(eye-star)*.251
  self.add(near,.231, gold*(.18+.72*on+flash*2.1))
  self.add(near,.823+.131*cos(t*2.24),gold*(.063+.172*on+.718*flash))
  self.add(star,.996+flash*.652+on*.468,gold*(.532*on+flash*1.29))
  self.add(near,1.93+flash*1.5,gold*(1.38*on+flash*1.5),9,rot=t*.053)
  self.add(near,.89+.12*sin(t*2.6),sugar*(.29+.89*on+flash*2.1),3,ry=1.24+.061*cos(t*2.61),rot=.06*cos(t*.7))
  self.add(near,2.187,sugar*(.25*on+1.43*flash),3,ry=.097)
  for j in range(5):
   q=star+ry(a+.342*sin(.94*t))@rz(j*2*pi/5)@Y*.543
   g=1.48*max(.0,cos(t*1.82+j*1.21))**6
   self.add(q+unit(eye-q)*.042,.18,sugar*(.27+g),3,ry=.246,rot=.19)
 def magic(self,t,eye,a):
  if t<.857 or t>10.23:return
  head=cometpos(t)
  active=smooth(.924,1.25,t)*(1.-smooth(7.48,7.95,t))
  self.add(head,1.235,gold*.349*active)
  self.add(head,.71,gold*active*1.39)
  self.add(head,.343,sugar*active*4.63)
  self.add(head,.501,sugar*active*4.43,4,rot=t*.31)
  self.add(head,.926,sugar*active*2.26,3,ry=.176,rot=-.144)
  for k in range(4):
   age=np.linspace(0,1.475,232)
   pt=t-age
   p=cometpos(pt)
   a0=age*10.+t*4.3+k*2.08
   if k!=0:p=p+np.stack([np.cos(a0),np.sin(a0),np.cos(a0*.7)],1)*np.sin(age[:,None]*1.97)*(.037+.029*k)
   f=(1.-smooth(.0,1.464,age))*smooth(.96,1.23,pt)*(1.-smooth(7.48,7.75,pt))
   glow=(gold*1.23+sugar*.71 if k==0 else gold*.77+sugar*.23)*f[:,None]
   width=(.027 if k==0 else .009)*(1.-.51*age)
   self.add(p[:-1],width[:-1],glow[:-1]*(4.52 if k==0 else 2.74),5,ry=width[1:],ex=p[1:])
   if k==0:self.add(p,.174*f+.012,gold*f[:,None]*.172)
  u=self.trail
  age=(t+u[:,0]*2.145)%2.145
  tp=t-age
  mask=(tp>=.942)&(tp<=7.62)
  u=u[mask];age=age[mask];tp=tp[mask]
  q=cometpos(tp)
  b=(u[:,1:4]-.5)
  drift=b*(.064+age[:,None]*(.16+u[:,5:6]*.613))-.233*Y*age[:,None]**2
  q+=drift
  w=age/(.55+1.588*u[:,6])
  power=smooth(.967,1.175,tp)*(1.-smooth(7.49,7.6,tp))*(1.-smooth(.032,1.,w))*(.372+.63*np.cos(t*(8.1+u[:,1]*4.)+u[:,4]*17.)**2)
  col=gold+(sugar-gold)*u[:,4:5]**2
  self.add(q,.006+.021*u[:,5],col*power[:,None]*5.3,1)
  self.add(q[::24],.026+.083*u[::24,7],sugar*power[::24,None]*1.67,3,rot=t*.53)
 def wisps(self,t,a):
  if t<7.37:return
  u=self.tw[:1376]
  # Slowly climbing gold motes around the boughs.
  h=.968+((u[:,0]+(t-7.38)*(.034+u[:,2]*.034))%1.)*5.62
  aa=t*.47+h*3.55+u[:,1]*4.6
  ra=radius(h)+.176+u[:,2]**2*.626
  q=Y*h[:,None]+radial(aa)*ra[:,None]
  w=smooth(.906,1.64,h)*(1.-smooth(5.94,6.56,h))*smooth(7.39,8.7,t)
  glow=(.13+.87*np.cos(13.5*u[:,3]+t*(2.1+2.33*u[:,4]))**8)*w
  self.add(q,.007+.017*u[:,7]**1.52,sugar*glow[:,None]*2.91,1)
  self.add(q[::16],.077+u[::16,6]*.085,sugar*(glow[::16,None]**2*1.58),3,rot=.121)
 def steam(self,t,eye):
  lamp=trainpoint(t,v(.612,.716,0))
  f=sat(np.dot(tangent(phase(t)),unit(eye-lamp))+.61)
  if t>3.72:self.add(lamp,.316,gold*(.67+f))
  self.add(lamp,.185,sugar*(.586+1.11*f),3)
  self.add(lamp,.156,sugar*(1.37+2.*f))
  for offset,x,y in [(0.,-.36,.818),(2.168,.16,.716),(2.168,-.18,.716)]:
   aa=phase(t)-offset/2.535
   p=radial(aa)*2.814+tangent(aa)*x+Y*y
   self.add(p,.423,gold*.232)
   self.add(p,.238,sugar*.093)
  for j,q in enumerate([v(.321,.966,.128),v(.091,.771,.075),v(-.373,.176,.272),v(-.55,.867,.246),v(.196,.528,.211)]):
   glow=max(.0,cos(2.87*t+.245+j*1.584))**8
   self.add(trainpoint(t,q),.113,sugar*glow*1.841,3,ry=.127,rot=.156)

  u=self.cloud[:152]
  age=(t+u[:,0]*1.59)%1.59
  tp=t-age
  aa=np.array([phase(g) for g in tp])
  drift=.644*age-.058*age**2
  pos=radial(aa)*2.535+tangent(aa)*(.322+.172*age)[:,None]+Y*(1.13+drift)[:,None]+(u[:,1:4]-.5)*(.096+age[:,None]*.38)
  w=(.39+.60*(.5+.5*np.sin(tp*12.36))**1.99)*(1.-smooth(.19,1.575,age))*smooth(0.,.102,age)
  r=.091+age*(.138+.087*u[:,4])
  alpha=w*.097
  self.add(pos,r,v(.51,.649,.756)*alpha[:,None],7,a=alpha,ry=r*.89,rot=u[:,4]*tau+t*.14,ex=u[:,6:7]*57.)
 def snowfall(self,t,eye,target,vp,a):
  u=self.motes
  x=(u[:,0]-.5)*26.+.211*t+.194*np.sin(u[:,2]*tau+t*.86)+.125*np.sin(u[:,4]*26.+t*1.37)
  y=((u[:,1]*15.-(.37+.728*u[:,2])*t) % 15.)-1.35
  z=(u[:,3]*34.-12.4)+.306*np.sin(u[:,6]*21.+t*.565)
  p=np.stack([x,y,z],1)
  clip=p@vp.T[:3,:]+vp[:,3]
  d=clip[:,3]
  vis=(d>1.36)&(abs(clip[:,0])<1.15*d)&(abs(clip[:,1])<1.11*d)&(y>-.55)&((x*x+z*z)>1.48**2)
  u=u[vis];p=p[vis];d=d[vis];clip=clip[vis]
  foc,_=focus(t,np.linalg.norm(eye-target))
  size=.007+u[:,4]**2*.032
  opacity=(.21+.66*u[:,5])*(.773+.211*np.sin(t*2.12+u[:,0]*33.))*smooth(1.4,3.6,d)
  opacity*=(1.-smooth(13.,13.54,p[:,1]))*(1.-.637*smooth(6.,14.,d-foc))
  opacity*=1.-.68*smooth(.50,.79,clip[:,1]/clip[:,3])*smooth(8.,10.,t)
  size+=.00155*np.abs(d-foc)
  near=smooth(1.41,8.3,foc-d)
  size+=.091*near*u[:,7]**2
  alpha=opacity*(1.-.75*near)
  k=np.where((near>.78)&(u[:,4]>.754),8.,np.where((u[:,4]>.79)&(near<.69)&(u[:,5]>.34),2.,1.))
  size*=np.where(k==2,1.54,.96)
  spin=u[:,6]*tau+t*(u[:,4]-.5)*3.19
  self.add(p,size,(v(.74,.87,1.)+sugar*.192)*alpha[:,None],k,a=alpha*.73,rot=spin)
 def draw(self,t,eye,target,vp,a,illu,W,H,noise,zoom,foc):
  from render import assign
  c=self.c
  assign(self.pr,t=t,zoom=zoom,eye=eye,vp=vp,canvas=(W,H),grain=2)
  noise.use(2)
  d=np.linalg.norm(eye-target)
  c.enable_only(gl.DEPTH_TEST|gl.BLEND)
  c.depth_func='<='
  c.fbo.depth_mask=False
  def submit():
   if len(self.parts):
    b=np.concatenate(self.parts)
    self.buf.write(b);self.vao.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=len(b))
    self.parts.clear()
  self.parts=[]
  c.blend_func=gl.ONE,gl.ONE
  for i,(start,x,y,r,k,intensity) in enumerate([]):
   if not -.971<t-start<2.64:continue
   if i==0:orig=Y*TOP-.421*radial(.372)
   else:
    e,q,b,a0=camera(start+.602,W/H)
    norm=unit(q-e);right=tangent(a0)
    up=np.cross(right,norm)
    orig=e+(norm+right*(x-.5)*.61146*(W/H)+up*(.5-y)*.61146)*26.
   self.firework(t,i,orig,r,k,intensity,t-start)
  if t>4.001:self.lighting(t,eye,illu,a)
  # self.magic(t,eye,a)
  # self.wisps(t,a)
  submit()
  c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
  if t>2.5:self.steam(t,eye)
  if t>4.2:self.snowfall(t,eye,target,vp,a)
  submit()
  c.fbo.depth_mask=True
  c.depth_func='<'
  c.enable_only(0)
def sat(x):
 return np.clip(x,0.,1.)

