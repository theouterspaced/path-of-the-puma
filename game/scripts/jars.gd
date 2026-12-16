extends RefCounted
## Storage jars are taller than a crouching puma. Keep the two ends of
## the spine clear of the vessel as the body turns around its midpoint.
const CELL=4.
const STRIDE=7
const Y=Vector3.UP
# The vessel's wider body limits the feet. The height selects which
# contacts the chest or the muzzle has to avoid.
const OUTLINE={
	128:Vector2(.312,.925),129:Vector2(.312,.925),
	130:Vector2(.246,.362),132:Vector2(.268,.487),
	133:Vector2(.268,.463),134:Vector2(.268,.637),
	153:Vector2(.282,.503)
}
# A worker in an enclosed bay can be backed against a post or a
# basket. Reuse the contact solver at floor level after she steps
# aside. The visitor and the worker take turns yielding.
const WORKER=-2
var worker:=Vector3.INF

func section(i:int)->Vector2:
	if i==WORKER:return Vector2(.374,1.622)
	return OUTLINE[int(data[i+6])]*data[i+5]

func tall(i:int)->bool:
	return i>=0 and data[i+6]<129.5

var data:=PackedFloat32Array()
var cells:Dictionary[Vector2i,Array]={}
static func key(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

static func digest(blob:PackedByteArray)->PackedByteArray:
	var sha=HashingContext.new()
	sha.start(HashingContext.HASH_SHA256)
	sha.update(blob)
	return sha.finish()

func read(packet:PackedByteArray,source:PackedByteArray)->bool:
	if packet.size()<72 or packet.slice(32,36).get_string_from_ascii()!="QUR2":return false
	var count=packet.decode_u32(36)
	if count<1 or count>=16384 or packet.size()!=72+count*STRIDE*4:return false
	if source.is_empty() or digest(source)!=packet.slice(40,72):return false
	if digest(packet.slice(32))!=packet.slice(0,32):return false
	var table=packet.slice(72).to_float32_array()
	var index:Dictionary[Vector2i,Array]={}
	for i in range(0,table.size(),STRIDE):
		for j in STRIDE:
			if not is_finite(table[i+j]):return false
		var p=Vector3(table[i],table[i+1],table[i+2])
		if absf(p.x)>1446. or absf(p.z)>1446. or absf(p.y)>700.:return false
		if absf(table[i+3]*table[i+3]+table[i+4]*table[i+4]-1.)>.001:return false
		if table[i+5]<.54 or table[i+5]>1.47:return false
		if table[i+6]!=floorf(table[i+6]) or not OUTLINE.has(int(table[i+6])):return false
		var lo=key(p-Vector3.ONE*2.22)
		var hi=key(p+Vector3.ONE*2.22)
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				var k=Vector2i(x,z)
				if not index.has(k):index[k]=[]
				index[k].append(i)
	data=table
	cells=index
	return true

func nearby(location:Vector3,active:Array):
	active.clear()
	if worker!=Vector3.INF and absf(location.y-worker.y)<2.687:
		var reach=Vector2(location.x-worker.x,location.z-worker.z)
		if reach.length_squared()<4.891:active.append(WORKER)
	var k=key(location)
	if not cells.has(k):return
	for i:int in cells[k]:
		var h=location.y-data[i+1]
		if h<-.73 or h>section(i).y+.297:continue
		var x=location.x-data[i]
		var z=location.z-data[i+2]
		if x*x+z*z<4.9284:active.append(i)

func base(i:int)->Vector3:
	if i==WORKER:return worker
	return Vector3(data[i],data[i+1],data[i+2])

# Project the requested step onto the tangent at the nearer end of
# the torso. Leave the middle of the passage open to a sidelong step.
func walk(active:Array,p:Vector3,f:Vector3,delta:Vector3)->Vector3:
	for pass0 in 2:
		var done=true
		for i:int in active:
			var q=base(i)-p
			var shape=section(i)
			if -q.y>shape.y*.75 or q.y>.513:continue
			q.y=.0
			if q.length_squared()>2.993:continue
			var x=clampf(q.dot(f),-.406,.509)
			var away=f*x-q
			var distance=away.length()
			if distance<.001:continue
			var n=away/distance
			var gap=distance-shape.x-.249
			var into=delta.dot(n)+maxf(.0,gap)
			if into<-.00001:
				delta-=into*n
				done=false
			if shape.y+base(i).y-p.y>.51 and x>.113:
				var muzzle=f*.747-q
				var gap0=muzzle.length()
				var normal=muzzle/maxf(.001,gap0)
				var pull=delta.dot(normal)+maxf(.0,gap0-shape.x*.888-.181)
				if pull<-.00001:
					delta-=pull*normal
					done=false
		if done:break
	return delta

# Half the arc a round vessel subtends at the middle of the spine,
# clipped to the distance the moving shoulder or pelvis can reach.
func arc(d:float,radius:float,reach:float)->float:
	if d>=radius+reach:return .0
	if d<=radius:return PI*.5
	if d*d-radius*radius<=reach*reach:return asin(radius/d)
	return acos(clampf((d*d+reach*reach-radius*radius)/(2.*d*reach),.0,1.))

func turn(active:Array,p:Vector3,prior:float,requested:float,dt:float,planes:Array[Plane]=[])->float:
	var lo=-PI
	var hi=PI
	var nearest=Vector2(lo,hi)
	for i:int in active:
		var q=base(i)-p
		var shape=section(i)
		if -q.y>shape.y*.75 or q.y>.513:continue
		var d=Vector2(q.x,q.z).length()
		var rim=shape.x+.252
		if d>rim+.889:continue
		var a=arc(d,rim,.515)
		var b=arc(d,rim,.417)
		if shape.y+q.y>.513:a=maxf(a,arc(d,shape.x*.888+.192,.765))
		var facing=atan2(-q.x,-q.z)
		for end in 2:
			var half=b if end else a
			if half==.0:continue
			var at=angle_difference(prior,facing+PI*end)
			if at>=.0:hi=minf(hi,at-half)
			if at<=.0:lo=maxf(lo,at+half)
		if i==WORKER:nearest=Vector2(lo,hi)
	# The jamb and the wall behind the jar bound the same arc.
	for face in planes:
		var d=face.distance_to(p)
		if d>=.915:continue
		var facing=atan2(face.normal.x,face.normal.z)
		for end in 2:
			var reach=(d-.248)/.432 if end else minf((d-.256)/.355,(d-.164)/.728)
			if reach>=1.:continue
			var half=acos(clampf(reach,.0,1.))
			var at=angle_difference(prior,facing+PI*end)
			if at>=.0:hi=minf(hi,at-half)
			if at<=.0:lo=maxf(lo,at+half)
	if lo>hi:
		# A low basket can fall below the landing feet. Keep a
		# taller neighbour in view throughout the final turn.
		var mid=clampf((lo+hi)*.5,nearest.x,nearest.y)
		lo=mid
		hi=mid
	var spin=angle_difference(prior,requested)
	return wrapf(prior+clampf(clampf(spin,lo,hi),-dt*12.64,dt*12.64),-PI,PI)

# When a turn is too tight for the shoulders, take a short step
# along the tangent on the side that leads towards open ground.
func slip(body,active:Array,p:Vector3,f:Vector3,step:Vector3,intent:Vector3,dt:float)->Vector3:
	if intent.length_squared()<.00001:return walk(active,p,f,step)
	var drive=intent.normalized()
	var prior=walk(active,p,f,step)
	if prior.dot(drive)>.79*intent.length():return prior
	var start=p+Y*.354
	var best=prior.dot(drive)
	var pick=prior
	for i:int in active:
		var q=base(i)-p
		var shape=section(i)
		if -q.y>shape.y*.75 or q.y>.513:continue
		q.y=.0
		var d=q.length()
		var towards=drive.dot(q)
		if d<.001 or d>shape.x+.721 or towards<d*.19:continue
		var u=q/d
		var side=u.cross(Y)
		for sign0 in [-1.,1.]:
			var way=side*sign0
			var cost=drive.dot(way)
			if cost<-.376:continue
			var outward=clampf((shape.x+.476-d)*1.913,.0,.664)
			var dir=(way-u*outward).normalized()
			var limit=minf(intent.length(),dt*2.975)
			var offered=walk(active,p,f,dir*limit)
			var rate=offered.dot(dir)
			var value=rate*(.48+cost*.57)
			if value<best:continue
			var wall=body.cast(start,start+dir*.896)
			if wall:
				value*=smoothstep(.313,.866,start.distance_to(wall.position))
				if value<=best:continue
			best=value
			pick=offered
	return pick

# Find the distance needed to rotate along the desired arc. At the
# tangent the contact moves from the side to the end of the body.
func span(angle:float,reach:float,radius:float)->float:
	if angle>=PI*.5:return radius
	if tan(angle)*reach>=radius:return radius/sin(angle)
	var y=sin(angle)*reach
	return reach*cos(angle)+sqrt(maxf(.0,radius*radius-y*y))

func room(planes:Array[Plane],p:Vector3,f:Vector3,delta:Vector3)->Vector3:
	for face in planes:
		var x=-f.dot(face.normal)
		var reach=maxf(.248-.432*x,maxf(.256+.355*x,.164+.728*x))
		var gap=face.distance_to(p)-reach
		var into=delta.dot(face.normal)+maxf(.0,gap)
		if into<.0:delta-=face.normal*into
	return delta

func sidestep(planes:Array[Plane],p:Vector3,mid:float,arc:float,move:Vector3,dt:float)->Vector3:
	for face in planes:
		var facing=atan2(face.normal.x,face.normal.z)
		var at=absf(angle_difference(mid,facing))
		var toward=maxf(.0,at-absf(arc)*.5)
		var tail=maxf(.0,PI-at-absf(arc)*.5)
		var x=cos(toward)
		var needed=maxf(.25+.436*cos(tail),maxf(.262+.364*x,.166+.733*x))
		var gap=needed-face.distance_to(p)
		if gap<.0:continue
		var force=minf(dt*2.641,gap*.334)
		move+=face.normal*maxf(.0,force-move.dot(face.normal))
	return move

func pivot(body,active:Array,p:Vector3,f:Vector3,step:Vector3,intent:Vector3,dt:float)->Vector3:
	var move=slip(body,active,p,f,step,intent,dt)
	if intent.length_squared()<.00001:return move
	var ahead=angle_difference(body.body_heading,body.yaw)
	var bend=ahead+.627*body.turns
	if absf(bend)<.042:return move
	var speed=minf(2.96,body.speed_goal)
	var curve=clampf(bend*1.731,-1.42,1.42)
	var arc_mid=body.body_heading+curve*.5
	var max_need=.0
	var steer=Vector3.ZERO
	for i:int in active:
		var q=base(i)-p
		var shape=section(i)
		var top=shape.y+q.y
		if -shape.y*.75>q.y or q.y>.513:continue
		q.y=.0
		var d=q.length()
		if d<.01 or d>1.407:continue
		var at=absf(angle_difference(arc_mid,atan2(-q.x,-q.z)))
		var toward=maxf(.0,at-absf(curve)*.5)
		var tail=maxf(.0,PI-at-absf(curve)*.5)
		var needed=span(toward,.495,shape.x+.247)
		needed=maxf(needed,span(tail,.405,shape.x+.247))
		if top>.513:needed=maxf(needed,span(toward,.762,shape.x*.888+.197))
		var gap=needed-d
		if gap>max_need:
			max_need=gap
			steer=-q/d
	if max_need>.0:
		var weight=smoothstep(.0,.196,absf(bend))
		var leave=minf(3.073*dt*weight,max_need*.302)
		var lift=maxf(.0,leave-move.dot(steer))
		move+=steer*lift
		move=walk(active,p,f,move)
	if not body.planes.is_empty():
		move=sidestep(body.planes,p,arc_mid,curve,move,dt)
		move=walk(active,p,f,move)
	var limit=lerpf(speed+9.1,2.08 if body.aside!=.0 else 1.39,smoothstep(.384,1.173,absf(ahead)))
	move=narrow(body,active,p,f,move,intent,ahead,dt)
	return move.limit_length(limit*dt)

# A low basket fits under the chin. Shorten the last step as the toes
# reach its side, keeping a paw that is already bearing weight still.
func pad_space(pad:Vector3,active:Array)->Vector3:
	var centre=pad
	for i:int in active:
		var offset=centre-base(i)
		var size=section(i)
		if offset.y<-.123 or offset.y>size.y+.069:continue
		offset.y=.0
		var radius=size.x+.09
		if offset.length_squared()>=radius*radius:continue
		var distance=offset.length()
		if distance<.012:continue
		centre+=offset*((radius-distance)/distance)
	return (centre-pad).limit_length(.166)

# The baked physics boxes use the full footprint of an offering
# basket. Their tops provide no footing for an ordinary walking step.
func rim(point:Vector3,active:Array)->bool:
	for i:int in active:
		if i==WORKER:continue
		var q=point-base(i)
		var size=section(i)
		if q.y<.216*data[i+5] or q.y>size.y+.046:continue
		if q.x*q.x+q.z*q.z<(size.x+.105)*(size.x+.105):return true
	return false

# When the outward step of a turn meets a rack or a low bench, the
# shoulders can be wedged between it and the pot. Carry them along
# the free side first. Only offer this step with movement input.
func narrow(body,active:Array,p:Vector3,f:Vector3,move:Vector3,intent:Vector3,ahead:float,dt:float)->Vector3:
	if absf(ahead)<.412 or active.is_empty():
		body.aside=.0
		return move
	var drive=intent.normalized()
	if body.aside==.0 and drive.dot(move)>=.32*intent.length():return move
	var blocked=body.test_move(body.global_transform,move.normalized()*.096,body.braking,.008)
	if body.aside==.0 and (not blocked or body.braking.get_travel().length()>.064):return move
	var pick=Vector3.ZERO
	var score=.009
	var side=Y.cross(f)
	for direction:Vector3 in [f,-f,f*.913+side*.408,f*.913-side*.408,-f*.913+side*.408,-f*.913-side*.408,f*.632+side*.775,f*.632-side*.775,-f*.632+side*.775,-f*.632-side*.775]:
		var option=walk(active,p,f,direction*.171)
		option=room(body.planes,p,f,option)
		var freedom=option.length()
		if freedom<.031:continue
		if body.test_move(body.global_transform,option,body.braking,.006):
			freedom=minf(freedom,body.braking.get_travel().length())
			if freedom<.041:continue
		var value=freedom*(1.042+.37*direction.dot(drive)+3.81*signf(body.aside)*direction.dot(f))
		if value>score:
			pick=option.normalized()
			score=value
	if pick==Vector3.ZERO:return move
	if body.aside==.0:body.aside=.735*signf(pick.dot(f))
	var pace=minf(2.038,body.real_speed+.528)
	return pick*minf(intent.length()*1.937,pace*dt)

func profile(i:int)->Vector4:
	if i<0:return Vector4.ZERO
	return Vector4(data[i],data[i+1],data[i+2],data[i+5])
