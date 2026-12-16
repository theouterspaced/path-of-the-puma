"""Andean condor and small flocking chiguanco. Curved tapered primaries and
an elbow joint give different wing profiles on the up and down stroke."""
from actor_mesh import *
from gestures import transform,here
from poses import rest
def feather(m,root,end,width,pigment,bone,level=1,camber=.01,drop=.0):
 end=np.asarray(end);root=np.asarray(root)
 step=end-root
 width_axis=unit(np.cross(step,arr(0,1,0)))
 curve=np.array([.0,.61,.91,1.]) if level else np.array([.0,.817,1.])
 p=root+curve[:,None]*step
 p[:,1]+=np.sin(curve*pi)*camber+drop*curve**4
 half=width*np.array([.354,.553,.47,.07] if level else [.453,.55,.022])
 normal=np.broadcast_to(arr(0.,1.,0.),(len(p),2,3)).reshape((-1,3))
 pp=np.stack([p-width_axis*half[:,None],p+width_axis*half[:,None]],1)
 f=grid(2,len(p))
 if np.cross(pp[0,1]-pp[0,0],pp[1,0]-pp[0,0])[1]<0:f=f[:,::-1]
 c=np.array([[.89*col(pigment),1.033*col(pigment)] for t in curve]).reshape((-1,3))
 m.add(pp,f,c,0,bone,normal,two=True)
 if level>=2:
  m.tube(p,.00218,col(pigment)*1.172,0,bone,3)
def condor(m):
 n=m.q(0,1,2)
 black='201e22'
 m.ellip([0,.157,-.038],[.17,.182,.384],black,0,0,n+1)
 m.ellip([0,.196,.206],[.139,.144,.186],'1a1920',0,0,n)
 m.ellip([0,.226,.295],[.142,.143,.086],'edebdc',0,0,max(n,1))
 m.ellip([0,.218,.374],[.072,.075,.116],'913d2b',0,3,n)
 m.ellip([0,.232,.456],[.069,.076,.089],'883d2c',0,3,max(n,1))
 m.ellip([0,.285,.469],[.024,.047,.064],'854330',0,3,n)
 m.tube([[0,.241,.503],[0,.226,.554],[0,.199,.582],[0,.182,.575]],[.04,.026,.012,.002],'9e8b6e',0,3,m.q(4,5,7))
 for k in range(9):
  t=(k-4)/4
  feather(m,[.081*t,.186,-.258],[.27*t,.168,-.63+.045*abs(t)],.084,'24252b',0,n,.011)
 for i,s in enumerate([-1,1]):
  if n:
   m.ellip([.065*s,.255,.475],[.009,.013,.014],'080708',10,3,1)
   m.tube([[s*.058,.065,-.117],[s*.104,.006,-.219],[s*.091,.023,-.357]],.0182,'76594a',0,0,5)
  # Thick shoulder and dark leading edge. Pale coverts on the upper side.
  for base,reach,height,depth,col0 in [(.058,1.176,.0,1.,'211f27'),(.211,1.157,.018,.62,'dedccc')]:
   count=m.q(6,11,19)
   t=np.linspace(.0,1.,count)
   x=s*(base+(reach-base)*t)
   y=.246+.091*t-.043*t**3+height
   front=.254+.074*ss(.253,.844,t)-.128*t**8-.071*(depth<.79)
   back=front-(.533+.118*np.sin(t*2.66)-.139*t**3)*depth
   top=np.column_stack([x,y,front]);bottom=np.column_stack([x,y-.03,back])
   mid=(top+bottom)*.5+arr(0,.075,.0)
   p=np.stack([top,mid,bottom],1)
   bone=np.repeat(wf(1+i,4+i,ss(.737,1.111,abs(x))),3,axis=0)
   ff=grid(3,count)
   if np.cross(p[0,1]-p[0,0],p[1,0]-p[0,0])[1]<0:ff=ff[:,::-1]
   m.add(p,ff,col0,0,bone,two=height==0)
  for j,(x,z) in enumerate([(1.469,.382),(1.555,.255),(1.596,.128),(1.574,-.016),(1.541,-.121),(1.491,-.217),(1.393,-.294),(1.289,-.342),(1.216,-.366),(1.134,-.389)]):
   feather(m,[s*(.92-j*.004),.298,.179-j*.022],[s*x,.333-j*.003,z],.082+j*.009,'27262e' if j%2 else '211e22',4+i,n,.032,.068-j*.005)
  for j in range(m.q(7,13,17)):
   x=.23+.86*j/(m.q(7,13,17)-1)
   feather(m,[s*x,.223+x*.044,.011],[s*(x+.03),.224,-.321-.081*sin(x*1.94)],m.q(.189,.122,.086),('302d33' if j%2 else '25262a'),1+i,n,.036,-.03)
def thrush(m):
 ink='494335'
 k=m.q(0,0,1)
 m.ellip([0,.088,.0],[.045,.05,.081],ink,0,0,k+1,axis=sx(-.32))
 m.ellip([0,.13,.052],[.034,.033,.037],'393730',0,3,k+1)
 m.ellip([0,.076,.033],[.039,.038,.059],'615b49',0,0,k+1,axis=sx(-.31))
 m.tube([[.0,.126,.079],[0.,.123,.104],[.0,.118,.127]],[.012,.008,.001],'e99b27',0,3,5)
 feather(m,[0,.089,-.038],[0,.081,-.16],.05,'38312c',0,k,.007)
 for i,s in enumerate((-1,1)):
  m.ellip([s*.031,.139,.069],[.006,.006,.006],'0d0906',10,3,k)
  m.tube([[s*.014,.071,.0],[s*.023,.036,-.01],[s*.021,.004,.009]],.0038,'835122',0,2*i+6,4)
  for z in (-1,1):
   m.tube([[s*.021,.004,.009],[s*.033,.003,.009+z*.021]],[.0023,.0011],'764e24',0,2*i+6,3)
  m.ellip([s*.043,.107,.002],[.024,.029,.064],'3f3b34',0,1+i,k+1,axis=sy(s*.7))
  n=m.q(3,6,8)
  for j in range(n):
   t=j/(n-1)
   feather(m,[s*.048,.106,.032-.047*t],[s*(.196-.106*t*t),.083,-.042-.076*t],m.q(.056,.033,.022),'352e2b' if j%2 else '433c36',1+i,k,.016)
def models(book):
 book.models('condor',condor)
 book.models('thrush',thrush)
def fly(t,giant=False,glide=False,ground=False):
 h=rest()
 a=t*tau
 fl=.028 if glide else (.451 if giant else 1.09)
 pitch=(.031 if giant else .13)*cos(a)
 if ground:pitch=.411*max(0.,sin(a))**7
 p=arr(.0,.175,.0) if giant else arr(.0,.071,.0)
 b=sx(pitch)
 h[0]=transform(b,p,p)
 q=arr(.0,.216,.32) if giant else arr(.0,.117,.04)
 h[3]=transform(b@sy(.17*cos(a))@sx(pitch*.88),q,here(h[0],q))
 for i,s in enumerate([-1,1]):
  hinge=arr(s*.128,.219,.09) if giant else arr(s*.03,.103,.021)
  if ground:
   m=b@sy(1.27*s)@sz(.064*s)
   m=m@np.diag([.794,.781,.681])
  else:m=b@sz((fl*sin(a)+(.066 if glide else .0))*s)
  h[i+1]=transform(m,hinge,here(h[0],hinge))
  if giant:
   elbow=arr(s*.936,.293,.105)
   angle=.81*fl*sin(a-.94)
   h[i+4]=transform(m@sz(s*angle),elbow,here(h[1+i],elbow))
  else:
   foot=arr(s*.021,.058,.0)
   if not ground:h[2*i+6]=transform(b@sx(.936),foot,here(h[0],foot))
 return h
def add_clips(clips):
 clips.append('thermal',lambda t:fly(t,True,True),4.11,32)
 clips.append('swoop',lambda t:fly(t,True),1.736,32)
 clips.append('flap',lambda t:fly(t),.173,17)
 clips.append('forage',lambda t:fly(t,ground=True),1.37,22)
