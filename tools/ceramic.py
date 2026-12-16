"""Original fired slip patterns for the urpu. A central stem of alternating
leaves and steps, narrow lines and shell marks follow documented motifs."""
def paint():
 from PIL import Image, ImageDraw
 import numpy as np
 from scipy.ndimage import gaussian_filter,map_coordinates
 import math
 W=1024
 # repeat around the belly twice. Height maps straight onto a 0.92 m vessel.
 c=['#b85a32','#301c18','#ebbf83','#7c2d1c','#df8b44','#51281e','#edce92']
 im=Image.new('RGB',(W,W),c[0]);g=ImageDraw.Draw(im)
 def rect(a,b,d,e,j):g.rectangle((a,b,d,e),fill=c[j])
 def line(x,y,x1,y1,w,j):g.line((x,y,x1,y1),c[j],width=w)
 def bar(y,l,j):rect(0,y,W,y+l,j)
 def loop(x,y,u,v,j):
  g.ellipse((x-u,y-v,x+u,y+v),fill=c[j])
 for low,high in [(6,34),(46,78),(96,126),(139,163),(177,209),(224,248),(267,317),(723,765)]:
  bar(low-5,high-low+10,1)
  bar(low,high-low,4)
  for x in range(0,1024,32):
   if low in (6,96,177,267,723):
    g.polygon([(x,low),(x+16,high),(x+32,low)],c[1])
    g.polygon([(x,high),(x+8,high-(high-low)*.5),(x+16,high)],c[2])
   else:
    line(x,low,x,high-7,5,1)
    line(x,high-7,x+15,high-7,6,1)
    line(x+15,high-7,x+15,low,6,1)
    loop(x+23,(low+high)*.5,3,3,6)
 for dx in (0,512):
  for a,b,j in [(0,511,1),(5,506,0),(21,490,6),(74,437,1),(82,429,4),(92,419,3),(103,407,1),(107,402,2)]:
   rect(a+dx,330,b+dx,708,j)
  for i in range(7):
   for x in (dx+47,dx+463):
    y=356+54*i
    g.polygon([(x-23,y),(x,y+24),(x+23,y),(x,y-24)],c[3])
    loop(x,y,12,12,1)
    loop(x,y,6,6,2)
  x=dx+256
  line(x,342,x,698,7,1)
  for i in range(5):
   for sign in (-1,1):
    y=405+i*69
    a=x+124*sign
    line(x,y,a,y-53,5,5)
    for j in range(3):
     t=.29+j*.263
     b=x+(a-x)*t
     h=y-t*53
     g.polygon([(b,h),(b+12*sign,h-26),(b+29*sign,h-29),(b+23*sign,h-21)],c[1])
     g.polygon([(b,h),(b+24*sign,h+1),(b+36*sign,h+9),(b+14*sign,h+11)],c[3 if j else 1])
    loop(a,y-53,8,8,1)
    loop(a,y-53,3,3,0)
  for e in (330,707):
   line(dx,e,dx+512,e,6,1)
 for i in (771,776,785):bar(i,3,1)
 arr=np.float32(im)/255.
 rng=np.random.default_rng(4301)
 yy,xx=np.mgrid[:W,:W].astype('f')
 def noise(s):
  a=gaussian_filter(rng.standard_normal((W,W),dtype='f'),s,mode='wrap')
  return a/a.std()
 # Irregularities in the slip and faint streaks from burnishing by hand
 coords=(yy+noise(26)*1.44+noise(6)*.49,xx+noise(37)*1.07+noise(4)*.43)
 arr=np.stack([map_coordinates(arr[...,j],coords,order=1,mode='grid-wrap') for j in range(3)],2)
 val=noise(.73)*.028+noise(3)*.021+noise(51)*.044+.017*noise((1.,22.))
 base=np.clip(arr*(1+val[...,None]),.0,1.)
 dy,dx=np.gradient(val*2.15)
 return base,np.dstack([-dx,-dy,np.ones_like(dx)])
