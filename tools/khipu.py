"""A teaching example, not a copy of a particular surviving khipu.

Four groups of five pendant cords. The last cord in each is a subtotal.
Hundreds and tens are counted with single knots. Units use figure eights
or the number of turns in a long knot. An empty position stands for zero.
The head cord passes through both hands. Five anchors carry the strands
through a change of grip without stretching them from the lower end.
"""
from actor_mesh import *
VALUES=[(126,85,52,38,301),(4,127,31,96,258),(106,207,10,21,344),(73,38,120,47,278)]
HUES=['d3af7c','a2462b','553323','b5743c','eadabb']
assert all(sum(g[:4])==g[4] for g in VALUES)
SPAN=.271
TOP=1.203
Z=.442

def knot_weights(x):
 a=np.clip((np.asarray(x)/SPAN+1.)*2.,.0,4.)
 i=np.minimum(a.astype(int),3)
 return wf(27+i,28+i,a-i)

def ply(m,knots,hue):
 # Three close plies. A closed cross section avoids tiny slivers
 # between separate strands at a distance.
 from scipy.interpolate import CubicSpline
 u=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(knots,axis=0),axis=1))]
 spline=CubicSpline(u,knots,bc_type='natural')
 n=368
 t=np.linspace(.0,u[-1],n)
 p=spline(t)
 ray=unit(spline(t,nu=1))
 base=ortho(ray[0])
 tangent=[]
 for d in ray:
  base=unit(base-np.dot(d,base)*d)
  tangent.append(base)
 tangent=np.asarray(tangent)
 top=np.cross(ray,tangent)
 # Bend-dependent corrections to the turns at both free ends.
 seg=12
 theta=np.linspace(.0,tau,seg,endpoint=False)[None,:]
 angle=t[:,None]*tau/.0267
 k=theta+angle
 ring=tangent[:,None,:]*np.cos(k)[:,:,None]+top[:,None,:]*np.sin(k)[:,:,None]
 radius=.00479*(1.+.106*np.sin(3.*theta))
 v=p[:,None,:]+ring*radius[:,:,None]
 color=hue[None,None,:]*(.899+.081*np.sin(3.*theta)+.028*np.cos(theta+.473))[:,:,None]
 color=color*(1.+.033*np.sin(171.*t))[:,None,None]
 a=np.around(np.clip((p[:,0]/SPAN+1.)*.5,.0,1.),8)
 v=v.reshape((-1,3))
 f=grid(seg,n,False,True)
 m.add(v,f,color.reshape((-1,3)),0,np.repeat(knot_weights((a*2.-1.)*SPAN),seg,axis=0))

def strings(m):
 q=m.quality
 # At long range the individual cords disappear below a pixel.
 if q==0:return
 rng=random.Random(43875)
 cr=col('d2ae79')
 anchors=np.linspace(-SPAN,SPAN,17)
 main=np.array([arr(x,TOP,Z) for x in anchors])
 # The two ends hang beyond the thumbs.
 left=arr(-SPAN,TOP,Z)+np.array([[-.064,-.192,.037],[-.071,-.119,.041],[-.062,-.042,.025],[-.038,-.009,.012]])
 right=arr(SPAN,TOP,Z)+np.array([[.056,-.014,.0],[.073,-.056,-.008],[.077,-.094,-.005],[.073,-.172,.024]])
 main=np.concatenate((left,main,right))
 if q==2:ply(m,main,cr)
 else:m.tube(main,.0052,.926*cr,0,knot_weights(main[:,0]),4,True)
 if q==2:
  for z in (left[0],right[-1]):
   a=knot_weights(z[0])
   m.ellip(z+[.0,.007,.0],[.0069,.012,.0069],cr*.74,0,a,1)
   for j in range(3):
    t=np.linspace(.0,tau,15)
    loop=np.stack([.006*np.cos(t),.0034*j+.0041+.0021*np.sin(t),.006*np.sin(t)],axis=1)
    m.tube(z+loop,.00286,cr*(.88+.053*j),0,a,5)
   for j in range(6):
    d=arr(.003*cos(j*1.047),.0,.003*sin(j*1.047))
    m.tube([z+d,z+d*1.28-arr(.0,rng.uniform(.009,.024),.0)],[.0017,.00053],cr,0,a,4)
  for z in (left[-1],):
   m.tube(z+np.array([[.0,.0,.0],[.014,.005,.011],[.028,.008,.027],[.022,.006,.047],[.007,.002,.04],[.0,.0,.0]]),.0045,cr,0,knot_weights(z[0]),6)
 for group,values in enumerate(VALUES):
  for k,value in enumerate(values):
   hue=col(HUES[(group*2+k)%5])
   x=(group-1.5)*.11+(k-2)*.0182
   length=rng.uniform(.413,.518)
   lean=rng.uniform(-.034,.039)
   arch=rng.uniform(-.029,.027)
   depth=rng.uniform(-.043,.047)
   shift=rng.uniform(.0,6.28)
   radius=rng.uniform(.00212,.00278) if q==2 else .0035
   a=knot_weights(x)
   def cord(t):
    # Hang from the hitch, with a little lateral curl near the tip.
    h=t/length
    return arr(x+(lean*t+.0051*sin(13.*t+shift)+.0024*sin(27.*t))*h,TOP-t,
               Z+(arch*sin(t*9.)+depth*h+.0031*sin(t*21.+shift))*h)
   ts=np.linspace(.0,length,m.q(2,5,17))
   m.tube([cord(t) for t in ts],radius,hue,0,a,m.q(3,3,6),True)
   if q<2:continue
   # Each pendant doubles back over the main cord.
   loop=arr(x,TOP,Z)
   turn=np.linspace(-.831*pi,.83*pi,13)
   m.tube(loop+np.stack([.0033*turn/pi,.0075*np.cos(turn),.0076*np.sin(turn)],axis=1),.0028,hue,0,a,6)
   m.ellip(cord(.009),[.0043,.0062,.0043],hue*.91,0,a,1)
   # Roughly aligned bands of knots. Extra geometry only at close range.
   for row,power in enumerate((100,10,1)):
    digit=value//power%10
    h=.107+.109*row+rng.uniform(-.007,.007)
    if digit==0:continue
    if power>1:
     for j in range(digit):
      b=cord(h+j*.0119)
      m.ellip(b,(.0056,.0052,.0054),hue*.84,0,a,1)
      m.tube(b+np.array([[-.002,.005,.0],[-.005,.002,.003],[-.003,-.001,.005],[.003,-.002,.005],[.005,-.003,.003],[.002,-.005,.0]]),
             radius*.86,hue,0,a,5)
    elif digit==1:
     b=cord(h)
     t=np.linspace(.0,tau,19)
     m.tube(b+np.stack([.0043*np.sin(2*t),.0076*np.cos(t),.0024*np.sin(t)],axis=1),radius,hue,0,a,6)
    else:
     t=np.linspace(.0,tau*digit,digit*7+1)
     twist=np.stack([.0044*np.cos(t),-.0042*t/tau,.0044*np.sin(t)],axis=1)
     path=np.array([cord(h-y) for y in twist[:,1]])
     twist[:,1]=0.
     m.tube(path+twist,radius,hue,0,a,5)
   m.ellip(cord(length),(.0021,.0042,.0021),hue*.88,0,a,0)

def brace(side,wave,alert,stepping):
 # The axis in a relaxed hand runs from the wrist towards -Y.
 palm=sx(-1.297+(.092 if alert else .05*sin(wave*2.)))@sy(-side*1.522)
 if alert:
  center=arr(.0,1.124,.378)
  delta=arr(.257,.038,.027)
  if stepping:
   center+=arr(.015*sin(wave),-.021+.014*cos(2*wave),.012*cos(wave))
   delta+=arr(.0,.015*cos(wave),-.019*sin(wave))
 else:
  center=arr(.039*sin(wave),TOP+.053*cos(wave)-.028*cos(2.*wave),Z-.026+.022*sin(2.*wave))
  delta=arr(.262+.008*sin(2*wave),.046*sin(wave+.74),-.028*sin(wave))
 target=center+delta*side
 return target,palm,target-palm@arr(-.024*side,-.083,.013)

def anchors(frame,wave,alert,stepping):
 a=brace(-1,wave,alert,stepping)[0]
 b=brace(1,wave,alert,stepping)[0]
 width=np.linalg.norm(b-a)
 slack=.034+.77*max(.0,.532-width)
 for k in range(5):
  t=k*.25
  f=4*t*(1.-t)
  q=mix(a,b,t)-arr(.0,f*slack,.0)
  # The hanging cords lag behind the small side-to-side motion.
  drift=.027 if stepping or not alert else .0
  spin=sz(-drift*cos(wave-.6*t))@sx(1.2*drift*sin(2.*wave+t))
  frame[27+k]=np.column_stack((spin,q-spin@arr((2.*t-1.)*SPAN,TOP,Z)))
