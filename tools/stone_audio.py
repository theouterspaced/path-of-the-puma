"""Short synthesized clicks for the two finishing strokes.

A dry, damped contact and the lower modes of the larger stone. Tiny late
collisions are flecks falling on chips from earlier passes.
"""
from acoustic import *
def finish():
 start(292465)
 for i in range(6):
  out=silence(.626)
  t=span(.235)
  part=rand(.854,1.121)
  body=curve(.0,.0017,t)*np.exp(-45.*t)
  contact=curve(.0,.00083,t)*np.exp(-116.*t)
  click=contact*(.37*air(t,1343.,8266.)+.227*air(t,603.,2041.))
  block=body*(.212*air(t,332.,953.)+.088*air(t,1403.,4262.))
  for k,j,d in [(264.,.166,37.),(579.,.245,44.),(987.,.347,57.),(1578.,.251,58.),(2138.,.186,48.),(3160.,.112,77.),(5372.,.086,103.)]:
   block+=j*osc(t,k*part*rand(.964,1.054),rand(0.,tau))*curve(0.,.00117,t)*np.exp(-d*t)
  combine(out,.002,block+click)
  combine(out,rand(.0076,.015),click,.155)
  # Quiet, slightly diffuse return from the other hard surfaces.
  combine(out,rand(.031,.062),filter0(block+click,317.,4355.),rand(.049,.137))
  combine(out,rand(.076,.109),filter0(block+click,233.,3189.),rand(.032,.067))
  for j in range(5):
   t=span(.078)
   chip=(air(t,1347.,4891.)*.588+osc(t,rand(1781.,4324.),rand(.04,3.14))*.453)*np.exp(-t*149.)*curve(0.,.0012,t)
   combine(out,rand(.371,.532),chip,rand(.021,.07))
  write('dress'+str(i),out,mean=.046,peak=.699,level=.62)
if __name__=='__main__':finish()
