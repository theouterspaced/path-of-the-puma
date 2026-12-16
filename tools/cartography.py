"""Draw the field map from the compiled level. Colour is symbolic. Distances
are in ground metres, north is up. Type and route pins live in the game UI."""
from city import *
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
from scipy.ndimage import gaussian_filter
import contourpy, io
SIZE=4096
S=SIZE/(RANGE*2)
DS=S*2
def pix(p,off=0):
 x,z=p
 return (round((x+RANGE)*DS+off),round((z+RANGE)*DS+off))
def pts(line,off=0):
 return [pix(p,off) for p in line]
def ink(draw,p,width,fill,off=0):
 if len(p)<2:return
 draw.line(pts(p,off),fill=fill,width=max(1,int(round(width*DS))),joint='curve')
def paint(draw,p,fill,outline=None,width=1,off=0):
 draw.polygon(pts(p,off),fill,outline,width=width)
def roundo(draw,p,rad,fill,outline=None,width=1,off=0):
 x,z=pix(p,off)
 a=round(rad*DS)
 draw.ellipse((x-a,z-a,x+a,z+a),fill,outline,width=width)
def noise_field(r,n,width=SIZE):
 return np.asarray(Image.fromarray(r.normal(0.,1.,(n,n)).astype('f')).resize((width,width),Image.Resampling.BICUBIC))
def base_color():
 h=np.load('cache/final-height.npy')
 a=gaussian_filter(h,1.83)
 dz,dx=np.gradient(a)
 f=dx*.939+dz*.776
 shade=(.854+f)/np.sqrt(1.+(dx*dx+dz*dz)*2.138)
 difference=h-gaussian_filter(h,8.81)
 shade=(shade-.854)*.45+np.clip(difference*.043,-.25,.25)
 print('relief',float(np.percentile(shade,.1)),float(np.percentile(shade,99.9)),flush=True)
 field=gaussian_filter(np.load('cache/final-field.npy'),4.56)
 slope=ss(.018,.49,np.hypot(dx,dz))
 raw=(np.clip(a,-50.,214.)+31.)/273.
 c=np.full((len(a),len(a),3),0,'f')
 colors=[(180,168,113),(204,182,126),(202,174,114),(176,156,107),(151,143,99),(126,129,97),(135,131,96),(161,140,94)]
 for i in range(3):
  c[:,:,i]=np.interp(raw,np.linspace(0,1,len(colors)),[row[i] for row in colors])
  c[:,:,i]+=18-11*slope
  c[:,:,i]+=shade*[84,101,107][i]+field*[-18,0.,-8][i]
 c=np.clip(c,24,249).astype('u1')
 img=Image.fromarray(c).resize((SIZE*2,)*2,Image.Resampling.BICUBIC)
 return img,a
def build(outpath='game/data/atlas.art'):
 D=json.load(open('cache/cartography.json'))
 img,h=base_color()
 r.seed(70701)
 d=ImageDraw.Draw(img,'RGBA')
 for pg,k in D['hills']:
  paint(d,pg,[(155,114,65,111),(92,127,76,183),(163,145,69,175),(162,99,62,164),(217,196,121,137)][k],(94,80,57,115),width=2)
  a,b,c,d0=map(pt,pg)
  if abs(c-b)>abs(b-a):a,b,c,d0=b,c,d0,a
  for step in range(1,int(abs(b-a)/2.06)):
   v=step*2.06/abs(b-a)
   ink(d,[xz(mix(a,b,v)),xz(mix(d0,c,v))],.35,(81,62,41,54))
 # Contours in warm ink, strong every fifty metres. Smooth the terrace edges.
 graph=contourpy.contour_generator(x=np.arange(NE)-RANGE,y=np.arange(NE)-RANGE,z=gaussian_filter(h,2.5),name='serial')
 for y in range(-70,281,10):
  for line in graph.lines(y):
   if len(line)>12:ink(d,line,.684 if y%50==0 else .411,(69,55,40,85 if y%50==0 else 64))
 for kind,v in D['areas']:
  if kind=='bench':
   ink(d,v,1.4,(237,210,145,130),-1)
   ink(d,v,.73,(91,78,40,131),1)
  elif kind=='outcrop':paint(d,v,(107,96,73,166),(84,73,54,192),width=3)
  elif kind=='pool':paint(d,v,(58,126,133,255),(63,86,75,232),width=4)
  elif kind=='worksite':paint(d,v,(227,192,127,137))
 for p in [PLAZA,INTI,RIMAQ,LIMAQ_SMALL]:
  paint(d,p,(247,219,158,192),(158,119,79,201),3)
 for v in BLOCKS.values():paint(d,v,(212,173,115,101))
 for l in D['lanes']:ink(d,l,1.82,(250,214,151,169))
 import qarmenqa,outroads,suchuna,calca
 for g in [True,False]:
  for name,w,k,line in suchuna.paths()+calca.paths()+qarmenqa.FREE+outroads.continuations():
   width=(.92+(.57 if k>=2 else .368))*w
   if g:ink(d,line,width,(117,81,52,166 if k else 112))
   else:
    ink(d,line,width-1.51,(252,224,169,239 if k>=1 else 197))
    if name in ('Kuntisuyu','Antisuyu','Collasuyu'):ink(d,line,1.26,(190,105,57,163))
 ink(d,qarmenqa.ITINERARY+outroads.RIDGETOP[1:],1.26,(190,105,57,163))
 for path in RIVERS:
  for off,more,color in [(0,4.91,(66,74,55,96)),(0,3.018,(62,76,69,210)),(0,1.797,(144,190,175,255)),(0,-.14,(36,106,113,255)),(-1,-3.6,(165,215,180,135))]:
   for a,b in zip(path,path[1:]):
    ink(d,[a[:2],b[:2]],max(.53,.5*(a[3]+b[3])+more),color,off)
 for path,bridges in zip(RIVERS,BRIDGES):
  for z,width,typ in bridges:
   p,_,w,u=river_at(path,z)
   paint(d,[xz(q) for q in plane(p,u,width+1.1,w+5.31)],(250,210,142,254),(90,56,41,248),3)
   for j in range(-2,3):
    q=p+u*j*(width+1.)/6.
    if typ:ink(d,[xz(q-u*1j*(w+3)*.5),xz(q+u*1j*(w+3)*.5)],.36,(114,63,43,179))
 for k,v in D['areas']:
  if k=='stairs' or k=='platform':
   paint(d,v,(159,125,82,227),(83,57,37,193),width=2)
   if k=='stairs' and len(v)==4:
    a,b,c,q=map(pt,v)
    for step in range(1,int(abs(b-c))):
     t=step/abs(b-c)
     ink(d,[xz(mix(a,q,t)),xz(mix(b,c,t))],.45,(247,206,147,216))
  if k=='temple':paint(d,v,(252,218,127,209),(157,95,24,188),6)
  if k=='round':roundo(d,*v,(134,66,44,239),(79,50,32,255),4)
  if k=='ring':roundo(d,*v,None,(72,57,37,231),5)
 for a,b,w in D['walls']:
  ink(d,[a,b],max(.6,w)+.33,(68,46,34,192),1)
  ink(d,[a,b],max(.56,w-.076),(123,82,56,245))
 for a,b,c,q,k in D['houses']:
  a,b,c,q=map(pt,[a,b,c,q])
  t=rnd(.0,1.)
  boundary=(77,43,29,248)
  main=(int(143+40*t),int(72+38*t),int(39+24*t),255)
  light=(int(199+13*t),int(111+31*t),int(68+16*t),255)
  shade=(int(121+22*t),int(62+24*t),int(33+12*t),255)
  if k>1:light=(216,126,61,252);shade=(122,56,32,255)
  x=[xz(p) for p in [a,b,c,q]]
  paint(d,x,(62,47,31,108),off=round(DS*1.87))
  paint(d,x,main,boundary,3)
  m=(a+q)*.5+U(b-a)*min(abs(b-a)*.28,abs(a-q)*.37)
  l=(b+c)*.5-U(b-a)*min(abs(b-a)*.28,abs(a-q)*.37)
  points=[a,b,l,m] if (a-q).real+(a-q).imag<0 else [q,c,l,m]
  other=[q,c,l,m] if points[0]==a else [a,b,l,m]
  paint(d,[xz(p) for p in points],light)
  paint(d,[xz(p) for p in other],shade)
  ink(d,[xz(m),xz(l)],.48,(254,211,120,207))
  paint(d,x,None,boundary,3)
 del d
 img=img.resize((SIZE,SIZE),Image.Resampling.LANCZOS)
 # A layered linen texture. No text is baked into the terrain.
 rng=np.random.default_rng(431)
 n=2.53*noise_field(rng,73)+1.92*noise_field(rng,398)+2.19*noise_field(rng,1700)+rng.normal(0.,5.67,(SIZE,SIZE)).astype('f')
 yy,xx=np.ogrid[:SIZE,:SIZE]
 n+=np.sin(xx*2.33+yy*.067)*1.71+np.sin(yy*2.69-xx*.112)*1.72
 c=np.asarray(img).astype('f')
 c=np.clip(c+n[:,:,None],2.,255.)
 img=Image.fromarray(c.astype('u1'))
 tmp=Path('cache/atlas-part.webp')
 img.save(tmp,format='WEBP',quality=94,method=4)
 tmp.replace(outpath)
 img.resize((1200,1200),Image.Resampling.LANCZOS).save('cache/map.jpg',quality=91)
 print(outpath,Path(outpath).stat().st_size,'bytes')
if __name__=='__main__':build()
