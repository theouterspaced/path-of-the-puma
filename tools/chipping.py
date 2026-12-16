"""Late dressing of a slab. The size and smooth shape of the river stone
are suggested by Protzen 1983, 188–190. The way the hands move is conjectural.
Local z=0 is the stance, +GAP is the face of the stone."""
from actor_mesh import *
from scipy.interpolate import CubicSpline,PchipInterpolator
GAP=.639
CENTER=arr(-.170,.778,.068)
WRIST=arr(-.239,.849,.058)
TAPS=(8,18)
@lru_cache(None)
def shape(quality):
 p,f=ball(2 if quality==2 else 1)
 a,b,c=p.T
 q=p*(1.-.056*np.sin(5.*a+2.*b-4.*c)*np.cos(3.07*c-b)+.051*a*c-.029*b*a)[:,None]
 q*=arr(.042,.035,.037)
 # Small scar where it meets the work, with a pale broken edge.
 along=unit(arr(.90,-.347,.268))
 scar=ss(.034,.04,q@along)
 q-=np.maximum(.0,q@along-.0398)[:,None]*along
 tone=.82+.097*np.sin(a*12.78+b*9.44+c*7.8)+.123*c+.53*scar
 return q,f,tone
def cobble(m):
 q,f,tone=shape(m.quality)
 m.add(q+CENTER,f,tone[:,None]*col('817b6f'),0,18)
def path(keys,monotone=False):
 k=np.asarray(keys)
 t=k[:,0]
 y=k[:,1:]
 x=np.concatenate([t[-2:]-42,t,t[:2]+42])
 f=np.concatenate([y[-2:],y,y[:2]])
 return (PchipInterpolator if monotone else CubicSpline)(x,f,axis=0)
# Two taps, a pause to brush the surface, another look. Follow the
# rebound first with the elbow then with the shoulders and hips.
stroke=path([
 (0, -.213,.875,.341,-.14),
 (4, -.247,.974,.308,.102),
 (6, -.187,.895,.427,-.123),
 (8, -.112,.805,GAP-.0398,-.432),
 (9, -.116,.806,.536,-.372),
 (12,-.182,.893,.383,-.129),
 (14,-.201,.936,.351,.037),
 (16,-.168,.881,.425,-.094),
 (18,-.092,.819,GAP-.0398,-.422),
 (19,-.098,.819,.557,-.39),
 (22,-.192,.785,.412,-.44),
 (28,-.257,.706,.345,-.344),
 (34,-.252,.677,.323,-.281),
 (38,-.217,.739,.346,-.233)
],True)
brush=path([
 (0,.222,.773,.364,-.785,-.08),
 (7,.202,.758,.319,-.852,.051),
 (12,.212,.75,.335,-.901,.099),
 (18,.209,.718,.345,-.854,.135),
 (22,.178,.806,.417,-.621,.454),
 (26,-.042,.973,.521,-.33,1.184),
 (28,-.069,.963,GAP-.0825,-.22,1.521),
 (31,.026,.909,GAP-.081,-.22,1.553),
 (34,.192,.837,GAP-.080,-.22,1.582),
 (37,.298,.801,.452,-.514,.97),
 (39,.267,.795,.39,-.727,.451)
],True)
body=path([
 # sample, side, drop, forward, pitch, yaw, roll, head pitch, gaze
 (0,-.021,-.102,-.019,.455,-.037,.0,.231,-.147),
 (5,-.025,-.098,-.041,.468,-.092,.058,.204,-.148),
 (9,-.028,-.142,.011,.595,.111,.058,.146,-.118),
 (14,-.019,-.116,-.015,.491,-.067,.071,.221,-.117),
 (19,-.014,-.143,.014,.583,.124,.056,.179,-.142),
 (23,.015,-.124,.017,.527,.02,-.012,.184,-.088),
 (29,.012,-.156,.038,.649,-.142,-.087,.092,-.059),
 (35,.038,-.164,.018,.681,-.072,-.1,.115,.181),
 (39,.012,-.124,.002,.58,.019,-.029,.187,-.011)
])
def trunk(t):
 q=body((42*t)%42)
 return q[:3],*q[3:]
def axial(axis,mat,target):
 q=Rotation.from_matrix(target@mat.T).as_quat()
 if q[3]<.0:q=-q
 return 2.*atan2(axis@q[:3],q[3])

def roll_arm(upper,lower,palm,arm,fore):
 # The two-link solution fixes the elbow, but still lets each segment
 # turn about its long axis. Share the twist between elbow and wrist.
 a,b=upper,lower
 for i in range(4):
  twist=.75*axial(fore,lower,palm)+.25*axial(fore,lower,a)
  b=Rotation.from_rotvec(fore*twist).as_matrix()@lower
  a=Rotation.from_rotvec(arm*.72*axial(arm,upper,b)).as_matrix()@upper
 return a,b
swivel=path([
 (0,-.783,.416,.153),
 (4,-1.181,.47,.133),
 (8,-.449,.431,.088),
 (9,-.53,.417,.097),
 (14,-1.15,.536,.104),
 (18,-.44,.462,.094),
 (19,-.53,.423,.124),
 (23,-.59,.367,.324),
 (30,-.26,.18,.314),
 (35,-.211,.207,.329),
 (39,-.33,.31,.212)
],True)
sweep=path([
 (0,-.647,-.032,-.12),
 (10,-.554,-.022,.05),
 (18,-.529,-.023,.068),
 (22,-.887,-.271,.12),
 (26,-1.316,-.636,.503),
 (30,-1.284,-.599,.588),
 (34,-1.162,-.394,.568),
 (37,-.893,-.292,.412),
 (39,-.828,-.141,.137)
],True)
def posture(side,t):
 when=(42*t)%42
 if side<0:
  x,y,z,_=stroke(when)
  incline,across,twist=swivel(when)
  palm=sy(twist)@sx(incline)@sz(across)@sy(-pi*.5)
  pad=shape(2)[0]@palm[2]
  z+=.0398-pad.max()
  return arr(x,y,z)-palm@(CENTER-WRIST),palm
 x,y,z,_,_=brush(when)
 incline,across,twist=sweep(when)
 palm=sx(incline)@sz(across)@sy(twist)
 # Four exposed fingertips, two on each topology. During the wipe
 # the foremost tip stays on the surface as the hand sweeps across.
 tip=np.array([[-.051585,-.13388,.057636],[-.044419,-.157505,.026458],
               [-.050165,-.132716,.059647],[-.043995,-.156691,.027611]])
 contact=ss(21,28,when)*ss(38.5,34,when)
 z=mix(z-.075*ss(22,27,when)*ss(38,34,when),GAP-(tip@palm[2]).max()-.00032,contact)
 y-=.116*contact
 return arr(x,y,z),palm

def flake(m):
 # A thin angular fragment with a pale fracture edge.
 p=arr(.0,.004,.0)
 q=arr(.001,-.003,-.002)
 ring=np.array([[-9,0,0],[-3,1,-6],[5,0,-4],[11,-1,1],[4,0,4],[-5,-1,5]])*.001
 for a,b in zip(ring,np.roll(ring,-1,axis=0)):
  for x,y,z,c in [(p,b,a,'ece2d6'),(q,a,b,'ad9f8c')]:
   m.add(np.array([x,y,z]),np.array([[0,1,2]]),col(c),0,0)
