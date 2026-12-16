"""Simple physical gestures and modal voices for the original score.
Reed pipe, vessel whistle, end-blown flute, stretched membrane, seed rattle.
No external samples or MIDI files.
"""
from acoustic import *
def pipe(f,length,voice="reed",air0=.88,attack=.028,bend=.0,expression=.5):
 # A soft forerunner of breath before the lip tone. Pressure affects tuning
 # at both ends of each note, with more resistance in the lower registers.
 t=span(length+.186)
 release=min(.194,.36*length)
 rate=rand(4.572,5.68)
 accent=rand(.94,1.019)
 pluck=.21 if voice=='vessel' else (1.18 if voice=='pan' else 1.)
 drift=rand(.79,1.)
 attack=min(length*.273,attack+rand(.008,.036))
 body=curve(.012,attack+.028,t)*curve(length+release,length*.907,t)
 airshape=curve(.0,attack*.947,t)*curve(length+.114,length*.821,t)
 pressure=.85+.174*np.exp(-t*4.)+mod(t,6.71,.064)
 pressure+=.038*np.sin(t*rate*tau-.81*accent)*curve(.167,.391,t)
 breath=(.453*air(t,810,3111)+.261*air(t,2554,6474)+.138*air(t,5124,9738))
 v=rate*rand(.994,1.006)
 vibrato=osc(t,v+mod(t,4.,.215),rand(.0,5.73))*curve(.111,.454,t)*.00561
 drift=rand(-.005,.005)+mod(t,12.,.0024)+mod(t,69.,.000621)
 bend_in=bend*np.exp(-t*24.)
 cutoff=curve(length*.931,length+.149,t)
 freq=f*(1.+drift+vibrato+bend_in-(.024*pluck+.021)*np.exp(-t*29.)-(.035 if voice!='pan' else .067)*cutoff)
 freq*=1.+.019*(pressure-.899)+mod(t,216.,.00184)
 fundamental=phase(freq)
 if voice=='vessel':colors=[1.,.061,.047,.006,.0,.0,.0,.0];breathiness=.025
 elif voice=='pan':colors=[1.,.178,.256,.049,.087,.014,.031,.007];breathiness=.113
 elif voice=='bass':colors=[1.,.44,.324,.20,.109,.096,.042,.027];breathiness=.062
 else:colors=[1.,.417,.207,.103,.087,.039,.031,.021];breathiness=.071
 if voice=='reed' and f>540:breathiness=.064
 note=np.zeros_like(t)
 for n,a in enumerate(colors):
  if a==0:continue
  layer=np.sin(fundamental*(n+1)+rand(.0,tau)+.061*mod(t,14.,1.))
  if n>0:
   layer*=pressure**.95*curve(.013,attack+n*.00267,t)*(1.-.37*cutoff)
   layer*=1.+mod(t,7.,.145)
  note+=layer*a
 tube=tone(breath,f,rand(4.1,11.))
 grain=breath+.388*tube+.317*tone(breath,2*f,9.6)
 energy=air0*airshape*(.77+.714*np.exp(-t*15.91)+.405*cutoff)
 wave=.651*note*body*pressure+grain*energy*breathiness*1.249
 return (wave*expression*(343./f)**.25).astype(F)
def skin(root,hardness=.67,depth=.74):
 # Inharmonic modes of a struck membrane.
 t=span(1.42*depth+.26)
 x=np.zeros_like(t)
 frequency=root*(1.+.058*np.exp(-27.*t)+mod(t,26.,.00096))
 for i,(mode,a,decay) in enumerate(((1.,.71,6.42),(1.591,.49,8.15),(2.104,.272,9.32),(2.343,.172,10.1),(2.633,.12,12.4),(2.897,.11,16.1),(3.155,.096,23.),(4.645,.054,27.7))):
  x+=a*(hardness if i>1 else .94)*osc(t,frequency*mode,rand(-.29,.25))*np.exp(-t*decay/depth)
 x+=.31*air(t,163,991)*np.exp(-t*69.)+.143*air(t,1157,4822)*np.exp(-t*93.)*hardness
 return np.tanh(x*.886)*flank(t,.0025,.091)
def seeds(vel):
 t=span(.276)
 source=air(t,3833,10451)
 x=air(t,1355,5371)*.151+source*.36
 for k in range(randint0(63,173)):
  duration=rand(.003,.031);sample=span(duration)
  bead=osc(sample,rand(2773.,7228.))*np.exp(-sample*307.)*rand(.43,.97)
  combine(x,rand(.0,.246),bead)
 return x*flank(t,.054,.154)*(.66+mod(t,32.,.326))*vel
def clack(f):
 t=span(.498)
 x=.53*osc(t,f)*np.exp(-t*46.)+.11*osc(t,f*2.69)*np.exp(-t*77.)
 x+=air(t,533,4657)*.18*np.exp(-t*62.)
 return x*curve(0.,.0013,t)
def drone(freq,duration):
 t=span(duration+.45)
 a=np.zeros_like(t)
 # A diffuse, modern, non-diegetic bed built from slow breath harmonics.
 for n in (1,2,3,4,6):
  layer=np.zeros_like(t)
  for k in range(2):
   f=freq*n*(1.+rand(-.004,.003)+mod(t,1.98,.0015))
   layer+=osc(t,f,rand(0.,tau))*(.531+mod(t,1.138,.31))
  a+=layer/(n**1.32)
 a+=tone(noise(t),freq*1.58,.86)*.114
 return a*flank(t,1.372,1.461)
def randint0(a,b):return int(rng.integers(a,b))
class Score:
 def __init__(self,tempo,beats,tonic,room,depth=1.):
  self.tempo=tempo;self.beat=60./tempo;self.tonic=tonic;self.count=beats
  self.depth=depth
  self.room=room
  duration=(beats+.5)*self.beat+4.9
  self.length=duration
  self.stems=[silence(duration,True) for j in range(3)]
  self.pitches=[0,3,5,7,10]
  # Rubato shared across parts.
  self.rubato=np.arange(-4,beats+8,4)
  self.delay=np.r_[0.,0.,rng.uniform(-.045,.075,len(self.rubato)-2)]
 def clock(self,t):
  return float(t)*self.beat+.52+np.interp(t,self.rubato,self.delay)
 def pitch(self,n):
  oct0,i=divmod(n,5)
  return self.tonic*2**(oct0+self.pitches[i]/12.)
 def pulse(self,t,amp=.31,high=False):
  f=(124. if high else 71.)*rand(.963,1.032)*self.depth
  m=skin(f,rand(.523,.737) if high else rand(.36,.74),.372 if high else .813)
  combine(self.stems[2],self.clock(t)+rand(-.022,.027),m,amp*rand(.91,1.08),rand(.194,.358) if high else rand(-.24,-.14))
 def shaker(self,t,amp=.08):
  combine(self.stems[2],self.clock(t)-.073+rand(-.012,.015),seeds(1.),amp*rand(.88,1.15),rand(-.732,-.49))
 def knock(self,t,amp=.142,hi=1.):
  combine(self.stems[2],self.clock(t)+rand(-.023,.021),clack(rand(363,429)*hi),amp,rand(.524,.721))
 def chord(self,t,n,length,amp=.249,pan=.0):
  wave=drone(self.pitch(n),length*self.beat)
  combine(self.stems[1],self.clock(t),wave,amp,pan)
 def phrase(self,t,notes,voice='reed',base=0,pan=-.183,amp=.358,hold=.91,shake=.0):
  # Notes are counted in the local five-degree scale. A negative octave
  # uses negative indices, rests use None. The final field is expression.
  prev=None
  if isinstance(notes,str):
   seq=[]
   for note in notes.split():
    values=note.split('/')
    seq.append((None if values[0]=='_' else int(values[0]),float(values[1]) if len(values)>1 else 1.,float(values[2]) if len(values)>2 else 1.))
   notes=seq
  for j,item in enumerate(notes):
   n,size,*k=item
   if n is not None:
    a=n+base
    pitch=self.pitch(a)
    level=k[0] if k else rand(.86,1.08)
    fall=clamp(self.pitch(prev)/pitch-1.,-.16,.16) if prev is not None else -.045
    inst=voice
    offset=pan
    if voice=='pair':
     inst='pan'
     offset=(-.45 if j%2 else .446)+pan*.3
    stretch=hold*rand(.956,1.044)
    if size<.76:stretch*=.86
    if j==0:level*=1.031
    start=self.clock(t)+rand(-.024,.028)
    duration=max(.105,(self.clock(size+t)-self.clock(t))*stretch)
    timbre=rand(.79,1.14)
    sound=pipe(pitch,duration,inst,timbre,.029 if size<=1.3 else .078,fall*.348,level)
    combine(self.stems[0],start,sound,amp,offset)
    # A fainter player on longer panpipe notes.
    if voice=='pair' and size>1. and rand()<.562:
     echo=pipe(pitch*.997,duration*.93,'pan',rand(.77,1.089),.021,fall*.246,level)
     combine(self.stems[0],start+rand(.025,.093),echo,amp*.287,-offset)
    prev=a
   else:prev=None
   t+=size
  return t
 def mix(self,name):
  room=self.room
  melody=reverb(self.stems[0],room,.43,.091)
  harmony=reverb(self.stems[1],room*1.36,.571,.121)
  percussion=reverb(self.stems[2],room*.713,.286,.068)
  raw=melody+harmony+percussion
  for offset,amt in [(.318,.066),(.762,.036),(.937,.029)]:
   combine(raw,offset,filter0(melody[:,::-1],264,2832),amt)
  y=filter0(raw,43,12341)
  t=span(self.length)
  y*=flank(t,.451,3.12)[:,None]
  return write(name,y,peak=.864,mean=.117,keep=True,level=.567)
def clamp(a,b,c):return max(b,min(c,a))
