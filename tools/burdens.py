"""Carrying cloths and small bags, assembled in the bind pose, in metres.

References for the small bags are late Inka examples. The precise folds and
fastening of a porter's bundle are conjectural. The two corners rise from
under the load and meet on the sternum, distributing it over both shoulders.
"""
from garments import *
from scipy.interpolate import PchipInterpolator

def burden(m,female):
  # Heavy contents pull a low round seat into the warp of the cloth.
  # The free corners are tucked back onto themselves on top.
  vals=np.asarray([(912,1,1,-271),(928,87,63,-272),(976,163,116,-275),
    (1057,214,151,-277),(1156,236,159,-278),(1236,225,143,-272),
    (1299,198,123,-258),(1331,145,91,-245),(1349,81,54,-235),
    (1343,44,32,-242),(1325,1,1,-245)],float)*.001
  q=np.linspace(.0,1.,m.q(8,13,23))[:,None]
  u=np.linspace(.0,1.,m.q(12,28,56)+1)[None,:]
  y,rx,rz,z0=[p[:,None] for p in PchipInterpolator(np.linspace(.0,1.,len(vals)),vals)(q.ravel()).T]
  ang=tau*(u-.5)
  # Carry the broad bands over the back in a shallow chevron as the
  # fabric unrolls from beneath the bundle and gathers near the nape.
  warp=np.sin(7*ang+1.824*q+.7*np.sin(3*ang-5*q))+.513*np.cos(11*ang-3.664*q+1.)+.378*np.sin(17*ang+3.901*q)
  pull=np.sin(pi*q)**.441
  shift=.0058*warp*pull
  x=(rx+shift+.007*np.cos(3.25*ang+4.24*q)*pull)*np.sin(ang)
  x*=.941+.023*np.sin(13.*q+.81)
  z=z0+.023-(rz*.846+shift)*np.cos(ang)-.039*female
  z+=.0105*pull*np.cos(12.*q+2.*ang-.36*np.sin(3.*ang))
  h=y+pull*(.0071*warp+.018*np.cos(2*ang+.15)*ss(.641,.903,q))
  p=np.stack([x,h,z],2)
  tone=.82+.062*warp*pull-.255*ss(.24,.0,q)-.243*ss(.763,1.,q)+.027*np.sin(17*q+ang)
  cloth(m,p,tone,CARRY,CHEST,u+.013*np.sin(2*ang+4*q)*pull,1.-q,True,closed=True)
  # Diagonally gathered edge from the lower opposite corners to a knot.
  # Each row contains the inside edge followed by the outside edge.
  guide=np.asarray([
   [[  0,1221,204],[ 19,1212,198]],
   [[ 15,1252,205],[ 52,1229,192]],
   [[ 55,1340,180],[133,1307,180]],
   [[ 86,1411,113],[179,1383,120]],
   [[106,1436, 15],[200,1407, 22]],
   [[ 88,1431,-78],[203,1395,-81]],
   [[ 78,1402,-159],[226,1348,-176]],
   [[ 64,1362,-232],[237,1241,-259]],
   [[ 66,1322,-325],[222,1156,-325]],
   [[ 75,1241,-378],[169,1032,-356]],
   [[ 88,1081,-391],[ 87,958,-323]],
   [[ 56, 992,-329],[ 31,933,-311]],
   [[ 25, 948,-298],[ 12,927,-288]]],float)*.001
  if not female:
   guide[:3,:,2]-=[.013,.014]
   guide[3,:,1]-=.009
   guide[4,:,1]-=.011
   guide[5,:,1]-=.003
   guide[5,1,0]-=.006
  else:
   guide[:3,:,2]+=.006
   guide[3:6,:,1]+=.01
   guide[5:7,1,1]+=.015
   guide[5,1,2]-=.024
   guide[6:,:,2]-=.039
  t=np.linspace(.0,1.,m.q(12,17,33))[:,None]
  d=np.linspace(.0,1.,m.q(4,6,11))[None,:]
  sides=PchipInterpolator([.0,.04,.126,.216,.29,.38,.479,.552,.64,.731,.844,.926,1.],guide)(t.ravel())
  for side in (-1,1):
    p=mix(sides[:,0,None],sides[:,1,None],d[:,:,None])
    # Orthogonal displacement controls small pleats and the rolled edge.
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    pleats=.516*np.sin(6.*pi*d+7.07*t+.67*side)+.55*np.sin(10.*pi*d-2.58*t)+.445*np.cos(2*pi*d)
    bunch=ss(.08,.27,t)*ss(.967,.71,t)
    p+=n*((pleats*.0068-.0044)*(.59+.51*bunch))[:,:,None]
    # Pull both edges flat on the bundle. Tuck under the front skirt.
    # Smooth the angle across the outer shoulder joint.
    u0=ss(.79,.964,t)
    p[:,:,2]+=.083*u0
    p[:,:,0]*=side
    p[:,:,1]+=.0025*side*ss(.35,.042,t)
    # A narrow portion in front expands into an entire quarter at the back.
    tone=.904+.088*pleats-.126*ss(.119,.0,t)-.138*ss(.812,.94,t)
    uv=.014+(d*.113+.354*d*ss(.337,.774,t))
    touch=ss(.134,.225,abs(p[:,:,0]))*ss(.197,.337,t)*ss(.536,.392,t)
    weight=wf(CHEST,ARM+(1 if side>0 else 0),touch*(.314 if female else .492))
    cloth(m,p,tone,CARRY,weight,uv,t,flip=side<0,lined=True)
    if m.quality:
      for i in (0,-1):m.tube(p[:,i],.00256,.735,TRIM,weight[:,i],m.q(3,4,5))
  knot(m,np.array([.003,1.222,.214 if female else .193]))
def knot(m,q):
  m.ellip(q,[.037,.035,.021],.835,TRIM,CHEST,m.q(0,1,2))
  for sign in (-1,1):
    path=np.asarray([[.045,.042,-.019],[.032,.021,.009],[.011,.007,.025],[-.011,-.003,.021],
          [-.028,-.014,.002],[-.047,-.038,-.006],[-.056,-.067,-.001]])
    path[:,0]*=sign
    path[:,2]+=.008*sign
    m.tube(q+path,[.01,.018,.016,.019,.014,.021,.011],.872 if sign>0 else .748,TRIM,CHEST,m.q(4,6,10),True,.669)
    if m.quality>1:m.tube(q+path[1:]+[.0,.0,.009],.0028,.849,THREAD,CHEST,5)

def chuspa(m):
  # A small rectangular shoulder bag with a continuous strap.
  # One edge is a fold, the other edges bound with a contrasting yarn.
  origin=arr(-.123,.879,.137)
  mat=sy(-.724)
  def world(grid):return grid@mat.T+origin
  def harness(x,y):
    return wf(np.where(y<1.019,BODY,SPINE),np.where(y<1.019,SPINE,CHEST),
      np.where(y<1.019,ss(.862,1.019,y),ss(1.017,1.247,y)))
  width=.088
  d=np.linspace(.0,1.,m.q(3,6,12))[:,None]
  s=np.linspace(-1.,1.,m.q(5,9,19))[None,:]
  x=(width-.008*d-.006*ss(.17,.0,d))*s
  y=(d-.5)*.182-.017*(1.-s*s)*d+.0035*np.cos(4.2*s)*(.9-d)
  z=.004-.004*d+.012*(1.-s*s)
  depth=np.maximum(.0,1.-s*s)**.551*(.009+.022*np.sin(pi*d)**.846)
  depth*=1.+.102*np.cos(14.*s+7.*d)
  v=.966+.079*np.sin(14.*s+7.*d)-.119*ss(.2,.0,d)
  for side in (-1,1):
    p=world(np.stack([x,y,z+depth*side],axis=2))
    weight=harness(p[:,:,0],p[:,:,1])
    cloth(m,p,v,POUCH,weight,(s+1.)*.5,d,side<0,lined=m.quality>0)
    if m.quality:
      if side>0:
        for idx in (0,-1):m.tube(p[:,idx],.0027,.875,TRIM,weight[:,idx],4)
        m.tube(p[0],.00291,.811,TRIM,weight[0],4)
      m.tube(p[-1],.0039,.752,TRIM,weight[-1],5)
  # The shoulder strap lies flat over the worn tunic and turns at the left hip.
  coords=np.array([
   [-63,965,190],[-46,1022,158],[16,1145,161],[79,1271,165],
   [116,1357,122],[137,1394,58],[139,1403,0],[125,1394,-72],
   [105,1357,-121],[57,1272,-167],[-56,1146,-159],
   [-143,1051,-114],[-182,1014,-65],[-198,993,4],[-190,966,84]],float)*.001
  coords[0]=world(arr(.08,.091,.0));coords[-1]=world(arr(-.08,.091,.0))
  arc=np.cumsum(np.r_[0,np.linalg.norm(np.diff(coords,axis=0),axis=1)])
  arc/=arc[-1]
  t=np.unique(np.r_[arc,np.linspace(.0,1.,m.q(0,21,51))]) if m.quality else arc
  path=PchipInterpolator(arc,coords)(t)
  delta=unit(np.gradient(path,t,axis=0))
  mid=coords*arr(1,0,1)+[.0,.0,.0]
  mid[2:10,0]*=.163
  mid[3:9,1]=[.021,.054,.112,.157,.112,.071]
  nr=PchipInterpolator(arc,unit(mid))(t)
  across=unit(np.cross(nr,delta))
  u=np.linspace(-1.,1.,m.q(2,3,6))
  p=path[:,None,:]+across[:,None,:]*.0123*u[None,:,None]
  p+=unit(nr)[:,None,:]*(1.-u*u)[None,:,None]*.0031
  w=harness(p[:,:,0],p[:,:,1])
  cloth(m,p,.946,TRIM,w,(u[None,:]+1.)*.5,t[:,None],lined=True)
  if m.quality:
    for i in (0,-1):m.tube(p[:,i],.00178,.89,THREAD,w[:,i],4)
    if m.quality==2:
      m.tube(path+unit(nr)*.0031,.00194,.926,CAPE,w[:,2],4)
      for i in (0,-1):
        m.ellip(path[i],[.009]*3,.942,TRIM,w[i,2],1)

def dress_pins(m):
  # The shoulders of the acsu are caught together with two long pins.
  for k,sign in enumerate((-1,1)):
    p=arr(.12*sign,1.358,.113)
    weight=wf(CHEST,ARM+k,.054)
    if m.quality:
      head=sy(.193*sign)@sx(-.494)
      m.ellip(p,[.0192,.0192,.0037],.903,JEWEL,weight,m.q(0,1,2),axis=head)
      m.ellip(p+head[:,2]*.00273,[.015,.015,.0032],.832,JEWEL,weight,1,axis=head)
      m.ellip(p+head[:,2]*.0054,[.006,.006,.0024],.948,JEWEL,weight,1,axis=head)
      points=np.array([[.12,1.356,.11],[.116,1.326,.126],[.109,1.271,.139],[.099,1.231,.153],[.096,1.219,.139]])
      points[:,0]*=sign
      m.tube(points,[.00277,.00233,.00211,.00198,.00061],.842,JEWEL,weight,5)
      if m.quality==2:
        line=np.array([[.102,1.355,.106],[.123,1.381,.074],[.134,1.391,.031],[.141,1.385,-.043],[.136,1.362,-.089],[.117,1.329,-.116]])
        line[:,0]*=sign
        m.tube(line,[.0041,.0048,.0051,.0034,.0028,.0014],.889,CLOTH,weight,5)
