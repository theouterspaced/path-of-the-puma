extends RefCounted
## World-space activity data, prepared on a loader thread. Only the camera's
## neighbourhood needs a pose or a graphics instance in the current frame.
var hummingbirds=preload("res://scripts/hummingbirds.gd").new()
var dogs=preload("res://scripts/yarddogs.gd").new()
var cavies=preload("res://scripts/cavies.gd").new()
var library=preload("res://scripts/actor_library.gd").new()
const CELL=54.
var sections:Dictionary={}
var routes:Array=[]
var counts={}
var grinding:Array[Individual]=[]
var fieldwork:Array[Individual]=[]
var total=0
var keys:Dictionary={}
var ground=preload("res://scripts/footways.gd").new()

class Individual:
	var furrow:=Vector3.ZERO
	var tilling:=false
	var bare:=false
	var footwear_visit:=-1
	var footwear_at:=-1.
	var model:String
	var act:String
	var group:int
	var palette:int
	var role:int
	var scale:float
	var frozen_at:=-1.
	var frozen_point:=Vector3.ZERO
	var last_place:=Vector3.ZERO
	var last_yaw:=0.
	var last_sample:=-2.
	var stamp_at:=-2.
	var stamp_phase:=.0
	var cadence:=0.
	var lateral:=0.
	var step_kind:=0
	var step_phase:=.0
	var step_amount:=.0
	var brace:=.0
	var seed:float
	var lead:=.0
	var location:Vector3
	var beam:=.0
	var frame_scale:=1.
	var room:=-1
	var across:=Vector3.ZERO
	var retreat:=Vector3.ZERO
	var kettle:=Vector4.ZERO
	var original:Vector3
	var correction:=Vector3.ZERO
	var updated:=-1.
	var supported:=false
	var margin:=.32
	var normal:=Vector3.UP
	var path_normal:=Vector3.ZERO
	var cross_gap:=.0
	var yaw:float
	var speed:float
	var origin:float
	var side:float
	var lag:float
	var pace:float
	var state:float
	var turn:float
	var active:bool
	var planted:bool
	var exits:=PackedVector3Array()
	var kneeling:bool
	var upright:=.0
	var warned_until:=-1.
	var shift:=Vector3.ZERO
	var dodge:=Vector3.ZERO
	var steering:=Vector3.ZERO
	var drift:=Vector3.ZERO
	var target:float
	var reaction:float
	var action_start:float
	var action_length:float
	var fly_start:=-500.
	var fly_bearing:float
	var radius_m:=.0
	var rise_m:=.0
	var lap:=7.
	var moved:=false
	var called:=false
	func _init(key,idx):
		model=key
		group=idx
	func is_human():
		return role==0

class Route:
	var bounds:Rect2
	var path:=PackedVector3Array()
	var direction:=PackedVector3Array()
	var steps:int
	var length:float
	var actors:Array[Individual]=[]
	func add_path(xyz,length_m):
		length=length_m
		path.resize(len(xyz))
		for i in xyz.size():
			var v=xyz[i]
			path[i]=Vector3(v[0],v[1],v[2])
			var b=Vector2(v[0],v[2])
			if i==0:bounds=Rect2(b,Vector2(.01,.01))
			else:bounds=bounds.expand(b)
		bounds=bounds.grow(3.)
		steps=path.size()-1
		direction.resize(path.size())
		for i in path.size():
			direction[i]=(path[mini(i+1,steps)]-path[maxi(0,i-1)]).normalized()

func who(d:Array):
	var person=Individual.new(d[0],keys[d[0]])
	person.act=d[1]
	person.role=0 if person.model.begins_with("p") else 1
	person.palette=int(d[2])
	person.scale=d[3]
	person.margin=.562 if person.role else .328
	var a=library.actions[person.act]
	person.action_start=a[0]
	person.action_length=a[1]
	person.pace=1./a[2]
	person.kneeling=person.act in ["invert","serve","cook","spin","sit","listen","grind"]
	person.planted=person.act in ["dig","invert","count","weave","serve","stone","sit","listen","cook","reap","spin","grind"]
	total+=1
	return person

func house(p:Individual):
	var loc=Vector2i(floori(p.location.x/CELL),floori(p.location.z/CELL))
	if not sections.has(loc):sections[loc]=[]
	sections[loc].append(p)

static func uphill(c,pt:Vector3,r:float):
	var h=c.height(pt.x,pt.z)
	var dx=clampf((h-c.height(pt.x+r,pt.z))/r,-.372,.372)
	var dz=clampf((h-c.height(pt.x,pt.z+r))/r,-.372,.372)
	return Vector3(dx,1,dz).normalized()

# These files share joint indices, motion ranges, keys and palette rows.
# Verify the set before creating graphics resources or interpreting any
# entry as an array offset. The hummingbird has its own binding in cantuta.
const CAST_FILES=["residents.json","clearance.dat","moves.art","handwoven.art",
		"people.art","ages.art","wild.art","caravan.art","cuy.art","cuartos.dat",
		"allqu.art","kennels.dat"]

static func verify_cast(folder:String="res://data")->bool:
	var manifest=FileAccess.open(folder.path_join("actors-index.dat"),FileAccess.READ)
	if not manifest or manifest.get_length()!=4+36*CAST_FILES.size():return false
	if manifest.get_buffer(4).get_string_from_ascii()!="QAC1":return false
	for name0 in CAST_FILES:
		var size=manifest.get_32()
		var expected=manifest.get_buffer(32)
		if size<1 or size>67108864 or expected.size()!=32:return false
		var path=folder.path_join(name0)
		var file=FileAccess.open(path,FileAccess.READ)
		if not file or file.get_length()!=size:return false
		file.close()
		if FileAccess.get_sha256(path)!=expected.hex_encode():return false
	return true


var cast_status:=0
func scan_cast():
	cast_status=1 if verify_cast() else -1

func prepare(c)->bool:
	if not cast_status:scan_cast()
	var verified:=cast_status>0
	cast_status=0
	if not verified:return false
	if not ground.prepare():return false
	if not library.prepare(c.materials[9],["people","wild","caravan","ages"]):return false
	if not cavies.prepare(c,library):return false
	if not dogs.prepare(c,library):return false
	if not hummingbirds.prepare(c,library):return false
	var json=JSON.parse_string(FileAccess.get_file_as_string("res://data/residents.json"))
	if not json is Dictionary:return false
	counts=json.counts
	var plot=json.get("plough")
	if not plot is Array or plot.size()!=4:return false
	for v in plot:
		if not v is float or not is_finite(v):return false
	c.materials[c.FLOWER].set_shader_parameter("worked_row",Vector4(plot[0],plot[1],plot[2],plot[3]))
	c.materials[c.SPROUT].set_shader_parameter("worked_row",Vector4(plot[0],plot[1],plot[2],plot[3]))
	for k in ["p0","p1","p2","p3","p4","p5","p6","p7","p8","p9","p10","p11","p12","p13","p14","p15","p16","llama","load","fleece","condor","thrush"]:
		keys[k]=keys.size()
	var pots=[]
	for row in c.records.effects:
		if row[0]=="hearth" and row.size()>=10 and row[4]:
			pots.append(Vector4(row[6],row[7],row[8],row[9]))
	for d in json.idle:
		var person=who(d)
		person.seed=d[4]
		person.location=Vector3(d[5],d[6],d[7])
		person.original=person.location
		if person.planted:
			# Workers can already be seated close to a loom or a basket.
			# Keep at least their starting clearance during a sidestep.
			person.margin=clampf(ground.free_at(person.location)-.009,.202,.323)
		person.normal=uphill(c,person.location,.59 if person.role else .26)
		person.yaw=d[8]
		if person.act=="weave":
			var floor_height=person.scale*(.995+person.seed*.061)
			var index=clampi(roundi((floor_height-.888)/.029),0,6)
			person.scale=.888+.029*index
			if index:
				var pose=library.actions["weft"+str(index)]
				person.action_start=pose[0]
			var post=person.location+Basis(Vector3.UP,person.yaw)*Vector3(-.01,.0,.715)
			person.beam=c.height(post.x,post.z)
			if d.size()>10:
				if d.size()!=14:return false
				person.room=int(d[10])
				person.frame_scale=d[11]
				person.beam=d[12]
				person.normal=Vector3.UP
				person.scale*=person.frame_scale
				if person.room<0 or person.room>=4096:return false
				if person.frame_scale<.8 or person.frame_scale>1.2:return false
				var site=c.halls.record(16*person.room)
				var wing=Vector3(site.z,.0,site.w)
				# The steep posts and the nearby yarn basket leave room to
				# retreat into the centre, or a little to the open side.
				person.across=wing*(-d[13])
				person.retreat=wing.cross(Vector3.UP)
		# At a shared activity use the same beat without disturbing
		# the order of arrival or the proportions on the two rigs.
		var clock:float=d[9] if d.size()>9 else person.seed
		person.lead=clock-person.seed
		person.pace*=.911+.169*clock
		if person.act=="grind":grinding.append(person)
		if person.act=="dig" or person.act=="invert":
			if d.size()!=12:return false
			person.pace=1./library.actions[person.act][2]
			person.tilling=true
			person.furrow=Vector3(d[10],d[6],d[11])
			if person.act=="dig":fieldwork.append(person)
		if person.act=="cook":
			# Find the vessel directly in front, in the same work group.
			var aim=person.location+Vector3(sin(person.yaw),.0,cos(person.yaw))*.88
			var best=.36
			for pot in pots:
				var gap=aim.distance_to(Vector3(pot.x,pot.y,pot.z))
				if gap<best:
					best=gap
					person.kettle=pot
		house(person)
	for g in json.paths:
		var road=Route.new()
		road.add_path(g[1],g[0][0])
		for d in g[2]:
			var person=who(d)
			person.speed=d[4]
			person.origin=d[5]
			person.lag=d[6]
			person.side=d[7]
			person.seed=fposmod(.593*person.palette+person.origin+person.lag*.137,1.)
			# The planted part of each gait moves backwards by this distance
			# per cycle. Account for the individual length of a body.
			var span=(.567/.561) if not person.role else (.598/.566)
			if person.act=="jog":span=.714/.389
			person.pace=person.speed/(span*person.scale*(.954+person.seed*.123))
			road.actors.append(person)
		routes.append(road)
	for d in json.birds:
		var bird=who(["thrush","forage",0,.921+d[4]*.215])
		bird.location=Vector3(d[0],d[1],d[2])
		bird.yaw=d[3]
		bird.seed=d[4]
		bird.role=2
		house(bird)
	return true
