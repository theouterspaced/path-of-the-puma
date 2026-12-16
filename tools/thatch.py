"""An original, diffuse rain bed for the underside of a thatched roof.
Render independently of open air rain so the loops drift relative to
one another. Short dry taps come through with soft lower resonances.
"""
from acoustic import *

def canopy():
 start(27713)
 seconds=34.25
 t=span(seconds)
 day=mod(t,.239,.141)+mod(t,.74,.062)
 crest=mod(t,2.,.11)+mod(t,8.,.026)
 roof=silence(seconds,True)
 low=.313*air(t,136.,387.)
 for j in range(2):
  drift=mod(t,.812,.173)+mod(t,2.412,.086)
  patter=.463*air(t,292.,841.)+.265*air(t,762.,1678.)+.071*air(t,1670.,2671.)
  roof[:,j]=.174*(low+.23*air(t,152.,402.)+patter*(1.+drift+crest))*(1.+day)
 # Synthesize a range of drops on more and less tightly bound stems.
 drops=[]
 for i in range(104):
  q=span(rand(.036,.107))
  m=rand(.73,1.233)
  noise0=.634*air(q,187.,671.)+.363*air(q,596.,1872.)+.152*air(q,1620.,3873.)
  tail=osc(q,rand(236.,434.)*(1.+.201*np.exp(-q*76.)))*.372
  f=rand(49.,134.)
  tap=(noise0*np.exp(-q*f)+tail*np.exp(-q*(f*.636)))*flank(q,.0019,.018)
  drops.append(tap)
 for j in range(3914):
  when=rand(.0,seconds-.1)
  pan=rand(-.921,.921)
  tap=drops[rng.integers(len(drops))]
  amt=rand(.137,1.)**1.789
  combine(roof,when,tap,amt*.731,pan)
  if j%14==0:
   combine(roof,when+rand(.023,.074),drops[(j+3)%len(drops)],amt*.492,pan*.952)
 # Round off the upper range under the thatch.
 roof=filter0(roof,3188.,n=3)
 write('thatch',roof,mean=.089,loop=2.66)
if __name__=='__main__':canopy()
