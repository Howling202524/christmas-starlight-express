from cinema import *
def light_mark(t):
 if t<2.50:
  src=trainpoint(t,v(.622,.716,0))
  strength=.61+.137*sin(t*2.79)+.3*float(flare(t,.76,.31))
 elif t<4.30:
  src=trainpoint(t,v(.32,.976,.09))
  strength=.012+.11*float(flare(t,4.16,.16))
 elif t<7.50:
  src=cometpos(t)
  strength=.24*smooth(4.254,4.685,t)+.42*float(flare(t,7.33,.13))
 elif t<11.82:src=starpos(t);strength=.141+.343*float(flare(t,7.98,.38))
 else:
  src=starpos(t);strength=.079+.164*smooth(12.675,13.659,t)+.26*float(flare(t,13.75,.314))
 return src,strength
def lens(t,eye,vp):
 p,mag=light_mark(t)
 clip=vp@np.r_[p,1.]
 uv=clip[:2]/max(.001,clip[3])*.5+.5
 v0=flare(t,2.499,.089)
 v1=flare(t,7.501,.094)
 v2=flare(t,13.775,.121)
 if 2.50<=t<=2.78:uv=v(.499,.501)
 if 7.23<t<7.501:uv=lerp(uv,v(.5,.5),smooth(7.25,7.457,t))
 trans=v0*.95+v1+v2*.493
 morph=flare(t,7.496,.267)+.56*flare(t,2.491,.158)+.71*flare(t,14.067,.262)
 exposure=.457+.04*smooth(2.47,3.45,t)+.059*smooth(5.21,6.54,t)-.066*flare(t,7.48,.55)+.047*smooth(14.2,17.,t)
 return v(*uv,mag,trans),float(morph),float(exposure)

