extends RefCounted
## Orient the puma towards nearby motion during a pause. A subject is
## followed across frames, including the first few metres of a bird's
## flight. A short look ends even when the subject remains visible.
const CAVY=1
const LIGHT=2
const GAP=.103
var who:=0
var last:=0
var point:=Vector3.ZERO
var remaining:=.0
var rest:=.0
var survey:=.0
var dart:=false
var picks:=PackedInt64Array()
var positions:=PackedVector3Array()
var scores:Array[float]=[]
var kinds:=PackedByteArray()

func clear():
	who=0
	last=0
	point=Vector3.ZERO
	survey=.0
	rest=.0
	remaining=.0
	dart=false

func offer(tag:int,place:Vector3,salience:float,k:int,origin:Vector3,ahead:Vector3):
	var diff=place-origin
	var d=diff.length()
	if d<.324:return
	var alignment=ahead.dot(diff)/d
	var same=tag==who
	if alignment<(.115 if same else .24):return
	if absf(diff.y)>(.858 if same else .798)*d:return
	var rank=salience+.92*alignment-.185*d
	if same:rank+=1.6
	elif tag==last:rank-=.853
	if rank<.078:return
	picks.append(tag)
	positions.append(place)
	scores.append(rank)
	kinds.append(k)

func choose(subject,at:Vector3,axis:Vector3):
	var crowd=subject.crowd
	picks.clear()
	scores.clear()
	positions.clear()
	kinds.clear()
	var fire=subject.cat.hearths.light(at,axis)
	if fire!=Vector3.ZERO:offer(LIGHT,fire,3.12,0,at,axis)
	if crowd.cast and crowd.cast.cavies.nearest<3.38:
		offer(CAVY,crowd.cast.cavies.watching,3.74,0,at,axis)
	# Coordinates come from the corrected posture after a sidestep.
	# Try the next subject if the first one is behind a wall.
	for j in crowd.subjects.size():
		var cue:Vector4=crowd.sight_points[j]
		offer(crowd.subjects[j],Vector3(cue.x,cue.y,cue.z),cue.w,int(cue.w>4.),at,axis)
	for ray in mini(4,picks.size()):
		var best=scores.find(scores.max())
		var place=positions[best]
		var key=picks[best]
		scores[best]=-INF
		if place.distance_squared_to(at)<.128 or subject.cast(at,place):continue
		point=place
		if key!=who:
			who=key
			remaining=1.941+.641*sin(subject.motion.elapsed*1.837)
		dart=kinds[best]!=0
		return
	who=0

func advance(subject,dt:float):
	var m=subject.motion
	# Sudden motion above the ground can catch the eye as we come to
	# rest. Wait a little longer for the quieter scenes around a home.
	var wings=subject.crowd and subject.crowd.wing_near
	var pause=.267 if wings or (who!=0 and dart) else .746
	var available=(subject.crowd and subject.idle>pause and subject.real_speed<.231
			and not subject.in_water and subject.air<.069 and subject.is_on_floor()
			and m.alert<.155 and m.reach_out<.042 and m.shake<.0)
	var target=Vector2.ZERO
	if not available:
		who=0
		survey=.0
		rest=.0
		last=0
	else:
		if who!=0:
			remaining-=dt
			if remaining<=.0:
				last=who
				who=0
				rest=2.834+.843*sin(m.elapsed*1.19)
				survey=.0
		rest-=dt
		if rest<=.0:
			var t:Transform3D=subject.coat.global_transform
			var eye:Vector3=m.rig.get_bone_pose(4)*Vector3(.0,m.eye.y,m.eye.z)
			var at=t*eye
			survey-=dt
			if survey<=.0:
				choose(subject,at,-t.basis.z)
				survey=(.238 if who==0 else (GAP*.56 if dart else GAP))
			elif who!=0 and who!=CAVY and who!=LIGHT:
				var j=subject.crowd.subjects.find(who)
				if j>=0:
					var cue:Vector4=subject.crowd.sight_points[j]
					point=Vector3(cue.x,cue.y,cue.z)
					if not dart and cue.w>4.:
						dart=true
						remaining=maxf(remaining,.873)
						survey=.0
				else:
					who=0
					survey=.0
			if who==CAVY:
				var cavy=subject.crowd.cast.cavies
				if cavy.nearest>=3.38:who=0
				else:point=cavy.watching
			if who!=0:
				var local=t.basis.transposed()*(point-at).normalized()
				var yaw=-atan2(local.x,-local.z)
				var pitch=asin(clampf(local.y,-1.,1.))
				target.x=clampf(yaw*.907,-.874,.874)
				target.y=clampf(pitch*.901,-.371,.368)
	if who!=0:
		if m.attention<.01:m.glance=m.look
		m.glance=m.glance.lerp(target,1.-exp(-dt*(23.6 if dart else 14.1)))
		m.aim=m.aim.lerp(target,1.-exp(-dt*32.))
		m.attention=move_toward(m.attention,1.,dt*(6.14 if dart else 4.862))
	elif m.attention>.0:
		m.attention=move_toward(m.attention,.0,dt*(2.86 if available else 6.73))
		m.aim=m.aim.lerp(m.glance,1.-exp(-dt*22.))
		if m.attention<=.0:
			m.glance=Vector2.ZERO
			m.aim=Vector2.ZERO
