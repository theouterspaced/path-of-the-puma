"""Original diegetic, player and interface sounds for Path of the Puma."""
from acoustic import *
def droplet(size=1.,pitch=1474.,speed=1.):
 t=span(.077*size)
 fall=curve(.0,.00125,t)*np.exp(-t*(118./size))
 f0=rand(.84,1.23)*pitch
 freq=f0*(1.+.133*np.sin(126.*t*speed)+.62*t)
 return (osc(t,freq)+.261*osc(t,2.*freq)+noise(t)*.091)*fall
def breaks(t,a,b,number=76):
 x=np.zeros_like(t)
 for j in range(number):
  q=span(rand(.004,.014))
  f=rand(a,b)
  phase=rand(.1,2.)
  n=(.71*osc(q,f,phase)+.33*noise(q))*np.exp(-q*rand(286.,541.))*curve(0,.001,q)
  combine(x,rand(.0,t[-1]),n,rand(.28,.88))
 return x
def fire():
 t=span(29.)
 h=air(t,83,193)*.36+air(t,329,1300)*.23+air(t,1312,4791)*.094
 x=h*(1.+mod(t,5.,.473))*(1.+mod(t,.76,.374))
 for i in range(323):
  pitch=rand(451.,2748.)
  q=span(rand(.028,.126));p=rand(.01,28.8)
  decay=curve(0,.00059,q)*np.exp(-q*rand(86.,286.))
  wave=(air(q,pitch*.529,pitch*1.32)*.55+noise(q)*.27+osc(q,pitch)*.35)*decay
  strength=rand(.5,2.4)**2.
  combine(x,p,wave,strength)
  if rand()<.58:combine(x,p+rand(.013,.193),wave,.541*strength)
 write('coals',filter0(x,134,9630),mean=.097,loop=1.1)
def river():
 t=span(31.)
 low=air(t,108,331)*(.39+mod(t,1.93,.14))
 tumble=air(t,363,1397)*(.41+mod(t,3.,.16))
 hiss=air(t,1135,4399)*(.347+mod(t,3.2,.054))
 spray=air(t,3402,9103)*(.162+mod(t,9.,.034))
 foam=air(t,487,4450)*air(t,27.,103.)*.125
 x=low+tumble+hiss+spray+foam
 for k in range(1784):
  d=droplet(rand(.37,1.14),rand(398.,2865.))
  combine(x,rand(.0,31.),d,rand(.145,.91))
 write('saphi',x,mean=.126,loop=.9)
def rain():
 t=span(26.)
 out=silence(26.,True)
 for k in range(2):
  air1=air(t,147,441)*.259+air(t,548,1918)*.325+air(t,2781,9318)*.174
  x=air1*(1.+mod(t,5.,.079))
  x+=air(t,275,7149)*mod(t,87.,.19)
  out[:,k]=x
 for i in range(3542):
  pan=rand(-.95,.95)
  b=rand(.0,26.)
  t0=span(rand(.015,.041))
  a=air(t0,680.,rand(2000.,7953.))*.37
  a+=osc(t0,rand(864,3075))*.164
  envelope=np.exp(-t0*rand(71.,321.))*curve(0,.0008,t0)
  combine(out,b,a*envelope,rand(.14,2.11),pan)
 write('rain',out,mean=.104,loop=1.3)
def wind():
 t=span(56.)
 gust=mod(t,.151,.49)+mod(t,.483,.138)
 phrase=mod(t,.297,.271)+mod(t,.127,.638)
 fire=mod(t,.211,.691)
 foundation=air(t,74,237)*.319
 corners=stereo(air(t,137,489),air(t,112,371))
 a=silence(56.,True)
 for i in range(2):
  grain=air(t,763,1960)*.128+air(t,1691,5872)*.058
  low=air(t,61,166)*.413+corners[:,i]*.22
  far=air(t,374,983)*.17+air(t,984,1668)*.064
  limbs=.076*air(t,3916,10901)*mod(t,8.7,.591)+.09*air(t,1690,5504)*air(t,19,84)
  a[:,i]=foundation+low*(1.+gust)+far*(1.+phrase)+grain*(1.+mod(t,3.,.173)+fire)+limbs*(.72+gust)
 write('air',a,mean=.119,loop=4.2)
 # A second layer drifts independently across ridges and housetops.
 t=span(34.)
 a=silence(34.,True)
 crags=air(t,253,332)*.43+air(t,441,538)*.21
 for i in range(2):
  a[:,i]=air(t,238,596)*.441+air(t,70,278)*.32+air(t,1450,5636)*.132+crags*mod(t,.4,.579)
 a*=(1.+mod(t,.271,.57))[:,None]
 write('ridge',a,loop=3.93,mean=.102)
def babble():
 # Formant-filtered breath and voiced glottal pulses. No spoken words or
 # borrowed recordings. Pitch and spacing vary across 16 distant sources.
 t=span(36.)
 out=silence(sec(t),True)
 for i in range(16):
  f0=rand(94,133) if i%2==0 else rand(162,221)
  level=rand(.062,.149)
  b=rand(-.6,2.4)
  pan=rand(-.934,.934)
  while b<36.:
   count=rng.integers(4,16)
   q=span(rand(.118,.193)*count)
   shift=mod(q,4.36,.107)+mod(q,12.91,.017)+mod(q,.976,.153)-q*.025
   a=phase(f0*(1.+shift+rng.normal(.0,.051)))
   wave=(2.*np.sin(a)+.73*np.sin(2*a)+.44*np.sin(3*a+.1)+.36*np.sin(4*a+.16)+.11*noise(q)).astype(F)
   # Parallel formants evolve smoothly between neutral vowels.
   first=tone(wave,rand(303,689),3.71)
   second=tone(wave,rand(1183,2129),5.14)
   amp=flank(q,.076,.115)
   amp*=limit(1.26*abs(mod(q,10.3,.95))+.17+mod(q,5.1,.22))
   a=amp*(first*.322+wave*.172+second*.088+air(q,1981,5403)*.039)
   combine(out,b,a,level,pan)
   b+=sec(q)+rand(.24,3.04)
 out=filter0(out,108,1873)
 delay=reverb(out,1.34,.55,.061)
 write('voices',delay,loop=2.76,mean=.092)
def bird():
 # Chiguanco-like notes, sparse chirps and irregular whistled descents.
 for k in range(7):
  lengths=[1.16,1.92,2.36,1.67,1.01,2.42,1.69]
  x=silence(lengths[k]+.446)
  b=.039
  low=rand(1522,2480)
  for n in range(13):
   if b>lengths[k]-.187:break
   t=span(rand(.067,.266))
   f0=low*rand(.871,1.133)
   f=contour(t,[(0,rand(.74,1.27)),(.039,rand(1.,1.44)),(.111,rand(.767,1.223)),(t[-1]+.111,rand(.66,.99))])*f0
   f=f+osc(t,rand(14.,48.))*rand(0.,106.)+31.*mod(t,56.)
   wave=(.912*osc(t,f)+.127*osc(t,2.*f)+.026*osc(t,3.*f+.318)+air(t,1342,4611)*.017)
   wave*=flank(t,.021,.038)*(.91+mod(t,14.,.19))
   combine(x,b,wave,rand(.213,.721))
   b+=sec(t)+rand(.031,.217)
  write('bird'+str(k),reverb(x,1.16,.31,.086).mean(axis=1),mean=.128,peak=.671)
 for k in range(3):
  x=silence(1.372)
  for j in range(7):
   t=span(rand(.068,.132))
   wing=air(t,122,666)*.58+air(t,1841,6756)*.446+air(t,4772,12031)*.167
   wing*=flank(t,.035,.053)*(.96+.174*osc(t,42.))
   combine(x,j*.113+rand(.0,.033),wing,exp(-j*.221))
  write('wings'+str(k),x,peak=.756)
def hover():
 # A low double pulse, stronger on the forward stroke. Light pressure
 # harmonics and broad-band air along the feather edges. This is a
 # synthesis for the visit, not a species recording or a bird call.
 t=span(8.64).astype('d')
 th=t*tau/8.
 a=th*100.+.76*np.sin(th*3.)+.19*np.sin(th*11.)+.1*np.cos(th*7.)
 slow=1.+.117*np.sin(th*4.)+.063*np.cos(th*9.)+.058*mod(t,2.6)
 down=(.5+.5*np.cos(a))**2.83
 back=(.5-.5*np.cos(a+.248))**4.13
 flow=slow*(.087+.941*down+.639*back)
 low=.68*air(t,71.,386.,2)+.61*air(t,261.,724.,2)
 high=.348*air(t,469.,1757.)+.088*air(t,2176.,4836.)
 pulse=np.zeros_like(t)
 for n in range(3,16):
  gain=(.75 if n%2==0 else .41)*np.exp(-.46*max(0.,n-6))
  pulse+=gain*np.sin(a*n+.118*n*n+.113*np.sin(th*(n%7+1)))
 x=flow*(low+high)+.337*norm(pulse)*slow+.051*air(t,71.,585.)
 write('hover',x,peak=.56,mean=.079,loop=.64,level=.55)

def insects():
 t=span(31.)
 out=silence(31.,True)
 for i in range(22):
  f0=rand(2430,5250)
  b=rand(.05,5.)
  pan=rand(-.75,.75)
  while b<31.:
   q=span(rand(.18,1.17))
   chirp=np.maximum(.0,osc(q,rand(9.34,42.1)))**2.
   wave=osc(q,f0*(1.+mod(q,10.,.013)))*flank(q,.052,.117)*chirp
   combine(out,b,wave,rand(.084,.366),pan)
   b+=rand(.27,5.41)
 for j in range(2):out[:,j]+=air(t,245,652)*.092+air(t,2161,8011)*.066
 write('insects',out,loop=2.5,mean=.073)
def paw():
 for medium in ['stone','earth','grass','sand','water']:
  for k in range(5):
   t=span(.338 if medium!='water' else .571)
   soften=medium in ('sand','grass')
   length=rand(23.,35.) if soften else rand(38.,51.)
   f0=rand(81.,96.) if soften else rand(108.,145.)
   env=curve(.0,.011 if soften else .006,t)*np.exp(-t*length)
   thump=air(t,56,184)*.41+.213*osc(t,f0*(.85+.584*np.exp(-t*36.)))
   mid=air(t,196,462)*.21+air(t,561,1280)*.082
   a=thump+mid
   x=a*env
   if medium=='stone':
    x+=air(t,771,3229)*np.exp(-t*77.)*curve(0,.002,t)*.308
    x+=.071*osc(t,rand(467,723))*np.exp(-t*44.)
   if medium=='earth' or medium=='sand':
    dust=breaks(t,1021.,5660.,randint(268,418))
    crunch=air(t,2336,8418)*.282+air(t,491,2162)*.361
    x+=(crunch+dust*.491)*flank(t,.019,.033)*np.exp(-t*(24. if soften else 37.))
   if medium=='grass':
    rustle=air(t,974,5177)*.41+air(t,3821,9312)*.121
    x+=rustle*curve(.0,.046,t)*np.exp(-t*15.)*(1.+mod(t,57.,.58))
   if medium=='water':
    x+=air(t,127,932)*flank(t,.026,.113)*np.exp(-t*13.)*.594
    x+=air(t,1272,7401)*flank(t,.038,.145)*np.exp(-t*11.)*.441
    for n in range(55):
     when=rand(.0,.32)
     combine(x,when,droplet(rand(.626,1.735),rand(312.,2366.)),rand(.026,.274)*exp(-when*4.55))
   write(medium+str(k),x,peak=.721,mean=.115 if medium!='water' else .157)
def cuy():
 # Quiet, uneven pulses and a short rising/falling note. The spectrum
 # of the chutter is concentrated from about .5 to 1.5 kHz. Original
 # sounds, informed by doi:10.3389/fnsys.2013.00072 and journal.pone.0051646.
 def chirp(life,base,fall,beat,soft):
  t=span(life)
  a=t/life
  f=base*(1.+.163*np.sin(pi*(a+.09))+fall*(a-.389)+mod(t,88.,.012))
  f*=1.+.026*osc(t,beat)+.017*osc(t,rand(44.,52.))
  envelope=flank(t,rand(.009,.021),life*rand(.2,.393))
  envelope*=1.+.186*osc(t,beat*.983)+mod(t,63.,.136)
  wobble=1.+.159*np.sin(t*rand(84.,112.))
  base_note=osc(t,f)*(.928 if soft else .617)
  notes=base_note+osc(t,2.*f,.86)*.677*wobble+.243*osc(t,3.*f,.221)
  notes+=osc(t,f*4.,.612)*.079+osc(t,f*5.)*.026
  notes+=air(t,1300.,3910.)*.032+air(t,734.,1471.)*.054
  return envelope*notes
 def steps(x,b,rush):
  for j in range(11 if rush else 3):
   length=rand(.022,.063)
   t=span(length)
   env=flank(t,.0024,.016)*np.exp(-t*47.)
   nails=(air(t,973.,6412.)*.431+air(t,628.,1635.)*.22)*env
   pad=(.631*air(t,113.,428.)+.25*osc(t,rand(94.,171.)))*flank(t,.003,.011)*np.exp(-t*63.)
   combine(x,b,pad+nails,rand(.201,.376) if rush else rand(.046,.12))
   b+=rand(.027,.051) if j%2==0 else rand(.073,.106)
  if rush:
   t=span(.349)
   scrape=(air(t,633.,4318.)*.084+air(t,173.,547.)*.113)*flank(t,.021,.252)
   combine(x,.019,scrape)
 for rush in [False,True]:
  for k in range(4):
   x=silence(1.036)
   b=.031+rand(.0,.073)
   n=3 if rush else (2+(k%2))
   steps(x,.006,rush)
   base=rand(395.,571.) if rush else rand(532.,725.)
   for j in range(n):
    life=rand(.095,.147) if rush else rand(.107,.188)
    f=base*rand(.872,1.115)
    call=chirp(life,f,rand(-.22,.219),rand(18.,33.),not rush)
    combine(x,b,call,rand(.67,1.)*(.851 if j>0 else 1.))
    b+=life+rand(.039,.117)
   for j in range(2):
    t=span(.026)
    grain=(air(t,972.,3369.)+.76*osc(t,1032.))*flank(t,.0024,.018)*np.exp(-t*116.)
    combine(x,b+.069*j,grain,.109)
   for offset,gain in [(.011,.163),(.037,.081),(.058,.034)]:
    i=round(offset*SR)
    x[i:]+=x[:-i]*gain
   write(('scurry' if rush else 'cuy')+str(k),x,peak=.57,mean=.087 if rush else .069)

def wool():
 # A muted pad, then fingers of rough fibre flex as the weight releases.
 # Mix in a low scrape from the plaited mat. The high end falls off quickly.
 for k in range(5):
  t=span(.317)
  base=rand(71.,99.)
  load=curve(0.,rand(.009,.015),t)*np.exp(-t*rand(26.,32.))
  bass=.338*air(t,60.,128.)+.234*osc(t,base*(1.+.284*np.exp(-t*27.)))
  brush=air(t,217.,644.)*.231+air(t,558.,1881.)*.067
  x=(bass+brush)*load
  for f in (369.,818.,1298.,1921.):
   rise=rand(.019,.037)
   peak=rand(.029,.067)
   settle=np.exp(-((t-peak)/rise)**2)
   shear=air(t,f,f*1.634)*curve(.0,.02,t)*settle*(1.+mod(t,69.,.44))
   x+=shear*(.021+.028*(1.-f/2400.))
  end=rand(.084,.12)
  fluff=(air(t,491.,1410.)*.036+air(t,1432.,2902.)*.012)
  x+=fluff*np.exp(-((t-end)/.035)**2)*curve(.0,.027,t)
  write('wool'+str(k),x,peak=.595,mean=.078)
def timber():
 # A soft pad on thin poles resting across heavier beams. The short
 # impulse excites the two supports and a higher, irregular plank ring.
 for k in range(5):
  t=span(.385)
  tap=air(t,106,335)*.318+air(t,329,745)*.164
  tap+=air(t,946,3037)*.077+air(t,2572,4079)*.029
  x=tap*curve(.0,.004,t)*np.exp(-t*49.)
  f0=rand(74.,103.)
  frame=.218*osc(t,f0*(1.+.33*np.exp(-39.*t)))+.141*air(t,66,149)
  x+=frame*curve(.0,.007,t)*np.exp(-t*26.)
  for j,(f,amp,loss) in enumerate([(172,.249,22.),(273,.175,29.),(520,.117,31.),(1127,.078,46.),(2278,.036,64.)]):
   onset=rand(.0,.0042)
   ring=osc(t,rand(.872,1.141)*f,rand(.0,pi))
   x+=ring*amp*curve(onset,onset+.004,t)*np.exp(-t*loss)
  thud=air(t,172,471)*.137+air(t,724,2201)*.061
  combine(x,rand(.016,.033),thud*curve(.0,.006,t)*np.exp(-t*51.),rand(.57,.825))
  x+=air(t,1831,5200)*.025*curve(.0,.042,t)*np.exp(-t*22.)
  write('timber'+str(k),x,peak=.713,mean=.104)
def randint(a,b):return int(rng.integers(a,b))
def creature():
 # A puma has a chirp, a higher contact call and a low rumble. Low pitched
 # flutter, onset rasp and a gently decaying shout give each one character.
 for k in range(5):
  t=span([1.52,1.39,1.8,1.98,1.63][k])
  a=[[(0,189),(.074,256),(.194,427),(.41,477),(.841,348),(1.09,201),(1.23,136)],
     [(0,161),(.078,237),(.193,341),(.33,312),(.636,211),(.744,119),(.86,94)],
     [(0,163),(.063,264),(.26,413),(.873,452),(.958,397),(1.2,228),(1.38,112)],
     [(0,104),(.227,87),(.51,128),(.816,141),(1.155,89),(1.512,67)],
     [(0,237),(.139,363),(.43,527),(.69,501),(.922,324),(1.18,142)]][k]
  pitch=contour(t,a)
  light=limit((pitch-149.)/236.)
  gasp=flank(t,.062,.17)*curve(a[-1][0]+.092,a[-1][0]-.16,t)
  v=pitch*(1.+mod(t,24.,.026)+.013*osc(t,5.9)+mod(t,216.,.011))
  pulse=phase(v)
  base=np.sin(pulse)+.562*np.sin(pulse*2.)+.317*np.sin(pulse*3+.342)+.186*np.sin(pulse*4.)+.091*np.sin(pulse*6)
  growl=(1.-light)*(.49+.5*np.cos(.5*pulse))*(.53+.22*mod(t,34.))
  base+=growl*air(t,197,634)*.691
  voiced=base*(.781+.335*light)*(.926+mod(t,18.,.155))
  chest=filter0(voiced,214,1873)
  line=.72*voiced+.53*chest+.249*tone(voiced,852,2.5)+.124*tone(voiced,1972,3.95)
  x=np.tanh(line*.787+air(t,532,3278)*(.127-.061*light))
  cry=x*gasp
  sample=silence(sec(t)+.73)
  combine(sample,.031,cry)
  if k==1:combine(sample,.759,cry*.15)
  write('puma'+str(k),reverb(sample,1.59,.284,.071).mean(axis=1),peak=.821)
 for k in range(5):
  t=span(rand(.771,1.43))
  pitch=rand(118.,184.)*(.993+.168*flank(t,.117,.35)+mod(t,15.,.016)+.036*osc(t,7.1))
  a=phase(pitch)
  source=np.sin(a)+.55*np.sin(2*a)+.346*np.sin(3*a)+.121*np.sin(4*a)
  x=np.tanh(.59*source+.364*tone(source,627.,4.75)+.052*air(t,439,1432))*flank(t,.09,.34)
  x*=.752+mod(t,7.,.215)
  write('llama'+str(k),x,peak=.714)
 for k in range(4):
  t=span(.751)
  noise0=air(t,137,831)+.315*air(t,1032,3176)
  y=air(t,74,186)+.165*air(t,371,1352)
  x=noise0*flank(t,.041,.15)*np.exp(-t*7.9)*.62
  x+=y*curve(.184,.316,t)*curve(.689,.386,t)*.166
  write('breath'+str(k),x,peak=.684)
def shake():
 # Broadband swish, a soft thump from each ear, then wet beads
 # landing on the pavement in small, separated clusters.
 for k in range(3):
  t=span(1.319)
  a=tau*(t*4.24-.681*t*t-.265)
  curve0=curve(.063,.166,t)*curve(.914,.666,t)
  motion=curve0*(.124+.824*np.sin(a-.15)**4)
  fur=air(t,113,453)*.428+air(t,544,1774)*.366+air(t,1741,5921)*.35
  x=(fur*motion+air(t,96,233)*curve0*.184)
  for peak in [.132,.246,.381,.508,.657,.782]:
   q=span(rand(.06,.124))
   p=peak+rand(-.005,.005)
   flop=air(q,138,577)+air(q,769,1706)*.397
   combine(x,p,flop*curve(.0,.006,q)*np.exp(-54.*q),rand(.375,.517))
   for _ in range(48):
    d=rand(.035,.38)
    combine(x,p+d,droplet(rand(.22,.572),rand(1011,4317)),rand(.23,.941)*(1.-d*1.41))
  write('shake'+str(k),x,peak=.641,mean=.109)
def ui():
 for name,length,notes in [
   ('wood',.369,[.0]),('accept',.971,[0.,7]),('back',.73,[3.,-5]),('record',1.84,[.0,7,10,14]),
   ('arrive',2.5,[-12.,.0,3.,7.,12]),('snap',.38,[-5,7]),('travel',1.449,[.0,3,7,10.])]:
  x=silence(length)
  for i,n in enumerate(notes):
   t=span(length)
   f=392.*2.**(n/12.)
   if name in ('wood','snap'):f*=.635
   swift=name in ('wood','back','snap')
   env=curve(.0,.0024,t)*np.exp(-t*(32 if swift else 6.39))
   bell=osc(t,f)+.19*osc(t,2.668*f)+.15*osc(t,4.128*f+.739)
   soft=air(t,352,1952)*.21*np.exp(-45.*t)
   click=(.47*bell+soft+air(t,96,379)*.47*np.exp(-41.*t))*env
   combine(x,i*(.052 if swift else .148),click,.84**i)
  if name=='travel':x+=air(t,148,571)*(.11+.45*t)*np.exp(-t*2.83)*np.sin(pi*t/t[-1])**2
  write(name,reverb(x,1.27,.316,.037),peak=.636)
if __name__=='__main__':
 import sys
 jobs=['paw','creature','bird','ui','wind','fire','rain','river','babble','insects','shake','timber','wool','cuy','hover']
 for k in jobs:
  start(6075+jobs.index(k))
  if len(sys.argv)==1 or k in sys.argv[1:]:globals()[k]()
