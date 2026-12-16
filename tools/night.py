"""Make an equatorial sky and date-of-observation lighting table for Cusco.
Use the Yale catalog's proper motions (the RA term is a great-circle rate).
Reproject the faint Gaia DR2 stellar background from J2000 to this epoch.
Intensity is remapped to keep the stars legible on a small screen.
"""
from math import *
from pathlib import Path
import gzip, re, json, os, urllib.request, hashlib
import numpy as np
import scipy.ndimage as nd
from PIL import Image
import ephem
import zstandard as zstd
from struct import pack
CAT=Path("research/heasarc_bsc5p.tdat.gz")
URL="https://heasarc.gsfc.nasa.gov/FTP/heasarc/dbase/tdat_files/heasarc_bsc5p.tdat.gz"
OUT=Path("game/data")
SITE=ephem.Observer()
SITE.lat='-13.51631'
SITE.lon='-71.97878'
SITE.elevation=3400.
SITE.pressure=0.
SITE.date='1450/07/24 14:00'
SITE.epoch='1450/07/24'
TRANSIT=SITE.next_transit(ephem.Sun())
SITE.date=TRANSIT
ST=float(SITE.sidereal_time())
YR=1450.58
W,H=4096,2048
def pos(body):
 az=float(body.az);alt=float(body.alt)
 return [cos(alt)*sin(az),sin(alt),-cos(alt)*cos(az)]
# Dates in the astronomical Julian calendar. Choose a full moon near
# each stage of the farming year for a legible night sky and landscape.
DAYS=["1450/04/26","1450/07/24","1450/10/20","1450/01/27"]
def source(name,url,sha):
 p=Path("research")/name
 if not p.exists():
  p.parent.mkdir(exist_ok=True)
  urllib.request.urlretrieve(url,p)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
  raise ValueError("Check source revision before use: "+name)
 return p
def lunar_map():
 # LROC WAC, from NASA SVS 4720, 2019 original release, centre 0°.
 file=source('lunarmap','https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_2k.tif',
             '13b797422e8c4b8607ff2b2623ac3a046a6da0132d567c2d272d92fad7052c4a')
 with Image.open(file) as photo:
  assert photo.mode=='RGB' and photo.size==(2048,1024)
  cells=photo.tobytes()
 comp=zstd.ZstdCompressor(level=13).compress(cells)
 (OUT/'moon.dat').write_bytes(pack('<II',len(cells),len(comp))+comp)
 print('Moon texture:',len(comp))
def coord(a,d,obs):
 ha=float(a)-float(obs.sidereal_time())
 lat=float(obs.lat)
 return np.array((cos(d)*sin(ha),cos(d)*cos(ha)*cos(lat)+sin(d)*sin(lat),cos(d)*cos(ha)*sin(lat)-sin(d)*cos(lat)))
def unit(a):
 return a/np.linalg.norm(a)
def facing(obs,body):
 # IAU 2009 rotational elements, NASA NAIF generic PCK 00011, BODY301
 # and BODY3_NUT_PREC_ANGLES. Model, not a historical observation.
 t=(ephem.julian_date(obs.date)+ephem.delta_t(obs.date)/86400.-2451545.)/36525.
 a=np.array([125.045,250.089,260.008,176.625,357.529,311.589,134.963,276.617,
             34.226,15.134,119.743,239.961,25.053])
 d=np.array([-1935.5364525,-3871.072905,475263.3328725,487269.629985,35999.0509575,
             964468.49931,477198.869325,12006.300765,63863.5132425,-5806.6093575,
             131.84064,6003.1503825,473327.79642])
 args=np.deg2rad(a+d*t)
 ra=269.9949+.0031*t+np.sin(args)@[-3.8787,-.1204,.07,-.0172,0.,.0072,0.,0.,0.,-.0052,0.,0.,.0043]
 dec=66.5392+.013*t+np.cos(args)@[1.5419,.0239,-.0278,.0068,0.,-.0029,.0009,0.,0.,.0008,0.,0.,-.0009]
 j=ephem.Equatorial(ephem.hours(radians(ra)),ephem.degrees(radians(dec)),epoch=ephem.J2000)
 of_date=ephem.Equatorial(j,epoch=obs.date)
 axis=coord(of_date.ra,of_date.dec,obs)
 # The libration angles in PyEphem are geocentric. The topocentric
 # observer obtains the small additional parallax from the viewing ray.
 earth=-coord(body.g_ra,body.g_dec,obs)
 assert abs(asin(earth@axis)-float(body.libration_lat))<radians(.12)
 f=unit(earth-axis*(earth@axis))
 lon=float(body.libration_long)
 prime=f*cos(lon)-np.cross(axis,f)*sin(lon)
 return [*prime,*axis]
def planets(observer):
 def point(obj):
  p=obj(observer)
  return [*pos(p),min(2.23,.48+pow(10.,(.45-float(p.mag))*.117)*.54)]
 return [x for obj in (ephem.Mercury,ephem.Venus,ephem.Mars,ephem.Jupiter,ephem.Saturn) for x in point(obj)]
def path(day):
 observer=ephem.Observer()
 observer.lat=SITE.lat
 observer.lon=SITE.lon
 observer.pressure=0.
 observer.elevation=SITE.elevation
 observer.date=day+" 13:00"
 observer.epoch=day
 noon=observer.next_transit(ephem.Sun())
 observer.date=noon
 lst=float(observer.sidereal_time())
 frames=[]
 for i in range(97):
  observer.date=ephem.Date(float(noon)+i/96.-.5)
  s=ephem.Sun(observer);m=ephem.Moon(observer)
  frames.append([*pos(s),*pos(m),float(observer.sidereal_time()),float(m.phase),
                 float(m.radius),float(s.radius),*facing(observer,m),*planets(observer)])
 observer.date=ephem.Date(float(noon)-.5)
 rise=observer.next_rising(ephem.Sun())
 setting=observer.next_setting(ephem.Sun())
 a,b=[(float(h)-float(noon))*24.+12. for h in (rise,setting)]
 print(str(noon),'dawn/dusk %.3f %.3f'%(a,b),'noon altitude %.2f'%(degrees(asin(frames[48][1]))),'moon at midnight %.1f%%'%frames[96][7])
 return dict(noon=str(noon),lst=lst,frames=frames,rise=a,dusk=b)
def settings():
 spec=dict(sites=[path(day) for day in DAYS])
 (OUT/'sunpath.json').write_text(json.dumps(spec,separators=(',',':')))
def direction(ra,dec):
 q=ephem.Equatorial(ephem.hours(radians(ra)),ephem.degrees(radians(dec)),epoch=ephem.J2000)
 a=ephem.Equatorial(q,epoch=TRANSIT)
 return float(a.ra),float(a.dec)
def stars():
 source(CAT.name,URL,'122628cde2d8bedf7e16ddf5f888167ac58c04b5592d6155408ce297f3073931')
 src=gzip.open(CAT,'rt',encoding='latin-1').read()
 keys=re.findall('(?m)^field\\[(.*?)\\]',src)
 data=src.split('<DATA>')[1].split('</DATA>')[0].strip().splitlines()
 for row in data:
  p=dict(zip(keys,row.split('|')))
  try:ra=float(p['ra']);dec=float(p['dec']);mag=float(p['vmag'])
  except:continue
  if mag>6.69:continue
  ra+=(YR-2000.)/3600.*float(p['pmra'] or '0')/max(.001,cos(radians(dec)))
  dec+=(YR-2000.)/3600.*float(p['pmdec'] or '0')
  alpha,delta=direction(ra,dec)
  bv=float(p['bv_color'] or '.6')
  colour=np.interp(bv,[-.4,.36,1.2,2.],[.63,.81,.952,1.]),np.interp(bv,[-.4,.38,1.55,2.],[.78,.88,.79,.65]),np.interp(bv,[.01,.5,1.4,2.],[1.,.93,.64,.46])
  yield (alpha,delta,mag,colour)
def background():
 # NASA SVS 4851, Gaia DR2 (ESA/Gaia/DPAC), distant stars only. Use
 # as a surface brightness map, not as proper motions for faint stars.
 import OpenEXR
 file=source('gaia2020.exr','https://svs.gsfc.nasa.gov/vis/a000000/a004800/a004851/milkyway_2020_4k.exr',
             '2eb802d6e68d170b410f766c7fec07f7518619f6b6708fdc81e9302d93e74fdb')
 cells=OpenEXR.File(str(file)).channels()['RGB'].pixels.astype(np.float32)
 assert cells.shape==(H,W,3)
 light=cells@np.array([.26,.56,.18],dtype='f')
 # Binning suppresses speckle when the sky is viewed at a wide angle.
 sm=nd.gaussian_filter(light,.887,mode=('nearest','wrap'))
 strength=np.maximum(.0,.743*sm+.257*light-.0095)
 intensity=np.minimum(.275,.49*np.power(strength,.813))
 palette=np.array([.664,.797,1.],dtype='f')*(1.+.14*(cells/np.maximum(.006,light[...,None])-1.))
 bg=(palette*intensity[...,None]).astype('f')
 # Equatorial basis at the observation epoch for each J2000 axis.
 def basis(a,d):
  ra,dec=direction(a,d)
  return [cos(ra)*cos(dec),sin(ra)*cos(dec),sin(dec)]
 m=np.array([basis(0,0),basis(90,0),basis(0,90)],dtype='f')
 # Increasing RA to the left in the source, increasing to the right
 # in the sky shader. Work in strips to limit temporary float buffers.
 a=(np.arange(W,dtype='f')+.5)*(tau/W)
 out=np.empty_like(cells)
 for y in range(0,H,128):
  d=((np.arange(y,y+128,dtype='f')+.5)*pi/H-pi*.5)[:,None]
  def dot(v):
   return (np.cos(a)*v[0]+np.sin(a)*v[1])*np.cos(d)+np.sin(d)*v[2]
  x0=(.5-np.arctan2(dot(m[1]),dot(m[0]))/tau)*W-.5
  y0=np.clip((.5-np.arcsin(np.clip(dot(m[2]),-1.,1.))/pi)*H-.5,0.,H-1.)
  for k in range(3):
   out[y:y+128,:,k]=nd.map_coordinates(bg[...,k],(y0,x0),order=1,mode='grid-wrap')
 return out
def render():
 a=background()
 n=0
 for alpha,delta,mag,clr in stars():
  n+=1
  centre=alpha/tau*W-.5
  cy=(delta/pi+.5)*H-.5
  c=max(.061,cos(delta))
  r=.524+min(.6,max(.0,(3.-mag)*.159))
  x=np.arange(floor(centre-4*r/c),ceil(centre+4*r/c)+1)
  y=np.arange(max(0,floor(cy-5.*r)),min(H,ceil(cy+5.*r)+1))
  sq=((x[None,:]-centre)*c)**2+(y[:,None]-cy)**2
  flux=min(1.314,pow(10,(1.73-mag)*.244))
  glow=(np.exp(-sq/(1.45*r**2))+.164*np.exp(-sq/(8.7*r*r)))*flux
  a[y[:,None],x[None,:]%W]+=np.array(clr)[None,None,:]*glow[...,None]
 print(n,'catalog stars')
 arr=(np.clip(a,0,1)*255.).astype('u1')
 encoded=zstd.ZstdCompressor(level=16).compress(arr.tobytes())
 (OUT/'firmament.dat').write_bytes(pack('<II',arr.size,len(encoded))+encoded)
 print(len(encoded),'bytes')
if __name__=='__main__':
 settings()
 lunar_map()
 render()
