"""Single laps, synthesized without samples. Contact, rising liquid,
tiny collapsing bubbles and the softer closing of the mouth."""
from acoustic import *

def lap():
 start(63585)
 for i in range(6):
  length=rand(.202,.259)
  t=span(length)
  peak=rand(.048,.067)
  suck=contour(t,[(0.,0.),(.009,.04),(.024,.12),(peak,.74),(peak+.018,1.),(peak+.044,.38),(.148,.015),(.18,0.)])
  thin=rand(.96,1.117)
  roll=air(t,517,2806)*.178+air(t,119.,446.)*.286+air(t,2367.,6403.)*.099
  out=roll*(1.+mod(t,86.,.481))*suck
  def bubble(delay):
   tail=rand(.0082,.0241)
   z=span(tail)
   freq=rand(674,3010)*thin
   u=z/tail
   wave=osc(z,freq*(.798+u*.61+u*u*.055),rand(0.,tau))
   piece=(wave+.207*air(z,641.,4817.))*flank(z,.0012,tail*.54)*np.exp(-u*3.4)
   combine(out,delay,piece,rand(.238,.778))
  for j in range(3):bubble(rand(.002,.021))
  for j in range(12):bubble(rand(peak-.013,peak+.081))
  head=span(.117)
  band=rand(389.,673.)
  lively=air(head,133.,1418.)
  low=tone(lively,band,4.3)
  close=flank(head,.012,.082)*(low*.28+air(head,85.,332.)*.22+air(head,1903.,3708.)*.098)
  combine(out,peak+.043,close,rand(.466,.852))
  out*=flank(t,.002,.049)
  write('lap'+str(i),out,peak=.524,mean=.062)
if __name__=='__main__':lap()
