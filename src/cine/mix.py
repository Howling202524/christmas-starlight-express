from orchestra import *
def whoosh(at,rise=.5,fall=.56,pan=1.,gain=.09,bass=.5,air=.5,spin=0.):
 t=ts(rise+fall)
 v=(t-rise)
 ramp=np.where(v<0,np.exp(v/(.254*rise)),np.exp(-v/(.279*fall)))
 vel=t/(t[-1]+1e-6)
 a=noise(t,47,259)*.994*bass+noise(t,677,2216)*.49+noise(t,3764,10873)*air
 a+=.421*noise(t,154,726)*(.63+.37*np.cos(t*12.83))
 a*=ramp*raised(t,.068,.086)
 position=np.tanh((vel-.52)*5.78)*pan
 if spin:position=np.sin(t*spin-.914)*pan
 place(at-rise,a,gain,position,.487)
def shimmer(start,dur,notes,gain,dir=1):
 keys=notes.split()
 for j,m in enumerate(keys):
  x=j/(len(keys)-1)
  at=start+(x**.823)*dur+un(-.005,.005)
  play(at,'ice',m,gain*(1.093-.271*x),dir*(x-.5)*1.292,.63)
  if j%2==0:play(at+.045,'chime',m,.153*gain,-.268,.73)
def soundfx():
 for args in [(.894,.873,.834,.356,.059,.619,.174),
  (2.479,.766,.798,-.788,.18,.918,.407),(3.51,.435,.446,.619,.054,.386,.273),
  (4.461,.569,.694,.524,.092,.476,.492),(5.872,.673,.605,.813,.046,.291,.275),
  (6.668,.574,.65,-.828,.056,.26,.55),
  (7.458,.498,.947,.59,.196,.874,.577),(8.418,.896,1.167,.716,.063,.566,.357,4.21),
  (9.582,.789,1.869,.723,.109,.651,.272,3.85),(10.764,.628,.97,.762,.087,.671,.318),
  (11.878,1.277,1.235,-.811,.096,.593,.607),
  (12.817,1.04,.681,.788,.081,.329,.356,6.533),
  (13.658,1.37,.388,.55,.143,.721,.626),
  (14.021,.276,1.364,-.931,.218,1.17,.865),
  (15.266,1.12,1.93,.635,.073,.383,.427,2.293),
  (17.428,.623,1.39,-.594,.047,.28,.66),
  (21.218,.67,.955,.746,.056,.358,.371)]:
  whoosh(*args)
 for at,dur,keys,g,dr in [(2.173,.303,'A4 C#5 E5 F#5 A5 E6 B5',.049,1),(4.406,.823,'G5 D6 G6 B6 A6 E6 A5 E5',.057,-1),
  (5.761,1.528,'A5 E6 G6 E6 F#6 A6 D7 A6 D7',.048,1),
  (7.507,.603,'B6 F#6 D6 B5 F#5 A5',.079,1),
  (11.612,1.246,'B4 D5 E5 G5 B5 E6 G6 E6 G6 A6',.061,-1),
  (13.803,.644,'D7 A6 D6 F#6 A6 F#6 E6 D6 A5',.076,1),
  (16.674,.723,'D6 B5 F#5 B5 D6 A6 B6',.054,1),
  (21.688,.478,'D6 A5 D6 F#6 A6',.038,-1)]:
  shimmer(at,dur,keys,g,dr)
 for at,gain in [(2.492,.19),(7.509,.258),(13.825,.416),(21.203,.164)]:
  t=ts(2.634)
  x=np.sin(tau*(43.62*t-.4*np.exp(-41.5*t)))*np.exp(-2.867*t)
  x+=.39*noise(t,54,149)*np.exp(-3.83*t)+.129*noise(t,245,730)*np.exp(-2.913*t)
  x+=.18*noise(t,3686,9843)*np.exp(-6.644*t)
  x*=raised(t,.009,.222)
  place(at,x,gain,.055,.512)
 for j,(at,amp) in enumerate([(7.428,.131),(13.633,.196)]):
  t=ts(2.677)
  x=(.27*noise(t,1176,3218)+.31*noise(t,4051,15483)+.768*noise(t,175,788))
  x*=np.exp(2.786*(t-t[-1]))*raised(t,.133,.037)
  place(at-t[-1],x,amp,.021,.319)
 for j,at in enumerate([14.82,14.974,15.535,15.921,16.97,17.425,18.56,18.963,19.931,20.141,21.294,21.681,21.909,22.093]):
  t=ts(.98)
  pan=(-1.)**(j+1)*.584
  pow=.124 if j==6 or j==7 or j==10 else .071
  wave=noise(t,44,162)*np.exp(-t*7.14)+.272*noise(t,396,2611)*np.exp(-t*43.82)
  place(at+.039,wave*raised(t,.004,.125),pow,pan,.567)
  tail=noise(t,2028,8847)*(.283+.69*np.sin(242.78*t)**4)*(np.exp(-3.72*t))
  place(at+.114,tail*raised(t,.071,.138),pow*.279,pan,.56)
  for k in range(18):
   t=ts(un(.022,.061))
   place(at+.16+un(.0,.637),noise(t,1173,8676)*np.exp(-t*187.83)*raised(t,.0011,.009),un(.004,.024),pan+un(-.18,.18),.446)
def mix(path,levels):
 result=np.zeros((n,2))
 wet=result.copy()
 for key,k in zip(['theme','orchestra','drums','train','magic'],levels):
  m=np.load('st-'+key+'.npz')
  result+=m['dry']*k;wet+=m['wet']*k
 for s,pan in [(.023,1),(.049,0),(.089,1),(.167,0)]:
  d=N(s)
  result[d:,pan]+=wet[:-d,1-pan]*.193
 t=ts(3.138)
 for j in range(2):
  ir=(.693*noise(t,97,2926)+.439*noise(t,247,7728)*np.exp(-t*3.842))*(ease((t-.022)/.046))*np.exp(-t*2.446)
  ir*=.931/np.sqrt((ir*ir).sum())
  reverb=wet[:,j]*.794+wet[:,1-j]*.258
  result[:,j]+=sig.fftconvolve(reverb,ir)[:n]
 result=filter_(result,33,'highpass',2,axis=0)
 # Slight warmth without obscuring the tines of the music box.
 result+=filter_(result,[68,179],axis=0)*.089
 result+=filter_(result,[4269,10647],axis=0)*.032
 rms=np.sqrt(np.maximum(uniform_filter1d(np.mean(result*result,axis=1),size=N(.268)),.0032))
 result*=np.minimum(1.30,(.151/rms)**.341)[:,None]
 timeline=ts(length)
 pts=np.array([(0,.712),(.49,.816),(1.29,.781),(2.0,.734),(2.35,.893),(2.5,1.093),(2.79,.839),(3.41,.91),(4.326,.78),(4.625,.865),(5.8,.674),(6.5,.696),(7.29,.792),(7.48,1.115),(7.97,.91),(9.485,.84),(10.66,.894),(11.348,.967),(12.29,.961),(13.39,.981),(13.575,.68),(13.68,.461),(13.74,1.222),(14.18,1.117),(14.98,.964),(15.87,.898),(16.33,.929),(17.528,.967),(18.23,.827),(19.11,.894),(20.892,.958),(21.245,1.022),(21.795,.926),(22.5,.364)])
 result*=np.interp(timeline,pts[:,0],pts[:,1])[:,None]
 peak=maximum_filter1d(np.max(abs(result),axis=1),size=N(.028))
 gain=uniform_filter1d(np.minimum(1.,.806/np.maximum(.172,peak)),size=N(.018))
 result*=gain[:,None]
 result=np.tanh(result*.716)*1.116
 result*=raised(timeline,.009,.58)[:,None]
 result*=.728/np.max(abs(result))
 print(path,'rms',20*np.log10(np.sqrt((result**2).mean())),'peak',20*np.log10(np.max(abs(result))),flush=True)
 wavfile.write(path,S,(result*32766.).astype(np.int16))
if __name__=='__main__':
 if not Path('st-magic.npz').exists():renderstem("magic",soundfx)
 levels=list(map(float,sys.argv[2:])) if len(sys.argv)>2 else [1.019,.883,.647,.99,.861]
 mix(sys.argv[1] if len(sys.argv)>1 else "score.wav",levels)

