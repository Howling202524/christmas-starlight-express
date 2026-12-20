import score2 as ch
from score2 import np, sig, ts, N, note, tone, raised, ease, noise, f, tau, S, un, play, rng, sat, wavfile, maximum_filter1d, uniform_filter1d, filter_
import sys,time
from pathlib import Path
length=22.5
ch.span=length
ch.samples=N(length)
n=ch.samples
ch.master=np.zeros((n,2));ch.wet=np.zeros((n,2))
place=ch.place
beat=1.25/6.
def renderstem(key,fn):
 ch.master.fill(0);ch.wet.fill(0)
 fn();np.savez('st-'+key+'.npz',dry=ch.master.astype('f4'),wet=ch.wet.astype('f4'))
 print('stem',key,flush=True)
def led():
 # Keep the theme from the original card, with five newly scored introductory bars.
 old=ch.place
 def shift(t,*args,**kwargs):
  return old(t+6.25,*args,**kwargs)
 ch.place=shift
 ch.compose()
 ch.place=old
 for i,(notes,keys) in enumerate([
  ('D4 A4 D5','D3 A3 D4 F#4 E4 A3'),
  ('F#5 A5 E5','F#3 A3 C#4 E4 F#4 A4'),
  ('D5 B4 F#5','B2 F#3 D4 A3 F#4 D4'),
  ('G5 F#5 E5','G2 D3 G3 B3 D4 G4'),
  ('A5 E5 C#5','A2 E3 A3 C#4 E4 A4')]):
  at=i*1.25
  for j,m in enumerate(keys.split()):
   gain=[.131,.151,.143,.151,.163][i]
   play(at+j*beat,'harp',m,gain*(1.11 if j%3==0 else .78),-.45+.6*(j/6),.57)
  for j,m in enumerate(notes.split()):
   hit=at+beat*[.042,1.995,3.577][j]
   play(hit,'celesta',m,[.174,.168,.167,.186,.184][i],.027,.596)
   play(hit+.016,'ice',note(m)+12,.037,.30,.361)
   if j==0:play(hit+.018,'chime',m,.087,-.163,.48)
 for at,m,g in [(.0,'D4',.221),(2.494,'B4',.20),(4.373,'G5',.128),(5.034,'E5',.10),(6.241,'A4',.141),(7.509,'B4',.192),(10.01,'D4',.132),(13.754,'D4',.238),(18.62,'B5',.106),(21.178,'D5',.214)]:
  play(at,'chime',m,g,.18,.678)
 for j,m in enumerate(['B4','D5','G5','B5','D6','E6','A6','C#7']):
  play(4.293+.1243*j-.0031*j*j,'ice',m,.067,-.59+.124*j,.73)
 for j,m in enumerate(['D6','E6','F#6','A6','D7']):
  play(7.224+.048*j,'ice',m,.072,-.34+j*.16,.56)
def bank(m,seconds,kind='string',pan=0.):
 # A section of slightly detuned players, with independent bow speeds and breath.
 hz=f(note(m))
 t=ts(seconds);stereo=[]
 high=kind=='string'
 for lr in [-1.,1.]:
  y=np.zeros(len(t))
  for player in range(3):
   base=un(0.,tau)
   drift=.0028 if high else .0021
   vibr=un(4.91,5.83)
   sf=t*(1.+drift*(un(-1.,1.)+lr*.31))
   sf+=.000081*np.sin(t*vibr*tau+un(.0,tau))+.000164*np.sin(t*6.12+base)
   p=tau*hz*sf
   for h in range(1,min(20,int(9700/hz))):
    if high:
     e=.91/(h**1.073)*(1.+.57*np.exp(-((h*hz-1810)/775)**2))*np.exp(-h*hz/5931.)
    else:
     e=(.772/h**.991)*np.exp(-h*hz/1832.)*(1.+.673*np.exp(-((h*hz-496)/318)**2))
    y+=e*np.sin(p*h+base*h+un(-.53,.53))*(.362+un(-.066,.086))
  y*=.884+.115*np.sin(t*5.13+un(0.,tau))
  stereo.append(y)
 return np.stack(stereo,axis=1)
def support():
 # Wide low strings and french horn harmony for the dolly and bird's-eye moves.
 rows=[
 ('D2 A2','F#3 A3 D4','A4'),('F#2 A2','E3 A3 C#4','E4'),('B1 F#2','D3 F#3 A3','D4'),
 ('G2 D3','G3 B3 D4','B4'),('A2 E3','G3 A3 C#4','E4'),
 ('D2 A2','A3 D4 F#4','A4'),('B1 F#2','F#3 A3 D4','F#4'),('G2 D3','B3 D4 F#4','G4'),
 ('F#2 A2','F#3 A3 D4','D4'),('E2 B2','G3 B3 D4','E4'),('A1 E2','G3 A3 C#4','E4'),
 ('D2 A2','D3 F#3 A3 D4','F#4'),('F#2 C#3','A#3 C#4 E4','F#4'),('B1 F#2','F#3 B3 D4','F#4'),
 ('G2 D3','B3 D4 G4','B4'),('E2 B2','G3 B3 D4','E4'),('A1 E2','A3 C#4 G4','E4'),('D2 A2','F#3 A3 D4','A4')]
 power=[.647,.792,.827,.69,.592,.452,.963,.817,.849,1.012,.912,1.276,1.047,.897,.895,.968,.861,1.127]
 cache={}
 for i,(root,g,upper) in enumerate(rows):
  at=i*1.25-(.084 if i==17 else 0.)
  lo,hi=root.split()
  rate=power[i]
  for j,m in enumerate([lo,hi]):
   pan=.12-.23*j
   play(at-.081,'bassbow',m,rate*(.198-.128*j),pan,.34,length=1.035)
   if i<5:play(at+.586*j,'bass',m,rate*(.275-.062*j),pan,.281)
  for j,m in enumerate(g.split()):
   play(at-.062+un(-.022,.022),'horn',m,rate*.097,[-.14,.24,-.32,.08][j],.571,length=1.283)
  for k,pt in enumerate([upper,note(lo)+12]):
   opt='string' if k==0 else 'horn'
   key=(note(pt),opt)
   if key not in cache:cache[key]=bank(pt,1.68,opt)
   sample=cache[key];t=np.arange(len(sample))/S
   arc=raised(t,.322 if i!=11 else .11,.516)*(.496+.467*np.sin(tau*t*.367))
   place(at-.108,sample*arc[:,None],rate*(.136 if k==0 else .167),-.21+.51*k,.493)
  if i in (0,1,2,3,6,7,8,9,10,11,12,14,15,16):
   # A short, propulsive lower-string ostinato.
   for j,order in enumerate([0,1,0,2,0,1]):
    m=[hi,note(lo)+12,note(g.split()[0])][order]
    play(at+beat*j+.011,'bass',m,rate*(.142 if j in (0,3) else .096),.32,.321,length=.169)
 for at,m,d,g in [(1.248,'A4',.493,.117),(1.873,'E4',.395,.092),(7.52,'F#4',.592,.117),(8.128,'D4',.419,.132),(11.31,'B3',.877,.133),(13.755,'D4',1.08,.24),(15.023,'C#4',.84,.122),(21.166,'D4',1.136,.168)]:
  play(at-.029,'horn',m,g,.099,.62,length=d)
def drums(at,weight,root='D2',pan=.0,rv=.48):
 t=ts(1.646)
 freq=f(note(root))
 drop=tau*freq*t+4.89*(1.-np.exp(-t*67.51))
 components=np.sin(drop)*np.exp(-5.423*t)*.72+.31*np.sin(drop*1.498)*np.exp(-8.487*t)+.33*np.sin(drop*2.193+.38)*np.exp(-13.1*t)
 attack=noise(t,110,768)*np.exp(-t*44.3)
 punch=noise(t,81,291)*np.exp(-t*6.33)
 bass=.42*np.sin(drop*.735)*np.exp(-3.139*t)
 x=(components+.256*attack+.163*punch+bass)*raised(t,.004,.144)
 place(at,x,weight,pan,rv)
def percussion():
 for j in range(18):
  root=['D2','F#2','B1','G2','A2','D2','B1','G2','F#2','E2','A1','D2','F#2','B1','G2','E2','A1','D2'][j]
  g=[.48,.23,.581,.24,.126,.086,.634,.242,.229,.355,.349,.873,.29,.286,.31,.288,.319,.526][j]
  drums(j*1.25-(.089 if j==17 else 0.),g,root)
  if j in [1,2,6,7,8,9,11,12,13,15]:
   drums(j*1.25+.634,.137,'A2',.17,.33)
  if j in [1,5,9,10,16]:
   for k in range(3):
    drums(j*1.25+.673+.159*k,.065+.028*k,'A2',(-1)**k*.24,.286)
 def jingle(at,amp,pan):
  t=ts(.261);x=t*0.
  for ff in [2534.,2976.,3311.,4026.,4745.,5428.,5931.,6937.,8377.,9073.]:
   q=np.maximum(t-un(.001,.027),0.)
   x+=np.sin(tau*q*ff*un(.968,1.024)+un(-.41,.38))*np.exp(-q*un(20,43))*ease(q/.0014)
  x+=noise(t,4531,11507)*.613*np.exp(-t*25.)
  place(at,x*raised(t,.001,.046),amp,pan,.437)
 for j in range(34):
  amp=.0169*(.673 if j<11 else .78 if j<22 else 1.)
  if j in (7,11,21,33):continue
  at=j*.625+.012
  jingle(at,amp,-.417 if j%2 else .47)
  jingle(at+.402,amp*.614,.432 if j%2 else -.42)
  if j>=6 and j%2:jingle(at+.198,amp*.36,.12)
 for i in range(3):
  t=ts(1.197+i*.216);x=noise(t,4068,13239)*.59+noise(t,1821,6214)*.412
  x*=np.exp(-t*2.729)*raised(t,.008,.207)
  place([2.497,7.499,13.753][i],x,[.036,.046,.088][i],.071,.57)
def locomotive():
 # Three interacting pulses: wheel rotation, rail joints and the steam exhaust.
 for j in range(31):
  a=j*.1821+.026
  pan=.082+.264*np.sin(a*1.7)
  t=ts(.23)
  power=.428+.68*float(ease((a-.038)/2.568))
  power*=float(ease((5.73-a)/1.693))
  x=noise(t,255,1193)*np.exp(-t*21.47)*raised(t,.008,.042)*.653
  x+=noise(t,73,247)*np.exp(-t*11.64)*raised(t,.014,.061)*.32
  place(a,x,.139*power,pan,.314)
  for d,coef in [(0.,1.),(.043,.52)]:
   z=np.sin(tau*t*un(244.,303.))*.51+np.sin(tau*t*un(1132.,1404.))*.186+noise(t,344,4500)*.451
   z*=np.exp(-t*72.327)*raised(t,.0012,.023)
   place(a+d,z,.119*power*coef,pan*.57,.286)
 for i,(s,L) in enumerate([(.338,.354),(.789,.937),(3.861,.418)]):
  t=ts(L)
  x=0.*t
  for nt,wt in [(62,.54),(69,.507),(74,.584),(78,.251)] if i<2 else [(67,.452),(71,.379),(74,.704)]:
   g=f(nt)*(1.-.121*np.exp(-t*33.34)+.00258*np.sin(tau*4.992*t)-.034*ease((t-L+.144)/.139))
   z=tau*np.cumsum(g)/S
   x+=wt*(np.sin(z)+.269*np.sin(2.006*z)+.073*np.sin(2.99*z))
  bed=noise(t,277,1876)*.149+noise(t,1415,6547)*.031
  x=(x*.622+bed)*raised(t,.076,.131)
  place(s,x,[.137,.182,.122][i],-.25+.16*i,.574)
 # Long brass scrape and clinks at the wheel sparks.
 for at in [2.59,2.78,3.107,3.318,3.568]:
  t=ts(.226)
  z=noise(t,3140,11446)*np.exp(-21*t)*raised(t,.003,.063)
  place(at,z,.041,un(-.387,.416),.293)
 t=ts(6.314)
 place(0.,(noise(t,52,147)*.65+noise(t,179,447)*.33)*raised(t,.29,1.821),.052,.009,.321)
if __name__=='__main__':
 for key,fn in [('theme',led),('orchestra',support),('drums',percussion),('train',locomotive)]:
  if len(sys.argv)<2 or key in sys.argv[1:]:renderstem(key,fn)

