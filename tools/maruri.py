"""Recesses and thin mineral finishes for the early capital.

The repeating rhythm inside the Hatuncancha is documented in Beltrán-
Caballero (2013), ch. 3, p. 150. See also Trever (2005), pp. 15, 27 and
Huarcaya & Cornejo (2026) on comparable courtyard forms. The precise
sequences, dimensions and colour assignments are interpretations.
"""
from meshpack import *
from chambers import Cut

# Keep the entire row on the same two beds of the fitted wall. The
# course heights derive from the six-course ashlar panel in dressing.
SILL=(1.-.575)*3.15
HEAD=(1.-.244)*3.15
PLAIN,CHALK,RED,EARTH=range(4)
ROUND=5

def scheme(room):
 # Use groups of four, the usual number of halls in a court. Vary
 # the colour without rerolling the settlement or the furniture.
 index=round(-32.-room)
 if index in (0,1,2,3):return RED
 if index==150:return CHALK
 if index==178:return EARTH
 if index==377:return PLAIN
 return (PLAIN,CHALK,PLAIN,EARTH,PLAIN,RED,CHALK,PLAIN)[(index//4*7+index//28)%8]

def profiles(style,side,width,depth,height,adobe,thickness,room,openings,finish_code=None):
 if style=='shrine' and finish_code is not None:style='royal'
 if style not in ['court','long','royal']:return None
 grand=style!='court'
 span=depth if side%2 else width
 field=(span*.5-thickness)
 row=[]
 paint=scheme(room) if not adobe else PLAIN

 def add(x,base,top):
  assert top>1.96 and height>top+.21
  depth=min(.436*thickness,.256 if not grand else .344)
  row.append(Cut(x,SILL,top,base,base*.762,depth,'alcove'))
 if finish_code is not None:paint=finish_code
 if side==2 or (side%2 and grand):
  reach=field*2.
  spread=1.63 if style=='royal' else (1.929 if grand else 1.87)
  count=max(1,round(reach/spread))
  size=min(.694 if grand else .581,reach/count*.49)
  for i in range(count):
   add((i-(count-1)*.5)*reach/count,size,HEAD)
 elif side==0 and grand:
  # Preserve a generous band of stone next to the sloping reveals.
  spans=[]
  start=-field
  for x,w,rise in openings:
   spans.append((start,x-w*.5))
   start=x+w*.5
  spans.append((start,field))
  for left,right in spans:
   steps=floor((right-left-.62)/1.771)
   if steps<1:continue
   for j in range(steps):
    add((left+right)*.5+(j-(steps-1)*.5)*(right-left-.72)/steps,.574,min(HEAD,rise-.128))
 return (row,[],paint)

def wash(finish,tint,mat,h,height):
 # All finishes still take light from the calculated solid angles of
 # the doors. Mark the pigment in the otherwise unused alpha channel.
 scale=.701+.201*min(1.,h*.75)-.143*max(.0,h-height+.812)
 if mat==CLAY:
  return (*color((.828,.879,.972),scale),.687)
 tint=color(tint,scale*(.871 if finish==PLAIN else 1.))
 return (*tint,(1.,.784,.847,.924)[finish])

def gable(M,points,fabric,axis,tint,room,floor,top,rise):
 # Continue the masonry courses through the base of the gable.
 # The top disappears into the shade cast by the thatch.
 sx,sy=TEX_SCALE[fabric]
 uv=[(dot(complex(x,z),-1j*axis)/sx,-(y-floor)/sy) for x,y,z in points]
 paint=scheme(room) if fabric!=CLAY else PLAIN
 c=wash(paint,tint,fabric,top,top)
 colours=[(*color(c,max(.34,1.-.65*(y-floor-top)/rise)),c[3]) for x,y,z in points]
 M.face(points,fabric,c,uv,v(-axis),cs=colours,t=room)

def angle_panel(M,L,j,count,p,n,bottom,radius,height,th,tint,inside):
 # The polygon is tilted on both faces. Each recess is cut into a
 # single facet, wholly below the upper band or the inner gallery.
 if inside:
  if j%2!=1:return False
  hole=Cut(0.,1.216,2.493,.91,.664,.318,'alcove')
 else:
  if j%3!=2:return False
  hole=Cut(0.,height*.51,height*.51+1.561,1.012,.757,.333,'alcove')
 k=cos(pi/count);s=sin(pi/count)
 center=p+n*radius*k
 low=(radius-th*int(inside))*s
 high=low-height*.057*s
 layout=([hole],[hole],ROUND,(j,radius,2.*s))
 from chambers import panel
 return panel(M,L,layout,center,-1j*n,bottom,height,th*k,.057*k,-low,low,-high,high,.0,height,-1 if inside else 1,ASHLAR,tint,.0)
