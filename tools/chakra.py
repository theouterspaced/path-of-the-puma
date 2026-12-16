"""Two rows preparing a plot. A possible reading of Garcilaso V.2
and Cobo XIV.8, with an ankle and hand pose informed by Guaman Poma
p.1163. The pole and footrest follow a composite of the accounts.
Distances in metres before applying the individual's scale.
"""
from people import *
from poses import rest
from scipy.interpolate import PchipInterpolator
from gestures import here,transform,joint2,person,AVOID

PERIOD=3.42
# The work plane is shared by the two people. Vertical +y, forward +z.
PEG=.375
PEG_X=.163
GRIP=arr(.217,.774,.077)
CLUMP=.638
OTHER=.681
BLADE=27
EARTH=28
ZERO=arr(0,0,0)
AX=arr(1,0,0)
UP=arr(0,1,0)
NOSE=arr(0,0,1)

# Free end of the blade, straight part of the shaft and the weight shift.
# The first motion lifts the blade out in front of the right shoulder.
# The left sole loads the crosspiece. The upper shaft then pivots
# backwards, lifting the roots in front of the buried blade.
#     t      y     z    rake    tilt  hip dy    dz   bend   twist    dx
stroke=np.array([
 [.00,  .022,.437,-.084,.154, -.036,-.006,.124, .006,-.018],
 [.09,  .069,.408,-.046,.131, -.057,-.038,.115, .105,-.053],
 [.23,  .143,.478,-.052,.149, -.023,-.046,.136, .124,-.079],
 [.28,  .151,.493,-.049,.154, -.021,-.036,.143, .087,-.074],
 [.34,  .007,.514,-.015,.135, -.063, .019,.178,-.052,-.036],
 [.409,-.286,.527,-.015,.125, -.159, .072,.331,-.047, .076],
 [.48, -.344,.533,-.036,.118, -.178, .087,.369,-.021, .056],
 [.56, -.338,.572,-.104,.128, -.193, .021,.274, .015, .029],
 [.64, -.255,.633,-.227,.162, -.223,-.047,.126, .083,-.002],
 [.71, -.151,.701,-.394,.189, -.201,-.098,.055, .123,-.034],
 [.76, -.052,.672,-.342,.183, -.116,-.099,.079, .142,-.056],
 [.83,  .084,.537,-.217,.163, -.067,-.076,.096, .137,-.071],
 [.92,  .024,.459,-.109,.156, -.049,-.024,.147, .043,-.032],
 [1.0,  .022,.437,-.084,.154, -.036,-.006,.124, .006,-.018]])
def cyclic(points):
 return PchipInterpolator(np.r_[points[-3:-1,0]-1.,points[:,0],points[1:3,0]+1.],
            np.vstack([points[-3:-1,1:],points[:,1:],points[1:3,1:]]))
path=cyclic(stroke)
def trunk(f,offset,lean,twist,roll,nod,look,seat=False):
 hip=arr(0,HIP,0)
 pelvis=sy(twist*.47)@sz(roll*.614)@sx(lean*(.0 if seat else .303))
 if not seat:f[BODY]=transform(pelvis,hip,hip+offset)
 pivot=arr(0,1.023,-.002)
 a=sy(twist*.65)@sz(roll*.64)@sx(lean*.684)
 block=sy(twist)@sz(roll)@sx(lean)
 f[SPINE]=transform(a,hip,hip+offset)
 f[CHEST]=transform(block,pivot,here(f[SPINE],pivot))
 neck=arr(0,1.442,.002)
 view=block@sy(look-twist*.67)@sx(nod)@sz(-roll*.406)
 f[HEAD]=transform(view,neck,here(f[CHEST],neck))
 return pelvis

def limb(f,k,ankle0,foot0,pelvis):
 side=2*k-1
 hip=arr(.094*side,HIP,.004)
 knee=arr(.088*side,KNEE,.014)
 ankle=arr(.086*side,ANKLE,-.028)
 start=here(f[BODY],hip)
 mid,end=joint2(hip,knee,ankle,start,ankle0,arr((.537 if k else .336)*side,.069 if k else -.054,1.))
 end0=end
 mid=mid+.445*(ankle0-end)
 end=ankle0
 thigh=swing(knee-hip,mid-start)*np.linalg.norm(mid-start)/np.linalg.norm(knee-hip)
 shin=swing(ankle-knee,end-mid)*np.linalg.norm(end-mid)/np.linalg.norm(ankle-knee)
 f[THIGH+k]=transform(thigh,hip,start)
 f[SHIN+k]=transform(shin,knee,mid)
 f[FOOT+k]=transform(foot0,ankle,end)
 f[HEM+k]=transform(thigh*.839+pelvis*.161,hip,start)
 f[SKIRT+k]=transform(shin*.662+thigh*.338,knee,mid*.803+.197*(.5*(start+end)))
 return mid,np.linalg.norm(ankle0-end0)

def arm(f,k,goal,basis,socket,fold=.0):
 side=2*k-1
 mirror=arr(side,1,1)
 shoulder,elbow,hand=[q*mirror for q in (SHOULDER,ELBOW,WRIST)]
 start=here(f[CHEST],shoulder)
 end=goal-basis@(socket*mirror-hand)
 mid,e=joint2(shoulder,elbow,hand,start,end,arr(side*.884,-.858,-.92))
 miss=end-e
 mid+=.5*miss
 for j,x,y,a,b in ((ARM,shoulder,elbow,start,mid),(FORE,elbow,hand,mid,end)):
  f[j+k]=transform(swing(y-x,b-a)*np.linalg.norm(b-a)/np.linalg.norm(y-x),x,a)
 f[HAND+k]=transform(basis,hand,end)
 if fold:
  q=arr(.219*side,.759,.076)
  f[30+k]=transform(basis@sz(-side*fold),q,here(f[HAND+k],q))
 return np.linalg.norm(miss),mid,end

def hands(f,t,tip,mat,grips):
 # The wrist rotates around a fixed grasp as the elbow swings. The
 # curved handle sits above the right hand. The left takes a lower
 # purchase on the pole while raising the pointed end.
 f[BLADE]=transform(mat,ZERO,tip)
 wrists=[]
 axis=mat[:,1]
 for k,g in enumerate(grips):
  shoulder=here(f[CHEST],arr(2*k-1,1,1)*SHOULDER)
  center=tip+axis*g
  n=center-shoulder
  approach=unit(n-axis*n.dot(axis)+mat[:,2]*.192)
  # Thumb and forefinger towards the top of the shaft.
  across=unit(np.cross(axis,approach))
  basis=np.column_stack((across,-approach,axis))
  wrists.append(arm(f,k,center,basis,GRIP))
 return wrists

def staff_pose(t):
 y,z,rake,tilt,*_=path(t)
 top=sz(tilt)@sx(rake)
 tip=arr(.016,y,z)
 q=ss(.309,.433,t)*ss(.85,.721,t)
 grips=[1.245+q*.115,.984+q*.202]
 return tip,top,grips

# Below the belt support the cloth on both thighs. In particular the
# advancing left knee carries its own side while the opposite hem hangs.
SEAM=np.array([-180.,-129.,-70.,-30.,-9.,15.,42.,69.,95.,123.,152.])
RIBS=np.array([14,15,16,17,20,21,22,23,24,25,26])
def drape(f):
 pelvis=f[BODY,:,:3]
 for deg,idx in zip(SEAM,RIBS):
  a=radians(deg)
  seam=arr(.201*sin(a),.524,.17*cos(a)+.016)
  k=1 if deg>0 else 0
  side=2*k-1
  hip=arr(.094*side,HIP,.004)
  knee=arr(.088*side,KNEE,.014)
  root=here(f[BODY],hip)
  joint=here(f[THIGH+k],knee)
  swing0=swing(knee-hip,joint-root)
  lifted=ss(.166,-.097,root[1]-joint[1])
  b=arr(seam[0]-hip[0],0.,seam[2]-hip[2])
  b[0]=max(.134,abs(b[0]))*side if 61<abs(deg)<107 else b[0]
  dst=root+(.882-.045*lifted)*(joint-root)+swing0@(b*1.037)+arr(.0,.026*lifted,.012*lifted)
  free=ss(.389,.14,root[1]-joint[1])
  if k and deg>66.:
   dst+=arr(.049,.0,-.008)*ss(60.,96.,deg)*free
  if abs(deg)<=18.:
   dst[2]+=.042
  if abs(deg)>=151.:
   dst[2]-=.033
  # At the waist the horizontal offsets vanish. Leave drape across
  # the front and back spans between the two arcs of the hem.
  base=here(f[BODY],seam)
  delta=(dst-base)/(.927-seam[1])
  f[idx]=f[BODY]
  f[idx,:,1]-=delta
  f[idx,:,3]+=.927*delta

def digging(t,inspect=False):
 f=rest()
 tip,b,grips=staff_pose(t)
 _,_,rake,tilt,dy,dz,lean,twist,dx=path(t)
 roll=.143*dx+.043*sin(tau*t-.53)
 bend=.271+.314*ss(.24,.395,t)*ss(.874,.749,t)
 pel=trunk(f,arr(dx,dy,dz),lean,twist,roll,bend,-.073+.105*cos(t*tau))
 r=limb(f,0,arr(-.163,ANKLE,-.147),sy(-.233),pel)
 rest0=arr(.192,ANKLE,.081)
 move=ss(.045,.162,t)*ss(.77,.602,t)
 step=tip+b@arr(PEG_X,PEG+.021,.0)
 # The sandal stays parallel to the tied footrest through impact.
 orient=sz(tilt*move)@sx(rake*move)@sy(.081)
 raised=step+orient@arr(.0,ANKLE-.002,-.093)
 pos=mix(rest0,raised,move)
 pos[0]+=.054*sin(pi*move)
 if t<.481:
  pos[1]=mix(rest0[1],raised[1],ss(.0,.098,t))+.076*sin(pi*move)
 else:pos[1]+=.139*sin(pi*move)
 l=limb(f,1,pos,orient,pel)
 drape(f)
 arms=hands(f,t,tip,b,grips)
 for i in range(4):f[EARTH+i]=turn(t,i)
 if inspect:return f,tip,b,grips,r,l,arms
 return f

def upright(action,t):
 f=person(action,t)
 drape(f)
 # Lift the tip clear before taking a step around the visitor.
 turn0=sin(t*tau)
 tip=arr(.042,.126+.012*turn0,.433+.009*turn0)
 b=sz(.241+.012*turn0)@sx(-.078)
 hands(f,t,tip,b,[1.215,.953])
 return f

def turn(t,i=0):
 # Roll the sod roots uppermost, then let fragments settle in the row.
 # From above, +z points to the worker directly opposite.
 load=ss(.438,.698,t)
 roll=ss(.541,.866,t)
 drop=ss(.747,.908,t)
 settle=ss(.878,.948,t)
 reset=ss(.948,1.,t)
 a=load*.629+roll*2.465-reset*3.094
 origin=arr(.0,-.067+.194*load-.167*drop-.08*settle+.053*reset,CLUMP-.011+.113*(roll-reset))
 rot=sx(a)@sy(.093*(roll-reset))
 if i:
  fling=sin(pi*ss(.633+.024*i,.895+.017*i,t))
  side=-1 if i==1 else 1
  origin+=arr(.051*side*i,.076+.037*i,.058*(2-i))*fling
  rot=rot@sz(fling*side*.527)
 return transform(rot,ZERO,origin)

def turning(t,inspect=False):
 f=person('spin',t)
 # Crouch beside the furrow, bring the two palms round the sod and
 # turn it towards the knees. Hands lift outwards as the roots fall.
 reach=ss(.176,.521,t)*ss(.978,.799,t)
 lean=.219+.961*reach-.214*ss(.594,.713,t)*ss(.913,.748,t)
 p=arr(.009*cos(t*tau),-.54+.011*sin(t*tau),-.078+.083*reach)
 twist=.066*sin(tau*t+.16)
 trunk(f,p,lean,twist,.047*sin(tau*t),.339-.211*reach,.055*sin(tau*t),True)
 contact=ss(.368,.526,t)*ss(.893,.756,t)
 ground=turn(t)
 centre=sy(pi)@ground[:,3]+arr(.0,.0,CLUMP+OTHER)
 arms=[]
 for k in range(2):
  side=2*k-1
  palm=arr((.241+.043*sin(t*tau+.271*k))*side,.432+.041*cos(t*tau+k),.344+.074*reach)
  aim=centre+arr(.139*side,.012,.007)
  aim[1]=max(.057,aim[1])
  z=mix(palm,aim,reach)+arr(.037*side,.026,.0)*sin(reach*pi)
  roll=.195+contact*.556
  basis=sy(-.266*side)@sx(-.841+.527*reach)@sz(-side*roll)
  arms.append(arm(f,k,z,basis,arr(.217,.748,.087),.538+contact*.706))
 if inspect:return f,centre,arms
 return f

def add_clips(clips):
 clips.append('dig',digging,PERIOD,68)
 clips.append('invert',turning,PERIOD,68)
 clips.append('hold',lambda t:upright('look',t),2.68,15)
 for label in AVOID:
  clips.append('d'+label,lambda t:upright(label,t),.743,12)
