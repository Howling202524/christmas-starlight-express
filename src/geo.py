import math, random, os, time, json
import numpy as np
from math import sin, cos, tau, pi, sqrt, atan2
from functools import lru_cache
from pathlib import Path
f32=np.float32
def v(*x):return np.array(x,dtype=float)
X,Y,Z=v(1,0,0),v(0,1,0),v(0,0,1)
O=X*0
def rx(a):
 c,s=cos(a),sin(a)
 return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
 c,s=cos(a),sin(a)
 return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
 c,s=cos(a),sin(a)
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def radial(a):return np.stack([np.sin(a),np.asarray(a)*0,np.cos(a)],-1)
def tangent(a):return np.stack([np.cos(a),np.asarray(a)*0,-np.sin(a)],-1)
def unit(x):return x/np.maximum(1e-9,np.linalg.norm(x,axis=-1,keepdims=True))
def axes(x,y,z):return np.stack([x,y,z],axis=-1)
def basis(up):
 up=unit(np.asarray(up))
 f=Z if abs(up[2])<.99 else X
 a=unit(np.cross(up,f))
 return axes(a,up,np.cross(a,up))
def curve(pts,n=21):
 t=np.linspace(0,1,n)[:,None];s=1.-t
 return sum(np.array(p)*(s**(len(pts)-i-1)*t**i*math.comb(len(pts)-1,i)) for i,p in enumerate(pts))
def smooth(a,b,x):
 f=np.clip((x-a)/(b-a),0,1)
 return f*f*(3-2*f)
@lru_cache(None)
def hexcol(c):
 if c.startswith('#'):c=c[1:]
 return (np.array([int(c[i:i+2],16) for i in (0,2,4)])/255.)**2.15
def rgb(c):return hexcol(c) if isinstance(c,str) else np.asarray(c)
@lru_cache(200)
def faces(h,w):
 xy=np.arange((h-1)*w,dtype=np.int32).reshape(-1,w)[:,:-1].ravel()[:,None]
 return (xy+np.array([0,1,w,1,w+1,w],np.int32)).flatten()
@lru_cache(100)
def sphere_(n,m):
 a=np.linspace(0,tau,n+1)
 b=np.linspace(-pi*.5,pi*.5,m+1)
 aa,bb=np.meshgrid(a,b)
 norm=radial(aa)*np.cos(bb[...,None])+np.sin(bb[...,None])*Y
 uv=np.stack([aa/tau,bb/pi+.5],-1)
 return norm.reshape(-1,3),uv.reshape(-1,2),faces(m+1,n+1)
def normgrid(p):
 d1=np.gradient(p,axis=1);d2=np.gradient(p,axis=0)
 return unit(np.cross(d1,d2))
class Mesh:
 def __init__(self):
  self._v=[];self._i=[];self.count=0
 def put(self,p,n,c,mat=(0,),uv=None,idx=None):
  p=np.asarray(p).reshape(-1,3); n=np.asarray(n).reshape(-1,3)
  a=np.zeros((len(p),14),np.float32)
  a[:,0:3]=p;a[:,3:6]=n
  a[:,6:9]=rgb(c).reshape(-1,3)
  if uv is not None:a[:,9:11]=np.asarray(uv).reshape(-1,2)
  if isinstance(mat,(int,float)):mat=(mat,)
  dim=np.shape(mat)[-1]
  a[:,11:11+dim]=np.asarray(mat).reshape(-1,dim)
  self._v.append(a)
  self._i.append((np.array(idx,dtype=np.uint32).ravel() if idx is not None else np.arange(len(a),dtype=np.uint32))+self.count)
  self.count+=len(p)
 def arrays(self):
  if not self.count:return np.zeros((0,14),np.float32),np.zeros(0,np.uint32)
  return np.concatenate(self._v),np.concatenate(self._i)
 def join(self,mesh,p=O,r=None,scale=1):
  a,i=mesh.arrays() if isinstance(mesh,Mesh) else mesh
  if not len(a):return
  a=a.copy()
  if r is not None:
   a[:,0:3]=a[:,0:3]@r.T
   a[:,3:6]=a[:,3:6]@r.T
  a[:,0:3]=p+a[:,0:3]*scale
  self._v.append(a);self._i.append(i+self.count);self.count+=len(a)
 def surface(self,pts,c,mat=0,norm=None,uv=None):
  h,w,_=pts.shape
  if norm is None:norm=normgrid(pts)
  if uv is None:uv=np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),-1)
  self.put(pts,norm,c,mat,uv,faces(h,w))
 def flat(self,tris,c,mat=0):
  t=np.asarray(tris).reshape(-1,3,3)
  no=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
  self.put(t,np.repeat(no,3,axis=0),c,mat)
 def ball(self,p,r,c,mat=0,ori=None,n=16,m=None):
  no,uv,i=sphere_(n,m or max(n//2,4))
  pos=no*r
  if not np.isscalar(r):no=unit(no/np.array(r))
  if ori is not None:pos=pos@ori.T;no=no@ori.T
  self.put(pos+p,no,c,mat,uv,i)
 def balls(self,p,r,c,mat=0,n=10,m=None):
  if not len(p):return
  no,uv,i=sphere_(n,m or max(n//2,4))
  l=len(p)
  pos=no[None,:,:]*np.asarray(r).reshape(-1,1,1)+np.asarray(p)[:,None,:]
  if np.ndim(c)>1:c=np.repeat(np.asarray(c).reshape(l,3),len(no),axis=0)
  if np.ndim(mat)>1:mat=np.repeat(np.asarray(mat).reshape(l,-1),len(no),axis=0)
  self.put(pos,np.tile(no,(l,1)),c,mat,np.tile(uv,(l,1)),i[None,:]+np.arange(l)[:,None]*len(no))
 def box(self,p,size,c,mat=0,ori=None,b=0):
  size=np.array(size)*.5
  b=min(b,.96*np.min(size))
  if ori is None:ori=np.eye(3)
  t=[-1,1] if b<=0 else [-1,0,0,1]
  for d in range(3):
   x=(d+1)%3;y=(d+2)%3
   def bounds(l):
    return [-l,l] if b<=0 else [-l,-l+b,l-b,l]
   for j in (-1,1):
    vs=np.zeros((len(t),len(t),3))
    vs[:,:,d]=size[d]*j
    vs[:,:,x],vs[:,:,y]=np.meshgrid(np.array(bounds(size[x]))*j,bounds(size[y]))
    if b>0:
     center=np.clip(vs,-size+b,size-b);ns=unit(vs-center)
     vs=center+ns*b
    else:
     ns=vs*0;ns[:,:,d]=j
    self.surface(vs@ori.T+p,c,mat,ns@ori.T)
 def lathe(self,p,profile,c,mat=0,n=32,ori=None):
  profile=np.array(profile)
  angles=np.linspace(0,tau,n+1)
  ring=radial(angles)
  pts=profile[:,0,None,None]*ring[None]+profile[:,1,None,None]*Y
  grad=np.gradient(profile,axis=0)
  ns=unit(grad[:,1,None,None]*ring[None]-grad[:,0,None,None]*Y)
  if ori is not None:pts=pts@ori.T;ns=ns@ori.T
  self.surface(pts+p,c,mat,ns)
 def cyl(self,p,r,h,c,mat=0,n=24,ori=None,b=0,cap=True):
  h*=.5
  k=min(.49*h,.4*r,b or .00005)
  profile=[(r,-h),(r,h)] if not cap else [(0,-h),(r-k,-h),(r,-h+k),(r,h-k),(r-k,h),(0,h)]
  self.lathe(p,profile,c,mat,n,ori)
 def line(self,a,b,r,c,mat=0,n=12):
  a,b=np.asarray(a),np.asarray(b)
  self.cyl((a+b)*.5,r,np.linalg.norm(a-b),c,mat,n,basis(b-a),cap=False)
 def ring(self,p,r,w,c,mat=0,n=40,m=8,ori=None):
  t=np.linspace(0,tau,m+1)
  self.lathe(p,np.stack([r+w*np.cos(t),w*np.sin(t)],-1),c,mat,n,ori)
 def tube(self,path,r,c,mat=0,n=8,normal=None):
  path=np.asarray(path)
  a=np.linspace(0,tau,n+1)
  tang=unit(np.gradient(path,axis=0))
  if normal is None:
   ref=np.eye(3)[np.argmin(abs(tang).max(axis=0))]
  else:ref=normal
  ex=unit(np.cross(tang,ref))
  ez=unit(np.cross(ex,tang))
  no=ex[:,None,:]*np.sin(a)[None,:,None]+ez[:,None,:]*np.cos(a)[None,:,None]
  self.surface(path[:,None,:]+np.asarray(r).reshape(-1,1,1)*no,c,mat,no)

# Materials: soft, velvet, metal, bauble, glass, needle, snow, pattern, candy, light, star, jewel, satin, wagon, frosting.
SOFT=0;VELVET=1;METAL=2;BAUBLE=3;GLASS=4;PINE=5;SNOW=6;PAPER=7;CANDY=8;BULB=9;STAR=10;JEWEL=11;SATIN=12;ENAMEL=13;FROST=14;WOOD=15;BACKGROUND=16
GOLD='ffbd50';PALE='ffdc85';RUBY='d60b2a';RED='c70822';MERLOT='86041e';CREAM='ffe6b2';MINT='259482';FIR='096157';NIGHT='112031';BRASS='bc6b25'
def star(mesh,p,r,depth,col=GOLD,mat=METAL,ori=None,inner=.47,n=5):
 a=np.arange(n*2)*pi/n
 radii=r*np.where(np.arange(n*2)%2,inner,1.)
 vs=np.stack([np.sin(a)*radii,np.cos(a)*radii,a*0],-1)
 if ori is None:ori=np.eye(3)
 for s in [-1,1]:
  tip=Z*depth*s
  t=np.stack([vs,np.roll(vs,-s,axis=0),np.tile(tip,(len(vs),1))],axis=1)
  mesh.flat(t@ori.T+p,col,mat)
def staroutline(p,r,ori=None,inner=.47,n=5):
 a=np.arange(n*2+1)*pi/n
 radii=r*np.where(np.arange(n*2+1)%2,inner,1.)
 vs=np.stack([np.sin(a)*radii,np.cos(a)*radii,a*0],-1)
 return vs@(np.eye(3) if ori is None else ori.T)+p

