extends RefCounted
## Local joint solutions for a small dog. Native +Z faces forward.
## The pad moves opposite to travel for the support part of a step.
const X=Vector3.RIGHT
const Y=Vector3.UP
const Z=Vector3.BACK
const PELVIS=Vector3(.0,.309,-.151)
const CHEST=Vector3(.0,.302,.166)
const NECK=Vector3(.0,.341,.161)
const CRANIUM=Vector3(.0,.435,.238)
const CHIN=Vector3(.0,.408,.279)
const TAIL=[
	Vector3(.0,.351,-.2),Vector3(.0,.35,-.251),Vector3(.0,.322,-.295),Vector3(.0,.279,-.327),
	Vector3(.0,.227,-.347),Vector3(.0,.177,-.354),Vector3(.0,.134,-.367),Vector3(.0,.111,-.388)]
var bones:Array[Transform3D]=[]
var feet:PackedVector3Array
var contact:PackedFloat32Array
var nose:=Vector3.ZERO
var ground
var where:=Transform3D.IDENTITY
var measure:=1.
var maximum:=1.
var minimum:=1.
var running:=.0
var speed:=.0
var velocity:=Vector3.ZERO
var twist:=.0
var stride:=.0
var clock:=.0
var wave:=.0
var seed:=.0
var turn:=.0

func _init():
	bones.resize(32)
	feet.resize(4)
	contact.resize(4)
func at(j:int,p:Vector3,q:Vector3,b:Basis):
	bones[j]=Transform3D(b,q-b*p)
func member(j:int,a:Vector3,b:Vector3,c:Vector3,d:Vector3):
	var v=b-a
	var u=d-c
	var h=v.normalized()
	var rotation=Basis(Quaternion(h,u.normalized()))
	var f=u.length()/v.length()
	maximum=maxf(maximum,f)
	minimum=minf(minimum,f)
	if absf(f-1.)>.0002:
		var shear=h*(f-1.)
		rotation*=Basis(X+shear*h.x,Y+shear*h.y,Z+shear*h.z)
	at(j,a,c,rotation)

func level(pt:Vector3)->float:
	if not ground:return .0
	var x=where*pt
	return (ground.height(x.x,x.z)-where.origin.y)/measure
static func step_length(v:float)->float:
	return .363+.253*smoothstep(.0,1.01,v)+.348*smoothstep(1.,3.4,v)+.556*smoothstep(3.1,7.2,v)+.371*smoothstep(6.5,9.68,v)

static func landing(fore:bool,right:bool,quick:float,run:float)->float:
	var side=lerpf(.5,.17,run) if right else .0
	if not fore:side+=lerpf(.321,.5,quick)-.067*run
	return side

func limb(i:int,phase:float):
	var fore=i<2
	var s=-1. if i%2==0 else 1.
	var id=9+i*4
	var a=Vector3(s*.05,.302,.166) if fore else Vector3(s*.052,.309,-.151)
	var b=Vector3(s*.055,.2,.104) if fore else Vector3(s*.053,.202,-.092)
	var c=Vector3(s*.05,.07,.134) if fore else Vector3(s*.055,.104,-.188)
	var d=Vector3(s*.051,.022,.15) if fore else Vector3(s*.054,.022,-.177)
	var base=bones[1 if fore else 0]
	var walk=smoothstep(.0,.46,speed)
	var quick=smoothstep(.84,2.19,speed)
	var step=phase+landing(fore,s>0.,quick,running)
	var part=fposmod(step,1.)
	var planted=.644-.176*quick-.219*running-.049*smoothstep(6.5,9.68,speed)
	var swing=clampf((part-planted)/(1.-planted),0.,1.)
	var airborne=sin(PI*swing)
	var offset=.5*planted-part+smoothstep(.0,1.,swing)
	var dt=offset*stride/maxf(.453,speed)
	# Integrate the same angular velocity for the offset of the pad
	# from the spine and for the translation of the spine itself.
	var theta=twist*dt
	var chord=velocity*dt
	if absf(twist)>.001:
		chord=(velocity*sin(theta)+Y.cross(velocity)*(1.-cos(theta)))/twist
	var lead=chord+d.rotated(Y,theta)-d
	var paw=d+lead
	var flex=walk*airborne*(.032+.022*quick+.048*running)
	var foot_pitch=walk*airborne*(.69-1.04*swing+.377*running)
	var paw_rot=Basis(Y,twist*dt)*Basis(X,foot_pitch)
	# Lift enough to accommodate all four pads over a small ridge.
	var height=maxf(level(paw),level(paw+Z*.035)*.987)
	paw.y+=height+flex
	feet[i]=Vector3(paw.x,height+.003,paw.z)
	contact[i]=1.-smoothstep(.0,.041,flex)
	# Solve the distal link on a sphere around the pad. The admissible
	# cone narrows as the wrist approaches the outer reach of the elbow.
	var ankle=c-d
	ankle.z-=lead.z*(.213 if fore else .379)
	ankle.x-=lead.x*.364
	var low=c.distance_to(d)
	ankle=ankle.normalized()
	var shoulder=base*a
	shoulder.z+=lead.z*(.344 if fore else .217)
	shoulder.x+=lead.x*.274
	var first=a.distance_to(b)
	var second=b.distance_to(c)
	var limit=(first+second)*.984
	var axis=shoulder-paw
	var reach=axis.length()
	axis/=maxf(.001,reach)
	var threshold=limit+low*.988
	if reach>threshold:
		reach=threshold
		shoulder=paw+axis*reach
	var cap=(low*low+reach*reach-limit*limit)/(2.*low*maxf(.001,reach))
	var cosine=ankle.dot(axis)
	if cosine<cap:
		var up=(ankle-axis*cosine).normalized()
		ankle=axis*cap+up*sqrt(maxf(0.,1.-cap*cap))
	var wrist=paw+ankle*low
	var gap=wrist-shoulder
	var length=maxf(.012,gap.length())
	var linear=(first*first-second*second+length*length)/(2.*length)
	var outward=gap/length
	var normal=Z*(-1. if fore else 1.)+X*.059*s
	var side=(normal-outward*normal.dot(outward)).normalized()
	var joint=shoulder+outward*linear+side*sqrt(maxf(0.,first*first-linear*linear))
	member(id,a,b,shoulder,joint)
	member(id+1,b,c,joint,wrist)
	member(id+2,c,d,wrist,paw)
	at(id+3,d,paw,paw_rot)

func pose(terrain,tr:Transform3D,size:float,vel:Vector3,angular:float,phase:float,
		seconds:float,personal:float,gaze:float,tilt:float,alert:float,investigate:float,breath:float):
	ground=terrain
	where=tr
	measure=size
	velocity=vel
	twist=angular
	speed=sqrt(vel.length_squared()+.041*twist*twist)
	clock=seconds
	seed=personal
	stride=step_length(speed)
	wave=phase*TAU
	var walk=smoothstep(.0,.51,speed)
	var quick=smoothstep(.87,2.06,speed)
	running=smoothstep(2.4,5.65,speed)
	turn=clampf(angular*.229,-1.,1.)
	var sniff=investigate*(1.-walk)*(1.-alert)
	var blink=1.-smoothstep(.018,.093,absf(fposmod(clock+personal*8.946,3.316+personal*1.744)-.917))
	var pulse=sin(clock*3.133+seed*46.831)
	var step=walk*(.0057+.008*quick)*sin(wave*2.-1.03)*(1.-running)
	var bound=running*sin(wave-.76)
	var sway=sin(wave)*.009*walk*(1.-running*.647)
	var roll=turn*.094*walk
	var yaw=sin(wave)*.084*walk
	var rotation=Basis(Y,-yaw*.72+turn*.258)*Basis(X,-.148*bound-.099*sniff)*Basis(Z,roll)
	var hip_height=level(PELVIS)+step-.013*alert-.009*quick-.014*running-.032*bound-.019*sniff
	var fore_height=level(CHEST)+step-.018*alert-.007*quick-.016*running+.027*bound-.081*sniff
	var back=PELVIS+Vector3(-sway,hip_height,-.011*bound)
	var front=CHEST+Vector3(sway,fore_height+.0026*pulse,.016*bound)
	at(0,PELVIS,back,rotation)
	at(1,CHEST,front,Basis(Y,yaw*.75-turn*.201)*Basis(X,-.112*bound+.163*sniff)*Basis(Z,roll))
	var neck=bones[1]*NECK
	var head_yaw=clampf(gaze,-1.26,1.26)
	var lift=tilt+.044*pulse-.032*alert+.014*walk*sin(2.*wave+.22)
	var neck_axis=Basis(Y,head_yaw*.52)*Basis(X,1.356*sniff+.14*walk+lift*.57)*Basis(Z,roll*.7)
	at(2,NECK,neck,neck_axis)
	var head=bones[2]*CRANIUM
	var cant=(.113*alert+.022)*sin(3.11*clock+seed*14.)*(1.-quick)
	var axis=Basis(Y,head_yaw)*Basis(X,lift+.824*sniff+.05*walk)*Basis(Z,cant+roll*.74)
	at(3,CRANIUM,head,axis)
	nose=bones[3]*Vector3(.0,.424,.391)
	# The ears turn separately and the jaw hinges under the cheek.
	for j in 2:
		var s=1. if j else -1.
		var ear=Vector3(s*.041,.478,.244)
		var eye=Vector3(s*.03145,.4478,.30356)
		var flick=pow(maxf(.0,cos(clock*3.27+seed*29.19+j*4.477)),48.)
		var ear_yaw=.117*sin(clock*.911+j*6.412+seed*28.)-head_yaw*.159
		var ear_back=-.163+.257*alert-.56*running-.296*flick+.085*walk*sin(wave+.71*j)
		var inner=Basis(Y,ear_yaw+s*(.17+.279*flick))*Basis(Z,s*(-.127+.071*alert-.137*running))*Basis(X,ear_back)
		at(4+j,ear,bones[3]*ear,axis*inner)
		var horizontal=Vector3(.774,.0,-.613*s).normalized()
		at(6+j,eye,bones[3]*eye,axis*Basis(horizontal,blink*1.517))
	at(8,CHIN,bones[3]*CHIN,axis*Basis(X,breath*(.141+.058*sin(clock*13.+personal*13.))))
	for i in 4:limb(i,phase)
	var root=bones[0]*TAIL[0]
	var wag=sin(clock*(4.42+personal*.691)+personal*13.)
	var swish=walk*sin(wave-1.16)
	for j in 7:
		var f=j/6.
		var bend=(1.-.56*alert)*(.14+.37*f)*sin(clock*4.416-f*1.35+seed*17.61)
		var sideways=.6*turn+wag*.051+bend+swish*(.134+.217*f)
		var rise=.06-.251*alert+.546*walk+.069*pulse+.113*bound
		var rot=Basis(Y,sideways)*Basis(X,rise+.163*f+.113*sin(f*4.26+clock*2.37))*Basis(Z,sideways*.834)
		at(25+j,TAIL[j],root,rot)
		root=bones[25+j]*TAIL[j+1]

func transfer(data:PackedFloat32Array,slot:int):
	var j=slot*384
	for bone in bones:
		var b=bone.basis
		var p=bone.origin
		data[j]=b.x.x
		data[j+1]=b.y.x
		data[j+2]=b.z.x
		data[j+3]=p.x
		data[j+4]=b.x.y
		data[j+5]=b.y.y
		data[j+6]=b.z.y
		data[j+7]=p.y
		data[j+8]=b.x.z
		data[j+9]=b.y.z
		data[j+10]=b.z.z
		data[j+11]=p.z
		j+=12
