"""Surrounding mountain country.

The central terrain, channels, roads and archaeological compounds are in
relief.py. These are *scenic* extensions into the rest of the Watanay basin.
Broad relief is sampled from SRTM. Rills, field patterns and groves describe
a possible agrarian setting, not a survey of individual ancient parcels.
"""
from pathlib import Path
from math import *
from time import perf_counter
import numpy as np
import scipy.ndimage as ndi
import struct,zstandard
import dem
from plan import ROADS,RIVERS
from relief import ss,noise

OUT=Path('game/data')
CACHE=Path('cache')
FAR_N,FAR_STEP=2304,6
MID_N,MID_STEP=2560,2.5
LIMIT=FAR_N*FAR_STEP/2.
START=perf_counter()
def progress(*a):print('%4.1fs'%(perf_counter()-START),*a,flush=True)
def byte(a):return np.uint8(np.clip(a*255.+.5,0,255))
def rgba(*a):return np.stack([byte(x) for x in a],axis=-1)
def ground_sheets(N,d):
 axis=(np.arange(N,dtype=np.float32)-N*.5+.5)*d
 return np.meshgrid(axis,axis)
def lookup(layer,x,z,d=FAR_STEP,order=1):
 half=layer.shape[0]*.5-.5
 return ndi.map_coordinates(layer,[z/d+half,x/d+half],mode='nearest',order=order)

def catchment(y):
 """D8 contributing area for narrowing and tinting minor ravines.
    Broken paths across radar pits stay local, never used for river paths."""
 n=y.shape[0]
 x=np.arange(y.size,dtype='i')
 gain=np.zeros_like(y)
 step=np.zeros_like(y,dtype='i')
 for a,b in [(-1,-1),(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1)]:
  v=(y-np.roll(y,(a,b),(0,1)))/np.float32(hypot(a,b))
  use=v>gain
  np.maximum(gain,v,out=gain)
  step[use]=-(n*a+b)
 step[[0,-1],:]=0
 step[:,[0,-1]]=0
 tail=step.ravel()+x
 tail[step.ravel()==0]=-1
 inflow=np.bincount(tail[tail>=0],minlength=y.size).astype('i')
 size=np.ones_like(x)
 cur=x[inflow==0]
 while len(cur):
  dest=tail[cur]
  valid=dest>=0
  cur=cur[valid];dest=dest[valid]
  np.add.at(size,dest,size[cur])
  np.add.at(inflow,dest,-1)
  cur=np.unique(dest[inflow[dest]==0])
 assert not np.any(inflow)
 return size.reshape(y.shape)

def topography():
 N=FAR_N
 s=FAR_STEP
 X,Z=ground_sheets(N,s)
 # A cubic interpolation of the central raster for the ridge normals.
 d=dem.demread()
 y=dem.sample(d,X.astype(float),Z.astype(float),order=3)-3405.
 del d
 y=ndi.gaussian_filter(y,.894)
 progress('Read high country',y.min(),y.max())
 # Break up the straight lines of the original 1 arcsecond raster. Relief
 # of short ridges is kept below the vertical precision of the source.
 dz,dx=np.gradient(ndi.gaussian_filter(y,1.8),s)
 pitch=np.hypot(dx,dz)
 lift=ss(.055,.57,pitch)
 def rough(seed,f):return noise(seed,f,N)
 y+= (.31+.69*lift)*(rough(514,193)*2.65+rough(70,434)*1.38+rough(613,1095)*.795)
 weight=catchment(y)
 progress('Drainage area',weight.max()*s*s*1e-6,'km2')
 thread=np.log1p(weight).astype('f')
 cut=ss(2.75,7.8,thread)
 width=ndi.gaussian_filter(cut,1.27)
 y-=lift*(2.86*width+cut*1.1)
 scale=ndi.gaussian_filter(y,14)-y
 valley=ss(1.8,22.,scale)
 exposure=ss(-.3,-18.,scale)
 # Eroded ravines hold moisture. Exposed crests and soils on the high
 # slopes are more likely to show pale scree or weathered bedrock.
 wet=.427+.021*scale+.18*width+.13*cut-.116*dx-.258*dz-.19*ss(440.,1020.,y)
 wet+=.158*rough(2592,60)+.105*rough(637,189)+.084*rough(9341,452)+.074*rough(327,1027)
 dz,dx=np.gradient(y,s)
 slope=np.hypot(dx,dz)
 streak=rough(177,183)*.052+rough(532,405)*.046+rough(433,1080)*.055
 fold=.036*np.cos(y*.163+X*.025+Z*.032+streak*2.)
 rock=ss(.335,.753,.35*pitch+.65*slope+.052*exposure-.071*valley+streak+fold)
 wet-=.109*rock
 out=rgba(.5-.434*dx,.5-.434*dz,wet,rock)
 np.save(CACHE/'high-slopes.npy',out)
 np.save(CACHE/'high-terrain.npy',y)
 progress('Slopes',out.shape,'mean',out.mean((0,1)))
 return out,y

# Headwaters above the mapped streets, the confluence below the city,
# and the winding trunk in the floor of the broad valley.
CHANNELS=[
 (4.7,[v[:2] for v in RIVERS[0][1::-1]]+[(-1536,-1471),(-1716,-1674),(-1953,-1742),(-2117,-1798),(-2294,-1886),(-2410,-2027),(-2437,-2325),(-2500,-2543),(-2528,-2815),(-2600,-3134)]),
 (3.6,[v[:2] for v in RIVERS[1][1::-1]]+[(28,-1716),(-86,-1894),(-235,-2025),(-355,-2077),(-536,-2388),(-510,-2809)]),
 (12.1,[v[:2] for v in RIVERS[2][-2:]]+[(1593,1570),(1605,1707),(1717,1814),(1776,1900),(1832,2102)]),
 (5.5,[v[:2] for v in RIVERS[3][-2:]]+[(1474,1565),(1590,1665),(1605,1707)]),
 (4.1,[v[:2] for v in RIVERS[3][1::-1]]+[(-1704,708),(-2001,827),(-2188,841),(-2420,628),(-2619,601),(-2841,619),(-3075,650)]),
 (2.05,[v[:2] for v in RIVERS[4][2::-1]]+[(-1500,-1172),(-1647,-1318),(-1705,-1536)]),
 (2.,[v[:2] for v in RIVERS[5][2::-1]]+[(1204,-1563),(1239,-1835),(1304,-2018),(1371,-2138),(1384,-2385)]),
 (9.3,[(-489,3158),(-472,2820),(-365,2591),(-136,2357),(137,2181),(432,2071),(536,2020),(777,2008),(994,1944),(1108,1952),(1162,1916),(1247,1934),(1417,2030),(1598,2079),(1785,2132),(1832,2102)]),
 (15.,[(1832,2102),(1957,2043),(2053,2122),(2230,2250),(2384,2247),(2499,2302),(2717,2367),(2866,2396),(3117,2492),(3270,2517)])]
ROUTES={
 'Antisuyu':[(1501,-1045),(1578,-1147),(1774,-1226),(1888,-1293),(2054,-1384),(2323,-1414),(2506,-1564),(2708,-1717),(2901,-1931)],
 'Quarries':[(1501,-1045)],
 'Chinchaysuyu':[(-1561,-1324),(-1775,-1541),(-1898,-1619),(-2131,-1688),(-2517,-1783),(-2636,-1905),(-2745,-2093),(-2999,-2242),(-3202,-2411)],
 'Kuntisuyu':[(-1365,1523),(-1283,1668),(-1260,1786),(-1474,2056),(-1521,2312),(-1698,2483),(-1820,2798)],
 'Collasuyu':[(1661,730),(1982,826),(2381,970),(2731,1081),(3210,1265)],
 'Tail fields':[(1567,1111),(1867,1265),(2035,1319)],
 'Pata Llaqta':[(1523,-176),(1647,-167),(1924,-99),(2133,-12)],
 'Crossing north':[(7,-1491),(-78,-1688),(-107,-1869),(-342,-1928)],
 'Tail west':[(1216,1384),(1316,1464),(1438,1409)],
 'Qoripata':[(114,1582),(184,1768),(255,1860),(440,1973)],
 'Qencha':[(1534,-43),(1796,-124)],
 'Terrace lanes':[(-1482,131),(-1596,211),(-1825,290)],
 'Beyond Picchu':[(-1544,530),(-1757,602),(-1823,742)],
 'Tete ascent':[(1523,-176)],
 'Lower ravine':[(1500,28),(1534,-43)]}
def strip(dst,pts,w,d=MID_STEP):
 n=dst.shape[0];m=n/2.-.5
 for (x1,z1),(x2,z2) in zip(pts,pts[1:]):
  def ix(a):return max(0,min(n,round(a/d+m)))
  x0=ix(min(x1,x2)-w*1.5-6)
  z0=ix(min(z1,z2)-w*1.5-6)
  x3=ix(max(x1,x2)+w*1.5+6)
  z3=ix(max(z1,z2)+w*1.5+6)
  x=(np.arange(x0,x3)[None,:]-m)*d-x1
  z=(np.arange(z0,z3)[:,None]-m)*d-z1
  u=x2-x1;v=z2-z1
  t=np.clip((x*u+z*v)/(u*u+v*v),0,1)
  dist=np.hypot(x-t*u,z-t*v)
  a=dst[z0:z3,x0:x3]
  np.maximum(a,ss(w*.5+1.625,w*.5-1.625,dist),out=a)

def cultivation(out,y):
 N=MID_N
 X,Z=ground_sheets(N,MID_STEP)
 g=np.maximum(abs(X),abs(Z))
 elev=lookup(y,X,Z)
 slope=lookup(np.hypot(out[:,:,0].astype('f')-127.5,out[:,:,1].astype('f')-127.5)/(255.*.434),X,Z)
 valley=lookup(out[:,:,2].astype('f')/255.,X,Z)
 progress('Nearer hills',elev.min(),elev.max())
 water=X*0.;trail=water.copy()
 for w,coords in CHANNELS:strip(water,coords,w)
 for name,w,k,coords in ROADS:
  if name in ROUTES:strip(trail,list(coords[-2:])+ROUTES[name],w)
 from outroads import RIDGETOP
 strip(trail,RIDGETOP,3.79)
 def broad(seed,f):return noise(seed,f,N)
 # Each small group of plots follows an independent ridge or irrigation
 # alignment. Bend boundaries as they travel along a contour.
 waterline=ndi.gaussian_filter(water,5.)
 bank=ss(.045,.277,waterline)
 parcel=np.zeros_like(water)
 local=0.0
 district=.59*broad(524,21)+.37*broad(15,43)+.178*broad(188,71)
 good=1.-ss(.164,.33,slope)
 low=1.-ss(205.,481.,elev)
 rank=.36+district*.31+.15*valley+.32*good+.307*low-.72*(1.-good)-.346*(1.-low)+.14*bank
 # Vary row width and orientation independently between sets of plots.
 X1=X+21.*broad(107,23)+6.4*broad(111,71)+1.42*broad(629,258)
 Z1=Z+18.*broad(173,27)+7.2*broad(70,65)+1.84*broad(98,327)
 for j,(ux,uz,s,section) in enumerate([(.918,.398,1.15,0),(.485,-.874,.955,1),(.991,-.136,1.02,2),(.786,.618,.725,3)]):
  if j==0:local=np.clip(np.int8(broad(98,24)*1.244+1.992),0,3)
  u=(ux*X1+uz*Z1)/(83.*s)
  v=(ux*Z1-uz*X1)/(29.*s)
  xi=np.floor(u).astype('i')
  v+=.142*(xi%7)
  zi=np.floor(v).astype('i')
  x=np.minimum(u-xi,1.-u+xi)*83.*s
  z=np.minimum(v-zi,1.-v+zi)*29.*s
  separation=np.minimum(x,z)
  rng=np.random.default_rng(8009+j)
  tile=rng.random((2,281,276),dtype='f')
  val=tile[0,zi%281,xi%276]
  crop=tile[1,zi%281,xi%276]
  mask=(local==section)&(val<np.clip((rank-.382)*.791,.006,.84))
  parcel[mask]=np.float32(.32+.65*crop[mask])*ss(-.371,1.917,separation[mask])
 parcel*=ss(475.,300.,elev)*ss(.43,.26,slope)*(1.-ss(.018,.224,waterline))
 parcel*=1.-ss(.0,.41,trail)*.919
 # A rim of pasture separates the already modelled parcels and these plots.
 parcel*=ss(1443.,1510.,g)*ss(3160.,2821.,g)
 shade=(.993-.117*bank-.195*ss(.042,.276,ndi.gaussian_filter(trail,1.54))-.088*ss(.34,.85,slope))
 shade+=.047*broad(119,362)+.042*broad(963,86)
 out=rgba(water,trail,parcel,shade)
 np.save(CACHE/'high-farms.npy',out)
 progress('Mean cover',out[g>1440.].mean(axis=0))
 return out

def maps(high,near):
 from calca import OUTWARD
 # A footpath across one more spur to join the northern route. It
 # crosses open ground between individual trees and rocks. Keep the
 # distribution of distant farmsteads independent of this branch.
 extra=np.zeros(near.shape[:2],dtype='f')
 strip(extra,OUTWARD[5:],2.261)
 glow=ss(.042,.276,ndi.gaussian_filter(extra,1.54))
 near=near.copy()
 near[:,:,1]=np.maximum(near[:,:,1],byte(extra))
 near[:,:,2]=np.uint8(near[:,:,2]*(1.-.914*ss(.0,.4,extra)))
 near[:,:,3]=np.uint8(near[:,:,3]*(1.-.182*glow))

 comp=zstandard.ZstdCompressor(level=7)
 with (OUT/'highlands.dat').open('wb') as f:
  for group in (high,near):
   pack=comp.compress(group.tobytes())
   f.write(struct.pack('<III',len(group),group.nbytes,len(pack)))
   f.write(pack)
 progress('Highland texture maps',f.tell() if not f.closed else (OUT/'highlands.dat').stat().st_size)
def load_cached():
 return np.load(CACHE/'high-slopes.npy'),np.load(CACHE/'high-terrain.npy')
if __name__=='__main__':
 import sys
 high,y=load_cached() if '--quick' in sys.argv else topography()
 near=cultivation(high,y)
 maps(high,near)
