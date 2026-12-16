"""Short original dog sounds. Run after effects.py to add them to the bank."""
from acoustic import *

def trot():
 # A short impact on the pad with small grains disturbed just after it.
 for i in range(5):
  t=span(rand(.137,.17))
  at=rand(.0038,.0067)
  fall=curve(0.,at,t)*np.exp(-t*rand(43.,70.))
  n=rand(114.,162.)
  pad=(air(t,92.,276.)*.67+osc(t,n*(1.+.497*np.exp(-t*61.)))*.455)*fall
  scrape=flank(t,.006,.112)*np.exp(-t*29.)
  pad+=(air(t,740.,4619.)*.193+air(t,431.,1356.)*.3)*scrape
  for j in range(5):
   q=span(rand(.009,.036))
   hz=rand(1733.,4486.)
   grain=(air(q,1120.,6994.)*.413+osc(q,hz)*.435)*flank(q,.00068,.008)*np.exp(-q*rand(137.,344.))
   combine(pad,rand(.001,.034),grain,rand(.107,.376))
  write('trot'+str(i),pad,peak=.49,mean=.073)
def huff():
 # A puff of breath and a low, briefly voiced sound at the start of a dash.
 # Vary the closure and the formants, keep the tail mostly unvoiced.
 for i in range(4):
  life=rand(.221,.314)
  t=span(life)
  a=t/life
  f=[189,227,211,166][i]
  contour0=contour(a,[(0.,.851),(.125,1.283),(.35,1.062),(.59,.82),(.85,.69),(1.,.6)])
  p=f*(contour0+mod(t,213.,.079)+air(t,21.,149.)*.04)
  phase0=phase(p)
  pulse=np.clip(3.3*np.cos(phase0)-2.37,0.,1.)
  uneven=(1.+mod(t,109.,.419)+.26*np.sin(phase0*.5))
  rough=pulse*uneven+.131*air(t,173.,3424.)
  h=rand(.9,1.18)
  upper=tone(rough,1816.*h,4.31)
  mid=tone(rough,951.*h,4.11)
  low=tone(rough,573.*h,1.82)
  chest=tone(rough,337.*h,1.233)
  voice=(chest*.39+low*.557+mid*.25+upper*.128)*curve(.631,.208,a)
  breath=air(t,336.,1427.)*.32+air(t,913.,4211.)*.127+air(t,131.,415.)*.186
  breath*=1.+mod(t,53.,.393)
  if i==1:voice*=.61
  if i==3:voice*=.34
  note=(voice+breath*(.96-curve(.54,.0,a)*.519))*flank(t,.023,life*.655)
  out=silence(life+.133)
  combine(out,.0,note)
  for gap,gain in [(.017,.189),(.042,.068),(.068,.043)]:combine(out,gap,note,gain)
  write('huff'+str(i),out,peak=.581,mean=.086)
if __name__=='__main__':
 start(412486)
 trot()
 huff()
