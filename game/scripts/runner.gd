extends CharacterBody3D
## Ground motion, controlled flight and slope adaptation. With no fall damage
## the city's paths, platforms and rooftops are all open to exploration.
const Y=Vector3.UP
const FORWARD=Vector3.FORWARD
const GRAVITY=17.35
const BOUND=1365.9
const SIZE=.295
const MAX_SPEED=11.65
var cat
var motion
var crowd
var gaze=preload("res://scripts/attention.gd").new()
var clearance_time:=0.
var woven:Array=[]
var vessels:Array=[]
var aside=.0
var planes:Array[Plane]=[]
var mat_lift:=.0
var stone_lift:=.0
var near_channel:=false
var stair_lift:=.0
var rear_floor:=0.
var wall_turn:=0.
var body_heading:=.0
var lane_axis:=Vector3.ZERO
var avoiding:=false
var rest_space:=false
var quiet:=0.
var coat:Node3D
var shape:CollisionShape3D
var query:PhysicsRayQueryParameters3D
var last_safe:=Vector3.ZERO
var turns:=0.
var yaw:=0.
var walked:=0.
var altitude:=0.
var ctrl:=0.
var pace:=0.
var air:=0.
var up:=Y
var real_speed:=0.
var airborne:=0.
var since_ground:=100.
var jumped:=-1.
var leap_queue:=-1.
var nudge:=0.
var idle:=0.
var elastic:=0.
var alert_time:=0.
var edge:=false
var speed_goal:=0.
var after_jump:=0.
var spring_time:=-1.
var spring_floor:=.0
var spring_weight:=.0
var recently_spawned:=0.
var quality:=1
var climbing:=false
var bound_hold:=0.
var in_water:=false
var damp:=.0
var wet_height:=.0
var spray_wet:=.0
var wet_paws:=.0
var shore:=.0
var needs_shake:=false
var shake_delay:=.0
var at:Color
var water_level:=-INF
var last_locomotion:=Vector3.ZERO
var last_intent:=Vector3.ZERO
var previous:=Vector3.ZERO
var moving_time:=0.
var high:=false
var wants_stalk:=false
var last_fall:=0.
var terrain_normal:=Y
var home:=Vector3(11.,0.,70.)
signal impact(magnitude)
signal bounds_changed(touched)
signal leap
signal rescue
signal call_sound
signal shed_water

func setup(c,pelt):
	cat=c
	collision_layer=2
	collision_mask=1
	floor_constant_speed=true
	floor_block_on_wall=true
	floor_max_angle=deg_to_rad(54.)
	floor_snap_length=.42
	wall_min_slide_angle=deg_to_rad(6.)
	safe_margin=.003
	max_slides=7
	shape=CollisionShape3D.new()
	var cap=CapsuleShape3D.new()
	cap.radius=SIZE
	cap.height=.735
	shape.shape=cap
	shape.position=Y*(cap.height*.5)
	add_child(shape)
	coat=Node3D.new()
	coat.name="Puma"
	add_child(coat)
	motion=preload("res://scripts/puma.gd").new()
	coat.add_child(motion)
	motion.bind(pelt.spawn(coat),pelt.rig)
	query=PhysicsRayQueryParameters3D.create(Vector3.ZERO,Y,1)
	query.hit_back_faces=true
	motion.lap_draw=preload("res://scripts/lap_draw.gd").new()
	coat.add_child(motion.lap_draw)
	motion.lap_draw.prepare()
	motion.flex=preload("res://scripts/flex.gd").new(self)

func cast(a:Vector3,b:Vector3)->Dictionary:
	query.from=a
	query.to=b
	return get_world_3d().direct_space_state.intersect_ray(query)

func paw_cast(a:Vector3,b:Vector3,film:=false)->Dictionary:
	var hit=cat.treads.surface(cast(a,b))
	if near_channel and not hit.has("step"):cat.gutters.resolve(hit,film)
	if hit and not woven.is_empty() and hit.normal.y>.67:
		var h:float=cat.bedding.surface(woven,hit.position)
		if h>hit.position.y+.009 and h<hit.position.y+.35 and h<a.y+.046:
			hit.position.y=h
			hit.normal=Y
			hit["mat"]=true
	return hit

# A cave and a point inside a rock can both look like empty space to
# the physics server. Check for solid stone only when placing the player.
class Outcrop:
	const SIDE=16
	var bounds:AABB
	var vertices:PackedVector3Array
	var bins=[]
	var u:float
	var v:float

	func column(x:float)->int:return clampi(floori((x-bounds.position.x)*u),0,SIDE-1)
	func row(z:float)->int:return clampi(floori((z-bounds.position.z)*v),0,SIDE-1)

	# Build this short vertical-ray index only if a candidate is within
	# the bounds. Throw it away as soon as a landing has been found.
	func partition():
		u=SIDE/bounds.size.x
		v=SIDE/bounds.size.z
		for i in SIDE*SIDE:bins.append([])
		for i in range(0,vertices.size(),3):
			var a=vertices[i]
			var b=vertices[i+1]
			var c=vertices[i+2]
			var x0=column(minf(a.x,minf(b.x,c.x)))
			var x1=column(maxf(a.x,maxf(b.x,c.x)))
			var z0=row(minf(a.z,minf(b.z,c.z)))
			var z1=row(maxf(a.z,maxf(b.z,c.z)))
			for z in range(z0,z1+1):
				for x in range(x0,x1+1):bins[z*SIDE+x].append(i)

	func inside(q:Vector3)->bool:
		if not bounds.has_point(q):return false
		if bins.is_empty():partition()
		var count=0
		# Half-open edges count exactly one crossing at a shared seam.
		var x=q.x
		var z=q.z
		for i in bins[row(z)*SIDE+column(x)]:
			var a=vertices[i]
			var b=vertices[i+1]
			var c=vertices[i+2]
			if maxf(a.y,maxf(b.y,c.y))<=q.y:continue
			var along=0
			if (a.z>z)!=(b.z>z) and x<a.x+(z-a.z)*(b.x-a.x)/(b.z-a.z):along+=1
			if (b.z>z)!=(c.z>z) and x<b.x+(z-b.z)*(c.x-b.x)/(c.z-b.z):along+=1
			if (c.z>z)!=(a.z>z) and x<c.x+(z-c.z)*(a.x-c.x)/(a.z-c.z):along+=1
			if along!=1:continue
			var det=(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x)
			if det==.0:continue
			if minf(a.y,minf(b.y,c.y))<=q.y:
				var k=((x-a.x)*(c.z-a.z)-(z-a.z)*(c.x-a.x))/det
				var l=((z-a.z)*(b.x-a.x)-(x-a.x)*(b.z-a.z))/det
				if a.y+k*(b.y-a.y)+l*(c.y-a.y)<=q.y:continue
			count+=1 if det>.0 else -1
		return count!=0

# The metre grid continues underneath a retaining wall. Its upper face
# may be high enough above the grid to look like a low opening. Resolve
# both halves of each coping and backfill from the loaded collision mesh.
# No extra terrain map or second copy of the geometry is kept in memory.
class Terrace:
	var points:=PackedVector3Array()

	func add(faces:PackedVector3Array,first:int,p:Vector3):
		if first<0 or first+12>faces.size():return
		for k in range(first,first+12,3):
			var a:=faces[k]
			var b:=faces[k+1]
			var c:=faces[k+2]
			# Include the full radius of a search for a nearby safe spot.
			if minf(a.x,minf(b.x,c.x))>p.x+6.3 or maxf(a.x,maxf(b.x,c.x))<p.x-6.3:continue
			if minf(a.z,minf(b.z,c.z))>p.z+6.3 or maxf(a.z,maxf(b.z,c.z))<p.z-6.3:continue
			points.append(a)
			points.append(b)
			points.append(c)

	func top(p:Vector3)->float:
		var surface:=-INF
		for i in range(0,points.size(),3):
			var a:=points[i]
			var b:=points[i+1]-a
			var c:=points[i+2]-a
			var d:=p-a
			var det:=b.x*c.z-b.z*c.x
			if absf(det)<.000001:continue
			var u:=(d.x*c.z-d.z*c.x)/det
			if u< -.00002 or u>1.00002:continue
			var v:=(b.x*d.z-b.z*d.x)/det
			if v< -.00002 or u+v>1.00002:continue
			surface=maxf(surface,a.y+u*b.y+v*c.y)
		return surface

	func inside(centre:Vector3)->bool:
		return top(centre)>centre.y

func terrace_below(land,at:Vector3)->Terrace:
	var soil:=Terrace.new()
	for row in cat.records.terraces:
		var tile=Vector2i(int(row[0]),int(row[1]))
		var c=cat.tile_size
		if absf(at.x-(tile.x+.5)*c)>.5*c+12. or absf(at.z-(tile.y+.5)*c)>.5*c+12.:continue
		var node=land.drawn[3].get(tile)
		if not node:continue
		for child in node.get_children():
			if child is CollisionShape3D and child.shape is ConcavePolygonShape3D:
				var faces=child.shape.get_faces()
				for start in row[2]:soil.add(faces,int(start),at)
				break
	return soil

func nearby_rocks(land,at:Vector3)->Array:
	var rocks=[]
	var cache={}
	for row in cat.records.volumes:
		var a=Vector3(row[4],row[5],row[6])
		var b=Vector3(row[7],row[8],row[9])
		var bound=AABB(a,b-a)
		if not bound.grow(7.).has_point(at):continue
		var tile=Vector2i(int(row[0]),int(row[1]))
		if not cache.has(tile):
			var node=land.drawn[3].get(tile)
			if not node:continue
			# The first archive contains the city's fixed structures.
			for child in node.get_children():
				if child is CollisionShape3D and child.shape is ConcavePolygonShape3D:
					cache[tile]=child.shape.get_faces()
					break
		if not cache.has(tile):continue
		var rock=Outcrop.new()
		rock.bounds=bound
		var start=int(row[2])
		var end=start+int(row[3])
		if end>cache[tile].size():continue
		rock.vertices=cache[tile].slice(start,end)
		# Cap the underside and hairline gaps left by simplification.
		for n in row[10]:rock.vertices.append(rock.vertices[int(n)])
		rocks.append(rock)
	return rocks

# A saved point may be on the other side of a retaining wall from the
# surface sampled at its centre. Test the full body once on arrival.
# A slight inset tolerates roundoff and the normal standing contact.
func open_landing(rocks:Array,probe:PhysicsShapeQueryParameters3D,p:Vector3)->bool:
	probe.transform=Transform3D(Basis.IDENTITY,p+shape.position+Y*.035)
	if not get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty():return false
	for rock in rocks:
		if rock.inside(probe.transform.origin):return false
	return true

func landing_position(land,p:Vector3,level:float)->Vector3:
	var rocks=nearby_rocks(land,p)
	var soil=terrace_below(land,p)
	if not soil.points.is_empty():
		p.y=maxf(p.y,soil.top(p))
		rocks.append(soil)
	var capsule=CapsuleShape3D.new()
	capsule.radius=SIZE-.011
	capsule.height=.713
	var probe=PhysicsShapeQueryParameters3D.new()
	probe.shape=capsule
	probe.collision_mask=1
	if open_landing(rocks,probe,p):return p
	# Keep both the saved horizontal position and the side of a crossing.
	# A capsule against a step can be resting higher than the floor
	# directly under its axis. Start from the saved sole in that case.
	var start=p
	if is_finite(level) and absf(level-p.y)<.79:
		start.y=level
		if open_landing(rocks,probe,start):return start
	for y in [.069,.148,.236]:
		var raised=start+Y*y
		if open_landing(rocks,probe,raised):return raised
	# An obstructed load is rare. Look for the nearest supported
	# alternative, preferring the same level to a roof or a bridge.
	var target=Vector3.INF
	var best=INF
	for radius in [.0,.17,.34,.61,.94,1.43,2.11,3.12,4.52,6.21]:
		if radius>best:break
		var n=1 if radius==.0 else (14 if radius<1. else 24)
		for i in n:
			var a=TAU*i/n
			var at=start+Vector3(cos(a),.0,sin(a))*radius
			if absf(at.x)>BOUND-1. or absf(at.z)>BOUND-1.:continue
			for rise in [.66,1.52,3.34,6.41,11.32,19.05]:
				if rise>1.52 and best<.62:break
				var floor0=cast(at+Y*rise,at-Y*2.35)
				if not floor0 or floor0.normal.y<.675:continue
				var foot:Vector3=floor0.position
				var score=radius+absf(foot.y-start.y)*.929
				if score>=best:continue
				if not open_landing(rocks,probe,foot):continue
				best=score
				target=foot
	return target if target.is_finite() else p

func drop(x:float,z:float,facing:float,level:float=INF,land=null):
	# Fresh visits have a small margin to settle into the landscape.
	# A saved foothold can be directly on the edge of the playable area.
	var bound=BOUND if is_finite(level) else BOUND-1.
	x=clampf(x,-bound,bound)
	z=clampf(z,-bound,bound)
	var h=cat.height(x,z)
	var initial=Vector3(x,h if not is_finite(level) else clampf(level,h-.45,h+55.),z)
	# A ground-relative cast can start inside the deck above a deep
	# channel. Aim from the crossing on a new visit. A saved height
	# is authoritative, including when wading beneath the same deck.
	var saved=is_finite(level)
	var deck=-INF if saved else cat.deck_height(initial)
	var reach=.66 if saved else maxf(2.65,deck-h+.58)
	var hit=cast(initial+Y*reach,initial-Y*(.72 if saved else 1.9))
	# The first ray can start inside a lintel, on a patch of thatch or
	# above a low roof. Its underside can report an upward normal with
	# two-sided meshes. Check for free space over a lower floor before
	# accepting the high contact. Preserve the chosen deck and all saves.
	if not saved and not is_finite(deck) and hit and hit.position.y>h+.95:
		var floor_hit=cast(initial+Y*.79,initial-Y*.74)
		if floor_hit and floor_hit.normal.y>.53:
			var foot:Vector3=floor_hit.position
			var header=cast(foot+Y*.033,hit.position+Y*.061)
			if header and header.position.y-foot.y>1.035:
				# The coping has two vertical faces and a solid top, but the
				# older river bed continues underneath the masonry. A ray
				# between those faces can return the bed as a walkable floor.
				var bank:Vector4=cat.river(initial)
				var coping=absf(bank.w)<.812 and absf(hit.position.y-bank.y-1.414)<.086
				if not coping:hit=floor_hit
	if hit and hit.normal.y>.24: initial.y=hit.position.y
	if land:initial=landing_position(land,initial,level)
	global_position=initial+Y*.035
	last_safe=global_position
	previous=global_position
	recently_spawned=.39
	velocity=Vector3.ZERO
	last_locomotion=Vector3.ZERO
	last_intent=Vector3.ZERO
	altitude=h
	air=0.
	elastic=0.
	after_jump=0.
	spring_time=-1.
	spring_weight=.0
	motion.push=.0
	motion.launch_speed=.0
	turns=0.
	climbing=false
	climbing_time=.0
	shelf_time=.0
	stair_time=.0
	aside=.0
	nudge=0.
	idle=0.
	moving_time=0.
	gaze.clear()
	alert_time=.0
	motion.alert=.0
	motion.trill=.0
	quiet=0.
	motion.attention=.0
	motion.easing=.0
	motion.following=Vector2.ZERO
	motion.aim=Vector2.ZERO
	rest_space=false
	clearance_time=.0
	rear_floor=.0
	stair_lift=.0
	lip_rise=.0
	mat_lift=.0
	stone_lift=.0
	near_channel=cat.gutters.near(global_position)
	woven.clear()
	vessels.clear()
	planes.clear()
	feelers()
	wall_turn=.0
	since_ground=.35
	leap_queue=-1.
	jumped=-1.
	last_fall=0.
	pace=0.
	real_speed=0.
	bound_hold=0.
	ctrl=0.
	yaw=wrapf(facing,-PI,PI)
	body_heading=yaw
	avoiding=false
	up=Y
	terrain_normal=Y
	motion.rest=.0
	motion.reach_out=.0
	motion.glance=Vector2.ZERO
	motion.wall_bend=.0
	motion.wall_side=.0
	motion.bow=.0
	motion.uncurl=.0
	motion.across=Vector3.ZERO
	motion.trail_ground=.0
	motion.look=Vector2.ZERO
	motion.turn=0.
	motion.landing=0.
	motion.approaching=.0
	motion.prior_air=.0
	motion.last_flight=.0
	motion.departing=false
	motion.wading=0.
	motion.sip.reset()
	motion.lap_draw.clear()
	damp=.0
	wet_height=.0
	wet_paws=.0
	spray_wet=.0
	motion.mat.set_shader_parameter("runoff_count",0)
	shore=.0
	needs_shake=false
	shake_delay=.0
	motion.shake=-1.
	motion.mat.set_shader_parameter("wet_coat",Vector2.ZERO)
	motion.clock=0.
	motion.stride.reset()
	motion.flex.reset()
	motion.tailMotion.fill(0.)
	motion.offsets.fill(0.)
	motion.paw_rise.fill(0.)
	motion.frame(0.,0.,0.,0.,0.,0.)
	coat.transform=Transform3D(Basis(Y,yaw),Vector3.ZERO)
	if edge:
		edge=false
		bounds_changed.emit(false)
	reset_physics_interpolation()
	sample_ground()

func gesture():
	if alert_time>.1:return
	alert_time=1.52
	call_sound.emit()

func jump():
	leap_queue=.17

func forward():
	return Basis(Y,yaw)*FORWARD

func sample_ground():
	var x=clampi(roundi(global_position.x)+cat.half,0,cat.half*2)
	var z=clampi(roundi(global_position.z)+cat.half,0,cat.half*2)
	at=cat.mask_cpu.get_pixel(x,z)
	altitude=cat.dem.get_pixel(x,z).r
	in_water=false
	water_level=-INF
	if cat.bio_cpu.get_pixel(x,z).g>.01 and global_position.y<altitude+1.09:
		var place=cat.river(global_position)
		water_level=place.y
		in_water=place.w<.014 and global_position.y<water_level+.035

var edge_point:=Vector3.ZERO
var inward_dir:=Vector3.ZERO
var climbing_time:=.0
var stair_time:=.0
var blocking=KinematicCollision3D.new()
var braking=KinematicCollision3D.new()

func low_step(h:Vector3,dt:float)->float:
	# A sideways glance along an edge can miss a ray cast straight ahead.
	# Probe with the same rounded volume as the feet and sample just past
	# the actual contact point. Test the whole overhead path separately.
	var step_to=h*dt
	var travel=step_to+h.normalized()*(.027 if is_on_wall() else .007)
	if not test_move(global_transform,travel,blocking,.004):return .0
	var normal=blocking.get_normal()
	if normal.y>.68 and stair_time>.0:
		# The lip just below the paws can mask the following step.
		var lifted=global_transform
		lifted.origin+=Y*.051
		if not test_move(lifted,travel,blocking,.004):return .0
		normal=blocking.get_normal()
	if normal.y>.68 or normal.y<-.27:return .0
	var inward=Vector3(-normal.x,.0,-normal.z).normalized()
	if h.dot(inward)<.103:return .0
	var q=blocking.get_position()+inward*.048
	q.y=global_position.y
	var ground=cast(q+Y*.391,q-Y*.033)
	if ground.is_empty() or ground.normal.y<.69:return .0
	var height:float=ground.position.y-global_position.y
	if height<.028 or height>.365:return .0
	if not vessels.is_empty() and cat.jars.rim(ground.position,vessels):return .0
	var rise=height+.018
	if test_move(global_transform,Y*rise):return .0
	var from=global_transform
	from.origin+=Y*rise
	if test_move(from,step_to):return .0
	edge_point=blocking.get_position()
	inward_dir=inward
	climbing_time=.728
	return rise

func lane(hip:Vector3,n:Vector3,rail:Dictionary,front:Dictionary)->bool:
	# A storage jar or a timber post can yield an opposing pair of
	# normals. Look for two continuous faces above the shoulders.
	if not front or front.normal.dot(n)>-.969:return false
	var width:float=(front.position-rail.position).dot(n)
	if width<.609:return false
	var s=.323*n.cross(Y)
	for side in [s,-s]:
		var pos=hip+side+Y*.397
		var right=cast(pos,pos+n*(.178+(front.position-hip).dot(n)))
		if not right or right.normal.dot(n)>-.931 or absf((right.position-front.position).dot(n))>.119:return false
		var left=cast(pos,pos-n*(.178+(hip-rail.position).dot(n)))
		if not left or left.normal.dot(n)<.931 or absf((left.position-rail.position).dot(n))>.119:return false
	return true

func measure_lane(origin:Vector3,obstacle:Dictionary):
	# Use one pair of planes to guide the shoulders, spine, feet and
	# tail. The probe directions stay fixed when the cat turns in place.
	var near=INF
	var wall=obstacle
	if not wall:
		for axis in [Vector3.RIGHT,Vector3.LEFT,FORWARD,-FORWARD]:
			var touch=cast(origin,origin+axis*1.618)
			if touch and absf(touch.normal.y)<.37:
				var dist=absf((touch.position-origin).dot(touch.normal))
				if dist<near:
					wall=touch
					near=dist
	if not wall or absf(wall.normal.y)>=.37:return
	var n=Vector3(wall.normal.x,.0,wall.normal.z).normalized()
	var rail=cast(origin,origin+n*2.168)
	if not lane(origin,n,wall,rail):return
	var lo=(wall.position-origin).dot(n)
	var hi=(rail.position-origin).dot(n)
	if hi-lo>2.168:return
	lane_axis=n
	motion.low_wall=lo
	motion.high_wall=hi

func clear_heading(dt:float)->Vector3:
	# Close to a wall the cat can turn its head without trying to push
	# its entire forequarters through. Let the shoulders stay on a free
	# tangent to the wall until there is space for the desired heading.
	var origin=global_position+Y*(.611-.147*ctrl)
	var blocked=false
	var goal=yaw
	resting_edge=Vector3.ZERO
	lane_axis=Vector3.ZERO
	if is_on_floor() and stair_time<=.0 and not climbing:
		var tip=origin+forward()*.828
		var touch=cast(origin,tip)
		if not touch and moving_time<=.0 and real_speed<.13 and up.y>.971 and mat_lift<.04:
			var below=global_position+Y*.251
			var ledge=cast(below,below+forward()*.797)
			if ledge and absf(ledge.normal.y)<.418:
				origin=below
				touch=ledge
		if touch and absf(touch.normal.y)<.48:
			blocked=true
			if moving_time<=.0 and real_speed<.16:resting_edge=touch.normal.slide(Y).normalized()
		if up.y>.93:measure_lane(origin,touch)
	# With parallel walls on either side, carry the turn in a single
	# sweep. Choosing a fresh tangent each tick can rock the body
	# between two equally good answers in a narrow lane.
	if lane_axis!=Vector3.ZERO:
		var span=motion.high_wall-motion.low_wall
		var turn_rate=lerpf(5.274,10.81,smoothstep(.846,1.91,span))
		# A sustained push straight against the side must leave the
		# spine free to relax. Aim the shoulders a little into that
		# wall and preserve the direction of travel along it.
		var intent=last_intent if last_intent!=Vector3.ZERO else forward()
		var drive=intent.dot(lane_axis)
		var gap=motion.high_wall if drive>.0 else -motion.low_wall
		var allow=clampf((gap-.164)/.979,.052,1.)
		if absf(drive)>allow+.002:
			var along=Y.cross(lane_axis)
			var side=intent.dot(along)
			if absf(side)<.245:side=(Basis(Y,body_heading)*FORWARD).dot(along)
			var aim=along*sqrt(1.-allow*allow)*(1. if side>=.0 else -1.)+lane_axis*signf(drive)*allow
			goal=atan2(-aim.x,-aim.z)
		body_heading=wrapf(rotate_toward(body_heading,goal,turn_rate*dt),-PI,PI)
		avoiding=absf(angle_difference(body_heading,yaw))>.002
		return Basis(Y,body_heading)*FORWARD
	if blocked:
		var difference=angle_difference(yaw,body_heading)
		var side=signf(difference) if absf(difference)>.047 else 1.
		var cost=INF
		for i in range(1,14):
			var arc=.169*i
			if arc>cost:break
			for s in [side,-side]:
				var probe=wrapf(yaw+arc*s,-PI,PI)
				var penalty=arc+absf(angle_difference(body_heading,probe))*.83
				if penalty>=cost:continue
				var ray=Basis(Y,probe)*FORWARD*.84
				if resting_edge.length_squared()>.01 and ray.dot(resting_edge)<.0:ray-=resting_edge*.217
				var hit=cast(origin,origin+ray)
				if hit:continue
				cost=penalty
				goal=probe
	if motion.launch_speed>.0 and not is_on_floor():
		if moving_time<=.0 and real_speed<.08 and avoiding:
			return Basis(Y,body_heading)*FORWARD
		var face=forward()
		var pos=global_position
		var limit=.959
		var wall=Vector3.ZERO
		# Allow time to align the shoulders before landing beside
		# a wall. Avoid turning away if the ledge is already clear.
		var lookahead=maxf(.0,-velocity.y*(.191 if real_speed<.62 else .095))
		for height in [.075-lookahead,.065-.72*lookahead,.058-.41*lookahead,.073,.45,.83]:
			var a0=pos+Y*height
			var hit0=cast(a0,a0+face*limit)
			if hit0 and absf(hit0.normal.y)<.41:
				wall=hit0.normal.slide(Y).normalized()
				limit=a0.distance_to(hit0.position)
		if wall!=Vector3.ZERO and limit<.88:
			var u=Y.cross(wall)
			var side0=u.dot(Basis(Y,body_heading)*FORWARD)
			var free=maxf(.0,limit*absf(face.dot(wall))-.256)
			var amount=clampf(free/.887,.0,1.)
			var aim=u*signf(side0 if absf(side0)>.001 else 1.)*sqrt(1.-amount*amount)-wall*amount
			goal=atan2(-aim.x,-aim.z)
			blocked=true
	if blocked or avoiding:
		var angular=11.9 if motion.launch_speed>.0 else 7.85
		if not vessels.is_empty():
			angular+=smoothstep(.287,1.773,absf(angle_difference(body_heading,goal)))*4.176
		body_heading=rotate_toward(body_heading,goal,dt*angular)
		avoiding=blocked or absf(angle_difference(body_heading,yaw))>.003
	else:body_heading=yaw
	return Basis(Y,body_heading)*FORWARD

var resting_edge:=Vector3.ZERO
var lip_axis:=Vector3.ZERO
var lip_point:=Vector3.ZERO
var lip_rise:=.0
var lip_pressure:=.0
var shelf_time:=.0

# A single step is narrower than the space between front and back
# paws. Confirm a real riser and usable landing across the stance
# before transferring support. Continuous slopes use the ground normal.
func ledge_support(f:Vector3,pos:Vector3,speed:float)->Vector3:
	lip_rise=.0
	lip_pressure=.0
	if in_water or up.y<.812 or velocity.y< -6.3 or (air>.43 and not climbing):return Y
	var reach=.847+.146*smoothstep(4.1,9.8,speed)+.16*ctrl
	var a=pos+f*reach
	var b=pos-f*.875
	var first=cast(a+Y*.546,a-Y*.794)
	if not first or first.normal.y<.859:return Y
	var last=cast(b+Y*.546,b-Y*.794)
	if not last or last.normal.y<.859:return Y
	var rise=first.position.y-last.position.y
	if absf(rise)<.082 or absf(rise)>.742:return Y
	var high=first.position if rise>.0 else last.position
	var low=last.position if rise>.0 else first.position
	var ramp=high-low
	var base=low+Y*clampf(absf(rise)*.55,.046,.227)
	var wall=cast(base,base+ramp.slide(Y))
	if not wall or absf(wall.normal.y)>.276:return Y
	var axis=-wall.normal.slide(Y).normalized()
	if absf(axis.dot(f))<.634:return Y
	var edge=wall.position
	var d=(pos-edge).dot(axis)
	var q=Vector3(edge.x,high.y,edge.z)+axis*.269
	var tangent=Y.cross(axis)
	if cat.treads.find(q,.38,.535):return Y
	# Thin fences, separate vessels and the low rims of hearths
	# cannot carry the shoulders or pelvis across a break in grade.
	for r in [-.403,.0,.403]:
		var pivot=q+tangent*r
		var top=cast(pivot+Y*.16,pivot-Y*.16)
		if not top or top.normal.y<.801 or absf(top.position.y-high.y)>.064:return Y
	if rise>.0 and high.y>pos.y+.372 and not climbing:return Y
	lip_axis=axis
	lip_point=Vector3(edge.x,high.y,edge.z)
	lip_rise=absf(rise)
	if lip_rise>.542 or shelf_time>.0 or jumped>.0:
		lip_pressure=nudge*.832
		return Y
	var half=.39*absf(axis.dot(f))
	var ascending=rise>.0
	var delay=.136 if not ascending else .202*ctrl
	var above=smoothstep(-.36-half,.22-half,d+delay)
	var below=smoothstep(-.13+half,.194+half,d+delay)
	if not ascending:
		below=lerpf(below,above,smoothstep(.18,.97,ctrl)*smoothstep(-.053,.263,d))
		below=maxf(below,smoothstep(-.02,.453,d)*.38)
	var w=(above+below)*.5
	lip_pressure=clampf(low.y+w*lip_rise-pos.y,-.219,.227)
	if not ascending and d>.06:
		lip_pressure+=.018*ctrl*smoothstep(.075,.447,d)*smoothstep(.807,.644,d)
	if rise<.0 and pos.y<low.y+.047 and d<-.747:
		lip_pressure=maxf(lip_pressure,nudge)
		return Y
	return (Y-axis*((above-below)*lip_rise/.833)).normalized()

func ledge_paw(heel:Vector3,sole:Basis)->float:
	var at=heel+sole*Vector3(.0,-.051,-.043)
	var side=absf(sole.x.dot(lip_axis))*.039
	var distance=(at-lip_point).dot(lip_axis)+absf(sole.z.dot(lip_axis))*.057+side
	var travel=velocity.dot(lip_axis)
	# The leading paw clears a lip before the shoulders reach it.
	# Release that extra clearance when the puma comes to a stop
	# with the entire pad still on the lower side.
	var span=lerpf(.019,.136,smoothstep(.019,.781,real_speed))+maxf(.0,travel)*.029
	var projected=.052*absf(sole.z.y)+.032*absf(sole.x.y)
	var rise=lip_point.y-at.y+projected+.014
	return smoothstep(-span,.0,distance)*clampf(rise,.0,.431)

func interact_ground(dt:float,speed:float):
	var floor_ok=is_on_floor()
	lip_rise=.0
	var goal=Y
	var rim=.0
	if floor_ok:
		goal=get_floor_normal()
		if goal.y<.56:goal=Y
		elif goal.y<.983:
			# A rounded capsule can balance on the corner of a sill.
			# Its contact points sideways even when both pairs of
			# paws stand on level paving. Check support under the spine.
			var centre=cast(global_position+Y*.18,global_position-Y*.292)
			if centre and centre.normal.y>.809 and centre.normal.dot(goal)<.98:
				goal=centre.normal
				rim=clampf(centre.position.y-global_position.y+.003,-.198,.0)
	var following=not floor_ok and since_ground<.068 and jumped<=.0 and air<.01 and not in_water
	if following:goal=terrain_normal
	var prior_heading=body_heading
	var f=clear_heading(dt)
	if (not vessels.is_empty() or not planes.is_empty()) and (floor_ok or following or climbing):
		body_heading=cat.jars.turn(vessels,coat.global_position,prior_heading,body_heading,dt,planes)
		f=Basis(Y,body_heading)*FORWARD
		avoiding=absf(angle_difference(body_heading,yaw))>.003
	elif not vessels.is_empty() and vessels[0]==cat.jars.WORKER:
		var start=coat.global_position
		start.y=cat.jars.worker.y
		body_heading=cat.jars.turn([cat.jars.WORKER],start,prior_heading,body_heading,dt)
		f=Basis(Y,body_heading)*FORWARD
		avoiding=absf(angle_difference(body_heading,yaw))>.003
	var spin=angle_difference(prior_heading,body_heading)
	var spanning=stair_time>.0 and (floor_ok or climbing or since_ground<.062) and jumped<=.0
	var offset=.0
	cat.bedding.near(global_position,woven)
	var fabric=.0
	near_channel=cat.gutters.near(global_position)
	var stone=.0
	var leading=false
	if spanning or floor_ok or following:
		# Read the grade under both shoulders before the collision capsule
		# crosses the lip of a terrace. Level paving either side of a
		# vertical ledge must not pull the coat through the obstacle.
		var reach=.34 if spanning else .397
		var lead=.0 if spanning else minf(.136,speed*.025)
		var front=global_position+f*(reach+lead)
		var back=global_position-f*(reach-lead)
		var one=cast(front+Y*.61,front-Y*.82)
		var two=cast(back+Y*.61,back-Y*.775)
		if one and two and absf(one.position.y-two.position.y)<(.76 if spanning else .963):
			var grade=one.normal.y>.553 and two.normal.y>.553
			var rise=one.position.y-two.position.y
			var station=(reach-lead)/(reach*2.)
			var level=two.position.y+rise*station-global_position.y
			var right=Vector3(-f.z,0,f.x)
			var across=right-goal*goal.dot(right)
			var slope=across.cross(one.position-two.position).normalized()
			if near_channel and grade and not spanning:
				# The chest and pelvis follow the average of the four
				# supports, even when only the outside pair is on a lip.
				for ground in [one,two]:
					var normal:Vector3=ground.normal
					for sign0 in [-.119,.119]:
						var edge=right*sign0
						var probe:Vector3=ground.position+edge
						var top:float=cat.gutters.stone(probe)
						var delta=top-probe.y+normal.dot(edge)/normal.y
						if delta>.0 and delta<.128:stone+=.212*delta
			if not woven.is_empty() and grade and not spanning:
				# Average the contact at the shoulders and pelvis to
				# preserve weight transfer over the edge of a mat.
				var lateral=right*.127
				for sample in [one.position,two.position]:
					for at in [sample-lateral,sample+lateral]:
						var top:float=cat.bedding.surface(woven,at,.066)
						var depth=top-sample.y
						if depth>.0 and depth<.344:fabric+=.25*depth
			if spanning:
				if one.normal.y>.47 and two.normal.y>.47:offset=clampf(level,-.191,.153)
				if slope.y>.0:goal=goal.lerp(slope,.938).normalized()
			elif grade:
				# At least one of the contact surfaces has to confirm
				# the direction of travel along this slope.
				var strength=signf(rise)
				var s1=-one.normal.dot(f)/one.normal.y*strength
				var s2=-two.normal.dot(f)/two.normal.y*strength
				var significant=maxf(s1,s2)
				leading=significant>.166 and absf(rise)>.059 and significant*reach*2.>absf(rise)*.6
				if leading:
					var intensity=smoothstep(.049,.21,absf(rise))
					offset=clampf(level,-.203,.123)*intensity
					var blend=.812 if goal.y<.984 else .941
					goal=goal.lerp(slope,blend*intensity).normalized()
				elif rim<-.012 and absf(level-rim)<.038 and absf(rise)<.119:
					leading=true
					offset=rim
				elif goal.y<.995 and slope.y>0.:goal=goal.lerp(slope,.65).normalized()
	if (floor_ok or climbing or following or since_ground<.23 or motion.approaching>.86):
		var top=ledge_support(f,global_position,speed)
		if lip_rise>.0:goal=top
	terrain_normal=goal
	goal=Y.lerp(goal,.91 if (floor_ok or following) and speed<6. else .79).normalized()
	up=up.lerp(goal,1.-exp(-dt*(23. if spanning else (25. if leading else 14.)))).normalized()
	var right=f.cross(up).normalized()
	var along=up.cross(right).normalized()
	coat.basis=Basis(right,up,-along).orthonormalized()
	if lip_rise>.0:
		nudge=lip_pressure
	elif spanning or leading:
		nudge=move_toward(nudge,offset,minf(7.95*dt,absf(offset-nudge)*(1.-exp(-dt*(23.5+speed*2.19)))))
	elif nudge!=.0:
		nudge=move_toward(nudge,.0,maxf(.358,absf(nudge)*16.1)*dt)
	var stair=cat.treads.find(global_position,.429,.243) if floor_ok or following or spanning else null
	var lift=stair.ease(global_position) if stair else .0
	# Lower the shoulders for the weight transfer onto the front
	# pads on a steep descent. Keep this out of the camera transform.
	var descent=smoothstep(.183,.632,terrain_normal.dot(f))
	lift*=1.-.636*descent
	stair_lift=move_toward(stair_lift,lift,dt*1.41)
	mat_lift=lerpf(mat_lift,fabric,1.-exp(-dt*19.2)) if mat_lift>.0001 or fabric>.0 else .0
	stone_lift=lerpf(stone_lift,stone,1.-exp(-dt*18.7)) if stone_lift>.0001 or stone>.0 else .0
	coat.position.y=maxf(mat_lift,stone_lift)+stair_lift+nudge-.009+maxf(0.,1.-up.y)*.19

	# During a quick about-face a standing cat needs room to pivot
	# the hips. Step out with the rear paws until the wall clears.
	var adjust=Vector3.ZERO
	var bow=.0
	motion.across=Vector3.ZERO
	if up.y>.93 and not spanning and floor_ok:
		var hip=global_position+Y*(.575+coat.position.y-.114*ctrl)
		var hit0=cast(hip,hip-f*.945) if lane_axis==Vector3.ZERO else {}
		if lane_axis!=Vector3.ZERO:
			var space=motion.high_wall-motion.low_wall
			var fit=smoothstep(1.548,.872,space)
			var axis=lane_axis
			if axis.dot(f)<.0:
				axis=-axis
				var low=motion.low_wall
				motion.low_wall=-motion.high_wall
				motion.high_wall=-low
			var pressure=smoothstep(.061,.969,axis.dot(f))
			var hand=signf(spin) if absf(spin)>.021 and absf(turns)<.1 else signf(turns)
			if absf(motion.bow)>.092:hand=signf(motion.bow)
			if hand!=.0:bow=hand*fit*pressure
			motion.across=(coat.basis.transposed()*axis).slide(Y).normalized()
			var by=(motion.low_wall+motion.high_wall)*.5*minf(1.,pressure*2.)
			var lead=hand*Y.cross(f).dot(axis)
			by-=fit*minf(.153,pressure*.51)*maxf(.0,lead)
			adjust=axis*clampf(by,-.184,.184)
		elif hit0 and absf(hit0.normal.y)<.37:
			var away=Vector3(hit0.normal.x,.0,hit0.normal.z).normalized()
			var gap=(hip-f*.477-hit0.position).dot(away)
			var by=clampf(.092-gap,.0,.234)
			if by>.0 and not cast(hip,hip+f*.873+away*by):
				adjust=away*by
	motion.bow=move_toward(motion.bow,bow,dt*5.82)
	var old=Vector3(coat.position.x,.0,coat.position.z)
	var shift=old.move_toward(adjust,dt*(4.18 if adjust!=Vector3.ZERO else 1.93))
	if (not vessels.is_empty() or not planes.is_empty()) and shift.length_squared()>.000001:
		shift=cat.jars.walk(vessels,global_position,f,shift)
		shift=cat.jars.room(planes,global_position,f,shift)
	coat.position.x=shift.x
	coat.position.z=shift.z
	if motion.across!=Vector3.ZERO:
		var side=shift.dot(coat.basis*motion.across)
		motion.low_wall-=side
		motion.high_wall-=side

func sense_space(immediate=false):
	# Check for a step or wall within the sweep of the tail. In a tight
	# passage bend it to the open side. Resting requires room on all sides.
	var body=coat.global_transform
	var from=body*Vector3(0.,.452,.18)
	var rear=body*Vector3(0.,.12,1.36)
	var close=cast(from,rear)
	if close and absf(close.normal.y)<.68:
		var pr=body.basis.x
		var d=pr.dot(close.normal)
		if absf(d)<.11:
			if not wall_turn:wall_turn=-1. if cast(from,from+pr*.73) else 1.
		else:wall_turn=signf(d)
	else:wall_turn=.0
	var floor_pos=body*Vector3(.0,0.,.992)
	var probe=paw_cast(floor_pos+Y*.39,floor_pos-Y*.45)
	rear_floor=clampf(probe.position.y-floor_pos.y,-.22,.31) if probe else -.12
	rest_space=terrain_normal.y>.929 and not in_water and not wall_turn and absf(rear_floor)<.137
	if rest_space and (immediate or idle>8.):
		if cast(from,body*Vector3(.0,.185,-.864)) or cast(from,body*Vector3(.611,.175,.568)):
			rest_space=false
		else:
			var point=body*Vector3(.0,.0,-.696)
			var foot=paw_cast(point+Y*.193,point-Y*.184)
			if not foot or absf(point.y-foot.position.y)>.081:rest_space=false

func poise(dt:float):
	clearance_time-=dt
	if clearance_time<=0. and is_on_floor():
		sense_space()
		clearance_time=.23 if idle>1. else .072
	motion.wall_side=move_toward(motion.wall_side,wall_turn if wall_turn else motion.wall_side,dt*6.)
	motion.wall_bend=move_toward(motion.wall_bend,1. if wall_turn and not air else 0.,dt*5.04)
	motion.trail_ground=move_toward(motion.trail_ground,rear_floor if not air else .0,dt*2.49)
	var can_rest=idle>.3 and is_on_floor() and ctrl<.04 and real_speed<.09 and rest_space and not motion.flex.snug and not in_water
	if not can_rest:quiet=.0
	elif not alert_time or motion.rest>.94:quiet+=dt
	var loop=fposmod(quiet,57.42)
	var sit=loop>12.4 and loop<39.52
	var extend=loop>41.28 and loop<43.36
	var rise=.948 if can_rest else 4.97
	motion.rest=move_toward(motion.rest,1. if sit else 0.,dt*(.819 if sit else rise))
	motion.reach_out=move_toward(motion.reach_out,1. if extend else 0.,dt*(1.034 if extend else rise))
	gaze.advance(self,dt)

func dry_off(dt:float):
	# The paws dry more quickly than the undercoat. Preserve a tide mark
	# where the water reached the belly or the flank.
	if not (in_water or damp>0. or spray_wet>.0 or wet_paws>0. or shake_delay>0. or motion.shake>=0.):return
	shake_delay=maxf(.0,shake_delay-dt)
	if in_water:
		shore=.0
		var depth=clampf(water_level-global_position.y,.0,.739)
		var splash=.036+.049*smoothstep(.23,3.2,real_speed)+.214*elastic
		var high=depth+splash
		if high>=wet_height-.097:damp=move_toward(damp,1.,dt*7.4)
		wet_height=maxf(high,wet_height)
		wet_paws=1.
		if damp>.55 and high>.283:needs_shake=true
	else:
		shore+=dt
		wet_paws=maxf(.0,wet_paws-dt*(.21+.023*real_speed))
		damp=maxf(.0,damp-dt*(.039+.003*real_speed))
		if damp<=.0:wet_height=.0
		if damp<.39 and spray_wet<.241:needs_shake=false
	if motion.shake>=0.:
		motion.shake+=dt
		if not in_water and motion.shake>.16 and motion.shake<.811:
			damp=maxf(.0,damp-dt*.796)
			wet_height=maxf(.1,wet_height-dt*.224)
		if motion.shake>1.06:motion.shake=-1.
	elif needs_shake and not shake_delay and shore>.46 and quiet>.197 and not wall_turn and not alert_time:
		motion.shake=.0
		needs_shake=false
		shake_delay=7.8
		shed_water.emit()
	motion.mat.set_shader_parameter("wet_coat",Vector2(wet_height,damp))

# Start the collision arc on the input tick. As the hind legs extend,
# the centre of mass trails the capsule slightly, then catches up by
# the first quarter of the leap. Shorten this load transfer at speed.
# A cat in flight is longer than the capsule that bears its weight.
# Sweep from the shoulders and paws before integrating the main arc.
# If the lintel is low, let gravity take over at the last clear height.
# The leading paws can catch the lip just before the centre of
# mass arrives. Transfer support only to an actual walkable top,
# with room to raise and move the capsule.
func catch_edge(h:Vector3,dt:float)->Vector3:
	if velocity.y>.411 or jumped>-.036 or h.length_squared()<.0029:return h
	var face=forward()
	if h.dot(face)<.047:return h
	var pos=global_position
	var range0=.994+maxf(.0,h.dot(face)*dt)
	var far=pos+face*range0
	var top=cast(far+Y*.222,far-Y*(.136-velocity.y*dt))
	if not top or top.normal.y<.891:return h
	var need=top.position.y-pos.y+.012
	if need>.16 or need<velocity.y*dt-.027:return h
	var foot_y=pos+Y*(need-.077)
	var wall=cast(foot_y,foot_y+face*range0)
	if not wall or absf(wall.normal.y)>.44:return h
	var flat=wall.normal.slide(Y).normalized()
	if flat.dot(face)>-.61:return h
	var close=wall.position+Y*.036-flat*.093
	var shelf=cast(close+Y*.221,close-Y*.284)
	if not shelf or shelf.normal.y<.816 or absf(shelf.position.y-top.position.y)>.086:return h
	if need>.0 and test_move(global_transform,Y*need):return h
	var from=global_transform
	from.origin+=Y*need
	if test_move(from,face*maxf(.218,range0-.094)):return h
	if cast(far+Y*(need+.115),far+Y*(need+.984)):return h
	var straight=h.dot(-flat)
	var ahead=h-flat*maxf(.0,minf(3.62,speed_goal)-straight)
	var fall=velocity.y
	global_position+=Y*need
	velocity.y=.0
	climbing=true
	climbing_time=.618
	shelf_time=.291
	inward_dir=-flat
	edge_point=wall.position
	if fall< -2.3:
		elastic=clampf(absf(fall)*.058,.1,1.)
		impact.emit(absf(fall))
	last_fall=.0
	return ahead

func ceiling(start:Vector3,end:Vector3)->Dictionary:
	# On a slope a shoulder probe may start just below the ground ahead.
	# A height field has exactly one surface at this x,z and no underside.
	# Continue above that surface to catch a real two-sided roof or lintel,
	# including one attached to the very same terrain tile.
	var hit=cast(start,end)
	if hit and hit.collider is CollisionObject3D:
		var owner_id=hit.collider.shape_find_owner(hit.shape)
		var node=hit.collider.shape_owner_get_owner(owner_id)
		if node is CollisionShape3D and node.shape is HeightMapShape3D:
			start.y=hit.position.y+.003
			return cast(start,end) if start.y<end.y else {}
	return hit

func bound_flight(h:Vector3,dt:float)->Vector3:
	var pos=global_position
	var face=forward()
	var up0=velocity.y*dt
	var front=face*.956
	var travel=h*dt
	if up0>.0:
		var cap=1.062-.093*smoothstep(1.4,6.2,real_speed)
		for sample in [-.495,.0,.452,.666,.826]:
			var p=pos+face*sample
			for shift in [Vector3.ZERO,travel]:
				var start=p+shift+Y*.094
				var end=p+shift+Y*(cap+up0+.065)
				var roof=ceiling(start,end)
				if roof and roof.normal.y<-.49:
					up0=clampf(roof.position.y-pos.y-cap,.0,up0)
		velocity.y=up0/dt
	if h.length_squared()<=.0009:return h
	var level=minf(.0,up0)
	var push=motion.push
	# Keep the toes and both edges of the shoulders inside the turn.
	# A narrow pier can miss the centre of the stride by just the
	# width of a paw while the cat is diving past the corner.
	var lateral=Y.cross(face)
	for y in [.06,.232,.493,.745,.942]:
		var q=pos+Y*(level+y-.146*push)
		for side in [.0,-1.,1.]:
			var reach=front
			if side!=.0:
				var breadth=.215 if y<.36 else .194
				var nose=.719 if y<.36 else (.837 if y<.84 else .684)
				reach=face*nose+lateral*(side*breadth)
			var tip=q+reach
			var hit=cast(q,tip+h*dt)
			if not hit or absf(hit.normal.y)>.444:continue
			var n=hit.normal.slide(Y).normalized()
			var budget=maxf(.0,(tip-hit.position).dot(n)-.008)/dt
			if h.dot(n)<-budget:h=h.slide(n)-n*budget
			if h.length_squared()<=.0009:return Vector3.ZERO
	return h

func push_off(dt:float):
	motion.push=.0
	if air<=.0:motion.launch_speed=.0
	if spring_time<.0:return
	spring_time+=dt
	if spring_time>=.244 or (velocity.y<.18 and is_on_floor()):
		spring_time=-1.
		return
	if spring_weight<=.0:return
	var clearance=maxf(.0,position.y-spring_floor)
	var h=after_jump*.039*(1.-exp(-spring_time/.039))
	h*=1.-smoothstep(.083,.244,spring_time)
	coat.position.y-=minf(h,clearance)*spring_weight
	motion.push=spring_weight*(1.-smoothstep(.047,.167,spring_time))

func ready_to_land(dt:float):
	# Estimate the touchdown time at the next foothold using the
	# vertical part of the trajectory. Reach with the forepaws first.
	var ready=.0
	if air>.0 and is_on_floor():ready=1.
	elif air>.28 and velocity.y<-.38:
		var speed=-velocity.y
		var reach=Vector3(velocity.x,.0,velocity.z)*minf(.153,.024+.022*speed)
		var center=global_position+reach
		var hit=cast(center+Y*.22,center-Y*(.64+.237*speed))
		if hit and hit.normal.y>.47:
			var d=maxf(.0,global_position.y-hit.position.y)
			var seconds=(sqrt(speed*speed+2.*GRAVITY*d)-speed)/GRAVITY
			ready=smoothstep(.181,.031,seconds)
	if air<.001:motion.approaching=.0
	elif is_on_floor():motion.approaching=1.
	else:motion.approaching=move_toward(motion.approaching,ready,dt*9.71)

func turn_clearance(side:float)->float:
	var origin=global_position+Y*.574
	var score=.0
	for i in [.267,.583,1.083,1.619,2.18]:
		var ray=forward().rotated(Y,side*i)
		var hit=cast(origin,origin+ray*1.284)
		var gap=origin.distance_to(hit.position) if hit else 1.284
		score+=minf(.893,gap)-2.8*smoothstep(.816,.291,gap)
	return score

func step(dt:float,desired:Vector3,rushing:bool,stalk:bool,walk:bool,looking:=Vector2.ZERO):
	shelf_time=maxf(.0,shelf_time-dt)
	leap_queue-=dt
	recently_spawned=maxf(0.,recently_spawned-dt)
	jumped-=dt
	alert_time=maxf(0.,alert_time-dt)
	sample_ground()
	var foot=(is_on_floor() or climbing) and jumped<.0
	var amount=clampf(desired.length(),0.,1.)
	var dir=desired.normalized()
	if foot:
		since_ground=0.
		if (global_position-last_safe).length_squared()>15. and get_floor_normal().y>.78 and not in_water:last_safe=global_position
	else:since_ground+=dt
	if amount>.04:
		idle=.0
		moving_time+=dt
	else:
		idle+=dt
		moving_time=0.
	var leap_now=leap_queue>0. and since_ground<.13 and jumped<-.03
	if leap_now:
		# A low stone spout may prevent the jump itself. Always
		# interrupt the drink on the input tick.
		if in_water:idle=.0
		leap_queue=-1.
		jumped=.18
		velocity.y=8.69 if rushing or in_water else 7.97
		if stalk:velocity.y=9.04
		after_jump=velocity.y
		motion.launch_speed=velocity.y
		spring_weight=.0
		if foot and not (climbing or in_water) and stair_time<=.0:
			spring_time=.0
			spring_floor=position.y
			spring_weight=smoothstep(.93,.995,minf(up.y,get_floor_normal().y))
			spring_weight*=1.-smoothstep(.015,.117,absf(nudge)+absf(stair_lift))
			spring_weight*=1.-.64*smoothstep(2.35,10.12,real_speed)
			spring_weight*=1.-smoothstep(.18,.62,maxf(motion.rest,motion.reach_out))
			if not motion.flex.small.is_empty():spring_weight*=.21
		foot=false
		since_ground=1.
		leap.emit()
	elif not foot:velocity.y=maxf(-28.,velocity.y-GRAVITY*dt)
	else:velocity.y=-.47
	# A small capsule climbs low risers, while an upper ray keeps the muzzle
	# from sliding through a vertical wall when walking straight towards it.
	var h=Vector3(velocity.x,0.,velocity.z)
	var fast=rushing and not stalk and not walk
	speed_goal=MAX_SPEED if fast else (1.27 if stalk else (1.81 if walk else 4.47))
	if in_water:speed_goal*=.73
	var want=dir*speed_goal*amount
	var accel=36. if fast else 29.
	if amount<.05:accel=37.
	if not foot and not leap_now:
		accel=18.3 if amount>.05 else 12.
		if amount>.01 and h.length()>want.length() and dir.dot(h.normalized())>.34:
			want=dir*h.length()
	if leap_now and amount>.05:
		h=dir*maxf(h.dot(dir),maxf(4.57,want.length()*.85))
	if amount>.05:
		last_intent=dir
		var facing=atan2(-dir.x,-dir.z)
		var target=angle_difference(yaw,facing)
		# An about-face has two almost equivalent paths. Prefer the side
		# with room for the muzzle, then keep turning along the shorter arc.
		if absf(target)>3.054 and foot and h.length()<4.:
			var towards=signf(target)
			if turn_clearance(towards)+.064<turn_clearance(-towards):
				target-=towards*TAU
		var angular=lerpf(13.,7.9,clampf(h.length()/11.,0.,1.))
		var d_yaw=clampf(target*(1.-exp(-dt*20.)),-angular*dt,angular*dt)
		yaw=wrapf(yaw+d_yaw,-PI,PI)
		turns=lerpf(turns,clampf(target*1.23,-1.,1.),1.-exp(-dt*7.7))
		if absf(target)>.77 and foot:
			want=forward()*speed_goal*amount*maxf(.06,cos(target*.8))
	else:turns=move_toward(turns,0.,dt*4.55)
	h=h.move_toward(want,accel*dt)
	if foot and h.length_squared()>.000001:h=cat.hearths.approach(global_position,forward(),h,dt)
	var proposed=h
	aside=move_toward(aside,.0,dt) if amount>.03 and foot else .0
	var y0=global_position.y
	cat.jars.nearby(global_position,vessels)
	var rise=.0
	climbing_time=maxf(.0,climbing_time-dt)
	if climbing:
		# Keep the shoulder over the riser while the feet are still at
		# its edge. Otherwise the curved capsule can roll backwards.
		var gap=(global_position-edge_point).dot(inward_dir)
		if gap>-.147 or h.dot(inward_dir)<.043 or climbing_time<=.0 or not foot:
			climbing=false
	if foot and h.length()>.16 and not climbing:
		rise=low_step(h,dt)
	if rise>.0:
		global_position+=Y*rise
		if stair_time>.0 and rise>.131:
			h*=minf(1.,(9.55-rise*12.5)/maxf(.1,h.dot(inward_dir)))
		climbing=true
	elif h.length()>.16 and not climbing:
		var lip=global_position+Y*(.462 if stalk else .623)
		# The body can pass close to the side of a door, but leaves
		# space for the head when moving directly towards a wall.
		var face=forward()
		var offset=.873
		var ray=face*offset+h*dt
		if not foot:lip=global_position+Y*.381
		# At a high terrace the lower face can be below the muzzle.
		# Only a riser low enough for the foot solver may come closer.
		var smooth_rise=stair_time>.0 or (foot and get_floor_normal().y<.973)
		if foot and not smooth_rise:lip=global_position+Y*.402
		var hit=cast(lip,lip+ray)
		if hit and foot and not smooth_rise:
			smooth_rise=cat.treads.find(hit.position,.832,1.123)!=null
			if smooth_rise:
				lip=global_position+Y*(.462 if stalk else .623)
				hit=cast(lip,lip+ray)
		if hit and absf(hit.normal.y)<.35:
			if foot and smooth_rise:
				var above=lip+Y*.566
				if not cast(above,above+ray) and not stalk:hit={}
			if hit:
				var flat=Vector3(hit.normal.x,0.,hit.normal.z).normalized()
				var gap=(lip+face*offset-hit.position).dot(flat)
				var budget=maxf(.0,gap)/maxf(dt,.001)
				if h.dot(flat)<-budget:h=h.slide(flat)-flat*budget
				# The tip can meet two different faces in a corner. Check
				# the side towards which the puma is still sliding.
				if h.length_squared()>.0009:
					var tip=lip+face*offset
					var check=cast(lip,tip+h*dt+h.normalized()*.169)
					if check and absf(check.normal.y)<.35 and check.normal.dot(flat)<.85:
						var other=Vector3(check.normal.x,0.,check.normal.z).normalized()
						var along=maxf(.0,(tip-check.position).dot(other))/maxf(dt,.001)
						if h.dot(other)<-along:
							h=h.slide(other)-other*along
							if h.dot(flat)<-budget-.002:h=Vector3.ZERO
					if h.length()>.04 and test_move(global_transform,h*dt,braking):
						if absf(braking.get_normal().y)<.49:
							h=h.limit_length(maxf(.0,braking.get_travel().length()-.004)/dt)
	if not foot and motion.launch_speed>.0 and not climbing:
		if amount>.22:h=catch_edge(h,dt)
		if not climbing:h=bound_flight(h,dt)
	planes.clear()
	var axis=Basis(Y,body_heading)*FORWARD
	if foot and not leap_now and not climbing:
		cat.halls.barriers(global_position,planes,axis,not vessels.is_empty())
	if not vessels.is_empty() and foot and not leap_now or not planes.is_empty():
		var body=coat.global_position
		if rise>.0:body.y-=rise
		var push=want.limit_length(minf(proposed.length()+.593,real_speed+.682)) if amount>.04 else Vector3.ZERO
		var slide=cat.jars.pivot(self,vessels,body,axis,h*dt,push*dt,dt)
		h=cat.jars.room(planes,body,axis,slide)/dt
	elif not vessels.is_empty() and vessels[0]==cat.jars.WORKER:
		# On a leap in a narrow bay, leave room to land clear of a
		# person even after the forepaws have left the floor.
		var mid=coat.global_position
		mid.y=cat.jars.worker.y
		h=cat.jars.walk([cat.jars.WORKER],mid,axis,h*dt)/dt
	var old=global_position
	if climbing:
		velocity.y=.0
		floor_snap_length=.0
	# Keep tangential motion at the basin limit. A sustained push
	# outwards should neither advance the odometer nor animate a run.
	if maxf(absf(old.x),absf(old.z))>BOUND-2.:
		var time=maxf(dt,.0001)
		h.x=clampf(h.x,minf(.0,-BOUND-old.x)/time,maxf(.0,BOUND-old.x)/time)
		h.z=clampf(h.z,minf(.0,-BOUND-old.z)/time,maxf(.0,BOUND-old.z)/time)
		# Within four millimetres, allow the contact solver to rest.
		# Otherwise its floor push and the attempted step can alternate.
		if old.x*h.x>.0 and absf(old.x)>BOUND-.004:h.x=.0
		if old.z*h.z>.0 and absf(old.z)>BOUND-.004:h.z=.0
	velocity.x=h.x
	velocity.z=h.z
	var preland=velocity.y
	move_and_slide()
	floor_snap_length=.42
	var delta=global_position-old
	stair_time=maxf(.0,stair_time-dt)
	if climbing:stair_time=.187
	var ground_speed=Vector2(delta.x,delta.z).length()/dt
	if not climbing and not is_on_floor() and jumped<=0. and preland<=0. and since_ground<.094:
		apply_floor_snap()
	if stair_time>.0 and not leap_now and jumped<=.0:
		nudge=clampf(nudge-global_position.y+y0,-.641,.349)
	elif air<.05 and is_on_floor() and global_position.y<y0-.173:
		# Cushion the vertical snap of the collision capsule across
		# a steep downward lip, even when it was not a climbing step.
		nudge=maxf(nudge,minf(.384,y0-global_position.y-.019))
	last_fall=minf(last_fall,preland)
	if is_on_floor():
		if not foot and last_fall< -2.3 and recently_spawned<=.0:
			elastic=clampf(absf(last_fall)*.058,.1,1.)
			impact.emit(absf(last_fall))
		last_fall=.0
	if is_on_floor() and velocity.y>0. and jumped<=0.:velocity.y=0.
	velocity.y=minf(10.1,velocity.y)
	# Stay in the reconstructed basin. The landscape beyond is scenic.
	var p=global_position
	var next=Vector3(clampf(p.x,-BOUND,BOUND),p.y,clampf(p.z,-BOUND,BOUND))
	if next!=p:
		# The slope response can deflect the last fraction of a step.
		global_position=next
		delta.x=next.x-old.x
		delta.z=next.z-old.z
		ground_speed=Vector2(delta.x,delta.z).length()/dt
		if next.x!=p.x:velocity.x=.0
		if next.z!=p.z:velocity.z=.0
	var border=maxf(absf(p.x),absf(p.z))>BOUND-6.
	if border!=edge:
		edge=border
		bounds_changed.emit(edge)
	if not p.is_finite() or p.y<altitude-4.4 or p.y>altitude+81.:
		var target=last_safe if last_safe.is_finite() and last_safe.distance_squared_to(p)<500. else home
		drop(target.x,target.z,yaw,target.y)
		rescue.emit()
		return
	air=move_toward(air,1. if not climbing and not is_on_floor() and (since_ground>.1 or jumped>.0) else 0.,dt*(7.35 if jumped>.0 else 6.4))
	elastic=move_toward(elastic,.0,dt*2.2)
	# Distance follows locomotion. A vertical floor correction with no
	# horizontal stride should not count as travel against a wall.
	if amount>.07 and ground_speed>.048:
		walked+=minf(dt*14.,delta.length())
	ctrl=move_toward(ctrl,1. if stalk else 0.,dt*4.3)
	real_speed=lerpf(real_speed,clampf(ground_speed,.0,14.),1.-exp(-dt*21.))
	pace=lerpf(pace,minf(real_speed,MAX_SPEED),1.-exp(-dt*(23. if real_speed<pace else 16.)))
	if pace<.068:pace=0.
	interact_ground(dt,real_speed)
	motion.look=motion.look.lerp(looking,1.-exp(-dt*4.))
	motion.turn=turns
	motion.landing=elastic
	ready_to_land(dt)
	# The call begins with a lift of the throat. The jaw opens as
	# the chin comes up, then eases back into the ordinary gait.
	motion.alert=smoothstep(.24,.84,alert_time)*smoothstep(1.52,1.312,alert_time)
	motion.wading=move_toward(motion.wading,1. if in_water else 0.,dt*8.9)
	motion.trill=motion.alert*clampf(1.-absf(alert_time-.94)*2.06,0.,1.)
	poise(dt)
	push_off(dt)
	dry_off(dt)
	motion.flex.sample(coat.global_transform,motion,dt)
	if in_water or motion.sip.amount>.0 or motion.sip.idle!=.0:motion.sip.advance(self,dt)
	motion.tick(dt,pace,air,velocity.y,ctrl,coat.global_transform)
	if motion.sip.amount>.0 or motion.lap_draw.visible:motion.lap_draw.draw_sip(self,motion.sip,dt)
	feelers()
	previous=global_position

var first_jar:=-1
var second_jar:=-1

func feelers():
	# Send only the two vessels closest to the whiskers. Their
	# positions are static, so update the uniforms on a change.
	var first:=-1
	var second:=-1
	if not vessels.is_empty():
		var at0:Vector3=coat.global_transform*motion.rig.get_bone_pose(4)*Vector3(.0,.659,-.781)
		var a=.687
		var b=a
		for i:int in vessels:
			if not cat.jars.tall(i):continue
			var offset:Vector3=at0-cat.jars.base(i)
			var distance=offset.x*offset.x+offset.z*offset.z
			if distance<a:
				b=a
				second=first
				a=distance
				first=i
			elif distance<b:
				b=distance
				second=i
	if first!=first_jar:
		first_jar=first
		motion.mat.set_shader_parameter("jar_first",cat.jars.profile(first))
	if second!=second_jar:
		second_jar=second
		motion.mat.set_shader_parameter("jar_second",cat.jars.profile(second))
