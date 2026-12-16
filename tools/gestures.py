"""Procedural animation clips; point-constrained feet and independent fingers/wrists.
A stride follows a constant ground velocity through its load-bearing portion.
The same rig has dedicated translations for the skirt and tunic hems."""
from people import *
import chipping
import companions,tapestry,khipu,fibre,batan,cookery
from poses import Motion,rest
def transform(mat,source,destination):
 return np.column_stack((mat,destination-mat@source))
def here(m,point):return m[:,:3]@point+m[:,3]
def joint2(a,b,c,start,target,pole):
 # Analytic two-link solve in the bend plane. The endpoint is limited
 # to the reach of each arm; lower legs flex through stance.
 x=l0=np.linalg.norm(b-a);l1=np.linalg.norm(c-b)
 aim=target-start
 axis=unit(aim)
 w=unit(pole-axis*np.dot(pole,axis))
 dist=np.clip(np.linalg.norm(aim),abs(l0-l1)+.005,l0+l1-.00043)
 proj=(dist*dist+l0*l0-l1*l1)/(2.*dist)
 joint=start+axis*proj+w*sqrt(max(l0*l0-proj*proj,0.))
 end=start+axis*dist
 return joint,end
# Steps around a passing puma. Directions in the local x,z plane.
AVOID={'aside':(1,0),'across':(-1,0),'retreat':(0,-1),'return':(0,1),'pivot':(0,0)}
def person(action,t,record=False,height=.966):
 paired=action in companions.EXCHANGES
 A=tau*t
 H,C=sin(A),cos(A)
 step=action in ('walk','jog','pack')
 releasing=action in ("leave","withdraw")
 tending=action=="tend"
 rising=action=="rise" or releasing or tending
 kneel=action in ('serve','cook','spin','sit','listen','grind')
 lift=action=='stone'
 greeting=action=='chat'
 avoid=action in AVOID
 wristed=action in ('look','caution') or avoid
 running=action=='jog'
 tools=action in ('weave','reap','stone')
 emote=action=='thank'
 stand=not step and not kneel
 frame=rest()
 # Subtle weight shift in the legs, chest counter-rotation and head tracking
 offset=arr(.013*H,-.004+.0042*C,.0)
 pelvic=arr(0.,HIP,0.)
 pelvis=sy(.021*H)@sz(.008*C)
 lean=.031+.023*H
 twist=.033*C
 roll=.017*H
 nod=.042*sin(2*A)
 look=.173*H+.042*sin(2*A+.39)
 breath=.0056*sin(A-.93)
 if step:
  mass=1. if not running else 1.42
  lean=.076+.029*sin(2*A)+(.124 if running else .121 if action=='pack' else 0.)
  offset=arr(-.026*H,-.041-.019*cos(2*A),-.016)
  if running:offset[1]=-.043-.056*cos(2*A+.723)
  pelvis=sy(.119*C*mass)@sz(.044*H)
  twist=-.138*C*mass
  roll=.063*H
  nod=.025*sin(2*A-.82)-lean*.391
  look=.071*C
  breath=.0
 if greeting:
  twist=.059+.164*H
  lean=.093+.046*sin(2*A+.29)
  nod=.103*sin(3.*A)+.039*sin(2*A)
  look=-.053*C
 if wristed:
  look=.057*H
  nod=.446+.021*H
  offset=arr(.011*C,-.012,-.043)
  lean=-.026+.017*H
 if avoid:
  xdir,zdir=AVOID[action]
  offset+=arr(-.023*H,-.034-.012*cos(A*2.),-.003)
  roll=.036*C
  twist=.083*H
  nod+=.088+.052*C
  lean=-.054+.046*H
  pelvis=sy(.071*C)@sz(.027*H)
 if emote:
  nod=.132+.153*H
  lean=.063+.131*(.6-.4*C)
  look=.063*H
 if kneel:
  offset=arr(.014*C,-.538+.017*H,-.082)
  lean=.236+.064*H
  nod=.273+.108*C
  twist=.093*sin(A+.4)
  look=.142*C
  if action=='cook':
   offset=arr(-.032+.018*H,-.538+.012*C,-.053+.012*H)
   lean=.564+.047*sin(2.*A)
   twist=-.061+.077*sin(A-.43)
   nod=.235+.042*C
   look=.041*H
   roll=.006+.017*C
  if action=='grind':
   angle,reach,draw=batan.pace(t)
   offset=arr(-angle*.076+.024*reach,-.539-.013*reach,.003+.021*reach)
   lean=.742+.077*abs(angle)+.316*reach
   twist=-.115*angle-.216*reach
   roll=.384*angle-.251*reach
   nod=.319+.022*H-.198*reach
   look=-.293*angle+.139*reach
  if action=='listen':
   lean=.094-.016*C
   nod=-.217+.046*H+.075*cos(3.*A)
   look=.119*H+.031*C
   twist=.054*cos(A+.74)
  if action=='sit':lean=.08;nod=.124;look=.27*H
 if action=='weave':
  x,g,s,k=tapestry.field(t)
  high=(height-.888)/.176
  offset=arr(-.032+.062*x,-.031-.027*high-.005*k,.016+.011*H)
  twist=.025+.153*x-.113*g-.034*s
  lean=.137+.125*high+.047*k+.041*s-.038*g
  roll=-.017+.044*k-.014*g
  nod=.412-.051*high+.041*k-.087*g+.016*C
  look=-.225+.274*x+.319*g+.211*s
  frame[27,:,3]=tapestry.tip(t)
  frame[28,:,3]=unit(arr(-.372-.223*x,.536+.23*k-.073*g,-.768+.08*k))
 if action=='reap':
  offset=arr(.051*C,-.163-.092*H,-.11-.023*H)
  lean=.881+.391*H
  twist=.193*C
  nod=.147-.127*H
  look=.12*C
 if lift:
  offset,lean,twist,roll,nod,look=chipping.trunk(t)
 if record and action=='count':
  look=.134*sin(A-.618)
  twist=.056*H
  nod=.316-.232*cos(A-.38)+.045*sin(2.*A)
  lean=.053-.027*C
 if rising:
  # From both knees, transfer weight to the right, step through with
  # the free foot, then drive up and bring the trailing leg underneath.
  ready=ss(.0,.38,t)
  up=ss(.27,.974,t)
  reach=ss(.09,.356,t)*(1.-ss(.59,1.,t))
  weight=sin(t*pi)
  offset=arr(.019+.087*sin(t*tau+.287)*weight,
             -.538+.107*ready+.417*up,
             -.082+.105*reach+.039*up)
  pelvis=sy(-.123*reach)@sz(.038*sin(t*tau))
  lean=.225+.244*reach-.247*up
  if releasing or tending:
   incline=1.-ss(.121,.424,t)
   offset[2]+=.056*incline
   lean+=.419*incline
  nod=.334+.125*up-.19*reach
  look=.062*reach
  twist=-.155*reach
  roll=.039*weight
  breath=.0
 if paired:
  offset,lean,twist,roll,nod,look=companions.posture(action,t)
 root=pelvic+offset
 frame[BODY]=transform(pelvis,pelvic,root)
 s=arr(0,1.023,-.002)
 waist=sy(twist*.65)@sz(roll*.64)@sx(lean*.684)
 block=sy(twist)@sz(roll)@sx(lean)
 frame[SPINE]=transform(waist,pelvic,root)
 frame[CHEST]=transform(block,s,here(frame[SPINE],s)+arr(0,breath,0))
 # Rotate near the base of the skull, preserving shoulder line and balance.
 pivot=arr(0,1.442,.002)
 angle=block@sy(look-twist*.67)@sx(nod)@sz(-roll*.406)
 frame[HEAD]=transform(angle,pivot,here(frame[CHEST],pivot))
 contacts=[]
 for k,side in enumerate((-1,1)):
  reflect=arr(side,1,1)
  u=(t+k*.5)%1.
  a=tau*u
  # Feet
  hip=arr(.094*side,HIP,.004)
  knee=arr(.088*side,KNEE,.014)
  ankle=arr(.086*side,ANKLE,-.028)
  start=here(frame[BODY],hip)
  swing_y=0.
  target=ankle+arr(side*.011,.0,side*.033)
  foot_angle=0.
  theta=.132*side
  if step:
   theta=.045*side
   portion=.389 if running else .561
   contact=.567 if not running else .714
   phase=ss(portion,1.,u)
   t1=sat((u-portion)/(1.-portion))
   swing_y=sin(t1*pi)**1.22
   # The foot continues moving backward for a moment as it leaves the ground.
   z=contact*(.5-u/portion)+phase*contact/portion
   h=swing_y*(.143 if running else .083)
   foot_angle=(.224*sin(t1*tau+.868)+.57)*swing_y if running else swing_y*(.482*sin(t1*tau)+.191)
   # Roll about the toe of the sandal as the heel lifts. The ankle
   # is above and well behind the front edge, also in the packed gait.
   arch=.213 if foot_angle>=0. else .065
   tip=arch*abs(sin(foot_angle))-(ANKLE-.004)*(1.-cos(foot_angle))
   h=max(h,tip)+(.031 if running else .011)*swing_y
   target=ankle+arr(.009*side*sin(a),h,z)
  elif avoid:
   portion=.565
   step_phase=.5*portion-u+ss(portion,1.,u)
   step_up=sin(pi*sat((u-portion)/(1.-portion)))
   foot_angle=.159*step_up
   xtravel=.375 if xdir else .0
   ztravel=.591 if zdir else .0
   dx=xtravel*xdir*step_phase+side*(.054 if xdir else .026)+.018*side*step_up
   dz=ztravel*zdir*step_phase+side*(.066 if xdir else .025)
   # For turning in place lift alternate feet without introducing
   # a forward or backward stride into the contact interval.
   if not zdir and not xdir:dz+=side*.063*H
   target=ankle+arr(dx,.077*step_up,dz)
   theta=.111*side
  elif tools:
   target+=arr(side*.044,.0,side*(.038 if action=='weave' else .143))
  if rising:
   cycle=ss(.012,.397,t) if k==0 else ss(.286,.775,t)
   lift_foot=sin(cycle*pi)
   goal=ankle+arr(.018*side,.0,.047 if not k else -.071)
   heel=arr(.152*side,.091,-.148)
   toe_goal=mix(heel,goal,cycle)
   toe_goal[0]+=side*.075*lift_foot
   toe_goal[1]+=.164*lift_foot
   toe_goal[2]+=(.104 if not k else -.114)*lift_foot
   phase=2.843*(1.-cycle)
   mid,end=joint2(hip,knee,ankle,start,toe_goal,arr(.125*side,.0,1.))
   # Contact is maintained at the kneecap before each foot comes free.
   swing_through=ss(.0,.208,t) if not k else ss(.121,.445,t)
   mid=mix(arr(side*.113,.092,.241),mid,swing_through)
   end=mix(heel,end,swing_through)
   thigh=swing(knee-hip,mid-start)
   shin=swing(ankle-knee,end-mid)
   sole=sy(side*(-.127+.259*cycle))@sx(phase)
   hem=transform(thigh*.839+pelvis*.161,hip,start)
   skirt=transform(shin*.662+thigh*.338,knee,mid*.803+.197*(.5*(start+end)))
   low_hem=transform(np.array([[1.13,0,0],[0,.446,.399],[.0,-.58,1.712]]),arr(.0,.533,.0),arr(.0,.134,.086))
   low_skirt=transform(np.diag([1.21,.44,2.013]),arr(0,.168,0.),arr(.0,.051,-.047))
   frame[HEM+k]=mix(low_hem,hem,ss(.12,.551,t))
   frame[SKIRT+k]=mix(low_skirt,skirt,ss(.12,.551,t))
  elif not kneel:
   mid,end=joint2(hip,knee,ankle,start,target,arr(side*.154,0.,1.))
   thigh=swing(knee-hip,mid-start)
   shin=swing(ankle-knee,end-mid)
   # Downward compression is limited at maximum reach to prevent a leg gap.
   if np.linalg.norm(target-end)<.049:
    mid+=.43*(target-end)
    end=target
    thigh=swing(knee-hip,mid-start)*np.linalg.norm(mid-start)/np.linalg.norm(knee-hip)
    shin=swing(ankle-knee,end-mid)*np.linalg.norm(end-mid)/np.linalg.norm(ankle-knee)
   sole=sy(theta)@sx(foot_angle)
   frame[HEM+k]=transform(thigh*.839+pelvis*.161,hip,start)
   cover=shin*.662+thigh*.338
   frame[SKIRT+k]=transform(cover,knee,mid*.803+.197*(.5*(start+end)))
  else:
   mid=arr(side*.113,.092,.241)
   end=arr(side*.152,.091,-.148)
   thigh=swing(knee-hip,mid-start)
   shin=swing(ankle-knee,end-mid)
   sole=sy(-side*.127)@sx(2.843)
   # Fabric pooling on each side of the thighs
   frame[HEM+k]=transform(np.array([[1.13,0,0],[0,.446,.399],[.0,-.58,1.712]]),arr(.0,.533,.0),arr(.0,.134,.086))
   frame[SKIRT+k]=transform(np.diag([1.21,.44,2.013]),arr(0,.168,0.),arr(.0,.051,-.047))
  contacts.append((start,mid,end))
  frame[THIGH+k]=transform(thigh,hip,start)
  frame[SHIN+k]=transform(shin,knee,mid)
  frame[FOOT+k]=transform(sole,ankle,end)
  # Shoulders, wrist targets and hand rolls for each activity
  shoulder=SHOULDER*reflect;elbow=ELBOW*reflect;hand=WRIST*reflect
  source=here(frame[CHEST],shoulder)
  reach=arr(side*(.254+.006*C),.844+.005*H,.084+.042*sin(a+.5))
  goal=here(frame[CHEST],reach)
  pole=arr(.241*side,-.511,-1.)
  turn=-.094
  if step:
   # Opposite arm swings forward at foot contact
   arc=-cos(a+.008)
   t2=arc*(.324 if not running else .531)
   relaxed=sy(twist)@sx(-t2)
   goal=source+relaxed@arr(.051*side,-.494,.129 if running else .028)
   if running:
    goal=source+relaxed@arr(.082*side,-.341,.198)
    pole=arr(.481*side,-.341,-1.)
   turn=-.09 if running else -.124
   if action=='pack':
    goal=here(frame[CHEST],arr(.11*side,1.195+.043*sin(a),.204))
    pole=arr(.63*side,-.53,-1.)
    turn=-.051
  if greeting:
   if k==0 or C<-.08:
    e=1. if not k else ss(.049,-.673,C)
    p=arr(side*(.193+.048*sin(a*2.)),1.068+.085*sin(2*A+.66),.373+.046*C)
    if k==1:p[1]+=.109
    goal=mix(goal,here(frame[CHEST],p),e)
    pole=arr(.456*side,-.716,-1.)
    turn=.22
  if wristed:
   goal=here(frame[CHEST],arr(.245*side,.928+.013*H,.227))
   turn=-.13
  if emote:
   goal=here(frame[CHEST],arr(.128*side,1.177+.093*H,.196+.037*C))
   pole=arr(.387*side,-.84,-1.)
  if kneel:
   goal=arr(.13*side,.248+.032*sin(a),.341+.028*cos(a))
   pole=arr(.74*side,-.46,-1.)
   turn=-.085
   if action=='grind':
    goal,palm=batan.posture(side,t)
    pole=arr(.661*side,-.474,-.671)
   if action=='cook':
    if k==0:
     goal,palm=cookery.pose(A)
     pole=arr(-.874,-.714,-.49)
    else:
     goal=arr(.188,.322+.021*C,.317+.039*H)
     pole=arr(.462,-.711,-.86)
   elif action=='spin':
    goal,palm=fibre.posture(side,A)
    pole=arr(.511*side,-.633,-.441)
   elif action=='serve':
    goal=arr(.179*side+.065*H,.447+.069*cos(a),.418-.066*H)
  if action=='weave':
   goal,palm=tapestry.posture(side,t,height)
   pole=arr(.781*side,-.533,-.52)
  if action=='reap':
   goal=source+arr(-side*.063,-.343-.112*sin(a),.142+.059*H)
   turn=.24
   pole=arr(.496*side,-.5,-1.)
  if lift:
   goal,palm=chipping.posture(side,t)
   pole=arr(.53*side,-.118,-1.)
  if rising:
   hold=arr(.179*side,.443,.392)
   stand=here(frame[CHEST],arr(.245*side,.928,.227))
   pole=arr(.62*side,-.72,-.593)
   goal=mix(hold,stand,ss(.059,.966,t))
   goal+=arr(.143*side,.052*side,.113)*sin(t*pi)
  if tending and not k:
   draw_spoon=ss(.164,.916,t)
   grip,palm=cookery.pose(.0,1.)
   goal=mix(grip,stand,draw_spoon)
   goal+=arr(-.149,.179,.063)*sin(pi*draw_spoon)
   pole=arr(-.874,-.714,-.49)
  if releasing:
   leave=ss(.124,.364,t)
   hold=arr(side*.216,.688,.648)
   if action=='withdraw' and side>0:hold=arr(.29,.653,.421)
   goal=mix(hold,goal,leave)+arr(.026*side,.136,-.041)*sin(pi*leave)
  if paired:
   reach,pole,turn,fingers=companions.wrist(action,t,side)
   goal=here(frame[CHEST],reach)
  if record:
   grip,palm,goal=khipu.brace(side,A,action!='count',avoid)
   pole=arr(.421*side,-.846,-.429)
  mid,end=joint2(shoulder,elbow,hand,source,goal,pole)
  upper=swing(elbow-shoulder,mid-source)
  lower=swing(hand-elbow,end-mid)
  if lift:upper,lower=chipping.roll_arm(upper,lower,palm,unit(mid-source),unit(end-mid))
  frame[ARM+k]=transform(upper,shoulder,source)
  frame[FORE+k]=transform(lower,elbow,mid)
  frame[HAND+k]=transform(lower@sx(turn)@sy(side*.023)@sz(side*.156),hand,end)
  if record or action in ('spin','grind','weave','stone'):
   frame[HAND+k]=transform(palm,hand,end)
  if not k and action=='cook':
   frame[HAND+k]=transform(palm,hand,end)
  if not k and tending:
   start=Rotation.from_matrix(palm.T@frame[HAND+k,:,:3]).as_rotvec()
   frame[HAND+k]=transform(palm@Rotation.from_rotvec(start*draw_spoon).as_matrix(),hand,end)
  if releasing:
   hold=sx(.142)@sy(-side*pi*.5)@sz(side*pi*.5)
   start=Rotation.from_matrix(hold.T@frame[HAND+k,:,:3]).as_rotvec()
   frame[HAND+k]=transform(hold@Rotation.from_rotvec(start*leave).as_matrix(),hand,end)
  if not record:
   # Flex at the base of the fingers while pinching the drafted yarn.
   v=1.027+.069*sin(A) if action=='spin' else .334 if wristed or rising else .0
   if not k and (action=='cook' or tending):v=1.112 if action=='cook' else mix(1.112,.346,draw_spoon)
   if action=='weave':v=1.144 if side<0 else 1.061
   if action=='grind':v=.965-(.736*batan.pace(t)[1] if side>0 else .0)
   if lift:v=.054 if k else 1.045
   if paired:v=fingers
   base=arr(.219*side,.759,.076)
   grip=frame[HAND+k]
   frame[30+k]=transform(grip[:,:3]@sz(-side*v),base,here(grip,base))
 if action=="grind":batan.prepare(frame,t)
 if record:khipu.anchors(frame,A,action!='count',avoid)
 elif action in ('spin','rise','look') or avoid:fibre.thread(frame,action,A,WRIST,HAND)
 # One moving envelope through the heights of both legs. The lower
 # sections widen during long strides. On kneeling they pool on the ground.
 for j,h in enumerate(DRESS_ROWS):
  if j==6:
   frame[20+j]=frame[BODY]
   continue
  if kneel:
   ynew=[.024,.068,.092,.128,.235,.297][j]+offset[1]*.0
   xscale=[1.11,1.12,1.22,1.19,1.14,1.075][j]
   znew=[.008,.039,.064,.084,.055,-.054][j]
   zscale=[1.999,1.984,2.27,2.15,2.12,1.282][j]
   v=np.array([[xscale,0.,0.],[.0,.928,[.0,.025,.033,.069,.41,.34][j]],[0.,.0,zscale]])
   frame[20+j]=transform(v,arr(.0,h,0),arr(.0,ynew,znew))
   continue
  low=sat((h-ANKLE)/(KNEE-ANKLE));high=sat((h-KNEE)/(HIP-KNEE))
  section=[mix(mix(foot,knee,low),hip,high) for hip,knee,foot in contacts]
  center=.5*(section[0]+section[1])
  delta=section[1]-section[0]
  reach=abs(delta[2])
  extend=1.+reach*(2.21 if j<3 else 2.602)
  tilt=delta[1]*1.94
  facing=np.clip(delta[2]*.733,-.344,.344)
  crossfade=ss(.645,.87,h)
  z=arr(0,h,0.)
  xscale=1.+.245*max(0.,abs(delta[0])-.191)
  yaw=sy(twist*.184)
  ground=arr(center[0],max(.139,center[1]),center[2])
  if avoid:
   xscale+=.162*abs(xdir)+.04
   if xdir:extend=max(1.141,extend)
  if action=='reap' or lift:extend*=1.192
  if running:extend*=1.029
  upper_push=pelvis[:,0]*.169
  v=np.array([[xscale,.0,-.03*facing],[tilt,.99,.0],[facing,.0,extend]])
  lower=transform(v,z,ground)
  frame[20+j]=mix(lower,frame[BODY],crossfade)
  if rising:
   # Extra cloth clearance before the first knee is unweighted.
   lo=[.024,.068,.092,.128,.235,.297][j]
   width=[1.11,1.12,1.22,1.19,1.14,1.075][j]
   front=[.008,.039,.064,.084,.055,-.054][j]
   span=[1.999,1.984,2.27,2.15,2.12,1.282][j]
   v=np.array([[width,0.,0.],[.0,.928,[.0,.025,.033,.069,.41,.34][j]],[0.,.0,span]])
   folded=transform(v,z,arr(.0,lo,front))
   frame[20+j]=mix(folded,frame[20+j],ss(.081,.556,t))
 return frame
def build(clips):
 for label,seconds,samples in [('idle',4.91,42),('walk',.944,32),('jog',.71,32),('pack',.964,32),('look',2.68,24),('chat',4.14,51),('serve',2.715,37),('cook',4.362,68),('spin',4.26,86),('sit',5.412,42),('reap',3.93,38),('stone',2.621,42),('thank',3.816,38)]:
  clips.append(label,lambda t:person(label,t),seconds,samples)
 # Height bands keep both hands at one edge, without changing a person's
 # height as they turn around. See residents.gd for the selection.
 for index in range(7):
  name='weave' if not index else 'weft'+str(index)
  clips.append(name,lambda t:person('weave',t,height=.888+index*.029),5.391,124)
 clips.append("grind",lambda t:person("grind",t),6.36,121)
 clips.append("resting",batan.release,1.,12,loop=False)
 clips.append("leave",lambda t:person("leave",t),.834,33,loop=False)
 clips.append("withdraw",lambda t:person("withdraw",t*13./33.),.834*13./33.,13,loop=False)
 clips.append("tend",lambda t:person("tend",t),.834,43,loop=False)
 clips.append("rise",lambda t:person("rise",t),.834,39,loop=False)
 for label in AVOID:
  clips.append(label,lambda t:person(label,t),.743,26)
 clips.append('listen',lambda t:person('listen',t),6.673,47)
 clips.append('count',lambda t:person('count',t,True),5.854,65)
 clips.append('keeper',lambda t:person('look',t,True),2.68,24)
 for label in AVOID:
  clips.append('k'+label,lambda t:person(label,t,True),.743,26)
if __name__=='__main__':
 clips=Motion()
 clips.append('bind',lambda k:rest(),2.,2)
 build(clips)
 clips.save()
