import numpy as np
from scipy import signal as sig
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from math import pi,tau,sin,cos,sqrt
from functools import lru_cache
from pathlib import Path
S=48000
span=16.
samples=int(S*span)
rng=np.random.default_rng(122524)
un=rng.uniform
N=lambda n: round(n*S)
def ts(n):return np.arange(N(n),dtype=float)/S
def sat(x):return np.clip(x,0.,1.)
def ease(x):
 x=sat(x)
 return x*x*(3.-2.*x)
def raised(t,on,off):return ease(t/on)*ease((t[-1]-t)/off)
def f(m):return 440.*2.**((m-69.)/12.)
def note(s):
 if not isinstance(s,str):return s
 m='C D EF G A B'.index(s[0].upper())
 return m+12*(1+int(s[-1]))+s.count('#')-s.count('b')
def filter_(x,band,kind='bandpass',order=2,axis=-1):
 return sig.sosfilt(sig.butter(order,band,fs=S,btype=kind,output='sos'),x,axis=axis)
def noise(t,lo=50,hi=16000):
 x=filter_(rng.normal(size=len(t)),[lo,hi])
 return x/(1e-6+np.std(x))
master=np.zeros((samples,2))
wet=np.zeros_like(master)
def place(start,x,gain,pan=.0,rv=.243):
 idx=round(start*S)
 a=max(0,idx);b=min(idx+len(x),samples)
 if b<=a:return
 seg=x[a-idx:b-idx]
 pp=np.asarray(pan)
 if pp.ndim>0:pp=pp[a-idx:b-idx]
 p=(pp+1.)*.25*pi
 w=gain*np.stack([np.cos(p),np.sin(p)],-1)
 if seg.ndim==1:seg=seg[:,None]
 stereo=seg*w
 master[a:b]+=stereo
 wet[a:b]+=stereo*rv

@lru_cache(maxsize=None)
def tone(key,m):
 freq=f(m)
 if key=='ice':
  # Short struck metal tines.
  t=ts(1.52)
  p=tau*freq*t
  curve=.00153*np.sin(t*31.+.17)
  x=(np.sin(p+.008*np.sin(6*t))*np.exp(-3.95*t)+.257*np.sin(p*2.012+.021)*np.exp(-6.96*t)+.24*np.sin(p*3.932-.51)*np.exp(-12.7*t)+.103*np.sin(p*6.238)*np.exp(-18.1*t)+.09*np.sin(p*2.71+.152)*np.exp(-21.71*t))
  x+=.033*noise(t,970,7100)*np.exp(-171*t)
  return (x*raised(t,.002,.088)).astype(np.float32)
 if key=='celesta':
  t=ts(2.5);p=tau*freq*t
  x=np.zeros(len(t))
  for mult,amp,decay in [(1.,.76,2.71),(.9981,.24,3.82),(1.999,.37,5.87),(3.014,.079,10.3),(4.027,.116,9.6),(5.236,.078,11.756),(6.826,.046,24.),(8.256,.035,29.)]:
   x+=amp*np.sin(p*mult+un(-.27,.27))*np.exp(-decay*t)
  x+=.127*np.sin(p*.5)*np.exp(-8.87*t)+.094*noise(t,510,2590)*np.exp(-91.*t)
  return (x*raised(t,.0033,.14)).astype(np.float32)
 if key=='harp':
  t=ts(1.98);p=tau*freq*t
  x=np.zeros(len(t))
  for j in range(1,14):
   if freq*j>13500:break
   a=(.44+.65*abs(sin(j*2.33)))*j**-1.443
   x+=a*np.sin(p*j*(1.+.000023*j*j)+un(0,1.41))*np.exp(-(2.34+j*.891)*t)
  x+=noise(t,382,2683)*.049*np.exp(-118*t)
  return (x*raised(t,.0043,.059)).astype(np.float32)
 if key=='bass':
  t=ts(.916);p=tau*freq*t
  x=np.zeros(len(t))
  for j in range(1,16):
   a=j**-.998*(.53+.476*abs(sin(j*2.62)))
   x+=a*np.sin(p*j*(1.+.0000099*j*j)+.19*j*np.exp(-13.18*t)+.142*j)*np.exp(-(4.672+j*.727)*t)
  x+=.107*noise(t,205,1100)*np.exp(-67*t)
  return (x*raised(t,.009,.093)).astype(np.float32)
 if key=='chime':
  t=ts(3.96);p=tau*freq*t
  x=np.zeros(len(t))
  for mult,amp,decay in [(.5,.274,2.03),(1,.691,1.72),(1.0021,.239,2.21),(2.01,.22,2.79),(2.400,.072,4.68),(2.93,.086,3.84),(3.982,.152,5.23),(4.71,.082,8.61),(6.063,.068,14.1),(8.52,.033,13.7)]:
   x+=amp*np.sin(p*mult+un(0,2.))*np.exp(-decay*t)
  return (x*raised(t,.0036,.245)).astype(np.float32)
 if key in ('strings','horn','bassbow'):
  t=ts(3.25);result=[]
  for lr in [-1,1]:
   x=np.zeros(len(t))
   for player in range(3):
    vib=un(4.71,5.45)
    rate=un(-.0018,.00182)+lr*.00082
    sample=t*(1.+rate)+.000037*np.sin(t*tau*vib+un(0,tau))+.00024*np.sin(t*2.18+un(0,tau))
    p=tau*freq*sample
    ph=un(0,tau)
    for j in range(1,10):
     if freq*j>7900.:break
     strength=(.78+.22*un())*j**(-1.63 if key=='horn' else -1.362)*np.exp(-j*freq/4645.)
     if key=='horn':strength*=np.exp(-.19*j)
     x+=strength*np.sin(p*j+ph*j+.04*np.sin(3.16*t))*1./sqrt(3.)
   result.append(x*(.83+.16*np.sin(t*tau*1.46+un(0,tau))))
  return np.stack(result,-1).astype(np.float32)
 raise ValueError(key)
def play(at,sound,name,gain,pan=.0,rv=.42,length=None):
 m=note(name)
 x=tone(sound,m)
 if sound in ('strings','bassbow','horn'):
  n=N(min(3.24,length+.328))
  t=np.arange(n)/S
  env=raised(t,min(.22*length,.214),min(.682,.419*length+.121))*(.73+.27*np.sin(t*pi/t[-1]))
  x=x[:n]*env[:,None]
 elif length:
  x=x[:N(length)]
  x=x*ease((len(x)-np.arange(len(x)))/(.059*S))
 place(at,x,gain,pan,rv)

def compose():
 # The six-eight ostinato opens like a music box and unfolds into strings.
 pulse=1.25/6
 bars=[
 ('D2 A2', 'F#3 A3 D4 E4 F#4','D4 F#4 A4'),
 ('B1 F#2','F#3 A3 B3 D4 F#4','D4 F#4 A4'),
 ('G2 D3', 'G3 B3 D4 F#4 A4','B3 D4 F#4'),
 ('F#2 A2','F#3 A3 D4 F#4 A4','A3 D4 F#4'),
 ('E2 B2', 'E3 G3 B3 D4 E4','G3 B3 D4'),
 ('A1 E2', 'G3 A3 C#4 E4 G4','A3 D4 E4'),
 ('D2 A2', 'F#3 A3 D4 E4 F#4','A3 D4 F#4'),
 ('F#2 C#3','F#3 A#3 C#4 E4 F#4','A#3 C#4 E4'),
 ('B1 F#2','F#3 B3 D4 F#4 A4','B3 D4 F#4'),
 ('G2 D3','G3 B3 D4 E4 G4','B3 D4 G4'),
 ('E2 B2','G3 B3 D4 E4 F#4','B3 D4 F#4'),
 ('A1 E2','A3 C#4 E4 G4 B4','A3 C#4 E4'),
 ('D2 D3','F#3 A3 D4 F#4 A4','A3 D4 F#4')]
 for i,(bass,harp,pads) in enumerate(bars):
  at=1.25*i-(.084 if i==12 else 0.)
  vol=[.66,.627,.723,.72,.879,.887,1.,.79,.846,.953,.897,.934,1.09][i]
  for j,key in enumerate(bass.split()):
   if i==12 and j==1:continue
   play(at+.625*j,'bass',key,(.377-.106*j)*vol,-.027,.18)
  if i==12:
   play(at,'chime','D4',.146,.08,.43)
   play(at+.023,'harp','D5',.19,-.08)
  pan=[-.39,.31,-.221]
  for j,key in enumerate(pads.split()):
   gain=vol*(.043 if i<3 else .094)
   play(at-.077+.011*j,'strings',key,gain,pan[j],.52,length=1.326)
  if i>=3:
   play(at-.072,'bassbow',note(bass.split()[0])+12,.145*vol,-.137,.485,length=1.149)
  nums=harp.split()
  for j,step in enumerate(([0,1,3,1,2,4] if i%2==0 else [0,2,4,1,3,2])):
   when=at+j*pulse+un(-.004,.004)
   gain=vol*[.167,.116,.134,.152,.128,.124][j]
   if i==12:when=at+j*.044;gain*=.68
   play(when,'harp',nums[step],gain,-.39+.135*step,.35)
   if i>=4 and j in [1,2,4,5] and i!=12:
    play(when+.024,'bass',nums[step],gain*.554,.312,.285,length=.208)
 # A small, rising call followed by a descending answer.
 tune=[
 [(0,'A4',1.03),(1,'D5',.813),(2,'F#5',.907),(3,'A5',1.13),(5,'E5',.72)],
 [(0,'F#5',1.04),(2,'D5',.752),(3,'B4',.964),(4,'D5',.72),(5,'F#5',.787)],
 [(0,'G5',1.09),(2,'A5',.766),(3,'B5',1.01),(5,'A5',.75)],
 [(0,'F#5',.951),(1,'E5',.708),(2,'D5',.759),(3,'A4',.869),(5,'F#4',.692)],
 [(0,'G4',.965),(1,'B4',.761),(2,'D5',.824),(3,'E5',.974),(5,'G5',.866)],
 [(0,'A5',.952),(2,'G5',.753),(3,'E5',.973),(4,'A5',.849),(5,'C#6',.924)],
 [(0,'D6',1.153),(2,'A5',.774),(3,'F#5',.981),(5,'D5',.831)],
 [(0,'C#5',1.03),(1,'E5',.772),(2,'F#5',.851),(3,'A#5',1.013),(5,'C#6',.772)],
 [(0,'B5',1.109),(2,'A5',.723),(3,'F#5',1.013),(4,'D5',.695),(5,'B4',.671)],
 [(0,'E5',.981),(2,'G5',.833),(3,'B5',1.067),(5,'D6',.798)],
 [(0,'B5',1.104),(2,'G5',.813),(3,'F#5',.966),(4,'E5',.794),(5,'D5',.811)],
 [(0,'C#5',.967),(1,'E5',.811),(2,'G5',.844),(3,'A5',1.033),(4,'E5',.69),(4.6,'C#5',.62)],
 [(0,'D5',1.02),(.32,'F#5',.653),(.66,'A5',.796),(1.25,'D6',1.05)]]
 for i,bar in enumerate(tune):
  for j,(beat,name,v) in enumerate(bar):
   at=i*1.25-(.084 if i==12 else 0.)+beat*pulse+.013+un(-.003,.005)
   k=note(name)
   gain=.214*v*(.956 if i<4 else 1.)
   pan=(k-75)*.013+un(-.069,.064)
   play(at,'celesta',k,gain,pan,.38)
   play(at+.014,'ice',k+12,gain*(.163 if k>80 else .248),pan+.237,.55)
   if j==0 or beat==3:
    play(at+.023,'harp',k-12,gain*.633,-.08,.382)
    if i>=5:
     play(at-.037,'horn',k-12,gain*.394,.098,.44,length=.448)
   if i in (4,6,8,9,10,11) and (j==0 or beat==3):
    play(at+.018,'ice',k,gain*.245,-.21,.55)
 for t0,dur,notes in [(1.039,.781,'D5 A5 D6 F#6 A6 D7'),(2.355,.65,'B5 D6 G6 A6 D7'),(4.519,.83,'D5 F#5 A5 D6 E6 G6 B6'),(6.535,.914,'A4 D5 E5 A5 C#6 E6 G6 A6 C#7'),(8.532,1.453,'D6 A5 F#5 D5 F#5 C#6 E6 F#6'),(13.981,.921,'A4 C#5 E5 G5 A5 E6 G6 A6 C#7')]:
  ns=notes.split()
  for j,s in enumerate(ns):
   u=j/len(ns)
   play(t0+dur*(1.-(1.-u)**1.15),'ice',s,.087*(1.33-.712*u),-.49+.98*u,.586)
 for at,nt,gain in [(0.016,'D5',.128),(1.104,'A5',.087),(7.468,'D5',.254),(7.487,'A5',.126),(7.539,'D6',.114),(10.,'B5',.098),(14.94,'D5',.171),(15.175,'D6',.128)]:
  play(at,'chime',nt,gain,.18,.55)

def ambience():
 def jingle(at,gain,pan):
  # Two short bursts of rattling silver bells
  t=ts(.216);x=0*t
  for freq in [2744.,3251.,3484.,3991.,4366.,5326.,6078.,7338.,9183.]:
   lag=un(0,.029);q=np.maximum(t-lag,0.)
   x+=np.sin(tau*q*freq*un(.98,1.02)+un(-.41,.46))*np.exp(-q*un(21,47))*ease(q/.0018)
  x+=.467*noise(t,5161,11439)*np.exp(-t*26.)
  place(at,x*raised(t,.001,.032),gain,pan,.374)
 for j in range(24):
  at=j*.625+.044
  if j in (11,23):continue
  gain=.0186*(.76 if j<5 else .76 if j<12 else 1.)
  jingle(at,gain,.542 if j%2 else -.466)
  jingle(at+.419,gain*.517,-.56 if j%2 else .416)
  if j%2==1 and j<20:jingle(at+.21,gain*.328,.36)
 # The train chuffs quietly under the music.
 for i in range(14):
  t=ts(.196)
  chuff=noise(t,233,1121)*np.exp(-t*21.)*raised(t,.017,.052)
  strength=.081*(1.-i/15)**1.29
  place(i*.214+.061,chuff,strength,min(.63,-.25+i*.07),.128)
  tap=np.sin(tau*(558.+un(-55,55))*t)*np.exp(-t*95.)*raised(t,.002,.045)
  place(i*.214+.032,tap,strength*.528,-.345+i*.058,.16)
 # A tiny two-note steam whistle, consonant with the opening chord.
 for i,(s,l) in enumerate([(.168,.214),(.455,.474)]):
  t=ts(l)
  x=0*t
  for n,w in [(74,.57),(78,.33),(81,.51)]:
   z=tau*np.cumsum(f(n)*(1.-.074*np.exp(-t*58.)+.0028*np.sin(27.1*t)-.028*ease((t-l+.093)/.081)))/S
   x+=w*(np.sin(z)+.172*np.sin(2.02*z)+.051*np.sin(3.*z))
  x=x*.67+noise(t,530,1950)*.05
  place(s,x*raised(t,.053,.117),.211-i*.008,-.31+.43*i,.61)
 # Soft orbital sweeps and a cymbal lift into the lighting cue.
 for start,dur,amp,pan in [(1.02,1.716,.023,-1.),(3.71,1.255,.028,1.),(5.893,1.586,.038,-1.),(8.43,2.21,.016,1.)]:
  t=ts(dur)
  q=t/dur
  x=(noise(t,821,3763)*.226+noise(t,152,554)*.576+noise(t,4001,9145)*.251)
  w=np.sin(pi*q)**1.96
  place(start,x*w,amp,(q-.5)*pan*1.57,.412)
 t=ts(1.58)
 x=(.362*noise(t,183,1115)+.32*noise(t,6381,13991)+.097*noise(t,1233,5508))*np.exp(-t*2.58)*raised(t,.015,.112)
 place(7.485,x,.094,.066,.52)
 for at,gain,pan in [(7.492,.187,0.),(8.567,.065,.66),(8.955,.061,-.46),(10.59,.046,-.51),(11.49,.055,.67),(13.05,.054,-.74),(13.48,.063,.496),(14.88,.054,-.41),(15.139,.058,.56)]:
  t=ts(.872)
  rumble=noise(t,45,177)*np.exp(-7.3*t)+.237*noise(t,593,3952)*np.exp(-42.35*t)
  place(at,rumble*raised(t,.007,.144),gain,pan,.687)
  fizz=noise(t,2751,9607)*np.exp(-t*4.19)*(.7+.2*np.cos(117.*t)+.113*np.sin(95.72*t))
  place(at+.08,fizz*raised(t,.087,.122),gain*.162,pan,.43)
 t=ts(span)
 place(0.,noise(t,224,914)*raised(t,.071,.479),.0045,.21,.18)
def finalize(out='music.wav'):
 # Independent early reflections plus a diffuse, frequency-dependent stereo tail.
 result=master.copy()
 for s,pan in [(.028,1),(.049,0),(.096,1),(.176,0)]:
  d=N(s)
  result[d:,pan]+=wet[:-d,1-pan]*.243
 t=ts(2.84)
 for j in range(2):
  ir=(.48*noise(t,173,4442)+.52*noise(t,302,8534)*np.exp(-t*3.56))*(ease((t-.017)/.053))*np.exp(-t*2.93)
  ir*=.876/np.sqrt((ir*ir).sum())
  mixed=wet[:,j]*.75+wet[:,1-j]*.35
  result[:,j]+=sig.fftconvolve(mixed,ir)[:samples]
 result=filter_(result,38,'highpass',2,axis=0)
 # Gentle linked gain riding and true stereo limiting.
 peak=np.max(abs(result),axis=1)
 power=uniform_filter1d(np.mean(result**2,axis=1),size=N(.197))
 rms=np.sqrt(np.maximum(power,.003))
 gain=np.minimum(1.34,(.15/rms)**.314)
 result*=gain[:,None]
 timeline=ts(span)
 dynamics=np.interp(timeline,[0.,.4,1.,1.35,2.5,3.25,4.92,6.55,7.195,7.31,7.53,7.94,8.77,9.7,10.3,11.58,12.4,13.54,14.92,15.4,16.],[.65,.66,.62,.77,.82,.74,.79,.76,.92,.64,1.23,.927,.87,.795,.925,.895,.873,.856,1.,.917,.542])
 result*=dynamics[:,None]
 peak=maximum_filter1d(np.max(abs(result),axis=1),size=N(.074))
 gain=uniform_filter1d(np.minimum(1.,.826/np.maximum(.16,peak)),size=N(.041))
 result*=gain[:,None]
 result=np.tanh(result*.663)*1.116
 result*=raised(ts(span),.008,.487)[:,None]
 result*=.758/np.max(abs(result))
 print(out,20*np.log10(np.max(abs(result))),20*np.log10(np.sqrt(np.mean(result**2))),flush=True)
 wavfile.write(out,S,(result*32766.).astype(np.int16))
if __name__=='__main__':
 compose()
 ambience()
 finalize('music2.wav')

