extends RefCounted
## Short routes in the living quarters. Each end of a door screen
## has an independent run with space to turn outside the narrow gap.
const STRIDE=13
const Y=Vector3.UP
const CELL=16.
const SkinData=preload("res://scripts/skin.gd")
var crossing:Array[Run]=[]
var groups:Dictionary[Vector2i,Array]={}
var homes:=0
var calls:=0
var active:=0
var nearest:=INF
var watching:=Vector3.ZERO
var voice:=Vector3.ZERO
var vocal_distance:=INF
var alarm:=false
var next_call:=-20.
var last_call:=-20.

class Run extends RefCounted:
	var room:=0
	var entry:=Vector3.ZERO
	var axis:=Vector3.ZERO
	var ahead:=Vector3.ZERO
	var threshold:=Vector3.ZERO
	var half:=.0
	var deep:=.0
	var across:=.0
	var portal:=.0
	var corner:=.0
	var first:=.0
	var second:=.0
	var last:=.0
	var length:=.0
	var hand:=.0
	var mouth:=.0
	var stop:=.0
	var size:=1.
	var color:=0
	var seed:=.0
	var wait:=.0
	var goal:=.0
	var look:=.0
	var pace:=.0
	var at:=.0
	var speed:=.0
	var turn:=.0
	var stride:=.0
	var head:=.0
	var angle:=.0
	var recent:=-50.
	var hiding:=false
	var position:=Vector3.ZERO
	var heading:=Vector3.ZERO
	var food:=Vector3.ZERO
	var food_basis:=Basis.IDENTITY

	const START=.324
	const STRAIGHT=.106
	# Distances along the centreline. From the wall out to a curved
	# section around the end of the screen and back towards the grass.
	func make(row:PackedFloat32Array,i:int,j:int,rooms:PackedFloat32Array):
		room=int(row[i])
		var base=room*16
		var right=Vector3(row[i+4],.0,row[i+5])
		ahead=Vector3(right.z,.0,-right.x)
		hand=1. if j==0 else -1.
		axis=right*hand
		entry=Vector3(row[i+1],row[i+2],row[i+3])+axis*row[i+6]
		half=rooms[base+4]*.5-rooms[base+8]
		deep=rooms[base+5]-2.*rooms[base+8]
		portal=rooms[base+11]*.5
		threshold=Vector3(rooms[base],entry.y,rooms[base+1])-ahead*(deep*.5)
		across=row[i+8]
		mouth=row[i+7]
		stop=row[i+9+j*2]
		corner=across-STRAIGHT
		first=START+STRAIGHT+PI*.5*corner
		second=first+(stop-across-mouth-corner)
		last=second+PI*.5*across
		length=last+row[i+10+j*2]
		seed=fposmod(sin((room*2+j+111.53)*532.6541)*9521.1117,1.)
		color=int(seed*1771.)%231
		size=.794+.207*fposmod(seed*197.23,1.)
		pose(length)
		food=position+heading*(.113*size)
		food_basis=Basis(Vector3.UP,angle+.73*seed-.36).scaled(Vector3.ONE*size)

	func pose(dist:float):
		var x=.0
		var y=mouth
		var bend=.0
		if dist<=START+STRAIGHT:
			x=dist-START
		elif dist<=first:
			bend=(dist-START-STRAIGHT)/corner
			x=STRAIGHT+corner*sin(bend)
			y+=corner*(1.-cos(bend))
		elif dist<=second:
			x=across
			y=mouth+corner+dist-first
			bend=PI*.5
		elif dist<=last:
			var a=(dist-second)/across
			x=across*cos(a)
			y=stop-across+across*sin(a)
			bend=PI*.5+a
		else:
			x=last-dist
			y=stop
			bend=PI
		position=entry+axis*x+ahead*y
		var tangent=axis*cos(bend)+ahead*sin(bend)
		angle=atan2(tangent.x,tangent.z)+hand*(turn*PI+head)
		heading=Vector3(sin(angle),.0,cos(angle))

	func nearby(hero:Vector3,velocity:Vector3)->bool:
		if absf(hero.y-entry.y)>1.572:return false
		var local=hero-threshold
		var x=local.dot(axis)
		var z=local.dot(ahead)
		if absf(x)<half and z>=.0 and z<deep:return true
		# Through the nearby opening or approaching it at a run.
		if z>=.0 or z< -12.:return false
		var toward=velocity.dot(ahead)
		if absf(x)<portal-.047 and z> -1.603:return true
		return toward>.714 and -z<toward*.928 and absf(x-z*velocity.dot(axis)/toward)<portal-.037

	func update(dt:float,time:float,hero:Vector3,velocity:Vector3,call:float,hour:float)->bool:
		var hazard=nearby(hero,velocity)
		var gap=100.
		var danger=false
		var warning=false
		var quick=false
		if hazard:
			var relative=position-hero
			relative.y=.0
			gap=relative.length()
			var speed_in=velocity.dot(relative)/maxf(.021,gap)
			var to_gate=(threshold-hero).dot(ahead)
			var coming=to_gate>.0 and velocity.dot(ahead)>1.8
			quick=(speed_in>.39 or coming)
			var bound=.938*maxf(speed_in,velocity.dot(ahead) if coming else .0)
			var limit=1.773+.303*seed+clampf(bound,.0,10.)
			danger=gap<limit or (gap<4.75 and time-call<.82)
			warning=gap<3.336+seed*.781 or danger
		var alert=false
		var t=time+6.512*seed
		if recent<time-.48 or recent>time+.005:
			var nap=(hour<5. or hour>20.) and sin(t*.391)<-.35
			hiding=danger or nap
			at=.0 if hiding else length
			goal=at
			turn=.0
			wait=1.312+seed*2.38
			pace=.0
			stride=seed
			head=.0
			speed=.0
			look=.0
		recent=time
		if dt<=.0:
			pose(at)
			return false
		wait-=dt
		if danger:
			if not hiding and at>first and quick:alert=true
			hiding=true
			wait=1.626+seed*2.51
			goal=.0
		elif wait<=.0:
			if hiding:
				hiding=false
				goal=length
				wait=5.74+seed*6.41
			elif warning:
				goal=length
				wait=1.35+seed
			else:
				var k=sin(t*2.718+seed*17.)
				var late=hour<5. or hour>20.
				if at>first and k<(-.23 if late else -.921):
					goal=.0
					hiding=true
					wait=(14.6 if late else 5.3)+seed*6.7
				elif goal<length-.01:
					goal=length
					wait=3.29+seed*3.24
				else:
					goal=length-.218-.078*k
					wait=1.738+seed*.901
		# In the narrow shelter, back out without changing orientation.
		# Wait for space at the end before turning through half a circle.
		var prior=turn
		# Keep the whole turn in the open even if a new alarm comes
		# just as this animal was emerging from shelter.
		var pivot=first+.068
		if at>pivot or (turn>.00001 and turn<.99999):
			turn=move_toward(turn,1. if hiding else .0,dt*(9.135 if danger else 3.86))
		var rotating=turn>.00001 and turn<.99999
		var limit=3.16+seed*.294 if danger else (1.122 if hiding else .411+.263*seed)
		if rotating:limit=1.75 if danger else .13
		var accel=33.55 if danger else 4.31
		# Carry the burst round the corner instead of stopping midway
		# if the puma crosses the animal’s line of sight at the jamb.
		if hiding and speed< -1.46:limit=maxf(limit,-speed)
		var dist=goal-at
		var wanted=signf(dist)*minf(limit,sqrt(2.*accel*absf(dist)))
		if danger and speed>.0:speed=.0
		speed=move_toward(speed,wanted,accel*dt)
		var step=clampf(speed*dt,-at,length-at)
		if absf(step)>=absf(dist) and step*dist>=.0:
			step=dist
			speed=.0
		if rotating and step<.0 and at+step<pivot:
			step=maxf(.0,pivot-at)
			speed=.0
		at=clampf(at+step,.0,length)
		var run=smoothstep(.0,.482,absf(speed))
		var gait=run*lerpf(.46,1.,smoothstep(.37,1.666,absf(speed)))
		if absf(turn-prior)>.00001:gait=maxf(.286,gait)
		pace=move_toward(pace,gait,dt*(22.6 if danger else 8.43))
		var delta=step*(1. if turn<.5 else -1.)
		stride=fposmod(stride+(delta+.107*absf(turn-prior))/(size*.196*maxf(.251,pace)),1.)
		var forage=at>length-.044 and not hiding and not warning
		var sniff=minf(1.,.849+.163*sin(6.513*t)+.101*sin(13.47*t))
		var lift=1. if warning and not hiding else (-sniff if forage and sin(1.878*t)<.721 else .086)
		look=move_toward(look,lift,dt*4.113)
		var glance=(.261*sin(1.612*t)+.17*sin(4.213*t)) if at>last and not hiding and not forage else .0
		head=move_toward(head,glance,dt*3.13)
		pose(at)
		return alert

static func tile(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func read(packet:PackedByteArray,rooms:PackedFloat32Array)->bool:
	if packet.size()<8 or packet.slice(0,4).get_string_from_ascii()!="QCV1":return false
	var n=packet.decode_u32(4)
	if n==0 or n>4096 or packet.size()!=8+4*n*STRIDE:return false
	var rows=packet.slice(8).to_float32_array()
	var index:Dictionary[Vector2i,Array]={}
	var allocated={}
	for i in range(0,rows.size(),STRIDE):
		for j in STRIDE:
			if not is_finite(rows[i+j]):return false
		if rows[i]!=floorf(rows[i]) or rows[i]<0. or rows[i]>=4096.:return false
		var room=int(rows[i])
		var f=room*16
		if f+15>=rooms.size() or allocated.has(room):return false
		if rooms[f+9]!=1. or rooms[f+14]<.999:return false
		allocated[room]=true
		var p=Vector3(rows[i+1],rows[i+2],rows[i+3])
		var across=Vector2(rows[i+4],rows[i+5])
		if absf(across.length_squared()-1.)>.001 or across.distance_to(Vector2(rooms[f+2],rooms[f+3]))>.001:return false
		if absf(p.y-rooms[f+6]-.012)>.001:return false
		var d=Vector2(p.x-rooms[f],p.z-rooms[f+1])
		if absf(across.cross(d)-rooms[f+5]*.5+rooms[f+8])>.002:return false
		var wall=minf(absf(across.dot(d))-rooms[f+11]*.5,rooms[f+4]*.5-rooms[f+8]-absf(across.dot(d)))
		if rows[i+6]<.73 or rows[i+6]>1.26 or rows[i+8]<.23 or rows[i+8]>.347:return false
		if wall<rows[i+6]+rows[i+8]+.149 or rows[i+7]<.084 or rows[i+7]>.149:return false
		var k=tile(p)
		if not index.has(k):index[k]=[]
		for j in 2:
			var path=Run.new()
			path.make(rows,i,j,rooms)
			if path.second<path.first or path.length<1. or path.length>3.4:return false
			if path.stop<.7 or path.stop>1.397 or path.length-path.last<.1 or path.length-path.last>.4:return false
			if not path.food.is_finite():return false
			index[k].append(path)
	groups=index
	homes=n
	return true

func prepare(cat,library)->bool:
	var raw=FileAccess.get_file_as_bytes("res://data/cuartos.dat")
	if not read(raw,cat.halls.data):return false
	var mat=cat.material("cavy",["cloud","portals"])
	var coat=SkinData.coat_texture()
	if not coat:return false
	mat.set_shader_parameter(&"fibers",coat)
	if not library.add_models(mat,["cuy"]):return false
	for key in ["coat0","coat1","coat2","grass"]:
		if not library.meshes.has(key):return false
	cat.materials[102]=mat
	return true

func animate(dt:float,crowd,bodies:Array,grass,hour:float):
	active=0
	crossing.clear()
	nearest=INF
	vocal_distance=INF
	alarm=false
	if not crowd.enabled:return
	var velocity:Vector3=crowd.prediction/.367
	var center=tile(crowd.focus)
	var steps=clampi(ceili(dt*60.),1,12)
	var h=minf(.2,dt)/steps
	var time:float=crowd.time
	var cut=17. if crowd.compact else 22.
	var range2=cut*cut
	for x in range(center.x-2,center.x+3):
		for z in range(center.y-2,center.y+3):
			var k=Vector2i(x,z)
			if not groups.has(k):continue
			for path:Run in groups[k]:
				if path.entry.distance_squared_to(crowd.focus)>range2:continue
				var rushed=false
				for j in steps:
					if path.update(h,time-(steps-j-1)*h,crowd.player,velocity,crowd.call_at,hour):rushed=true
				var p=path.position
				var visible=path.at>.146
				var near=p.distance_squared_to(crowd.player)
				if visible and near<17.24 and path.nearby(crowd.player,Vector3.ZERO):
					if near<4.25:crossing.append(path)
					if near<nearest:
						nearest=near
						watching=p+Y*.077
					if rushed or (not alarm and near<vocal_distance and path.at>path.last):
						vocal_distance=near
						voice=p+Y*.05
						alarm=rushed
				var distance=p.distance_to(crowd.focus)
				if distance>cut:continue
				if crowd.framing and crowd.outside(p,.592,distance,true):continue
				var view=distance/crowd.eye_zoom
				var code=path.room+1 if path.room<2048 else 2047-path.room
				if view<10.2:
					grass.put(path.food,path.food_basis,.0,.0,.0,code)
				var q=2 if view<(1.19 if crowd.compact else 2.+crowd.quality*.42) else (1 if view<(4.72 if crowd.compact else 7.12) else 0)
				var pose=Basis(Y,path.angle).scaled(Vector3.ONE*path.size)
				bodies[q].put(p,pose,path.stride,path.pace,path.look,code,path.color)
				if view<10.4:
					crowd.shades.put(p+Y*.003,pose*Basis.from_scale(Vector3(.108,1.,.191)),.0,.0,.0,.0,.651)
				active+=1
	nearest=sqrt(nearest)
	vocal_distance=sqrt(vocal_distance)
	if dt>.0 and vocal_distance<4.15 and ((alarm and last_call<time-1.34) or time>next_call):
		next_call=time+4.71+1.737*sin(time)
		last_call=time
		calls+=1

func lift(pad:Vector3)->float:
	# Maintain room over the back of a small animal crossing between
	# paw placements. Include at most two fixed ticks of travel since
	# the last visit to the crowd, even at modest graphics settings.
	var dy=.0
	for path:Run in crossing:
		var x=pad.x-path.position.x
		var z=pad.z-path.position.z
		if x*x+z*z>.288:continue
		var margin=minf(.124,absf(path.speed)*.035)
		var reach=.128*path.size
		var width=.058*path.size
		var side=absf(path.heading.z*x-path.heading.x*z)
		var along=absf(path.heading.x*x+path.heading.z*z)
		var outside=maxf(side-width,along-reach)-margin
		if outside>=.19:continue
		var rise=path.position.y+path.size*.124+.044-pad.y
		if rise>.0 and rise<.326:
			dy=maxf(dy,rise*smoothstep(.178,.066,outside))
	return dy
