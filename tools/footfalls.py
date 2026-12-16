"""Quiet stride samples for passing walkers and caravans.
A sandal flexes under the toes just after the heel has taken weight.
A camelid lands on a padded pair of toes. Keep the impacts close
together on one foot. The animation supplies the timing between feet.
"""
from acoustic import *
def contact(material,index):
 board=material=='plank'
 rock=material=='pave'
 dust=material=='dust'
 hard=board or rock
 for kind in ['sandal','sole','pad']:
  shod=kind=='sandal'
  padded=kind=='pad'
  out=silence(.267+(.052 if board else .0))
  tempo=rand(.88,1.136)
  mass=rand(.86,1.134)
  for second in range(2):
   # Shoe heel → forefoot, or either half of a soft, cloven pad.
   delay=(.004 if not second else rand(.045,.077)/tempo) if not padded else (.003 if not second else rand(.006,.017))
   gain=1. if not second else rand(.48,.87)
   t=span(.163)
   f=(rand(99.,139.) if padded else rand(135.,178.))/mass
   ring=osc(t,f*(1.+.34*np.exp(-t*76.)),rand(0.,.72))
   body=(air(t,67.,246.)*.68+.592*ring)*curve(.0,rand(.0034,.0076),t)*np.exp(-t*rand(37.,51.))
   click=air(t,386.,1718. if hard else 1318.)*.72+air(t,1763.,5264. if hard else 3652.)*.46
   if not shod:click*=.485 if padded else .59
   if board or rock:click*=1.317 if shod else .983
   smooth=.0019 if hard and shod else (.0051 if not padded else .0086)
   touch=body+click*flank(t,smooth,.03)*np.exp(-t*rand(79.,153.))
   if hard:
    # Short, damped modes in the contact surface, with variation
    # between timbers. Keep the first arrival on the moving foot.
    for h,a in ([(153.2,.527),(419.1,.436),(681.,.25),(1287.,.182)] if board else [(473.1,.193),(1042.,.227),(2640.,.092)]):
     tone0=osc(t,h*rand(.936,1.093),rand(-.32,.32))
     shape=flank(t,.0023,.054)*np.exp(-t*((24.4 if board else 50.1)+h*.016))
     touch+=a*tone0*shape*(1. if shod else .757)
   if padded:
    scuff=(air(t,285.,1262.)*.274+air(t,928.,3437.)*.134)*flank(t,.015,.071)*np.exp(-t*27.)
    touch+=scuff
   combine(out,delay,touch,gain)
  # Sliding and crunch through the final load, with sand and larger
  # grains sounding at slightly different intervals.
  t=span(rand(.094,.157)/tempo)
  band=air(t,380.,1604.)*.417+air(t,1033.,4740.)*.317
  if dust:band+=air(t,3420.,7120.)*.117
  lift=(.39 if hard else 1.)*(.814 if not shod else 1.)
  slide=.354*lift*band*(1.+mod(t,172.,.685))*flank(t,.024,.087)
  combine(out,rand(.017,.036),slide)
  for k in range((4 if shod else 2) if hard else (18 if dust else 11)):
   at=rand(.005,.128)
   x=span(rand(.006,.014))
   centre=rand(1408.,4417.) if dust else rand(851.,3716.)
   v=air(x,710.,7120.)*.67+osc(x,centre)*.328
   grain=v*flank(x,.00053,.0041)*np.exp(-x*rand(194.,447.))
   combine(out,at,grain,rand(.046,.304)*(.69 if dust else 1.)*curve(.15,.04,at))
  write(kind+'_'+material+str(index),out,peak=.535,mean=.067 if hard else .061)
if __name__=='__main__':
 start(314195)
 for surface in ['soil','dust','pave','plank']:
  for i in range(4):contact(surface,i)
