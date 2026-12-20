from geo import *
from train import loco,wheel,INK
def richer():
 m=Mesh();loco(m)
 axis=rz(-pi/2);s=Y*.507+X*.587
 # Fine beading, nested gold and enamel rings, crest
 for r,dx,rim,c in [(.148,-.011,.0067,GOLD),(.127,-.009,.0037,PALE),(.118,-.009,.0019,BRASS),(.201,-.034,.0032,GOLD)]:
  m.ring(s+X*dx,r,rim,c,METAL,72,9,axis)
 for j in range(30):
  a=j*tau/30
  p=s+rx(a)@Y*.136-X*.01
  m.ball(p,.0036 if j%3 else .0058,PALE,METAL,n=11)
 for j in range(5):
  a=rx((j+.5)*tau/5)
  p=s+a@Y*.092
  star(m,p,.011,.004,'ffe29e',METAL,a@ry(pi/2),.4,4)
 star(m,s+.024*X,.042,.017,'ffe8aa',(JEWEL,.0),ry(pi/2))
 for sign in [-1,1]:
  pos=v(.614,.254,.147*sign)
  m.cyl(pos,.032,.006,NIGHT,METAL,32,axis,.0017)
  m.ring(pos+.004*X,.028,.0027,GOLD,METAL,26,6,axis)
  m.cyl(pos+.004*X,.016,.008,BRASS,METAL,6,axis,.001)
  m.cyl(pos+.009*X,.01,.006,PALE,METAL,18,axis,.002)
  m.ring(v(.55,.355,.231*sign),.036,.003,GOLD,METAL,28,6,axis)
  # Driver face and rails
  z=sign*.254
  for xx in [-.42,-.076,.315]:
   m.box(v(xx,.367,z*.83),(.148,.033,.016),MERLOT,ENAMEL,b=.005)
  for a in np.linspace(-.5,.49,17):
   m.ball(v(a,.315,z),.0053,PALE,METAL,n=9)
  for j in [-.488,-.238]:
   for k in [1,-1]:
    m.ball(v(j,.451+k*.037,sign*.275),.0062,GOLD,METAL,n=9)
 # Whistle trim
 pos=v(.322,.89,0)
 for h in [.079,.087,.097]:
  m.ring(pos+h*Y,.121,.0037,BRASS,METAL,45,5)
 m.cyl(v(.322,1.004,0),.093,.011,'15080b',SOFT,64)
 m.ring(v(.322,1.004,0),.098,.0082,GOLD,METAL,48,10)
 # Headlamp gasket
 for rev in range(28):
  a=rx(tau*rev/28)
  m.ball(v(.595,.716,0)+a@Y*.073,.0038,PALE,METAL,n=9)
 return m
def wheelx():
 m=Mesh()
 r=.137
 face=rx(pi/2)
 m.cyl(O,r,.049,INK,ENAMEL,68,face,.007)
 m.ring(Z*.018,r*.911,.0118,PALE,METAL,64,9,face)
 m.cyl(Z*.024,r*.796,.009,MERLOT,ENAMEL,54,face)
 m.ring(Z*.031,r*.739,.009,RUBY,ENAMEL,48,10,face)
 m.ring(Z*.034,r*.835,.003,BRASS,METAL,48,5,face)
 for j in range(12):
  d=rz(pi/6*j)
  m.line(Z*.029,d@Y*r*.735+Z*.029,.009,RUBY,ENAMEL,9)
  m.ball(Z*.04+d@Y*r*.734,.0043,PALE,METAL,n=10)
 m.cyl(Z*.041,r*.287,.021,GOLD,METAL,36,face,.004)
 m.ball(Z*.052,r*.141,RED,ENAMEL,n=22)
 m.ring(Z*.053,r*.18,.0038,BRASS,METAL,34,7,face)
 return m
def jewel():
 src=np.load('../tree.npz')
 a=src['a'];i=src['i'];lamps=src['lamps']
 # Rebuild the closeup ruby as a smooth optical surface while retaining the original orientation.
 begin=1274720
 gl=a[begin:begin+726].copy()
 assert np.all(gl[:,11]==3.)
 uv0=sphere_(32,21)[0]
 target,off=np.linalg.lstsq(np.column_stack([uv0,np.ones(len(uv0))]),gl[:,:3],rcond=None)[:2]
 normals=np.linalg.lstsq(uv0,gl[:,3:6],rcond=None)[0]
 g=Mesh()
 ns,uv,index=sphere_(192,112)
 g.put(ns@target[:3]+target[3],unit(ns@normals),gl[0,6:9],(3,2,42),uv,index)
 va,ix=g.arrays()
 keep=(i<begin)|(i>=begin+726)
 assert np.all(keep.reshape(-1,3)==keep.reshape(-1,3)[:,0,None])
 np.savez('tree.npz',a=np.concatenate([a,va]),i=np.r_[i[keep],ix+len(a)].astype('uint32'),lamps=lamps)
 # Recover the exact vertex attached to the snowflake emblem.
 center=target[3]
 coords=np.stack([v(sin(k*pi/3),0,cos(k*pi/3)) for k in range(6)])
 vals=coords@target[:3]+center
 ind=vals[:,2].argmax()
 print('crest',vals[ind],coords[ind]@normals, 'up',Y@normals)
if __name__=='__main__':
 for filename,m in [('train',richer()),('wheel',wheelx())]:
  a,i=m.arrays();np.savez(filename+'.npz',a=a,i=i)
 jewel()


