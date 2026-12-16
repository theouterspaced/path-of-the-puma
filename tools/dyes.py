"""Original woven borders drawn on a stepped lattice, by garment.
Channels encode how much of the cloth takes each of three additional
dyes. The shader supplies the yarn colours. Based on Phipps 2004, pp.
18–21 and the dimensions of The Met 1982.365, a slightly later example.
No motif here is assigned a lexical or kinship meaning."""
from actor_mesh import *
N=512
SIZE=N*2
# Y starts at the garment's lower edge, X wraps around the body.
u=(np.arange(SIZE,dtype='f')[None,:]+.5)/SIZE
v=u.T
dx=np.abs(u-.5)
side=np.abs(dx-.25)
def odds(k):
 return np.floor(k).astype('i')%2==0
def alt(k,a,b):
 return np.where(odds(k),a,b)
def sym(k):
 return np.abs(k%1.-.5)*2
def ribbon(lo,hi,color):
 ink[:]=np.where((v>=lo)&(v<hi),color,ink)
def band(h,r,w):
 ribbon(h-r,h+r,w)
def step(x,y,count,levels,s):
 # Signed steps of equal count in each direction.
 a=np.floor(sym(x*count)*levels)
 b=np.floor(abs(y)*levels)
 return (a+b<s*levels)
def braid(h,r,count,dark=1,red=2,straw=3,reflect=0):
 t=(v-h)/r
 y=np.floor(abs(t)*14.)/14.
 x=u+(.5/count if reflect else .0)
 band(h,r,red)
 between=step(x,t,count,9,1.059)
 within=step(x,t,count,9,.717)
 inner=step(x,t,count,9,.378)
 eye=step(x,t,count,9,.209)
 ink[between&((y<.94)|(y>1.012))]=straw
 ink[within]=dark
 ink[inner]=red
 ink[eye]=straw
 # Alternating opposed chevrons in negative space.
 for k,col in [(1.81,straw),(1.92,dark)]:ink[(y<.877)&(sym(x*count)+y>k)]=col
def tapes(h,f,repeat=28,reverse=False):
 # A small repeating meander on contrasting fields.
 x=repeat*u
 t=(v-h)/f
 if reverse:t=-t
 y=(t+1.)*6.
 a=abs((np.floor(x*16.))%16.-7.5)
 s=np.floor(y)
 inside=(abs(t)<1.)
 red=alt(x,1,2)
 color=alt(x,2,1)
 diag=2.+np.floor(a*.5)*2.
 flag=np.where(s<diag,color,red)
 ink[:]=np.where(inside,np.where((s==diag)|(s==diag+1),3,flag),ink)
def edging(fraction,repeat=135):
 color=alt(u*repeat,2,1)
 ribbon(.0,fraction,np.where(odds(u*repeat*2),color,3))
 ribbon(fraction,fraction+.004,1)
def countband(h,b,amount):
 for i in range(amount):
  k=i//2
  band(h+(i%2*2.-1.)*(k+.5)*b,.5*b,[1,3,2,3,1,2,1][k%7])
def make(k):
 ink.fill(0)
 if k<=5: # tunic, folded at shoulders
  if k==1:
   ribbon(.016,.054,1)
   band(.036,.004,3)
   band(.063,.003,2)
  if k==2:
   ribbon(.91,1.,1)
   band(.91,.01,2)
   band(.911,.0035,3)
  if k==3:
   ribbon(.281,.332,1)
   ribbon(.342,.365,2)
   ribbon(.271,.281,3)
   tapes(.076,.028,22)
   band(.046,.006,1)
  if k==4:
   ribbon(.314,.451,2)
   braid(.382,.058,16)
   band(.017,.005,2)
   tapes(.032,.012,54)
  if k==5:
   # Interlocking stepped fields with two narrow lower bands.
   tapes(.388,.061,12)
   braid(.29,.025,31,2,1,3)
   band(.343,.004,1)
   band(.455,.005,2)
   band(.46,.003,3)
   band(.104,.039,1)
   band(.036,.022,2)
  if k>=2:ink[:]=np.where(side<.0064,alt(v*111,1,3),ink)
  else:ink[:]=np.where(side<.0032,1,ink)
  edging(.011,142)
  # The slit is left open on the loom. Weft turns at its edges.
  front=v>.772
  slit=.0018+np.maximum(v-.768,0.)**1.9*.376
  if k in (1,3,5):
   ink[:]=np.where(front&(dx<slit+.025),1 if k==1 else 2,ink)
   ink[:]=np.where(front&(dx<slit+.012),3,ink)
  ink[:]=np.where(front&(dx<slit+.006),1,ink)
 elif 6<=k<=9: # acsu / anaku
  if k==6:
   band(.078,.008,2)
   band(.089,.003,3)
  if k>6:
   ribbon(.017,.096,1 if k!=8 else 2)
   for shift in (-1,1):
    band(.084+shift*.006,.002,3)
    band(.046+shift*.004,.002,2 if k!=8 else 1)
   band(.102,.004,2)
   if k==8:braid(.128,.017,32,2,1,3)
   elif k==9:
    braid(.054,.019,31)
    countband(.149,.007,10)
  edging(.009,144)
 elif 10<=k<=13: # woman's shoulder mantle
  for z,s in ((.0,1.),(1.,-1.)):
   band(z,.023,2)
   band(z+.026*s,.005,1)
   band(z+.038*s,.004,3)
   if k>10:
    band(z+.079*s,.021,1 if k!=12 else 3)
    band(z+.08*s,.003,3 if k!=12 else 1)
   if k>11:
    band(z+.188*s,.068,2)
    braid(z+.191*s,.05,23) if k==12 else tapes(z+.191*s,.057,18,reverse=s<0.)
    band(z+.28*s,.01,1)
    band(z+.291*s,.004,3)
  if k in (11,13):
   countband(.5,.008,10)
   for y in (.416,.584):band(y,.007,2)
 elif k in (14,15): # plain yacolla with restrained edges
  for z,s in ((.0,1.),(1.,-1.)):
   band(z,.009,1)
   if k==15:
    band(z+s*.018,.004,3)
    band(z+s*.039,.011,2)
 elif k in (16,17): # chumpi
  band(.5,.312,1)
  for y in (.146,.854):countband(y,.029,6)
  braid(.5,.244,19) if k==16 else tapes(.5,.234,16)
 elif k in (18,19,20,21):
  # Small bags and larger carrying cloths, vertical mirrored bands.
  for j in range(2 if k<20 else 4):
   dx1=np.abs(dx-(j+.5)*(.106 if k>=20 else .204))
   w=.066 if k<=19 else .043
   ink[:]=np.where(dx1<w,2,ink)
   ink[:]=np.where(dx1<w*.81,1,ink)
   ink[:]=np.where(dx1<w*.654,3,ink)
   ink[:]=np.where(dx1<w*.55,2 if k%2 else 1,ink)
   ink[:]=np.where((dx1<w*.46)&step(v,dx1/w*2,15,6,1.),3,ink)
  edging(.022,73)
  band(.954,.014,2)
 else: # folded cloth or narrow headband
  band(.025,.025,2)
  band(.935,.036,2)
  if k==23:tapes(.54,.23,17)
  for y in (.114,.871):
   band(y,.033,1)
   band(y+.012,.008,3)
 channels=(ink[:,:,None]==[1,2,3]).reshape(N,2,N,2,3).sum(axis=(1,3),dtype=np.uint16)
 return np.uint8((channels*255+2)//4)
if __name__=='__main__':
 atlas=Atlas('handwoven')
 ink=np.zeros((SIZE,SIZE),dtype='u1')
 for i in range(24):
  atlas.add(str(i),make(i).tobytes())
 atlas.finish(dict(resolution=N))
