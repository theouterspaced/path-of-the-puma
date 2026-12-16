"""A Julian solar year at Cusco. No astronomical software runs in the game.

The clock reads local apparent solar time. Epoch and the stellar texture
are shared with night.py. Each knot is placed by inverting the apparent
hour angle of the Sun. The two spare knots let the runtime interpolate
right up to either end of the day without extrapolating through midnight.
"""
from night import SITE,coord,unit,pos,planets,facing,OUT
from math import pi,tau,remainder,asin,degrees
import numpy as np
import ephem
from pathlib import Path
import hashlib,struct,json
START=float(ephem.Date('1450/1/1'))
DAYS=365
# NASA Five Millennium Catalog of Lunar Eclipses. Entries 08320, 08321.
# Local day index, greatest eclipse in TD, delta T (s), umbral & penumbral
# magnitudes and durations (min) of totality, umbral and penumbral phases.
ECLIPSES=[
 (26,'1450/01/28 00:45:08',252.,1.2148,2.2686,69.0,213.2,348.5),
 (204,'1450/07/24 19:00:10',251.,1.5742,2.5888,97.8,222.4,346.6)]
def solar_angle(obs):
 return remainder(float(obs.sidereal_time())-float(ephem.Sun(obs).g_ra),tau)
def hour(obs):
 return 12.+solar_angle(obs)*12./pi
def station(obs,noon,k):
 a=(k-48)/96.
 obs.date=noon+a
 for i in range(2):
  delta=remainder(solar_angle(obs)-a*tau,tau)
  obs.date=float(obs.date)-delta/tau
 assert abs(remainder(solar_angle(obs)-a*tau,tau))<1.e-7
 return float(obs.date)
def crossing(obs,midnight,body,rising):
 obs.date=midnight
 fn=obs.next_rising if rising else obs.next_setting
 # Centres over a flat mathematical horizon. Terrain and buildings can
 # delay the first sight, or obscure the Moon or Sun altogether.
 event=fn(body(),use_center=True)
 obs.date=event
 local=hour(obs)
 return local if float(event)-midnight-local/24.<.5 else -1.
def one_day(d,obs=SITE):
 obs.date=START+d+.5
 obs.epoch=START+d
 noon=float(obs.next_transit(ephem.Sun()))
 assert 0.<noon-START-d<1.
 midnight=station(obs,noon,0)
 crossings=[crossing(obs,midnight,body,rise) for body in (ephem.Sun,ephem.Moon) for rise in (True,False)]
 frames=[]
 for i in range(-1,98):
  t=station(obs,noon,i)
  sun=ephem.Sun(obs)
  moon=ephem.Moon(obs)
  frames.append([*pos(sun),*pos(moon),float(obs.sidereal_time()),float(moon.phase),
                 float(moon.radius),float(sun.radius),*facing(obs,moon),*planets(obs)])
  if i==48:
   # Signed elongation in ecliptic longitude distinguishes waxing/waning.
   a=float(ephem.Ecliptic(moon,epoch=t).lon)
   b=float(ephem.Ecliptic(sun,epoch=t).lon)
   phase=(a-b)%tau/tau
 obs.date=noon
 year,month,day=obs.date.tuple()[:3]
 assert year==1450
 heights=[degrees(asin(frames[49][1])),degrees(asin(frames[49][4]))]
 meta=[d,month,day,(noon-START-d)*24.,phase,frames[49][7],*heights,*crossings]
 assert len(meta)==12 and len(frames)==99
 return meta,frames
def shadow_xy(obs):
 # Geocentric angular distance between the Moon and Earth's shadow,
 # projected onto the celestial east and north vectors, in lunar radii.
 m=ephem.Moon(obs);s=ephem.Sun(obs)
 globe=coord(m.g_ra,m.g_dec,obs)
 shadow=-coord(s.g_ra,s.g_dec,obs)
 north=coord(0.,pi/2,obs)
 east=unit(np.cross(north,globe))
 pole=np.cross(globe,east)
 radius=1737.4/(ephem.Moon(obs.date).earth_distance*ephem.meters_per_au*.001)
 return np.array([shadow@east,shadow@pole])/radius
def shadow_flux(radii,xy):
 # Mean direct lunar illumination. Integrate the shaded fraction over
 # the disc. The color of light refracted through air remains artistic.
 u,v=radii
 a=np.sqrt((np.arange(40)+.5)/40.)
 b=tau*(np.arange(144)+.5)/144.
 points=np.stack([a[:,None]*np.cos(b),a[:,None]*np.sin(b)],axis=-1).reshape((-1,2))
 depth=np.linalg.norm(xy[:,None,:]-points[None,:,:],axis=2)
 t=np.clip((depth-u)/(v-u),0.,1.)
 return (t*t*(3.-2.*t)).mean(axis=1)
def eclipse(spec,obs=SITE):
 d,stamp,ut,mag,pmag,dur,partial,outer=spec
 centre=float(ephem.Date(stamp))-ut/86400.
 obs.epoch=START+d
 def at(delta):
  obs.date=centre+delta/1440.
  return shadow_xy(obs)
 gap=np.linalg.norm(at(0.))
 u,p=(gap-1.+2.*m for m in (mag,pmag))
 # Use the tabulated greatest phase, magnitude and phase durations.
 # Small radial corrections match the contacts to a circular shadow
 # with durations symmetric about greatest eclipse.
 minutes=np.array([-outer,-partial,-dur,0.,dur,partial,outer])*.5
 radii=np.array([p+1.,u+1.,u-1.,gap,u-1.,u+1.,p+1.])
 corrections=radii-[np.linalg.norm(at(dt)) for dt in minutes]
 assert np.abs(corrections).max()<.07
 times=np.arange(-180,181)
 coords=[]
 for t in times:
  p0=at(t)
  q=p0+unit(p0)*np.interp(t,minutes,corrections)
  coords.append(q)
 coords=np.array(coords)
 flux=shadow_flux((u,p),coords)
 assert np.isfinite(flux).all() and flux[0]==1. and flux[-1]==1. and flux[180]==0.
 obs.date=centre
 clock=hour(obs)
 # Preserve the small change of local apparent time over the eclipse.
 obs.date=centre-.125
 first=hour(obs)
 obs.date=centre+.125
 last=hour(obs)
 print('Eclipse',d,'centre',clock,'contacts',np.round(clock+(last-first)*minutes/360.,5),'radii',u,p,'adjustment',corrections.max())
 return [d,clock,(last-first)/360.,u,p,dur,partial,outer],np.column_stack((coords,flux))
def bake():
 target=OUT/'year.dat'
 content=bytearray()
 meta_rows=[]
 frame_rows=[]
 for d in range(DAYS):
  row,frames=one_day(d)
  meta_rows.append(row)
  frame_rows.append(frames)
  if row[2]==1:print(int(row[1]),row)
 data=np.array(frame_rows,'<f4')
 assert data.shape==(365,99,36) and np.isfinite(data).all()
 # From 23:45 to 00:15 consecutive days overlap at three samples.
 err=np.abs(data[1:,:3,:]-data[:-1,-3:,:])
 assert np.max(err)<.00008,np.max(err)
 print('Adjacent day agreement',err.max())
 content.extend(np.array(meta_rows,'<f4').tobytes())
 content.extend(data.tobytes())
 for event in ECLIPSES:
  meta,points=eclipse(event)
  content.extend(np.array(meta,'<f4').tobytes())
  content.extend(np.array(points,'<f4').tobytes())
 header=struct.pack('<4s5I',b'QSY1',1450,DAYS,99,36,len(content))
 digest=hashlib.sha256(content).digest()
 target.write_bytes(header+digest+content)
 print('Ephemeris',target.stat().st_size,digest.hex())
if __name__=='__main__':bake()
