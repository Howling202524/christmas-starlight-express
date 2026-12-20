from geo import *
from train import TRACK
from tree import TOP
from math import asin as asin1

def place(p=O,r=None,s=1.):
 m=np.eye(4)
 if r is not None:m[:3,:3]=r
 m[:3,:3]*=s;m[:3,3]=p
 return m
def phase(t):
 return -.62+.452*(t-4.64)-.052*max(0.,t-19.2)**2
def transforms(t,a,all_names):
 scene=[]
 for name in ['town','ground','tree']:
  if name in all_names:scene.append((name,place()))
 from cinema import starpos,starori
 lr=starori(t)
 scene.append(('topper',place(starpos(t),lr)))
 for j,(name,offset) in enumerate([('train',0.),('car1',1.135),('car2',2.168),('car3',3.14)]):
  ang=phase(t)-offset/TRACK
  ori=ry(ang)
  p=radial(ang)*TRACK+Y*.108
  if name not in all_names:continue
  scene.append((name,place(p,ori)))
  for s in [-1,1]:
   wmat=ry(0 if s==1 else pi)
   for x in [[-.374,-.054,.327],[-.254,.254],[-.302,.302],[-.192,.192]][j]:
    r=.137 if j==0 else .111
    turn=asin1(x/(TRACK+.202*s))
    center=radial(ang+turn)*(TRACK+.202*s)+Y*(.124+r)
    theta=-ang*TRACK/r*s
    scene.append(('wheel',place(center,ry(ang+turn)@wmat@rz(theta),r/.137)))
   if j==0:
    arc=rz(-ang*TRACK/.137)@X*.062
    scene.append(('rod',place(p+ori@(arc+v(0,.153,.275*s-.012)),ori if s>0 else ori@np.diag([1.,1.,-1.]))))
 return scene
def trainpoint(t,q):
 a=phase(t)
 return radial(a)*TRACK+Y*.108+ry(a)@q

