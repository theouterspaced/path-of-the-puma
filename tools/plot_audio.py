"""Short original cues for the cooperative task at Qolqanpata.

Garcilaso V.2 names a recurring refrain. Only the shared pulse and
the two open/closed vowel colours inform these wordless calls.
No historical tune, tuning or pronunciation is implied.
"""
from acoustic import *

def earth():
 for k in range(5):
  t=span(.53)
  size=rand(.91,1.11)
  initial=curve(0.,.0042,t)
  thump=(.35*air(t,78,247)+.638*osc(t,size*(105.+89.*np.exp(-t*32.)),.429))*np.exp(-t*18.)*initial
  tap=air(t,312.,1868.)*.375+air(t,1318.,4182.)*.091
  grain=air(t,145.,705.)*.24+air(t,773.,2925.)*.138+air(t,2421.,7942.)*.031
  graze=grain*curve(.0,.021,t)*np.exp(-t*11.3)*(1.+mod(t,76,.64))
  wood=sum(osc(t,size*f,rand(-pi,pi))*np.exp(-t*decay)*weight for f,decay,weight in [
    (213.,32.,.226),(479.,47.,.209),(961.,57.,.061),(1537.,95.,.041)])
  impulse=(wood+.68*tap*np.exp(-t*47.))*initial
  final=thump+impulse+graze
  combine(final,.041,thump,.24)
  combine(final,.094,impulse,.16)
  for i in range(12):
   q=span(rand(.025,.071))
   bit=(air(q,483.,1673.)*.39+air(q,1923.,7657.)*.185)*curve(.0,.0009,q)*np.exp(-q*134.)
   combine(final,rand(.043,.201),bit,rand(.036,.294))
  write('dig'+str(k),final,mean=.061,peak=.598)
 for k in range(4):
  t=span(.883)
  lift=curve(.0,.193,t)*curve(.495,.26,t)*(.82+mod(t,47,.394))
  sound=(air(t,107.,386.)*.178+air(t,627.,1356.)*.091+air(t,1830.,5591.)*.037)*lift
  for i in range(31):
   q=span(rand(.031,.077))
   length=rand(.0,1.)
   if i<9:
    seed=air(q,316.,1380.)+.417*osc(q,rand(838.,1210.))
    at=rand(.141,.332)
    amp=.15
   else:
    seed=air(q,1351.,5152.)+.316*air(q,735.,1647.)
    at=rand(.287,.681)
    amp=.074
   combine(sound,at,seed*curve(0.,.001,q)*np.exp(-q*rand(63.,194.)),rand(.47,1.36)*amp)
  q=span(.303)
  fall=air(q,84.,314.)*.595+air(q,599.,1904.)*.261+osc(q,91.)*.136
  combine(sound,rand(.405,.5),fall*curve(.0,.016,q)*np.exp(-q*23.61))
  write('sod'+str(k),sound,mean=.055,peak=.56)

def sing(hz,close,span0,high):
 # Time-varying glottal pulse and a bank of moving resonances.
 # Add breath to the attack and a tiny instability to each singer.
 t=span(span0)
 x=t/span0
 size=rand(.983,1.022)
 wobble=rand(4.56,5.8)
 glide=contour(x,[(0,.868),(.116,1.018),(.27,1.),(.418,.998),(.564,close*1.012),(.837,close),(1.,close*.931)])
 pitch=hz*size*glide*(1.+mod(t,14.,.009)+mod(t,94.,.006)+.007*osc(t,wobble,rand(-pi,pi)))
 p=phase(pitch)
 # Three moving formants and a much weaker upper cluster.
 throat=rand(.934,1.046)*(1.096 if high else 1.)
 shape=curve(.174,.43,x)
 tail=curve(.471,.61,x)
 f1=throat*(731.-302.*shape-134.*tail)
 f2=throat*(1290.+563.*shape+323.*tail)
 f3=throat*(2610.+327.*shape+194.*tail)
 open0=rand(.39,.57)
 voice=np.zeros_like(x)
 for i in range(1,45 if not high else 24):
  f=pitch*i
  # A natural notch in the spectrum of each pulse.
  envelope=abs(np.sinc(i*open0*.477))*.76+.24
  formants=.026+1.51/(1.+((f-f1)*.0092)**2)+.934/(1.+((f-f2)*.0074)**2)+.617/(1.+((f-f3)*.0047)**2)+.312/(1.+((f-3581.)*.0036)**2)
  voice+=np.sin(i*p+np.sin(p*.17)*.019)*(envelope*formants/i**.694)
 a=contour(x,[(.0,.0),(.079,.932),(.194,1.),(.371,.816),(.452,.186),(.529,.676),(.67,.853),(.84,.478),(1.,.0)])
 breath=air(t,407.,1787.)*.061+air(t,1766.,4261.)*.034
 breath*=curve(.0,.06,x)*curve(.26,.071,x)+a*.367
 return norm(filter0(voice*flank(t,.085,.146)*a*(1.+mod(t,18.,.049))+breath,79.,4586.))

def chorus():
 # Change tessitura and length on every call. Different singers lead.
 for k,notes in enumerate([(4,0),(2,0),(3,4),(0,-1),(3,2)]):
  out=silence(1.953)
  degree=[0,3,5,7,10]
  def value(i):return 129.775*2**(degree[i%5]/12+i//5)
  for j in range(7):
   high=j in (3,4,5,6)
   f=value(notes[0])*(2 if high else 1)
   amount=.76 if (high and k%2==0) or (not high and k%2) else .416
   duration=rand(.87,1.13)*(1.151 if k<2 else .973)
   tune=sing(f,value(notes[1])/value(notes[0]),duration,high)
   combine(out,rand(.007,.157),tune,amount*rand(.54,1.))
  out=filter0(out,124.,3477.)
  area=reverb(out,.924,.31,.063).mean(axis=1)
  write('row'+str(k),area,mean=.081,peak=.633,level=.57)
if __name__=='__main__':
 start(404432)
 earth()
 start(229863)
 chorus()
