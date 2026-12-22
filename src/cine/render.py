from geo import *
import moderngl as gl
from PIL import Image
import sys
from scipy.ndimage import gaussian_filter
from tree import TOP
from optics import lens
from transforms import transforms,trainpoint,phase
def view(eye,target):
 z=unit(eye-target);x=unit(np.cross(Y,z));y=np.cross(z,x)
 m=np.eye(4);m[:3,:3]=np.stack([x,y,z]);m[:3,3]=-m[:3,:3]@eye
 return m
def persp(fovy,aspect,n=.15,f=120):
 a=1/math.tan(fovy*.5*pi/180.)
 return np.array([[a/aspect,0,0,0],[0,a,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
def ortho(w,h,n=.1,f=60):
 return np.array([[2/w,0,0,0],[0,2/h,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])
def model(p=O,r=None,s=1.):
 m=np.eye(4)
 if r is not None:m[:3,:3]=r
 m[:3,:3]*=s;m[:3,3]=p
 return m
def assign(pr,**kwargs):
 for k,x in kwargs.items():
  if k not in pr:continue
  if isinstance(x,np.ndarray):
   if x.ndim==2:pr[k].write(x.T.astype('f4').tobytes())
   else:pr[k].value=tuple(x.tolist())
  else:
   pr[k].value=x
def oldcam(t,asp=9/16,static=False):
 a=.057+(t-14.)*.051
 d=18.4;height=5.14;aim=4.03;fov=34.
 target=Y*aim
 eye=target+radial(a)*d+Y*(height-aim)
 vp=persp(fov,asp)@view(eye,target)
 return eye,target,vp,a
def oldillum(t):
 h=.43+6.34*smooth(1.5,7.5,t)
 on=smooth(7.31,7.7,t)
 return v(h+on*1.1,on,0.,0.)
from cinema import camera,illumination,cometpos,focus
def envmap():
 W,H=1024,512
 rng=np.random.default_rng(223)
 r=rng.uniform
 y,x=np.mgrid[0:H,0:W]
 x=x/W;y=y/H
 sky=v(.158,.26,.438)*(.4+.86*y[:,:,None])+v(.147,.063,.041)*(1.-y[:,:,None])
 sky[y<.53]*=.185
 for x0,y0,w,h,p in [(.426,.682,.049,.108,(1.9,1.73,1.41)),(.676,.529,.021,.173,(1.,1.84,2.5)),(.33,.664,.018,.118,(1.,.93,.85)),(.08,.75,.065,.145,(.95,.71,.46)),(.755,.17,.070,.023,(.56,.52,.27)),(.925,.494,.014,.286,(.71,.91,1.54))]:
  c=np.maximum(abs((x-x0)/w),abs((y-y0)/h))
  sky+=(1.-smooth(.91,1,c))[:,:,None]*v(*p)
 for i in range(450):
  ix=rng.integers(0,W);iy=rng.integers(int(.17*H),int(.818*H));sz=r(1,9)
  sl=np.s_[max(0,iy-16):iy+17,max(0,ix-16):ix+17]
  d=np.hypot((x[sl]*W-ix)*max(.42,sin(pi*iy/H)),(y[sl]*H-iy))/sz
  col=v(1.,r(.32,.81),r(.047,.31)) if r()<.78 else v(.369,.71,1.)
  sky[sl]+=(np.exp(-d*d*.84)*.76+.56*smooth(1.,.8,d))[:,:,None]*col*r(.27,8.1)
 return np.ascontiguousarray(sky,dtype='f2')
def volume(lamps):
 W,H=104,130
 a=np.zeros((W,H,W,3),np.float32)
 for x,y,z,r,l,f in lamps:
  ix,iy,iz=(round((x+3)/6*W),round(y/7.5*H),round((z+3)/6*W))
  a[iz,iy,ix]+=np.array([1.,.306+.195*l,.028+.048*l])*(r/.025)**2
 b=gaussian_filter(a,(1.48,1.48,1.48,0))*220+gaussian_filter(a,(4.,4.,4.,0))*97
 return np.ascontiguousarray(b,dtype='f2')
vert='''#version 430
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,.999999,1.);}
'''
shadow_v='''#version 430
uniform mat4 lightView;
uniform mat4 world;
in vec3 vert;
void main(){gl_Position=lightView*world*vec4(vert,1.);}
'''
shadow_f='''#version 430
void main(){}
'''
def textfile(p):return Path(p).read_text('utf-8')
class Renderer:
 def __init__(self,W,H):
  clock=time.time()
  self.W,self.H=W,H
  c=self.c=gl.create_standalone_context(require=430)
  print(c.info['GL_RENDERER'],W,H,flush=True)
  self.items={}
  self.obj=c.program(vertex_shader=textfile('object.vert'),fragment_shader=textfile('object.frag').replace('#include DIAL',textfile('astral.glsl')))
  self.shadow=c.program(vertex_shader=shadow_v,fragment_shader=shadow_f)
  def screen(f):
   pg=c.program(vertex_shader=vert,fragment_shader=textfile(f).replace("#include INK",textfile("wide.glsl" if W>H else "ink.glsl")).replace("#include LENS",textfile("lens.glsl")).replace("#include BEAM",textfile("beam.glsl")))
   return c.vertex_array(pg,[])
  self.dof=screen('depth.frag');self.sky=screen('sky.frag');self.post=screen('post.frag');self.blur=screen('blur.frag')
  self.noise=c.texture((512,512),3,np.random.default_rng(131).integers(0,256,(512,512,3),dtype=np.uint8))
  self.noise.build_mipmaps()
  letter=Image.open('widelet.png' if W>H else 'lettering.png')
  self.letters=c.texture(letter.size,4 if W>H else 3,letter.tobytes())
  self.letters.build_mipmaps()
  self.letters.repeat_y=False;self.letters.repeat_x=False
  self.lettering=(H/W,1.,.00)
  from scipy.ndimage import gaussian_filter1d
  self.stroke=c.texture((1024,2 if W>H else 1),1,np.load('widestroke.npy') if W>H else gaussian_filter1d(np.load('inkline.npy'),5).astype(f32),dtype='f4')
  self.env=c.texture((1024,512),3,envmap(),dtype='f2')
  self.env.build_mipmaps()
  for name in ['tree','topper','ground','train','car1','car2','car3','town','wheel','rod']:
   if not Path('../'+name+'.npz').exists():continue
   with np.load((name if Path(name+'.npz').exists() else '../'+name)+'.npz') as m:
    vb=c.buffer(m['a']);ib=c.buffer(m['i'])
    self.items[name]=(c.vertex_array(self.obj,[(vb,'3f 3f 3f 2f 3f','vert','norm','col','tex','prop')],ib),c.vertex_array(self.shadow,[(vb,'3f 44x','vert')],ib))
    if name=='tree':self.lamps=m['lamps']
  self.vol=c.texture3d((104,130,104),3,volume(self.lamps),dtype='f2')
  self.vol.repeat_x=False;self.vol.repeat_y=False;self.vol.repeat_z=False
  self.shadowTex=c.depth_texture((3072,3072));self.shadowTex.repeat_x=False;self.shadowTex.repeat_y=False
  self.shadowFbo=c.framebuffer(depth_attachment=self.shadowTex)
  self.lightView=ortho(9.48,9.48)@view(Y*3.2+v(-.55,.78,.71)*14.,Y*3.2)
  self.depth=c.depth_texture((W,H))
  self.depth.compare_func=''
  self.scene=self.fbo(W,H,depth=self.depth)
  self.lens=self.fbo(W,H)
  self.lensfx=c.framebuffer([self.lens.color_attachments[0]],self.depth)
  self.out=self.fbo(W,H,dtype='f1')
  self.bloom=[]
  self.bwork=[]
  for i in range(1,6):
   w,h=max(2,W//2**i),max(2,H//2**i)
   self.bloom.append(self.fbo(w,h))
   self.bwork.append(self.fbo(w,h))
  from celebrate import Finale as FX
  from chips import Crystals
  self.crystals=Crystals(c)
  self.fx=FX(c,self.lamps)
  self.lit_cached=False
  self.blaze=(v(.5,.5,1.,0.),0.,.54)
  print('setup',round(time.time()-clock,2),flush=True)
 def fbo(self,w,h,dtype='f2',depth=None):
  tx=self.c.texture((w,h),4,dtype=dtype)
  tx.repeat_x=False;tx.repeat_y=False
  return self.c.framebuffer([tx],depth)
 def transforms(self,t,a):
  return {name:(model(Y*TOP,ry(a+.32*sin(t*1.36))) if name=='topper' else model()) for name in self.items}
 def scene_objects(self,t,a):
  return transforms(t,a,self.items)
 def camera(self,t):
  return camera(t,self.W/self.H)
 def render(self,t,dx=0.,dy=0.,read=True):
  c=self.c
  eye,target,vp,a,foc,zoom=self.camera(t)
  vp[0]+=vp[3]*dx*2./self.W
  vp[1]+=vp[3]*dy*2./self.H
  ill=illumination(t)
  self.blaze=lens(t,eye,vp)
  world=self.scene_objects(t,a)
  comet=cometpos(t)
  engine=trainpoint(t,v(.597,.705,0))
  if not self.lit_cached:
   self.shadowFbo.use();self.shadowFbo.clear()
   c.enable_only(gl.DEPTH_TEST)
   assign(self.shadow,lightView=self.lightView)
   for name,m in world:
    if self.items[name][1] is None or name in ('topper','town','train','car1','car2','car3','wheel','rod'):continue
    assign(self.shadow,world=m)
    self.items[name][1].render()
   self.lit_cached=True
  self.scene.use();self.scene.clear()
  c.disable(gl.DEPTH_TEST)
  self.noise.use(2)
  assign(self.sky.program,inv=np.linalg.inv(vp),eye=eye,grain=2,t=t,yaw=a,px=1./(zoom*self.H))
  self.sky.render(vertices=3)
  self.vol.use(0);self.env.use(1);self.shadowTex.use(3)
  assign(self.obj,vp=vp,isWide=self.W>self.H,lightView=self.lightView,eye=eye,illum=ill,comet=comet,engine=engine,rail=phase(t),t=t,yaw=a,lights=0,studio=1,grain=2,shadowTex=3)
  c.enable_only(gl.DEPTH_TEST)
  for name,m in world:
   if name=="town" and 7.5<=t<(12.09 if self.W>self.H else 10.61):continue
   if name=='bracket' and getattr(self,'capture',False):
    self.background_depth=self.depth_map()
   assign(self.obj,world=m)
   self.items[name][0].render()
  if getattr(self,'capture',False):
   self.pendant_mask=self.depth_map() < self.background_depth
  self.crystals.draw(t,vp,eye)
  c.enable_only(0)
  self.lens.use()
  self.scene.color_attachments[0].use(0)
  self.depth.use(1)
  d=np.linalg.norm(eye-target)
  assign(self.dof.program,tex=0,depth=1,foc=foc,lightPos=engine,lightFwd=tangent(phase(t)),viewPos=eye,inv=np.linalg.inv(vp),size=(self.W,self.H),camera=(float(d),t))
  self.dof.render(vertices=3)
  self.lensfx.use()
  self.fx.draw(t,eye,target,vp,a,ill,self.W,self.H,self.noise,zoom,foc)
  self.process(t)
  if read:return self.out.read(components=3,alignment=1)
 def process(self,t):
  self.lens.color_attachments[0].use(0)
  self.bloom[0].use()
  assign(self.blur.program,mode=0,dir=(0.,0.),tex=0)
  self.blur.render(vertices=3)
  for j,(f,b) in enumerate(zip(self.bloom,self.bwork)):
   b.use()
   if j==0:f.color_attachments[0].use(0)
   else:self.bloom[j-1].color_attachments[0].use(0)
   assign(self.blur.program,mode=1,dir=(1.24,0.))
   self.blur.render(vertices=3)
   f.use();b.color_attachments[0].use(0)
   assign(self.blur.program,dir=(0.,1.24 if j==0 else .87))
   self.blur.render(vertices=3)
  self.out.use()
  self.lens.color_attachments[0].use(0)
  for j,f in enumerate(self.bloom):f.color_attachments[0].use(j+1)
  self.letters.use(6)
  self.stroke.use(7)
  self.noise.use(8)
  mark,run,e=self.blaze
  assign(self.post.program,t=t,ratio=self.W/self.H,flareUV=mark,speed=run,grain=8,letters=6,stroke=7,lettering=self.lettering,caption=getattr(self,"caption",1.),exposure=e,scene=0,bloom0=1,bloom1=2,bloom2=3,bloom3=4,bloom4=5)
  self.post.render(vertices=3)
 def save(self,t,file=None):
  start=time.time()
  pic=Image.frombytes('RGB',(self.W,self.H),self.render(t)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  print('render',t,round(time.time()-start,3),flush=True)
  pic.save(file or ('p%g.png'%t))
if __name__=='__main__':
 W=int(sys.argv[1]) if len(sys.argv)>1 else 640
 r=Renderer(W,round(W*16/9))
 for t in sys.argv[2:] or ['13.5']:r.save(float(t))

