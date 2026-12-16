extends Node3D
## Live gait synthesis for a digitigrade quadruped. All lengths are in metres.
## The paws move in support/recovery cycles. The forearm and shin fit the
## chosen contacts analytically, keeping the facing of the elbow and stifle.
const X=Vector3.RIGHT
const Y=Vector3.UP
const Z=Vector3.BACK
var flex
var approaching:=0.
var prior_air:=0.
var last_flight:=0.
var departing:=false
var push:=.0
var launch_speed:=.0
var launch_pose=[]
var calm_neck:=Basis.IDENTITY
var calm_face:=Basis.IDENTITY
var stride=preload("res://scripts/stride.gd").new()
var rig:Skeleton3D
var morphology:Dictionary
var freeze_pose:Array[Transform3D]=[]
var neck:Vector3
var head:Vector3
var ear:Vector3
var eye:Vector3
var legs:Array=[]
var vertebrae:Array[Vector3]=[]
var clock:=0.
var elapsed:=0.
var turn:=0.
var look:=Vector2.ZERO
var alert:=0.
var wading:=0.
var lap_draw
var sip=preload("res://scripts/lapping.gd").new()
var trill:=0.
var shake:=-1.
var shake_wave:=.0
var shake_turn:=.0
var landing:=0.
var rest:=0.
var reach_out:=0.
var hips_down:=0.
var paw_rise:=[0.,0.,0.,0.]
var trail_ground:=0.
var wall_side:=0.
var wall_bend:=0.
var bow:=.0
var uncurl:=.0
var across:=Vector3.ZERO
var low_wall:=.0
var high_wall:=.0

var glance:=Vector2.ZERO
var aim:=Vector2.ZERO
var fixation:=Vector2.ZERO
var mat:ShaderMaterial
var prints=[Vector3.ZERO,Vector3.ZERO,Vector3.ZERO,Vector3.ZERO]
var planted=[true,true,true,true]
var offsets=[0.,0.,0.,0.]
var footfall:Callable
var attention:=0.0
var tracked:=Vector2.ZERO
var following:=Vector2.ZERO
var easing:=.0
var memory:=0.
var tailMotion=PackedFloat32Array()

func inside(p:Vector3,margin:float)->Vector3:
	var x=p.dot(across)
	return p+across*(clampf(x,low_wall+margin,high_wall-margin)-x)

# Shorten a link's projection on the wall normal, conserving the
# chord. The neck arcs up and the muzzle tilts towards the ground.
func arc_clear(v:Vector3,n:Vector3,available:float,vertical:float)->Basis:
	var past=v.dot(n)
	if past<=available+.0001:return Basis.IDENTITY
	var chord=v.length()
	var projection=clampf(available/chord,-.77,.9998)
	var lateral=v.slide(n)/chord
	var axis=Y.cross(n)
	var peer=axis*lateral.dot(axis)
	var bias=peer+Y*(.29*lateral.y+vertical*sqrt(maxf(.0,1.-projection*projection-lateral.dot(peer))))
	var tangent=lateral.lerp(bias,smoothstep(.0,.283,past/chord-projection))
	if tangent.length_squared()<.0001:tangent=Y*vertical
	var aim=n*projection+tangent.normalized()*sqrt(1.-projection*projection)
	return Basis(Quaternion(v/chord,aim))

func vec(x:Array)->Vector3:
	return Vector3(x[0],x[1],x[2])
func bind(skeleton:Skeleton3D,d:Dictionary)->void:
	rig=skeleton
	morphology=d
	head=vec(d.head)
	neck=vec(d.neck)
	ear=vec(d.ear)
	eye=vec(d.eye)
	for group in d.legs:
		var bones:Array[Vector3]=[]
		for item in group: bones.append(vec(item))
		legs.append(bones)
	for joint in d.tail: vertebrae.append(vec(joint))
	tailMotion.resize(vertebrae.size())
	mat=skeleton.get_node("Coat").mesh.surface_get_material(0)
	frame(0.,0.,0.,0.,0.,0.)

func bend(idx:int,origin:Vector3,target:Vector3,rotation:Basis)->Transform3D:
	var pose=Transform3D(rotation,target-rotation*origin)
	rig.set_bone_pose(idx,pose)
	return pose

func align_segment(idx:int,a:Vector3,b:Vector3,c:Vector3,d:Vector3,extend:=true,spin:=Basis.IDENTITY):
	var v=b-a
	var u=d-c
	var q=spin*Basis(Quaternion(v.normalized(),(spin.transposed()*u).normalized()))
	if extend and absf(v.length_squared()-u.length_squared())>.00004:
		var h=v.normalized()
		var stretch=h*(u.length()/v.length()-1.)
		q*=Basis(X+stretch*h.x,Y+stretch*h.y,Z+stretch*h.z)
	bend(idx,a,c,q)

func track_motion(desired:Vector2,dt:float,slow:float)->Vector2:
	# Critical damping gives the head a slightly later, heavier response
	# than the eyes. Limit angular speed when a crossing suddenly brings
	# a different figure into view on the other side of the animal.
	if dt<=.0:
		easing=.0
	elif attention>.0:
		easing=lerpf(.274,.545,slow)
	else:
		easing=maxf(.0,easing-dt)
	if easing<=.0:
		tracked=desired
		following=Vector2.ZERO
		return desired
	var freq=29.12
	var gap=tracked-desired
	var drift=(following+gap*freq)*dt
	var gain=exp(-dt*freq)
	following=((following-drift*freq)*gain).limit_length(2.96)
	var endpoint=desired+(gap+drift)*gain
	tracked=tracked.move_toward(endpoint,2.96*dt)
	return tracked.lerp(desired,1.-smoothstep(.0,.216,easing))

static func length_at(speed:float)->float:
	# At a creep it is the length of the step that shortens first.
	var a=minf(.087+speed*.839,lerpf(.706,1.159,smoothstep(.15,2.05,speed)))
	a=lerpf(a,2.24,smoothstep(1.72,5.3,speed))
	return lerpf(a,4.78,smoothstep(4.45,11.,speed))

func tick(dt:float,speed:float,air:float,vy:float,crouch:float,body:Transform3D):
	if air>.0 and air>prior_air and prior_air<=.0:
		launch_pose=stride.prior.duplicate()
		departing=stride.initialized
	if air<prior_air:departing=false
	if air>=prior_air:
		# A low lintel can brake the torso in a single physics tick.
		# Let the extension of the paws dissipate over the next few.
		if prior_air>.0 and last_flight>.11 and launch_speed>.0:
			last_flight=maxf(vy,last_flight-dt*85.1)
		else:last_flight=vy
	var touching=prior_air>.99 and air<prior_air and approaching>.89
	prior_air=air
	stride.advance(dt,body,speed,air)
	speed=lerpf(speed,stride.stride_speed,.88)
	if stride.initial and stride.start<.045:clock=.324
	var airborne=(air if departing else .0)
	var freq=speed/length_at(speed)*(1.-.83*airborne)
	if touching:clock=.0
	clock=fposmod(clock+dt*freq,1.)
	frame(clock,speed,dt,air,last_flight if air>.0 else vy,crouch)
	stride.advancing=false

static func guided(from:Basis,to:Basis,rate:float)->Basis:
	var a=from.get_rotation_quaternion()
	var b=to.get_rotation_quaternion()
	var diff=a.angle_to(b)
	if diff<=rate:return to
	return Basis(a.slerp(b,rate/diff))

func frame(phase:float,speed:float,dt:float,air:float,vy:float,crouch:float):
	elapsed+=dt
	var t=elapsed
	var w=phase*TAU
	var move=smoothstep(.015,1.24,speed)
	var step_size=smoothstep(.014,.157,speed)
	var trot=smoothstep(1.65,4.25,speed)
	var run=smoothstep(4.45,8.64,speed)
	var step=move*(1.-air)
	var slow=1.-move
	var bend_legs=clampf(crouch+landing,0.,1.)*(1.-air)*(1.-wading)
	var launch=smoothstep(-5.4,6.,vy)
	var pitch=air*(launch-.48)*.62
	# In a leap the spine opens, then flexes as the hind legs
	# gather beneath it. Keep an ordinary drop free of this impulse.
	var progress=clampf(.5-.5*vy/maxf(.1,launch_speed),.0,1.)
	var arc_weight=air if launch_speed>.0 and dt>.0 else .0
	var drive=smoothstep(.071,.242,progress)*(1.-smoothstep(.272,.541,progress))
	var gather=smoothstep(.276,.612,progress)*(1.-smoothstep(.609,.875,progress))
	var brace=smoothstep(.637,.887,progress)*(1.-smoothstep(.858,1.,progress))
	var flare=arc_weight*smoothstep(1.5,8.33,speed)
	pitch+=arc_weight*(.083*drive-.048*gather)
	var sit=smoothstep(.0,1.,rest)*slow*(1.-air)
	var extend=smoothstep(.0,1.,reach_out)*slow*(1.-air)
	hips_down=sit
	var pulse=sin(t*2.86+sin(t*.7)*.38)
	var sway=sin(w-.5)
	var rock=sin(w*2.-1.32)
	var curve=turn*.114
	# The twist starts in the neck. The chest and hips follow a
	# fraction of a beat later while all four paws hold their contacts.
	var shake_scale=(1.-smoothstep(.095,2.7,speed))*(1.-air)*(1.-wading)*(1.-bend_legs)*(1.-alert)
	var bracing=.0
	var shake_hip=.0
	var shake_chest=.0
	shake_turn=.0
	shake_wave=.0
	if shake>=.0 and shake_scale>.0:
		var angle=TAU*(shake*4.24-.681*shake*shake-.265)
		bracing=shake_scale*smoothstep(.0,.15,shake)*(1.-smoothstep(.758,1.054,shake))
		shake_wave=bracing*smoothstep(.048,.149,shake)*(1.-smoothstep(.664,.933,shake))
		shake_turn=sin(angle)*shake_wave
		shake_hip=sin(angle-2.31)*shake_wave
		shake_chest=sin(angle-1.24)*shake_wave
	var compression=push*(1.-smoothstep(.075,.5,air))
	var hip_delta=Vector3(.014*sway*(1.-run)*step,-bend_legs*.153+slow*pulse*.003,0.)
	var chest_delta=Vector3(-hip_delta.x*.85,-bend_legs*.177+slow*pulse*.005,0.)
	hip_delta.y+=step*lerpf(-.012-.011*rock,-.015+.056*cos(w-.67),run)-.314*pitch
	chest_delta.y+=wading*.041+step*lerpf(-.022-.013*rock,-.028+.059*cos(w+1.95),run)+.314*pitch
	hip_delta.z-=step*run*maxf(0.,-sin(w))* .071
	chest_delta.z+=step*run*maxf(0.,-sin(w))*.054
	# The lumbar spine inclines from the seated pelvis to the raised
	# chest. The forepaws remain under the shoulders as the weight shifts.
	hip_delta+=sit*Vector3(.003,-.370,.033)+extend*Vector3(.0,.02,.033)
	chest_delta+=sit*Vector3(.0,.008,.145)+extend*Vector3(.0,-.286,.009)
	hip_delta+=Vector3(-shake_hip*.018,-bracing*.029,.0)
	chest_delta+=Vector3(-shake_chest*.029,-bracing*.069,.0)
	# The last pressure is under the pelvis, then the back unfurls.
	hip_delta.y-=.056*compression
	chest_delta.y-=.051*compression
	hip_delta.z-=.018*compression
	var drink=smoothstep(.0,1.,sip.amount)
	if drink>.0:
		hip_delta+=Vector3(.0,-.022,-.015)*drink
		chest_delta+=Vector3(.0,-sip.shoulder,-.029)*drink
	var flank_delta=(hip_delta+chest_delta)*.5
	flank_delta.y+=step*run*(-sin(w)*.041)
	flank_delta.z+=sit*.039
	flank_delta.y+=sit*.012-extend*.046
	flank_delta.x+=.011*sway*step+turn*.022
	flank_delta.y+=flare*(.044*gather-.022*drive)
	var yaw=(.056-.025*run)*cos(w)*step
	var roll=turn*.104+step*sway*.038*(1.-run)
	var flexion=step*run*-.26*sin(w)
	flexion+=flare*(.12*gather-.071*drive)
	var pelvis=Vector3(0.,.549,.331)
	var breast=Vector3(0.,.537,-.326)
	var center=Vector3(0.,.535,0.)
	# Fit the spine to a circular arc in a tight turn. The shoulders
	# lead into the bend, the pelvis lags and the ribs move outward.
	var coil=bow*(1.-air)*(1.-sit)*(1.-extend)
	var angle_spine=coil*1.21
	var tension=absf(coil)
	if tension>.001:
		var draw=.331*(1.-sin(angle_spine)/angle_spine)+tension*.036
		var side_step=.331*(1.-cos(angle_spine))/angle_spine
		var move_out=coil*.079
		var footshift=move_out-side_step
		chest_delta+=Vector3(footshift,-.034*tension,draw)
		hip_delta+=Vector3(footshift,-.027*tension,-draw)
		flank_delta+=Vector3(move_out,.018*tension,0.)
		curve=angle_spine+curve*.175
	var qa=Basis(Y,-yaw-curve)*Basis(X,pitch+flexion+.36*sit-.39*extend)*Basis(Z,roll*.84+.174*shake_hip)
	var qb=Basis(Y,curve+yaw)*Basis(X,pitch-flexion*.7+.509*sit-.275*extend)*Basis(Z,roll+.273*shake_chest)
	var qc=Basis(Z,-roll*.81+.114*(shake_hip+shake_chest))*Basis(X,atan2(chest_delta.y-hip_delta.y,.66))
	var confined=across!=Vector3.ZERO and flex and dt>0.
	if confined:
		hip_delta=inside(pelvis+hip_delta,.242)-pelvis
		chest_delta=inside(breast+chest_delta,.222)-breast
	var A=bend(0,pelvis,pelvis+hip_delta,qa)
	bend(1,center,center+flank_delta,qc)
	var B=bend(2,breast,breast+chest_delta,qb)
	# The head stays substantially steadier than the shoulders. Occasional
	# turns, ear twitches & independent blinking provide a quiet idle cycle.
	var curiosity=pow(maxf(.0,cos(t*.81-.4)),7)*sin(t*1.09)
	var gaze=clampf(lerpf(look.x+.18*turn+slow*curiosity*.86,glance.x,attention),-1.,1.)
	var tilt=lerpf(look.y,glance.y,attention)
	var head_direction=track_motion(Vector2(gaze,tilt),dt,slow)
	gaze=head_direction.x
	tilt=head_direction.y
	if flex and dt>.0 and slow>.23 and absf(gaze)>.091 and not confined:gaze*=lerpf(1.,flex.look_space(gaze),slow)
	var dip=slow*(.049*sin(t*1.83)+.37*pow(maxf(.0,sin(.68*t-1.12)),9.))
	dip*=(1.-wading)*(1.-extend*.9)*(1.-.924*attention)
	dip=lerpf(dip,.331,bracing)
	gaze*=1.-bracing*.84
	var sn=Basis(Y,gaze*.49)*Basis(X,.15*slow-.35*move-.54*bend_legs-dip+pitch*.54+alert*.31+wading*.415+sit*.463-extend*.56)*Basis(Z,roll*.35)
	if stride.advancing:sn=guided(calm_neck,sn,dt*7.34)
	calm_neck=sn
	if shake_wave>.0:sn=sn*Basis(Y,.087*shake_chest)*Basis(Z,.273*shake_turn+.191*shake_chest)
	if tension>.001:sn=Basis(Y,angle_spine)*sn
	var skull=B*neck+sn*(head-neck)
	skull.y+=step*lerpf(.011*rock,-.034*cos(w+1.95),run)
	var breathe=.017*pulse+.015*rock*step
	var face=Basis(Y,gaze)*Basis(X,tilt*(1.-wading)-.084*move+wading*.138-dip*.9-.114*bend_legs+breathe+pitch*.36+alert*.32-.003*sit-.218*extend)*Basis(Z,roll*.24+curiosity*.051*slow)
	if stride.advancing:face=guided(calm_face,face,dt*6.947)
	calm_face=face
	if tension>.001:face=Basis(Y,angle_spine*1.11)*face
	if shake_wave>.0:face=face*Basis(Y,shake_turn*.148)*Basis(Z,shake_turn*.928)
	if drink>.0 and dt>.0 and flex:
		if sip.ready:sip.solve(flex.to_world,B*neck,head,neck)
		sn=sn.slerp(sip.neck_pose,drink)
		skull=B*neck+sn*(head-neck)
		face=face.slerp(sip.gaze_pose,drink)
	if flex and dt>.0:
		var muzzle=skull+face*(Vector3(0.,.648,-.824)-head)
		var avoid=Vector3.ZERO
		if confined:
			var anchor=B*neck
			var chord=skull-anchor
			var end=muzzle-skull
			var wall=muzzle.dot(across)
			var mid=skull.dot(across)
			var toward=wall-mid>.0 if absf(wall-mid)>.07 else mid>(low_wall+high_wall)*.5
			var n=across if toward else -across
			var edge=high_wall if toward else -low_wall
			var gap=edge-anchor.dot(n)
			var press=smoothstep(.687,.324,gap)*smoothstep(.011,.954,end.dot(n)/end.length())
			if press>.0:
				var lift=Basis(chord.slide(Y).normalized().cross(Y),press*1.173)
				sn=lift*sn
				chord=lift*chord
				skull=anchor+chord
				face=face*Basis(X,-press*.367)
				end=face*(Vector3(0.,.648,-.824)-head)
			var need=chord.dot(n)+end.dot(n)-gap+.071
			var available=minf(gap-.222,chord.dot(n)-.73*maxf(.0,need))
			var arc=arc_clear(chord,n,available,.86)
			skull=anchor+arc*chord
			sn=arc*sn
			face=arc_clear(end,n,gap-(skull-anchor).dot(n)-.077,-1.)*face
			flex.guard=flex.guard.move_toward(Vector3.ZERO,dt*13.)
		else:
			avoid=flex.head(muzzle,dt,skull-sn*(head-neck),sn*(head-neck),muzzle-skull)
		if avoid.length_squared()>.00001:
			var arc=Basis(Y,avoid.x*.8)*Basis(X,avoid.y)
			var adjust=Vector3(0.,.0,avoid.z)
			skull+=arc*(sn*(head-neck))-sn*(head-neck)+adjust
			sn=arc*sn
			face=Basis(Y,avoid.x)*Basis(X,avoid.y*.596)*face
		# Blend back from the last world pose, including on the few
		# frames after an opening when only one side is constrained.
		if confined:uncurl=.198
		if uncurl>.0:
			uncurl=maxf(.0,uncurl-dt)
			var neck_turn=guided(flex.keep*rig.get_bone_pose(3).basis,sn,dt*23.1)
			var link=skull-B*neck
			skull=B*neck+neck_turn*(sn.transposed()*link)
			sn=neck_turn
			face=guided(flex.keep*rig.get_bone_pose(4).basis,face,dt*20.14)
	bend(3,neck,B*neck,sn)
	var H=bend(4,head,skull,face)
	var jaw=Vector3(0.,.633,-.639)
	var opening=trill*.35+run*(.059+.04*sin(t*7.3))
	opening+=.207*sip.parted*drink
	bend(36,jaw,H*jaw,face*Basis(X,-opening))
	var blink=1.-.999*pow(maxf(0.,cos(t*1.62+2.3+.79*sin(t*.57)+.52*sin(.296*t))),148.)
	blink*=(1.-.596*extend)*(1.-bracing)*(1.-.264*drink)
	for j in 2:
		var signx=1. if j==0 else -1.
		var side=Vector3(signx,1.,1.)
		var E=ear*side
		var twitch=pow(maxf(.0,cos(t*2.67+j*.49)),16.)*sin(t*11.+j)
		# The nearer pinna turns first. The other stays more nearly
		# forward as the eyes settle and the head catches up.
		var ear_yaw=clampf(aim.x-gaze+.216*gaze,-.36,.36)
		var swivel=attention*ear_yaw*(.995 if aim.x*signx<.0 else .447)
		twitch*=1.-.712*attention
		bend(5+j,E,H*E,face*Basis(X,-.37*run-.21*air+twitch*.28-.438*bracing)*Basis(Y,signx*(.19*twitch-.15*alert)+swivel)*Basis(Z,signx*(.112*alert-.09-.157*run+twitch*.24)+.221*shake_chest))
	# Small changes of fixation accompany the larger movements of the
	# head. Both pupils track the same direction, even with the lids down.
	var scan=slow*(1.-extend)*(1.-alert)*smoothstep(.27,.51,cos(t*1.89+.727*sin(t*1.07)))
	scan*=1.-.91*attention
	var target_x=-gaze*.152-turn*.069+sin(t*1.62)*.088*scan-(aim.x-gaze)*.71*attention
	var target_y=(tilt-dip*.7)*.31+sin(t*2.23)*.039*scan+(aim.y-tilt)*.712*attention
	fixation=Vector2(clampf(target_x,-.222,.222),clampf(target_y,-.154,.154))
	if drink>.0:fixation=fixation.lerp(Vector2(.0,-.097),drink)
	if mat:mat.set_shader_parameter("focus",fixation)
	# The corneas remain still. A pair of independently weighted lids
	# wraps over the eyes, preserving the slant between their corners.
	var shut=1.-blink
	bend(7,eye,H*(eye+Vector3(.0,-.01084,-.00491)*shut),face)
	bend(8,eye,H*(eye+Vector3(.0,.00978,-.00477)*shut),face)
	# Walk is a four-beat lateral sequence, trot couples diagonals, gallop
	# places both hind feet under the body before the next reach.
	var behind=lerpf(.226,.49,trot)
	var support=lerpf(lerpf(.633,.365,trot),.191,run)
	var distance=length_at(speed)
	# The contact patch travels the full ground distance under the body.
	# Shorten the stance time as the gait opens into an aerial gallop.
	support=minf(support,lerpf(.753,.71,run)/distance)
	var sweep=.5*support*distance
	for j in 4:
		var fore=j<2
		var side=1. if j%2==0 else -1.
		var idx=9+4*j
		var a:Vector3=legs[j][0]
		var b:Vector3=legs[j][1]
		var c:Vector3=legs[j][2]
		var d:Vector3=legs[j][3]
		var fc=(-behind if not fore else 0.)+(.5 if side<0. else 0.)
		var gallop=[.0,.118,-.433,-.326][j]
		var off=lerp_angle(fc*TAU,gallop*TAU,run)/TAU
		var fp=fposmod(phase-off,1.)
		var s=stride.tempo(j,fp,support,dt*speed/distance*(1.-.83*air))
		var height=sin(s*PI)
		var reach=sweep*(4.*minf(stride.phase[j],.5)-1.) if stride.advancing else sweep*(2.*minf(fp/support,1.)-1.)
		var toe=.0
		if s>0.:
			# Match velocity through toe-off and touchdown. The rebound
			# is quicker when the limb is already close to full extension.
			var rebound=.72+2.11*trot+5.75*run
			if fore:rebound+=3.96*trot+22.4*run
			var push=distance*(1.-support)/(1.+rebound*s*(1.-s))
			reach=sweep*(1.-2.*s*s*(3.-2.*s))+push*s*(s-1.)*(2.*s-1.)
			toe=height*(-1.08+.91*s)*(1. if fore else .79)
		reach=reach*step_size
		var lift=pow(maxf(height,0.),1.23)*lerpf(.107,.209,trot)*lerpf(move,step_size,.337)
		lift+=height*run*.038
		# Keep the returning forepaw below the sternum until it passes
		# the chest. The main lift comes as the wrist rolls forward.
		if fore:
			var return_arc=lerpf(.537,.963,smoothstep(.289,.765,s))
			return_arc+=.395*(1.-smoothstep(.0,.19,s))
			lift*=lerpf(1.-bend_legs*.221,return_arc,trot)
		var arc=(.96-.39*bend_legs)
		var leap_gain=lerpf(.3,1.,smoothstep(.4,6.9,speed))
		var target=lerpf(-.187,-.382,launch)*leap_gain if fore else lerpf(-.149,.505,launch)*leap_gain
		var flying_height=.083+.119*launch if fore else .144+.052*launch
		# Hold a small lead between the left and right paws. The
		# hind pastern unfolds after the thigh as the back straightens.
		if arc_weight>.0:
			if fore:
				target+=flare*(.094*gather-.045*drive-.089*brace-.041*side)
				flying_height+=arc_weight*(.089*gather-.025*brace+.018*side)
			else:
				target+=flare*(.176*drive-.029*gather+.05*brace+.038*side)
				flying_height+=arc_weight*(-.077*drive+.071*gather+.019*brace-.022*side)
		var flight=pow(air,2.67) if not departing and approaching>.985 else air
		if air>.0:
			var goal=(-.294 if side>.0 else -.242) if fore else (-.154 if side>.0 else -.101)
			target=lerpf(target,goal*leap_gain,approaching)
			flying_height=lerpf(flying_height,(.001 if side>.0 else .021) if fore else .121,approaching)
		reach=lerpf(reach,target,flight)
		lift=lerpf(lift*arc if fore else lift*arc*.80,flying_height,flight)
		toe=lerpf(toe*move*(1.-.36*bend_legs),(lerpf(-.56+.70*launch,.029,approaching) if fore else -1.24+.44*launch),flight)
		toe+=flare*((-.58*gather+.19*brace) if fore else (-.363*drive-.136*gather))
		var contact=s<=0. and stride.standstill<.0 and air<.012 and speed>.11
		if contact and not planted[j] and footfall.is_valid():
			footfall.call(j,speed)
		planted[j]=contact
		# The hind paw passes outside the forepaw. The narrow front
		# track opens up towards the haunches during the gathered phase.
		var flared=.003-.037*smoothstep(.82,1.83,speed) if fore else .023+.034*smoothstep(1.08,2.04,speed)
		flared+=height*move*(-.012 if fore else .021)
		var ankle=d+Vector3(side*flared+turn*reach*.24,lift+offsets[j],reach)
		if fore:
			ankle.z+=.159*sit-.291*extend+side*(.024*sit+.033*extend)
			ankle.x+=side*extend*.03
		else:
			ankle.z-=.161*sit-.026*extend
			ankle.x+=side*sit*.026
		if stride.advancing:
			var from_support:Vector3=stride.prior[j]
			var park=d+Vector3(side*(.003 if fore else .023),offsets[j],.0)
			ankle=stride.place(j,ankle,d,s,contact,park)
			# Preserve the instant of take-off. The flight and recovery
			# phases are independent of the last supporting pair of paws.
			if departing and air>.0 and air<1.:
				var target_air=d+Vector3(side*flared+turn*target*.24,flying_height,target)
				var release=smoothstep(.0,1.,air)
				var support0:Vector3=launch_pose[j]
				if push>.0:
					# Retain the planted pair as the ground recedes. The wrist
					# lifts first. The heel unfolds a fraction of a beat later.
					var fixed:Vector3=stride.delta*from_support
					var load=push*(1.-smoothstep(.007 if fore else .197,.296 if fore else .564,air))
					var limit=-.049 if fore else -.132
					var reach0=(fixed-support0).limit_length(.176)
					reach0.y=maxf(limit,reach0.y)
					support0+=load*reach0
					if not fore:support0.y+=.0073*load
					if not fore:release=lerpf(release,smoothstep(.16,1.,air),push)
				ankle=support0.lerp(target_air,release)
				stride.prior[j]=ankle
			lift=maxf(0.,ankle.y-park.y)
			if air<.05 or approaching>.97:
				var rollover=lerpf(5.36,10.71,smoothstep(.031,.103,lift)) if fore else 10.71
				toe=maxf(toe,-rollover*lift)
			reach=ankle.z-d.z-.159*sit+.291*extend if fore else ankle.z-d.z+.161*sit-.026*extend
		var yaw_leg=angle_spine if fore else -angle_spine
		var swivel=Basis.IDENTITY
		if tension>.001:
			swivel=Basis(Y,yaw_leg)
			var joint=B if fore else A
			var low=ankle
			low.z=lerpf(low.z,d.z,.92*tension)
			low.x=lerpf(low.x,d.x,.79*tension)
			var placed=joint*Vector3(low.x,.545,low.z)
			ankle.x=placed.x
			ankle.z=placed.z
		if confined:ankle=inside(ankle,.121)
		paw_rise[j]=lift
		if flex and dt>.0:
			if not flex.small.is_empty() and air<.36:
				if not confined:ankle=flex.inside_wall(ankle)
				if flex.hearth>=0 and air<.17:ankle=flex.avoid_lip(ankle)
			var swing=s if stride.moving else .0
			var next=Vector3.ZERO
			if swing>.35 and not flex.small.is_empty():
				var until=(1.-swing)*(1.-support)*distance
				next.z=clampf(d.z-sweep-until-ankle.z,-.793,.0)
				next.x=clampf(side*flared+d.x-turn*sweep*.24-ankle.x,-.111,.111)
				next.y=-lift
				next*=smoothstep(.35,.669,swing)
			var shift=flex.around(j,ankle,dt,swing,air,next)
			ankle+=shift
			if air<.36 and not confined:ankle=flex.inside_wall(ankle)
			if flex.hearth>=0 and air<.17:ankle=flex.avoid_lip(ankle)
			var level=flex.footing(j,ankle,lift,offsets[j],dt,air)
			ankle.y+=level-offsets[j]
			offsets[j]=level
			if tension>.001:
				stride.prior[j].y=ankle.y
			else:stride.prior[j]=ankle-shift
			ankle.z-=flex.advances[j]
			ankle=flex.stair_pose(j,ankle,lift,contact,dt,air)
		var paw=Basis(Y,turn*.088-height*side*.098)*Basis(X,toe+.182*extend*float(fore))
		if tension>.001:paw=swivel*paw
		if flex and dt>.0 and flex.pad_lean[j]!=Y:paw=Basis(Quaternion(Y,flex.pad_lean[j]))*paw
		if flex and dt>.0:ankle=flex.pad_clearance(j,dt,s if stride.moving else .0,ankle,paw,air,lift)
		var hip:Vector3=B*a if fore else A*a
		hip.y+=lift*(.154 if fore else .11)
		hip.z+=reach*(.269 if fore else .169)
		if not fore:
			hip.z+=reach*.124
		if confined and not fore:hip=inside(hip,.157)
		var meta=lerpf(atan2((c-d).z,(c-d).y),-.15 if fore else .12,trot)
		meta+=reach*(-.924 if fore else -.97)
		meta+=bend_legs*(.27 if fore else .58)
		if fore:
			meta+=height*move*.799
		else:
			meta+=height*move*.26
		meta=lerpf(meta,.16 if fore else -.73,air)
		meta+=flare*((-.496*gather+.207*brace) if fore else (-.382*drive+.529*gather))
		if fore:meta+=extend*1.29-sit*.44
		else:meta=lerpf(meta,1.44,sit)
		var hock=ankle+swivel*Vector3(c.x-d.x,cos(meta),sin(meta))*c.distance_to(d)
		if confined:hock=inside(hock,.082)
		var line=hock-hip
		var l0=a.distance_to(b)
		var l1=b.distance_to(c)
		# Bring the metapodial in line with the load when planting
		# on a low stone at full reach. Preserve the pastern length.
		if flex and (flex.available or not flex.small.is_empty()) and line.length()>(l0+l1)*1.064:
			var bearing=hip-ankle
			var lean=atan2(bearing.z,bearing.y)
			var adjust=clampf((line.length()/(l0+l1)-1.064)*2.13,.0,.485)
			meta=move_toward(meta,lean,adjust)
			hock=ankle+swivel*Vector3(c.x-d.x,cos(meta),sin(meta))*c.distance_to(d)
			line=hock-hip
		# Shoulder blades can glide along the rib cage as the leg extends.
		var extra=maxf(0.,line.length()-(l0+l1)*.98)
		# If the next step falls outside the reach of the leg, release
		# the contact rather than stretching the wrist down the cliff.
		if extra>.13 and offsets[j]<.0:
			var free=minf(-offsets[j],(extra-.13)*1.43)
			hock.y+=free
			ankle.y+=free
			offsets[j]+=free
			if stride.advancing:stride.prior[j].y+=free
			line=hock-hip
			extra=maxf(.0,line.length()-(l0+l1)*.98)
		if extra>.0:
			hip+=line.normalized()*minf(.124,extra*.81)
			line=hock-hip
		var D=line.length()
		var P=line/D
		var offset=(D*D+l0*l0-l1*l1)/(2.*D)
		var elbow=hip+P*offset
		var axis=swivel*Vector3(.148*side,0.,1. if fore else -1.)
		var pole=(axis-P*axis.dot(P)).normalized()
		var arm_radius=sqrt(maxf(.000051,l0*l0-offset*offset))
		if fore:
			# The olecranon glides around the rib cage on a folded leg.
			# Rotate the bend plane, keeping both bone lengths unchanged.
			var point=elbow+arm_radius*pole
			var local=B.basis.transposed()*(point-B.origin)
			var fold=smoothstep(.291,.433,local.y)*smoothstep(-.427,-.209,local.z)
			var out_axis=side*B.basis.x
			var out_pole=out_axis.slide(P)
			var room=out_pole.length()
			if room>.113 and fold>.0 and absf(pole.dot(out_pole))<.917*room:
				out_pole/=room
				var neutral=pole.slide(out_pole).normalized()
				var s0=pole.dot(out_pole)
				var desired=.103+.066*fold
				var s1=clampf(s0+(desired-local.x*side)/maxf(.017,room*arm_radius),s0,maxf(s0,.766))
				var outward=lerpf(s0,s1,fold*smoothstep(.113,.402,room)*(1.-smoothstep(.812,.917,absf(s0))))
				pole=neutral*sqrt(maxf(.0,1.-outward*outward))+outward*out_pole
		if confined:
			# Slide the elbow around the limb axis. This preserves the two
			# bone lengths while drawing the wrist or knee in from the wall.
			var outward=across.slide(P)
			var radius=outward.length()*arm_radius
			if radius>.012:
				var radial=outward.normalized()
				var gap=elbow.dot(across)
				var offset0=radial.dot(pole)
				var margin=.095 if fore else .127
				var allowed=clampf(offset0,(low_wall+margin-gap)/radius,(high_wall-margin-gap)/radius)
				allowed=clampf(allowed,-.959,.959)
				if absf(allowed-offset0)>.0005:
					var tangent=pole.slide(radial)
					if tangent.length_squared()>.0004:
						pole=radial*allowed+tangent.normalized()*sqrt(1.-allowed*allowed)
		elbow+=pole*arm_radius
		if confined:elbow=inside(elbow,.085 if fore else .12)
		if fore and extend>0.:
			var k=smoothstep(.37,.93,extend)
			elbow=elbow.lerp(Vector3(side*.138,.084,-.371),k)
			hock=hock.lerp(ankle+Vector3(.0,.021,.070),k)
		if not fore and sit>0.:
			# During the final fold the hock lies close to the soil. As
			# the two contact points converge, guide the knee forwards.
			var fold=smoothstep(.37,.96,sit)
			var tucked=Vector3(side*.168,.219,.129)
			elbow=elbow.lerp(tucked,fold)
		align_segment(idx,a,b,hip,elbow,true,swivel)
		align_segment(idx+1,b,c,elbow,hock,true,swivel)
		align_segment(idx+2,c,d,hock,ankle,true,swivel)
		bend(idx+3,d,ankle,paw)
		prints[j]=ankle+paw*Vector3(.0,-.052,-.038)
	# Each tail segment conserves its rest length. Waves propagate aft,
	# carrying residual angular momentum when the player changes direction.
	var start=A*vertebrae[0]
	var base=start
	var torque=.0
	var deficit=.0
	var tside=qa.x
	var tback=qa.z
	var curl=lerpf(.95,.55,move)+.18*air
	for j in range(vertebrae.size()-1):
		var a=vertebrae[j]
		var b=vertebrae[j+1]
		var f=float(j)/(vertebrae.size()-2)
		var lag=1.-exp(-dt*(17.-5.*f))
		tailMotion[j]=lerpf(tailMotion[j],turn if j==0 else tailMotion[j-1],lag)
		var yaw_tail=tailMotion[j]*(.45+f*.83)
		yaw_tail+=sin(t*1.48-f*2.36)*(.21+.5*f)*slow+.107
		yaw_tail+=air*smoothstep(5.,9.,-vy)*(.285+.086*f)
		yaw_tail+=step*(.145+.19*f)*sin(w-f*3.55)
		yaw_tail+=shake_wave*sin(shake*18.21-f*1.82)*(.12+.145*f)
		var curve_left=smoothstep(.0,.8,f)
		yaw_tail=lerpf(yaw_tail,.392+f*3.51+.087*sin(t*1.38-f*2.3),sit)
		yaw_tail-=angle_spine*(1.-smoothstep(.11,.81,f))
		yaw_tail+=wall_side*wall_bend*(.67+1.44*smoothstep(.0,.45,f))
		if confined:
			var squeeze=smoothstep(1.818,.84,high_wall-low_wall)
			yaw_tail=lerpf(yaw_tail,-angle_spine,squeeze*.743)
		var drop=lerpf(.081,.0,move)+curl*(.32+.71*sin(f*PI*1.25)-smoothstep(.49,1.,f)*.43)
		drop=lerpf(drop,.28+.33*sin(f*TAU)+pitch*.35,air+run*step*.6)
		drop+=flare*(.245*gather-.137*drive)*sin(f*PI*1.34+.389)
		drop-=.173*air*smoothstep(4.,9.,-vy)*smoothstep(.211,.758,f)
		drop+=.12*step*sin(w-f*3.99)+.24*slow*f*sin(t*1.73-f*1.74)
		drop=lerpf(drop,.626-.53*smoothstep(.04,.6,f),sit)
		drop-=extend*.51
		var landing_y=lerpf(.055,.047,sit)+trail_ground*curve_left
		drop=minf(drop,maxf(-.34,(start.y-landing_y)*4.1))
		var tip=start+Vector3(sin(yaw_tail)*cos(drop),-sin(drop),cos(yaw_tail)*cos(drop))*a.distance_to(b)
		if tip.y<landing_y:
			tip=start+Vector3(tip.x-start.x,landing_y-start.y,tip.z-start.z).normalized()*a.distance_to(b)
		if flex and dt>.0:
			tip=flex.project(j,start,tip,a.distance_to(b),signf(yaw_tail) if absf(yaw_tail)>.136 else wall_side)
		# Parallel transport along the tail avoids a half turn and an
		# abrupt change of thickness at the tip of a tight curl.
		var axle=(b-a).normalized()
		var along=(tip-start).normalized()
		tside=(Quaternion(tback,along)*tside).normalized()
		tside=(tside-along*along.dot(tside)).normalized()
		tback=along
		var rotation=Basis(tside,along.cross(tside),along)*Basis(X,axle.cross(X),axle).transposed()
		bend(j+25,a,start,rotation)
		start=tip
		if confined and j>=2:
			var pos=tip.dot(across)
			var diff=clampf(pos,low_wall+.104,high_wall-.104)-pos
			if absf(diff)>deficit:
				var lever=Y.cross(tip-base).dot(across)
				var reach=(tip-base).slide(Y).length()
				if reach>.087:
					var extent=pos-base.dot(across)
					var before=asin(clampf(extent/reach,-1.,1.))
					var after=asin(clampf((extent+diff)/reach,-1.,1.))
					deficit=absf(diff)
					torque=(after-before)*signf(lever)
	# If an unrolling tail would clip a wall, let the entire arc
	# swing a few degrees at the root. No link changes length or bend.
	if absf(torque)>.0001:
		var swivel=Basis(Y,clampf(torque,-.166,.166))
		var delta=Transform3D(swivel,base-swivel*base)
		for j in 11:
			rig.set_bone_pose(25+j,delta*rig.get_bone_pose(25+j))
			flex.prior[j]=swivel*flex.prior[j]

	if confined and deficit>.0:
		relax_tail(base)

func relax_tail(base:Vector3):
	# When a curled tip points back towards the body, the root alone
	# has little leverage. Spread the remaining angle over the links
	# that run parallel to the wall, preserving height and length.
	var pos=base.dot(across)
	var weight=.0
	var demand=.0
	var adjust=.0
	var axis=across.cross(Y)
	for j in 11:
		var link=flex.prior[j]
		pos+=link.dot(across)
		weight+=pow(link.dot(axis),2)/link.length()
		var diff=clampf(pos,low_wall+.063,high_wall-.063)-pos
		if j>=3 and absf(diff)>demand:
			demand=absf(diff)
			adjust=clampf(diff/maxf(.052,weight),-.195,.195)
	if demand<.001:return
	var anchor=base
	for j in 11:
		var link=flex.prior[j]
		var amount=adjust*link.normalized().dot(axis)
		var arc=Basis(Y,amount)
		var delta=Transform3D(arc,anchor-arc*base)
		rig.set_bone_pose(25+j,delta*rig.get_bone_pose(25+j))
		flex.prior[j]=arc*link
		base+=link
		anchor+=flex.prior[j]

func remember_pose():
	freeze_pose.clear()
	for b in rig.get_bone_count():freeze_pose.append(rig.get_bone_pose(b))

func pose_for_photo(which:int):
	if not freeze_pose:return
	if lap_draw:lap_draw.visible=which==0 and lap_draw.actual
	if which==0:
		if mat:mat.set_shader_parameter("focus",fixation)
		for b in freeze_pose.size():rig.set_bone_pose(b,freeze_pose[b])
		return
	# Solve in a temporary context. The next frame of play resumes with
	# exactly the same stride, contacts, balance, ears and tail momentum.
	var still=get_script().new()
	still.bind(rig,morphology)
	still.elapsed=.41
	still.rest=1. if which==2 else 0.
	still.reach_out=1. if which==3 else .0
	still.alert=1. if which==5 else .0
	still.trill=.88 if which==5 else .0
	still.look=Vector2(.17 if which==2 else .0,.01 if which!=3 else .0)
	still.trail_ground=trail_ground
	still.offsets=offsets.duplicate()
	still.frame(.0,.0,.0,.0,.0,1. if which==4 else .0)
	still.free()
