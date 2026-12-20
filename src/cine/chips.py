from geo import *
import moderngl as gl
from cinema import *
class Crystals:
 def __init__(self,c):
  m=Mesh()
  star(m,O,1.,.257,GOLD,METAL,None,.467,5)
  vtx,idx=m.arrays()
  self.vertex=c.buffer(vtx[:,:6].copy())
  self.index=c.buffer(idx)
  self.instance=c.buffer(reserve=1271*48,dynamic=True)
  self.pr=c.program(vertex_shader=Path('chips.vert').read_text(),fragment_shader=Path('chips.frag').read_text())
  self.vao=c.vertex_array(self.pr,[(self.vertex,'3f 3f','position','normal'),(self.instance,'3f 3f 3f 3f /i','origin','angle','ink','dims')],self.index)
  self.rng=np.random.default_rng(47361).uniform(size=(1324,12))
 def pieces(self,p,angles,col,size,brightness):
  self.p.append(np.column_stack([p,angles,col,size,brightness,np.zeros(len(p))]))
 def draw(self,t,vp,eye):
  from render import assign
  if t<7.5 or t>18.766:return
  self.p=[]
  def col(x):return np.asarray(x).reshape(-1,1)
  if t<11.164:
   u=self.rng[:192]
   ring=np.arange(len(u))//48
   angs=np.arange(len(u))*tau/48.0+np.where(ring%2==0,-1.,1.)*(t-8.45)*.233+ring*2.731
   h=.04+.17*np.sin(angs*7.14+t*.963)+.09*ring
   rad=3.27+ring*.99
   q=radial(angs)*col(rad)+Y*col(h)
   turn=np.stack([angs*.714+u[:,4],np.sin(t*2.66+angs)*.413-pi/2,angs+t*.176],1)
   amp=smooth(7.605+ring*.107,8.243+ring*.135,t)*(1.-smooth(9.635,11.095-ring*.071,t))
   tint=v(1.,.468,.098)+col((ring%2))*v(-.631,.292,.901)
   self.pieces(q,turn,tint,amp*(.072+.044*np.sin(3*angs+t)),amp*.611)
  if 11.61<t<13.717:
   u=self.rng[192:374]
   death=smooth(12.58+u[:,2]*.446,13.68,t)
   alive=smooth(11.63+u[:,4]*.551,12.29+u[:,4]*.57,t)*(1.-death)
   a=u[:,0]*tau+(t-11.5)*(.865+u[:,3]*.984)
   rad=(.914+u[:,2]*1.784)*(1.-.875*death)
   y=((u[:,5]-.5)*2.47+np.sin(2.65*t+u[:,6]*tau)*.584)*(1.-death)
   q=starpos(t)+radial(a)*col(rad)+Y*col(y)
   turn=np.stack([a+u[:,2]*5.8,np.cos(a+t*2.+u[:,8])*.59,t*1.52+u[:,8]*tau],1)
   tint=v(1.,.535,.143)+col(u[:,1]**3)*v(-.158,.214,.647)
   self.pieces(q,turn,tint,alive*(.0077+.0271*u[:,8]**3),alive*(.21+.31*u[:,3]))
  if 13.766<t<18.751:
   u=self.rng[374:]
   dt=np.maximum(.0,t-(13.798+u[:,3]*.37))
   wave=1.-np.exp(-1.05*dt)
   delta=wave+.136*dt
   d=u[:,5]*1.919-.92
   ang=u[:,0]*tau
   speed=1.61+u[:,1]*4.55
   direction=radial(ang)*col(np.sqrt(1.-d*d))+Y*col(d)
   q=CROWN+direction*col(delta*speed)-Y*col(.675*dt**2)+X*col(np.sin(3.41*dt+u[:,4]*tau)*wave*.325)
   turn=np.stack([ang+dt*(1.31+3.97*u[:,8]),np.cos(t*3.631+u[:,4]*tau)*1.14,u[:,6]*tau+dt*2.53],1)
   alive=smooth(.0,.217,dt)*(1.-smooth(.818+u[:,7]*1.76,1.539+u[:,7]*2.157,dt))
   tint=v(1.,.478,.086)+col(u[:,8]**4)*v(-.313,.226,.894)
   sizes=alive*(.0089+.055*u[:,2]**3)
   sizes*=1.-.8*smooth(14.69,16.29,t)*smooth(6.9,8.,q[:,1])
   self.pieces(q,turn,tint,sizes,alive*(.083+.486*u[:,0]))
  if len(self.p):
   b=np.concatenate(self.p).astype(f32)
   b=b[b[:,9]>.00036]
   if not len(b):return
   self.instance.write(b);assign(self.pr,vp=vp,eye=eye,t=t)
   self.vao.render(instances=len(b))

