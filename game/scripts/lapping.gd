extends RefCounted
## Two short bouts of lapping separated by a swallow. Idle only. The
## drinking motion has no authority over the controller or the camera.
const X=Vector3.RIGHT
const Y=Vector3.UP
const LIP=Vector3(.0,.596,-.799)
const JAW=Vector3(.0,.633,-.639)
var elapsed:=.0
var idle:=.0
var amount:=.0
var phase:=-1.
var strokes:=.0
var pulse:=.0
var parted:=.0
var swallow:=.0
var shoulder:=.0
var surface:=.0
var time:=.0
var speed:=2.59
var neck_pose:=Basis.IDENTITY
var gaze_pose:=Basis.IDENTITY
var retry:=.0
var place:=Vector3.ZERO
var up:=Y
var ready:=false

func reset():
	elapsed=.0
	idle=.0
	amount=.0
	phase=-1.
	strokes=.0
	pulse=.0
	parted=.0
	swallow=.0
	shoulder=.0
	surface=.0
	retry=.0
	ready=false
	up=Y

func room(actor,body:Transform3D)->bool:
	var forward=-body.basis.z.slide(Y).normalized()
	var right=forward.cross(Y)
	var origin=body.origin
	var middle=origin+forward*.759
	middle.y=actor.water_level
	var skin=actor.cat.water_skin
	var y:float=skin.sample(middle,time,false)
	var depth=y-origin.y
	if depth<.111 or depth>.564 or absf(y-actor.water_level)>.156:return false
	# The mouth reaches ahead of the forefeet. Leave room for the
	# whisker pads on both sides and test the way down from the chest.
	for d:float in [-.193,.0,.193]:
		var edge=middle+right*d
		for h:float in [-.172,.132]:
			var q=edge+forward*h
			if absf(skin.sample(q,time,false)-y)>.077:return false
			q.y=y+.023
			var floor_hit=actor.cast(q+Y*.674,q-Y*.092)
			if floor_hit and floor_hit.position.y>y-.049:return false
		var clearance=actor.cast(origin+Y*.563+right*d,edge+Y*.041+forward*.152)
		if clearance:return false
	place=origin
	surface=y
	up=body.basis.transposed()*Y
	var shoulder_level=(body*Vector3(.0,.593,-.338)).y
	shoulder=clampf((shoulder_level-y-.169)*.436,.037,.177)
	return true

func advance(actor,dt:float):
	var still=actor.in_water and actor.idle>1.43 and actor.jumped<=.0 and actor.is_on_floor() and actor.real_speed<.062 and actor.terrain_normal.y>.96 and actor.ctrl<.037 and actor.alert_time<=.0 and actor.motion.across==Vector3.ZERO and not actor.wall_turn and not actor.motion.flex.snug
	var seeking=false
	if still:
		var body:Transform3D=actor.coat.global_transform
		time=actor.cat.water_skin.seconds+dt
		retry-=dt
		if retry<=.0 or (ready and body.origin.distance_squared_to(place)>.0004):
			ready=room(actor,body)
			retry=.208 if ready else .731
		if ready:
			idle+=dt
			if idle>=.65:
				if elapsed<=.0:speed=2.59+.119*sin(actor.motion.elapsed*1.13)
				elapsed+=dt
				if elapsed>8.61:
					idle=-21.3
					elapsed=.0
				else:
					seeking=elapsed<7.75
	else:
		idle=.0
		retry=.0
		elapsed=.0
		ready=false
	var rate=1.141 if seeking else (1.258 if still else 5.162)
	amount=move_toward(amount,1. if seeking else .0,dt*rate)
	phase=-1.
	if seeking and elapsed>1.016:
		var first=(elapsed-1.016)*speed
		var second=(elapsed-1.016-7./speed-.886)*(speed+.128)
		if first<7.:phase=first
		elif second>=.0 and second<7.:phase=second
		strokes=smoothstep(6.68,7.25,first)*(1.-smoothstep(-1.17,-.12,second))
		strokes+=smoothstep(6.581,7.37,second)
		if phase>=.0:phase=fposmod(phase,1.)
	else:strokes=.0
	swallow=move_toward(swallow,strokes,dt*3.2)
	if phase>=.0:
		pulse=smoothstep(.102,.461,phase)*(1.-smoothstep(.571,.884,phase))
		parted=smoothstep(.0,.337,phase)*(1.-smoothstep(.655,.881,phase))
	else:
		pulse=move_toward(pulse,.0,dt*12.36)
		parted=move_toward(parted,.0,dt*11.35)

func solve(body:Transform3D,base:Vector3,head:Vector3,neck:Vector3):
	# Solve the vertical component on the arc of the neck while
	# preserving its length. Keep the nose clear of the surface.
	var link=head-neck
	var height=(body*base).y
	var diff=height-surface
	var yaw=.029*sin(1.668*elapsed+.65)
	var tilt=-clampf(.328+diff*1.41,.296,.856)-.019*pulse+.139*swallow
	gaze_pose=Basis(Quaternion(Y,up.normalized()))*Basis(Y,yaw)*Basis(X,tilt)
	var lever=gaze_pose*(LIP-head)
	var gap=.072-.0036*pulse+.061*swallow
	var y=surface+gap-height-up.dot(lever)
	var length=link.length()*sqrt(up.y*up.y+up.z*up.z)
	var angle=asin(clampf(y/maxf(length,.15),-.845,.842))+atan2(up.z,up.y)-atan2(link.y,-link.z)
	neck_pose=Basis(X,angle)
