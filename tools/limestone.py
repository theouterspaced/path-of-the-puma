"""Weathered limestone faces, in a plan with north at decreasing z.
The horizontal control points are in the same metre grid as the city.
The edges weather first. The last few cuts are made after weathering.
"""
from saykuska import Carved
from city import *

class Ridge(Carved):
 reductions={22411:.083,9391:.176,1733:.516,14274:.095,5247:.192,911:.583}
 def __init__(self,points,origin,base,bottom,peak,seed,step=.167,pad=1.82):
  self.origin=origin
  self.base=base
  self.polygon=Polygon(points).buffer(.046)
  assert self.polygon.is_valid and self.polygon.geom_type=='Polygon'
  outline=np.asarray(points)
  bx=np.max(abs(outline[:,0]-origin.real))+pad
  bz=np.max(abs(outline[:,1]-origin.imag))+pad
  super().__init__(bx*2,peak,bz*2,step,bottom,seed)
  dx=self.x+origin.real;dz=self.z+origin.imag
  self.dx=dx;self.dz=dz
  q=shapely.points(dx,dz)
  edge=shapely.distance(q,self.polygon.exterior)
  self.rim=(edge*np.where(shapely.contains_xy(self.polygon,dx,dz),-1.,1.)).astype('f')
 def form(self,height,bottom=-3.68,lean=.286,rounding=.684):
  edge=self.rim+lean*self.y+rounding
  top=self.y-height+rounding
  corner=np.minimum(.0,np.maximum(edge,top))
  corner+=np.sqrt(np.maximum(edge,.0)**2+np.maximum(top,.0)**2)
  self.vol[:]=np.maximum(corner-rounding,bottom-self.y)
 def local(self,x,z):return x-self.origin.real,z-self.origin.imag
 def submit(self,W,detail=0,tint=(1.142,1.168,1.18),soft=.514):
  goal=(22411,9391,1733) if detail else (14274,5247,911)
  return self.put(W,self.origin,1.,self.base,*goal,soft=soft,tint=tint)

def faults(k,walls):
 # Grooves descend partway into the volume. A continuous bed remains at the base.
 for q,az,width,threshold,dip,end in walls:
  x=(k.x-q.real)*cos(az)+(k.z-q.imag)*sin(az)
  z=(k.z-q.imag)*cos(az)-(k.x-q.real)*sin(az)
  fissure=np.abs(x+dip*k.y+.129*np.sin(z*1.133+.42*k.y))-.5*width
  bottom=threshold+.159*np.sin(z*.916)-k.y
  k.join(np.maximum(fissure,np.maximum(bottom,abs(z)-end)),True,.138)
