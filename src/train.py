from geo import *
from tree import bow,bell,candy
TRACK=2.535
IVORY='fff2c9';CYAN='086f68';INK='142034';CHERRY='b80821';EBONY='221629'
BRIGHT=(BULB,0,-4.92)
def goldline(m,start,end,r=.009):
 m.line(np.array(start),np.array(end),r,PALE,METAL,8)
def gift(m,p,s,col,ribbon,ang=0,kind=1):
 obj=Mesh()
 x,y,z=s
 w=.168*min(x,z)
 obj.box(Y*y*.434,(x,y*.862,z),col,(PAPER,kind),b=.016)
 obj.box(Y*y*.901,(x+.023,y*.201,z+.022),col,VELVET,b=.013)
 for sign in [-1,1]:
  obj.box(v(0,.483*y,sign*(z*.5+.012)),(w,.966*y,.008),ribbon,SATIN)
  obj.box(v(sign*(x*.5+.012),.49*y,0),(.008,.98*y,w),ribbon,SATIN)
 obj.box(Y*(y+.003),(x+.02,.011,w),ribbon,SATIN)
 obj.box(Y*(y+.003),(w,.009,z+.026),ribbon,SATIN)
 # Curled rosette
 for h in np.arange(4)*pi/2.+.31:
  dir=radial(h);lat=tangent(h)
  t=np.linspace(0,2*pi,21)
  q=dir[None,:]*(.16*(1.-np.cos(t[:,None])))+Y*(.066*(1.-np.cos(t[:,None]))+.105*np.sin(t[:,None]))
  q=unit(q+Y*.000001)*np.linalg.norm(q,axis=1,keepdims=True)
  strip=np.stack([q-lat*.053,q+lat*.053],axis=1)*min(x,z)+Y*(y+.023)
  obj.surface(strip,ribbon,SATIN)
  for idx in (0,1):obj.tube(strip[:,idx],.004,CREAM,METAL,4,lat)
 obj.ball(Y*(y+.052),min(x,z)*.105,ribbon,METAL,n=10)
 m.join(obj,p,ry(ang))
def wheel(m,r):
 face=rx(pi*.5)
 m.cyl(O,r,.039,INK,ENAMEL,32,face,.008)
 m.ring(O+Z*.014,r*.9,.012,PALE,METAL,36,7,face)
 m.cyl(O+Z*.021,r*.796,.009,MERLOT,ENAMEL,32,face)
 m.ring(O+Z*.029,r*.71,.008,RUBY,ENAMEL,27,6,face)
 for i in range(10):
  d=rz(pi*.2*i)
  m.line(Z*.029,d@Y*r*.71+Z*.029,.009,RUBY,ENAMEL,6)
 m.cyl(Z*.041,r*.287,.021,GOLD,METAL,21,face,.005)
 m.ball(Z*.051,r*.14,RED,ENAMEL,n=10)
def digits(m,p,h):
 segs=[[(0,2),(1,2)],[(1,1),(1,2)],[(1,0),(1,1)],[(0,0),(1,0)],[(0,0),(0,1)],[(0,1),(0,2)],[(0,1),(1,1)]]
 for j,d in enumerate(['12','01643','01643','05623']):
  for i in d:
   a,b=segs[int(i)]
   def pt(q):return p+v((j-1.5)*1.55+q[0]-.5,q[1]-1.,0)*h*.5
   m.line(pt(a),pt(b),h*.073,CREAM,(JEWEL,0.),7)
def chassis(m,l,col,front=False):
 m.box(Y*.282,(l,.083,.51),col,ENAMEL,b=.017)
 m.box(Y*.247,(l+.01,.021,.522),GOLD,METAL,b=.007)
 m.box(Y*.311,(l+.01,.023,.515),PALE,METAL,b=.006)
 m.box(Y*.197,(l-.08,.08,.32),EBONY,METAL,b=.012)
 for sign in [-1,1]:
  m.box(X*sign*(l*.5+.03)+Y*.224,(.116,.052,.116),INK,METAL)
  for z in [-.147,.147]:
   m.line(v(sign*l*.48,.254,z),v(sign*(l*.5+.047),.254,z),.031,INK,METAL,12)
   m.cyl(v(sign*(l*.5+.047),.254,z),.04,.028,BRASS,METAL,18,rz(pi/2))
  for x in np.linspace(-l*.45,l*.45,8):m.ball(v(x,.281,sign*.259),.011,PALE,METAL,n=8)
def roof(m,p,l,r,col):
 a=np.linspace(-1,1,20)
 z=r*a
 y=.084*(1.-a*a)
 for i in [-1,1]:
  pts=p+np.array([np.stack([x+z*0,y+i*.018,z],1) for x in [-l*.5,l*.5]])
  m.surface(pts,col if i>0 else MERLOT,ENAMEL)
  if i==1:
   for path in pts:m.tube(path,.015,GOLD,METAL,7,X)
   for j in [0,-1]:m.line(pts[0,j],pts[1,j],.017,PALE,METAL,8)
   for x in np.linspace(-l*.36,l*.36,3):m.tube(p+np.stack([x+z*0,y+i*.018,z],1),.008,BRASS,METAL,7,X)
def wreath(m,p,r):
 for i in range(17):
  ang=i*tau/17
  u=rz(ang)@Y
  m.ball(p+u*r,.29*r,'04614a' if i%2==0 else '139953',VELVET,n=9)
  if i%3==0:m.ball(p+u*r+Z*.259*r,.154*r,RED,ENAMEL,n=8)
 bow(m,p+Y*r+Z*.309*r,1.12*r,np.eye(3),RUBY,False)
def loco(m):
 chassis(m,1.128,MERLOT,True)
 axis=rz(-pi/2)
 center=Y*.507
 # Boiler in red enamel, lamps, firebox, copper bands and pumps.
 m.cyl(center+X*.166,.194,.741,CHERRY,ENAMEL,48,axis,.011)
 for x in [-.155,-.094,.128,.362,.456,.512]:
  m.cyl(center+x*X,.201,.026 if x!=.456 else .015,GOLD,METAL,36,axis,.004)
 m.cyl(center+.523*X,.211,.057,INK,METAL,46,axis,.014)
 m.ring(center+.554*X,.188,.015,PALE,METAL,47,8,axis)
 m.cyl(center+.558*X,.146,.026,MERLOT,ENAMEL,36,axis,.006)
 star(m,center+.581*X,.109,.03,PALE,JEWEL,ry(pi/2))
 for a in np.arange(12)*tau/12:m.ball(center+X*.56+rz(0)@rx(a)@Y*.169,.013,PALE,METAL,n=8)
 # Headlight
 lamp=v(.512,.716,0)
 m.cyl(lamp,.085,.147,BRASS,METAL,28,axis,.008)
 m.ring(lamp+X*.072,.074,.012,GOLD,METAL,24,8,axis)
 m.ball(lamp+.074*X,(.035,.067,.067),'ffe4a1',(BULB,.34,-10.),n=22)
 # Flared stack
 m.lathe(v(.322,.67,0),[(.108,0),(.104,.03),(.067,.086),(.058,.171),(.066,.208),(.124,.287),(.128,.31),(.102,.32),(.088,.28),(.033,.151)],INK,ENAMEL,34)
 for h,r in [(.713,.09),(.854,.067),(.959,.127),(.992,.132)]:m.cyl(v(.322,h,0),r,.022,GOLD,METAL,32,b=.005)
 m.cyl(v(.322,1.005,0),.093,.008,'0f0911',SOFT,22)
 m.cyl(v(.024,.722,0),.096,.1,CYAN,ENAMEL,25,b=.01)
 m.ball(v(.024,.779,0),(.102,.065,.102),GOLD,METAL,n=22)
 m.ring(v(.024,.763,0),.1,.012,GOLD,METAL,22,6)
 # Wooden driver's cabin with luminous arch windows
 cab=v(-.359,.591,0)
 m.box(cab,(.421,.534,.467),'05554f',ENAMEL,b=.033)
 m.box(cab-Y*.144,(.454,.213,.479),MERLOT,ENAMEL,b=.012)
 for x in [-.552,-.166]:
  for z in [-.232,.232]:
   m.cyl(v(x,.596,z),.022,.532,PALE,METAL,10)
 for z in [1,-1]:
  ori=np.eye(3) if z==1 else ry(pi)
  def local(x,y,d=.0):return cab+ori@v(x,y,.242+d)
  m.box(local(0,-.017),(.408,.032,.035),GOLD,METAL,ori,b=.006)
  m.box(local(0,-.142),(.288,.124,.024),PALE,METAL,ori,b=.013)
  m.box(local(0,-.142,.014),(.27,.106,.026),MERLOT,ENAMEL,ori,b=.009)
  digits(m,local(0,-.142,.033),.077)
  for x in [-.083,.083]:
   m.box(local(x,.106),(.142,.184,.016),'ff851e',BRIGHT,ori,b=.012)
   m.ball(local(x,.176),(.071,.053,.009),'ff851e',BRIGHT,ori,n=18)
   pts=[local(x-.078,.005,.012),local(x-.078,.177,.012)]+[local(x+.078*cos(a),.175+.063*sin(a),.012) for a in np.linspace(pi,0,14)]+[local(x+.078,.005,.012)]
   m.tube(pts,.012,PALE,METAL,7,ori@Z)
   goldline(m,local(x-.076,.159,.012),local(x+.076,.159,.012),.007)
  m.line(v(-.176,.534,.204*z),v(.504,.534,.204*z),.012,GOLD,METAL)
  m.cyl(v(.382,.336,.249*z),.074,.21,MERLOT,ENAMEL,19,axis,.012)
  for x in [.29,.436,.476]:m.ring(v(x,.336,.249*z),.072,.008,PALE,METAL,22,6,axis)
 for x in [-.578,-.141]:
  for z in [-.117,.117]:
   m.box(v(x,.73,z),(.017,.172,.158),'ff9726',BRIGHT,b=.006)
 roof(m,v(-.357,.873,0),.565,.306,RED)
 # Pilot
 for z in np.linspace(-.23,.23,10):
  m.line(v(.54,.252,z),v(.73-.06*abs(z)/.23,.105,z*1.18),.014,CHERRY,ENAMEL,7)
 m.line(v(.683,.119,-.28),v(.683,.119,.28),.019,GOLD,METAL,9)
 m.line(v(.563,.258,-.255),v(.563,.258,.255),.016,GOLD,METAL)
 for z in [-.231,.231]:
  m.cyl(v(.519,.354,z),.039,.066,GOLD,METAL,14,axis)
  m.ball(v(.55,.355,z),.034,'ffc742',BRIGHT,n=10)
def car1(m):
 chassis(m,.865,CYAN)
 for z in [-.238,.238]:
  m.box(v(0,.382,z),(.863,.162,.042),CYAN,ENAMEL,b=.014)
  m.box(v(0,.466,z),(.867,.021,.055),PALE,METAL,b=.008)
  for i in (-1,0,1):star(m,v(i*.254,.388,1.10*z),.054,.019,GOLD,JEWEL,ry(pi if z<0 else 0))
 for x in [-.419,.419]:
  m.box(v(x,.394,0),(.042,.16,.48),CYAN,ENAMEL,b=.01)
 gift(m,v(-.244,.355,.0),(.278,.273,.353),RED,PALE,.04,0)
 gift(m,v(.059,.348,.07),(.256,.342,.201),GOLD,RUBY,.02,2)
 gift(m,v(.293,.354,.02),(.18,.223,.255),CREAM,RUBY,.16,1)
 gift(m,v(.158,.35,-.115),(.186,.431,.16),RUBY,PALE,.0,0)
 candy(m,v(-.058,.674,-.133),.36,rz(.374))
 gift(m,v(-.23,.664,.006),(.181,.166,.181),FIR,GOLD,.31,0)
def passenger(m):
 chassis(m,.975,RED)
 m.box(Y*.567,(.918,.494,.461),CHERRY,ENAMEL,b=.019)
 for z in [-1,1]:
  oz=ry(pi if z<0 else 0)
  for h in [.376,.487,.76,.788]:
   m.line(v(-.46,h,.241*z),v(.46,h,.241*z),.012,PALE,METAL,8)
  for i in range(4):
   x=(i-1.5)*.21
   m.box(v(x,.612,z*.24),(.187,.22,.025),PALE,METAL,b=.012)
   m.box(v(x,.612,z*.252),(.154,.199,.026),'ff942e',BRIGHT,b=.012)
   m.line(v(x-.086,.652,z*.268),v(x+.086,.652,z*.268),.008,BRASS,METAL,6)
   m.line(v(x,.519,z*.268),v(x,.711,z*.268),.007,BRASS,METAL,6)
   star(m,v(x,.432,.244*z),.042,.013,PALE,METAL,oz)
  for x in [-.448,.448]:
   m.cyl(v(x,.567,z*.238),.017,.488,GOLD,METAL,9)
 for x in [-.46,.46]:
  m.box(v(x,.567,0),(.057,.432,.185),FIR,ENAMEL,b=.014)
  m.box(v(x*1.067,.64,0),(.012,.141,.139),'ff902d',BRIGHT,b=.013)
 roof(m,Y*.812,1.042,.283,'054b47')
 for x in [-.338,.338]:
  m.cyl(v(x,.922,0),.047,.058,GOLD,METAL,15)
  m.ball(v(x,.951,0),(.066,.034,.066),CYAN,ENAMEL,n=12)
def snowcar(m):
 chassis(m,.729,MERLOT)
 m.box(Y*.392,(.68,.162,.433),RED,ENAMEL,b=.025)
 for z in [-.227,.227]:
  m.box(v(0,.408,z),(.71,.142,.034),MERLOT,ENAMEL,b=.068)
  m.line(v(-.354,.482,z),v(.354,.482,z),.016,GOLD,METAL)
  wreath(m,v(0,.408,z*1.112),.094)
 for i in range(11):m.ball(v(.271*sin(i*2.4),.465,.164*cos(i*2.4)),(.125,.058,.105),'ecf8ff',FROST,n=14)
 m.ball(Y*.578,(.19,.203,.164),'fffbf4',FROST,n=26)
 m.ball(Y*.824,.15,'fffbf4',FROST,n=25)
 for i in [-1,1]:
  m.ball(v(i*.054,.842,.143),.018,INK,SOFT,n=12)
  m.ball(v(i*.087,.801,.109),(.03,.017,.023),'ee7354',VELVET,n=12)
  m.line(v(i*.105,.624,0),v(i*.286,.763,.02),.016,BRASS,WOOD)
  m.ball(v(i*.288,.759,.019),.047,RED,SATIN,n=13)
 for smile in np.linspace(-.051,.051,7):
  m.ball(v(smile,.772+smile**2*5.,.143),.0075,INK,SOFT,n=7)
 for i in range(3):m.ball(v(0,.51+.065*i,.169),.021,INK,SOFT,n=12)
 m.lathe(v(0,.811,.123),[(.027,0),(.025,.05),(.0,.107)],'ff6317',SOFT,16,rx(pi/2))
 m.ring(Y*.702,.136,.038,RED,VELVET,n=23)
 m.box(v(-.071,.631,.168),(.073,.183,.042),RED,SATIN,rz(-.38),b=.012)
 m.ball(v(-.011,.943,0),(.154,.136,.157),RED,VELVET,n=20)
 m.ring(v(0,.912,0),.132,.034,CREAM,FROST,n=22)
 m.ball(v(-.058,1.084,0),.056,'fff9dd',FROST,n=14)
def rod(m):
 m.box(v(-.019,0,0),(.702,.029,.021),PALE,METAL,b=.008)
 for x in [-.373,-.054,.327]:
  m.cyl(v(x,0,.004),.028,.028,BRASS,METAL,13,rx(pi/2),b=.004)
  m.ball(v(x,0,.021),.012,CREAM,METAL,n=9)
def generate():
 for name,f in [('train',loco),('car1',car1),('car2',passenger),('car3',snowcar),('wheel',lambda m:wheel(m,.137)),('rod',rod)]:
  m=Mesh();f(m);a,i=m.arrays()
  np.savez(name+'.npz',a=a,i=i)
  print(name,m.count)
if __name__=='__main__':generate()

