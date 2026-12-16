extends Node3D
## Shared articulated meshes. Assets, terrain and actors all use one scale.
## People and animals make room for a nearby puma, without an invisible wall.
const Book=preload("res://scripts/residents.gd")
const Resident=Book.Individual
const Route=Book.Route
const Y=Vector3.UP
const CELL=Book.CELL
var cast
var land
var quality:=1
var enabled:=true
var groups=[]
var shades:Patch
var ground
var probe:=PhysicsRayQueryParameters3D.create(Vector3.UP,Vector3.DOWN,1)
var waiting:Array[Resident]=[]
var responses:Array=[]
var settled:=PackedVector3Array()
var margins:=PackedFloat32Array()
var clearances:=PackedVector3Array()
var num_settled:=0
var time:=0.
var field_phrase:=-1.
var visit:=0
var wetness:=.0
var player:=Vector3.ZERO
var focus:=Vector3.ZERO
var active_people:=0
var active_herd:=0
var active_birds:=0
var close_people:=0
var close_herd:=0
var seen:=0
var total_time:=0
# A short list of nearby movements for the puma. Use final world positions
# before the camera culls a figure. Keep the soundscape's origins separate.
var wing_near:=false
var subjects:=PackedInt64Array()
var sight_points:=PackedVector4Array()

var nearby_animal:=Vector3.ZERO
var nearby_bird:=Vector3.ZERO
var animal_d:=INF
var bird_d:=INF
var level:=1.
var call_at:=-50.
var radius:=176.
var silhouette:=96.
var small_groups=[]
var dogs=[]
var cuyes=[]
var greens:Patch
var spindles=[]
var cobbles=[]
var flakes:Patch
var stones=[]
var ladles=[]
var weaving=[]
var clods=[]
var furrows=[]
var compact=false
var close_limit:=15.
var far_limit:=63.
var phase=0
var last_view:=Vector3(INF,INF,INF)
var batch_origin:=Vector3.ZERO
var neighbours:Array[Resident]=[]
var moving_near:Array[Resident]=[]
var refresh_steering:=true
var steer_delay:=0.
var prediction:=Vector3.ZERO
var old_hero:=Vector3.ZERO
var postures:Dictionary
var lens:Camera3D
var sunlight:DirectionalLight3D
var framing:=false
var framed:=Transform3D.IDENTITY
var cached_fov:=.0
var visible_size:=Vector2.ZERO
var eye_zoom:=1.
var limit_left:=Vector3.ZERO
var limit_right:=Vector3.ZERO
var limit_top:=Vector3.ZERO
var limit_bottom:=Vector3.ZERO
var shadow_reach:=Vector4.ZERO
signal wings(pos:Vector3)
signal field_cue(kind:String,where:Vector3,gain:float)
signal foot_sound(at:Vector3,scale_m:float,camelid:bool,bare:bool)
signal footstep(at:Vector3,direction:Vector3,scale_m:float,camelid:bool,side:float)

class Patch:
	var multi:MultiMesh
	var node:MultiMeshInstance3D
	var data:PackedFloat32Array
	var count=0
	var capacity=0
	var last_size=0
	var area=AABB()
	var changed=false
	var actor:bool
	func _init(parent,obj,title,shadow=true,articulated=false):
		actor=articulated
		multi=obj
		node=MultiMeshInstance3D.new()
		node.name=title
		node.multimesh=multi
		if not shadow:node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.visible=false
		parent.add_child(node)
	# Each silhouette shares the actor's actual transforms, packed joint
	# times, planted feet, articulation and culling bounds. It only needs
	# the next coarser topology in the directional shadow atlas.
	var cast_node:MultiMeshInstance3D
	var outline:MultiMesh

	func cast_with(shape:MultiMesh):
		# A missing lower level leaves the regular shadow untouched.
		if not shape or not shape.mesh:return
		outline=shape
		cast_node=MultiMeshInstance3D.new()
		cast_node.name="Silhouette"
		cast_node.multimesh=outline
		cast_node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(cast_node)

	func sync(size:int):
		if outline.instance_count!=capacity:outline.instance_count=capacity
		outline.visible_instance_count=size
		outline.custom_aabb=multi.custom_aabb
		outline.buffer=data

	func lighting(enabled:bool):
		if not cast_node or cast_node.visible==enabled:return
		if enabled and last_size:sync(last_size)
		cast_node.visible=enabled
	func put(p:Vector3,b:Basis,t0:float,t1:float,q:float,dye:float,shade:float=1.,feet:int=0,hall:int=-1,bare:=false):
		if count==capacity:
			capacity=maxi(8,capacity*2)
			data.resize(capacity*20)
			changed=true
		var j=count*20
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
		if not actor:
			data[j+12]=shade
			data[j+13]=1.
			data[j+14]=1.
			data[j+15]=1.
			data[j+16]=t0
			data[j+17]=t1
			data[j+18]=q
			data[j+19]=dye
		else:
			# The Compatibility renderer packs each instance channel to
			# half precision. All integers through 2048 survive. Keep
			# the two low eleven-bit rows in custom.x/y, their high bits
			# alongside the eight-bit dye, and both subframes in colour.a.
			# The negative second clock still holds a stair displacement.
			var pose0=roundi(t0*32.)
			var pose1=roundi(t1*32.)
			# On a flight, the unused second pose can hold the walker's
			# placement along the stair. A negative row distinguishes it.
			if feet>16777215:pose1=-1-((feet>>24)&65535)
			var ink=floori(dye)
			# A level workshop needs no sandal tilt. Its twelve bits
			# instead carry the room address for the person and tools.
			if hall>=0:feet=(feet&4095)|(hall<<12)
			data[j+12]=feet&2047
			data[j+13]=(feet>>11)&2047
			if hall>=0:data[j+13]=-1.-data[j+13]
			data[j+14]=((feet>>22)&3)+4*roundi((dye-ink)*1022.)
			# The sign is free even for a resident with a packed room.
			if bare:data[j+14]=-1.-data[j+14]
			data[j+15]=1024+(pose0&31)+((pose1&31)<<5)
			data[j+16]=(pose0>>5)&2047
			data[j+17]=(pose1>>5) if pose1<0 else ((pose1>>5)&2047)
			data[j+18]=q
			data[j+19]=ink+((pose0>>16)<<8)+((maxi(pose1,0)>>16)<<9)
		if not count:area=AABB(p,Vector3.ONE*.01)
		else:area=area.expand(p)
		count+=1
	func emit_all():
		if count:
			if changed:
				multi.instance_count=capacity
				changed=false
			if last_size!=count:multi.visible_instance_count=count
			multi.custom_aabb=area.grow(2.58)
			multi.buffer=data
			if cast_node and cast_node.visible:sync(count)
			node.visible=true
		elif last_size:
			node.visible=false
		last_size=count
		count=0

func notice(figure:RefCounted,where:Vector3,weight:float):
	subjects.append(figure.get_instance_id())
	sight_points.append(Vector4(where.x,where.y,where.z,weight))

var cast_patch:Patch
var cutout:ShaderMaterial
var project_sun:=false

func prepare_cutout():
	# One box per moving silhouette. The shader resolves a ray to the
	# visible surface, so a sloping bank or a step needs no separate decal.
	cutout=ShaderMaterial.new()
	cutout.shader=preload("res://materials/sunprint.gdshader")
	cutout.set_shader_parameter(&"frames",cast.library.textures[0])
	cutout.set_shader_parameter(&"rows",1./cast.library.textures[0].get_height())
	if land.horizons:cutout.set_shader_parameter(&"horizons",land.horizons)
	if land.canopy:cutout.set_shader_parameter(&"cover_heights",land.canopy)
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	var vertices=PackedVector3Array()
	for i in 8:vertices.append(Vector3(i&1,(i>>1)&1,(i>>2)&1))
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_INDEX]=PackedInt32Array([
		0,1,3,0,3,2, 5,4,6,5,6,7, 4,0,2,4,2,6,
		1,5,7,1,7,3, 4,5,1,4,1,0, 2,3,7,2,7,6])
	var tint=PackedColorArray()
	tint.resize(8)
	tint.fill(Color.WHITE)
	arrays[Mesh.ARRAY_COLOR]=tint
	var box=ArrayMesh.new()
	box.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	box.surface_set_material(0,cutout)
	var many=MultiMesh.new()
	many.transform_format=MultiMesh.TRANSFORM_3D
	many.use_colors=true
	many.use_custom_data=true
	many.mesh=box
	cast_patch=Patch.new(self,many,"Sunlight",false,true)
	cast_patch.node.extra_cull_margin=9.

func cast_light():
	project_sun=false
	if not compact or not sunlight or sunlight.shadow_enabled:return
	var basis=sunlight.global_basis
	var heading=basis.z
	var strength=smoothstep(.068,.414,sunlight.light_energy)
	strength*=smoothstep(.083,.251,heading.y)
	if strength<.002:return
	project_sun=true
	cutout.set_shader_parameter(&"sun_view",basis.transposed())
	cutout.set_shader_parameter(&"power",strength*sunlight.shadow_opacity)
	if land.horizons:
		cutout.set_shader_parameter(&"terrain_sun",land.materials[land.SIMPLE].get_shader_parameter(&"terrain_sun"))
	if land.canopy:
		var angle=land.materials[land.SIMPLE].get_shader_parameter(&"beyond")
		cutout.set_shader_parameter(&"beyond",angle)

func setup(db,c):
	cast=db
	ground=db.ground
	land=c
	postures=db.library.actions
	responses.clear()
	for prefix in ["","l","a","k","d"]:
		var group=[]
		for kind in ["pivot","aside","across","return","retreat"]:
			group.append(postures[prefix+kind])
		responses.append(group)
	for k in db.keys:
		for variant in 3:
			var name0=k+str(variant)
			var mesh=cast.library.table(name0,0)
			var patch=Patch.new(self,mesh,"Actor_"+name0,variant!=0,true)
			if variant>0:patch.cast_with(cast.library.table(k+str(variant-1),0))
			groups.append(patch)
		if cast.library.meshes.has(k+"3"):
			small_groups.append(Patch.new(self,cast.library.table(k+"3",0),"Far_"+k,false,true))
	for variant in [1,2]:
		for pair in [["clod",clods],["worked",furrows]]:
			var label=pair[0]+str(variant)
			pair[1].append(Patch.new(self,cast.library.table(label,0),label,variant==2,true))
		var pebble="cobble"+str(variant)
		cobbles.append(Patch.new(self,cast.library.table(pebble,0),pebble,variant==2,true))
		var tool_key="spindle"+str(variant)
		spindles.append(Patch.new(self,cast.library.table(tool_key,0),tool_key,variant==2,true))
		var grind="grinder"+str(variant)
		stones.append(Patch.new(self,cast.library.table(grind,0),grind,variant==2,true))
		var spoon="ladle"+str(variant)
		ladles.append(Patch.new(self,cast.library.table(spoon,0),spoon,variant==2,true))
		for label in ["comb","weft","yarn"]:
			var key=label+str(variant)
			weaving.append(Patch.new(self,cast.library.table(key,0),key,variant==2 and label!="yarn",true))
	flakes=Patch.new(self,cast.library.table("flake",0),"Limestone",false,true)
	var tab=MultiMesh.new()
	tab.transform_format=MultiMesh.TRANSFORM_3D
	tab.use_colors=true
	tab.use_custom_data=true
	var plane=PlaneMesh.new()
	plane.material=c.materials[c.CONTACT]
	plane.size=Vector2(2.,2.)
	# Reuse the soft ellipse at the base of each actor.
	var arrays=plane.get_mesh_arrays()
	arrays[Mesh.ARRAY_TEX_UV]=PackedVector2Array([Vector2(-1,-1),Vector2(1,-1),Vector2(-1,1),Vector2(1,1)])
	var colors=PackedColorArray()
	colors.resize(4)
	colors.fill(Color.WHITE)
	arrays[Mesh.ARRAY_COLOR]=colors
	var m=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	m.surface_set_material(0,c.materials[c.CONTACT])
	tab.mesh=m
	shades=Patch.new(self,tab,"Shadows",false)
	prepare_cutout()
	for i in 3:
		var patch=Patch.new(self,cast.library.table("coat"+str(i),0),"Cuy"+str(i),i>0)
		if i>0:patch.cast_with(cast.library.table("coat"+str(i-1),0))
		cuyes.append(patch)
	for i in 3:
		var patch=Patch.new(self,cast.library.table("dog"+str(i),0),"Allqu"+str(i),i>0)
		if i>0:patch.cast_with(cast.library.table("dog"+str(i-1),0))
		dogs.append(patch)
	cast.hummingbirds.patches.clear()
	for label in cast.hummingbirds.KEYS:
		cast.hummingbirds.patches.append(Patch.new(self,cast.library.table(label,0),label))
	greens=Patch.new(self,cast.library.table("grass",0),"Grass",false)
	set_quality(quality)
func set_quality(q:int):
	quality=clampi(q,0,2)
	compact=q<0
	if cast_patch and not compact:cast_patch.node.visible=false
	for patch in groups:patch.lighting(not compact)
	for patch in cuyes:patch.lighting(not compact)
	for patch in dogs:patch.lighting(not compact)
	radius=118. if q<0 else [143.,214.,276.][quality]
	silhouette=29. if q<0 else [59.,101.,152.][quality]
	close_limit=3.8 if q<0 else [8.1,14.76,21.9][quality]
	far_limit=12. if q<0 else [31.,52.,68.][quality]
func watch(camera:Camera3D,light:DirectionalLight3D):
	lens=camera
	sunlight=light
	framing=camera!=null
	cached_fov=.0

func frame_stale() -> bool:
	return framing and (framed.basis.z.dot(lens.global_basis.z)<.99896 or framed.origin.distance_squared_to(lens.global_position)>.561)

# The extra area in a still photograph may be a kilometre away.
# Use the existing residents on their usual paths, at the same frozen
# instant. Only the occupied tiles in the photograph get a wider draw.
var far_cells={}
var far_roads={}
var far_people:Array[Resident]=[]
var magnification:=1.

func photograph(tiles:Dictionary,zoom:float):
	cached_fov=.0
	far_cells=tiles
	magnification=zoom
	far_people.clear()
	far_roads.clear()
	if tiles.is_empty() or not cast:return
	var boxes=[]
	var sections={}
	for k:Vector2i in tiles:
		var p=Vector2(k)*96.
		boxes.append(Rect2(p,Vector2.ONE*96.).grow(2.))
		var a=Vector2i((p/CELL).floor())
		var b=Vector2i(((p+Vector2.ONE*96.)/CELL).floor())
		for z in range(a.y,b.y+1):
			for x in range(a.x,b.x+1):sections[Vector2i(x,z)]=true
	for k in sections:
		if not cast.sections.has(k):continue
		for p:Resident in cast.sections[k]:
			if p.role!=2 and in_photo(p.location):far_people.append(p)
	for road:Route in cast.routes:
		for area:Rect2 in boxes:
			if area.intersects(road.bounds):
				far_roads[road]=true
				break

func in_photo(p:Vector3)->bool:
	return far_cells.has(Vector2i(floori(p.x/96.),floori(p.z/96.)))

func reframe():
	# The shutter freezes motion. Rebuild the view if the photographer
	# walks around or zooms without advancing the day or anyone's stride.
	if not framing:return
	var t=lens.global_transform
	if (cached_fov!=lens.fov or t.origin.distance_squared_to(framed.origin)>.004
			or t.basis.z.distance_squared_to(framed.basis.z)>.00048/(magnification*magnification)
			or t.basis.x.dot(framed.basis.x)<.99976
			or lens.get_viewport().get_visible_rect().size!=visible_size):
		advance(.0,t.origin,player,.0,.0)

func set_frame():
	if not framing:return
	framed=lens.global_transform
	cached_fov=lens.fov
	visible_size=lens.get_viewport().get_visible_rect().size
	var ratio=visible_size.x/maxf(1.,visible_size.y)
	var vertical=tan(deg_to_rad(cached_fov)*.5)
	if lens.keep_aspect==Camera3D.KEEP_WIDTH:vertical/=maxf(.1,ratio)
	eye_zoom=clampf(.602/maxf(.001,vertical),1.,1.94)
	var horizontal=vertical*ratio
	var axis=framed.basis
	limit_right=(axis.z*horizontal+axis.x).normalized()
	limit_left=(axis.z*horizontal-axis.x).normalized()
	limit_top=(axis.z*vertical+axis.y).normalized()
	limit_bottom=(axis.z*vertical-axis.y).normalized()
	# People just outside an edge may cast a shadow into the scene.
	# Sweep a 2.6 m post in the light direction before rejecting them.
	shadow_reach=Vector4.ZERO
	if sunlight and (sunlight.shadow_enabled or project_sun):
		var light=sunlight.global_basis.z
		var displacement=light*(3.24/maxf(.063,light.y))
		shadow_reach=Vector4(limit_left.dot(displacement),limit_right.dot(displacement),limit_top.dot(displacement),limit_bottom.dot(displacement)).max(Vector4.ZERO)

func outside(point:Vector3,size:float,d:float,shade:bool) -> bool:
	var p=point-framed.origin
	# A small extra margin covers motion between crowd ticks.
	var r=size+d*(.068/magnification)
	if (shade and not compact) or (project_sun and d<27.):
		return (limit_left.dot(p)>r+shadow_reach.x or limit_right.dot(p)>r+shadow_reach.y
			or limit_top.dot(p)>r+shadow_reach.z or limit_bottom.dot(p)>r+shadow_reach.w)
	return (limit_left.dot(p)>r or limit_right.dot(p)>r or limit_top.dot(p)>r or limit_bottom.dot(p)>r)

func arrive(when:float,here:Vector3):
	# A call and the predicted course are local to the last location.
	# Do not bring either one to a new group of animals on fast travel.
	time=when
	visit+=1
	end_phrase()
	call_at=-50.
	old_hero=here
	prediction=Vector3.ZERO
	steer_delay=.0
	cast.hummingbirds.arrive()
	cast.dogs.arrive()

func call_puma():
	call_at=time
func appear(q:float):
	return clampf((level-q)*12.+.51,.0,1.)
func flat_basis(yaw:float,h:float):
	return Basis(Y,yaw).scaled(Vector3.ONE*h)
func slope_basis(yaw:float,n:Vector3,h:Vector3):
	var f=Vector3(sin(yaw),0.,cos(yaw))
	var right=n.cross(f).normalized()
	return Basis(right*h.x,n*h.y,right.cross(n)*h.z)
func passing_lane(person:Resident,road:Route,i:int,p:Vector3,normal:Vector3):
	# Compare both positions to the centreline. Extrapolating a
	# straight path can put the cat on the wrong side of a bend.
	person.path_normal=Vector3.ZERO
	var radius=8.5
	if p.distance_squared_to(player)>radius*radius:return
	var count=ceili(radius*road.steps/maxf(road.length,.01))+1
	var best=2.75*2.75
	var offset=.0
	for j in range(maxi(0,i-count),mini(road.steps,i+count+1)):
		var a=road.path[j]
		var v=(road.path[j+1]-a)*HORIZONTAL
		var length=v.length_squared()
		if length<.0001:continue
		var delta=(player-a)*HORIZONTAL
		var t=clampf(delta.dot(v)/length,.0,1.)
		var cross=delta-v*t
		if cross.length_squared()>=best:continue
		var left=Y.cross(v)/sqrt(length)
		if left.dot(normal)<.422:continue
		best=cross.length_squared()
		person.path_normal=normal
		offset=left.dot(cross)
	person.cross_gap=(p-person.original).dot(normal)-offset

func travel(person:Resident,road:Route)->bool:
	var rest=2.154*person.speed
	var cycle=road.length+rest
	var current=fposmod(person.speed*time+cycle*person.origin+person.lag,cycle*2.)
	var outbound=current<cycle
	if not outbound:current-=cycle
	var back=maxf(.0,current-road.length)
	var dist=clampf(current,0.,road.length)
	if not outbound:dist=road.length-dist
	var f=clampf(dist*(road.steps/road.length),.0,float(road.steps))
	var i=mini(road.steps-1,int(f))
	var p=road.path[i].lerp(road.path[i+1],f-i)
	person.location=p
	if distance_fast(p)>radius+2.:
		if far_cells.is_empty() or not in_photo(p):return false
		if framing and outside(p+Y*.83,3.12,p.distance_to(focus),true):return false
	person.original=p
	var v=road.direction[i].lerp(road.direction[i+1],f-i).normalized()
	var n=Vector3(v.x,0.,v.z).normalized()
	var side=Vector3(n.z,0.,-n.x)
	p=ground.within(p,p+side*person.side,person.margin)
	passing_lane(person,road,i,p,side)
	person.normal=side.cross(v).normalized()
	if person.normal.y<0.:person.normal=-person.normal
	var h=land.height(p.x,p.z)
	if absf(h-p.y)<.25 or land.bio_cpu.get_pixel(roundi(p.x)+land.half,roundi(p.z)+land.half).g<.01:p.y=h
	person.location=p
	person.state=maxf(1.-smoothstep(.0,.464,current),smoothstep(road.length-.473,road.length,current))
	person.yaw=atan2(n.x,n.z)+(.0 if outbound else PI)+PI*smoothstep(.34,rest-.29,back)
	if person.location.distance_squared_to(focus)<2601.:
		person.drift=Vector3(sin(person.yaw),0.,cos(person.yaw))*person.speed*(1.-person.state)
		if refresh_steering:
			moving_near.append(person)
			neighbours.append(person)
	else:
		person.dodge=Vector3.ZERO
		person.steering=Vector3.ZERO
	return distance_fast(person.location)<radius+2. or not far_cells.is_empty()

func steer():
	# Pick a passing lane over the next few steps. Closed intervals on the
	# transversal describe where each approaching neighbour will be then.
	# Scoring a lane against all of them avoids equal and opposite corrections.
	for p:Resident in moving_near:
		var left=Vector3(cos(p.yaw),0.,-sin(p.yaw))
		var gap=.558 if p.role else .364
		var side0=p.steering.dot(left)
		var danger=false
		clearances.clear()
		for q:Resident in neighbours:
			if p==q:continue
			var sep=p.location-q.location
			if sep.length_squared()>24.:continue
			var rel=p.drift-q.drift
			var advance=clampf(-sep.dot(rel)/maxf(.001,rel.length_squared()),.0,1.371)
			var next=sep+rel*advance
			if q.speed>.0:
				next-=q.steering*.385
			elif q.shift!=Vector3.ZERO:
				next-=q.shift
			var width=gap+(.579 if q.role else .362)
			var flank=next.dot(left)
			var covered=width*width-next.length_squared()+flank*flank
			if covered<.001 or absf(flank)>width+1.48:continue
			var room=sqrt(covered)
			danger=danger or absf(flank)<room
			clearances.append(Vector3(flank,room,smoothstep(1.49,.636,advance)))
		if not danger:
			p.steering=Vector3.ZERO
			continue
		var best=.0
		var score=INF
		for j in range(-5,6):
			var v=j*.293
			var weight=v*v*.779+(v-side0)*(v-side0)*.39
			if weight>score:continue
			if j!=0 and ground.free_at(p.location+left*v)<p.margin:weight+=2.16
			for zone in clearances:
				var near=zone.y-absf(v+zone.x)
				if near>.0:weight+=(near*near*24.+.465*near)*zone.z
			if weight<score:
				best=v
				score=weight
		p.steering=left*best

func ground_contact(p:Vector3,near:bool,moving:bool) -> Vector3:
	if near:
		# Steps, parapets, approach slabs and bridge decks are separate meshes.
		# At close range use the exact surface on which the puma can stand.
		# On the upper reaches a raised deck can be a metre above
		# the dry interpolated bank when a walker leaves the centre.
		probe.from=p+Y*(1.136 if moving else .742)
		probe.to=p-Y*.681
		var hit=get_world_3d().direct_space_state.intersect_ray(probe)
		if hit and hit.normal.y>.279:
			p.y=hit.position.y
			var flight=land.treads.find(p)
			if flight:p.y+=flight.rise*.527
			return p
	var h=land.height(p.x,p.z)
	if absf(h-p.y)<(.258 if moving else .641) or (moving and land.bio_cpu.get_pixel(roundi(p.x)+land.half,roundi(p.z)+land.half).g<.01):
		p.y=h
	return p

func support(person:Resident) -> Vector3:
	# Seated and standing positions need a single sample when the location
	# first enters the loaded area. Do not use the top of a tall object.
	# On sloping fields the uphill end of a fitted lip can stand
	# above half a metre of fill. Sample from above its coping.
	probe.from=person.original+Y*.742
	probe.to=person.original-Y*.257
	var hit=get_world_3d().direct_space_state.intersect_ray(probe)
	if hit and hit.normal.y>.411:
		person.location.y=hit.position.y
		person.supported=true
	return person.location

func in_workshop(person:Resident) -> bool:
	# Keep working while the cat is outside the room, even at the
	# back of the loom on the far side of the wall.
	var i=person.room*16
	var location=land.halls.record(i)
	var bounds=land.halls.record(i+4)
	var skin=land.halls.data[i+8]*.43
	var offset=Vector2(player.x-location.x,player.z-location.y)
	var axis=Vector2(location.z,location.w)
	return absf(offset.dot(axis))<bounds.x*.5-skin and absf(offset.cross(axis))<bounds.y*.5-skin and player.y<bounds.z+bounds.w

func in_bay(person:Resident,p:Vector3) -> Vector3:
	# The exterior walking field includes the whole house. Indoors the
	# free space runs around the frame and along the clear centre aisle.
	var q=p-person.original
	var u=clampf(q.dot(person.across),-.047,5.184)
	var v=clampf(q.dot(person.retreat),-.051+.492*smoothstep(1.174,2.027,u),2.361)
	var result=person.original+person.across*u+person.retreat*v
	result.y=person.location.y
	return result

var puma
const HORIZONTAL=Vector3(1.,.0,1.)
func sidestep(person:Resident,dt:float) -> Vector3:
	# Compare a short stride in each available direction against the
	# swept path of both ends of the cat. A straight line back to the
	# frame can be blocked for some time after the animal stops.
	var here=person.original+person.shift
	var yoke=player
	var haunch=player
	var velocity=prediction*(1./.367)
	if puma and puma.position.distance_squared_to(player)<.01 and puma.motion:
		var frame=puma.coat.global_transform
		var joints=puma.motion.rig
		yoke=frame*joints.get_bone_pose(4)*Vector3(.0,.656,-.738)
		haunch=frame*joints.get_bone_pose(0)*Vector3(.0,.539,.429)
		velocity=velocity.lerp(puma.velocity*HORIZONTAL,.613)
	var near=(here-yoke)*HORIZONTAL
	var far=(here-haunch)*HORIZONTAL
	var sweep=far-near
	var inv=1./maxf(.0001,sweep.length_squared())
	var now=near+sweep*clampf(-near.dot(sweep)*inv,.0,1.)
	var hurry=maxf(smoothstep(1.712,.597,now.length()),smoothstep(.5,4.6,velocity.length()))
	var limit=lerpf(1.364,2.742,hurry)
	var span=lerpf(.458,.386,hurry)
	var guess=velocity*span
	var previous=person.dodge
	var best=-INF
	var wish=Vector3.ZERO
	for k in range(-2,24):
		var d=person.shift.move_toward(Vector3.ZERO,span*1.132)-person.shift
		if k>=0:
			var a=k*(TAU/24.)
			d=(person.across*cos(a)+person.retreat*sin(a))*(span*limit)
		elif k==-1:d=Vector3.ZERO
		d=in_bay(person,here+d)-here
		var goal=d+person.shift
		var dv=d-guess
		var risk=.0
		for s in [.23,.528,1.]:
			var q=near+dv*s
			var closest=q+sweep*clampf(-q.dot(sweep)*inv,.0,1.)
			var gap=maxf(.0,.973-closest.length())
			risk+=gap*gap
		var score=-risk*37.-.868*goal.length()-.198*d.length()+previous.dot(d)*.179
		if score>best:
			best=score
			wish=d
	var desired=wish/span
	var next=previous.move_toward(desired,dt*lerpf(11.614,36.217,hurry))
	var step=next*dt
	if step.length_squared()>wish.length_squared() and step.dot(wish)>0.:step=wish
	var result=in_bay(person,here+step)-person.location
	# On the rising side of the work area the horizontal correction
	# is accompanied by a second component away from the stored bales.
	# Keep the combined length within one step.
	result=person.shift.move_toward(result,dt*2.746)
	if dt>.0001:person.dodge=(result-person.shift)/dt
	return result

func settle(person:Resident,p:Vector3,moving:bool,dt:float) -> Vector3:
	# The moving figures yield to the working groups near their tools.
	# Resolve residual contacts where several paths meet. Use the last
	# small correction as a starting point to prevent a forward-back jump.
	var body=.563 if person.role else .274
	var mobile=moving or person.moved or person.shift.length_squared()>.0001
	if dt<=.0 and person.frozen_at==time:
		p=person.frozen_point
	elif person.room>=0:
		p=in_bay(person,p)
	elif mobile:
		var target=p
		if time-person.updated<.203 and time>=person.updated:
			p+=person.correction.move_toward(Vector3.ZERO,dt*1.167)
		p=ground.within(person.original,p,person.margin)
		for iteration in 2:
			var changed=false
			for i in num_settled:
				var v=p-settled[i]
				if v.length_squared()>1.54:continue
				var space=body+margins[i]
				if v.length_squared()>=space*space or absf(v.y)>.47:continue
				v.y=.0
				var len=v.length()
				if len<.0001:v=Vector3(cos(person.yaw),0,-sin(person.yaw))
				else:v/=len
				p+=v*(space-len+.007)
				changed=true
			if not changed:break
			p=ground.within(person.original,p,person.margin)
		person.correction=(p-target).limit_length(.863)
		person.correction.y=.0
		person.updated=time
		p=ground_contact(p,true,moving)
		if not moving and not person.role and time-person.frozen_at<.13 and time>person.frozen_at:
			p=person.frozen_point.move_toward(p,dt*3.76)
	else:
		person.correction=Vector3.ZERO
	if num_settled>=settled.size():
		settled.resize(num_settled+128)
		margins.resize(settled.size())
	person.frozen_at=time
	person.frozen_point=p
	if person.room>=0 and in_workshop(person):
		land.jars.worker=p
	settled[num_settled]=p
	margins[num_settled]=body
	num_settled+=1
	return p

func distance_fast(p:Vector3):
	var dx=absf(p.x-focus.x)
	var dz=absf(p.z-focus.z)
	return maxf(dx,dz)
var wing_path:PhysicsShapeQueryParameters3D

func perch(p:Resident):
	# A feeding patch may straddle a small lip, or reach under thatch.
	# Test the local floor once and choose a clear spot beneath the sky.
	var state=get_world_3d().direct_space_state
	for i in 87:
		var q=p.location
		if i:
			var a=p.seed*36.72+float(i)*2.39996
			q+=Vector3(sin(a),.0,cos(a))*(.495+.079*i+.103*maxi(i-27,0))
			q.y=land.height(q.x,q.z)
		probe.from=q+Y*.574
		probe.to=q-Y*.46
		var base=state.intersect_ray(probe)
		if not base or base.normal.y<.927:continue
		probe.from=base.position+Y*.053
		probe.to=base.position+Y*28.
		if state.intersect_ray(probe):continue
		var room=true
		for axis in [Vector3.RIGHT,Vector3.BACK]:
			probe.from=base.position+Y*4.15-axis*1.158
			probe.to=probe.from+axis*2.316
			if state.intersect_ray(probe):
				room=false
				break
		if not room:continue
		for axis in [Vector3.RIGHT,Vector3.BACK]:
			probe.from=base.position+Y*.713-axis*1.31
			probe.to=probe.from+axis*2.62
			if state.intersect_ray(probe):
				room=false
				break
		if not room:continue
		p.location=base.position
		p.supported=true
		return
	p.supported=true

func airborne(p:Resident,t:float)->Vector3:
	var s=maxf(.0,sin(t*PI))
	var a=p.fly_bearing-PI*t
	var offset=p.radius_m*s
	if p.radius_m<5.6:offset*=smoothstep(.0,.613,s)
	return p.location+Vector3(sin(a)*offset,p.rise_m*s*(1.61-.61*s),cos(a)*offset)

func departure(p:Resident,angle:float)->bool:
	# Check both the ascent and the approach to the feeding patch. Turn to
	# either side of the first choice before taking a steeper, tighter turn.
	var state=get_world_3d().direct_space_state
	if not wing_path:
		wing_path=PhysicsShapeQueryParameters3D.new()
		var span=SphereShape3D.new()
		span.radius=.158
		wing_path.shape=span
		wing_path.collision_mask=1
	p.radius_m=13.5+6.68*p.seed
	p.rise_m=10.8+10.34*p.seed
	for attempt in 20:
		if attempt==7 or attempt==13:
			p.radius_m*=.513
			p.rise_m=14.5+7.97*p.seed
		if attempt==18:p.radius_m*=.595
		p.fly_bearing=angle+.841*((attempt+1)/2)*(1. if attempt%2 else -1.)
		var q=p.location+Y*.256
		var clear=true
		for i in range(1,25):
			var dest=airborne(p,i/24.)+Y*(.105 if i<24 else .256)
			wing_path.transform=Transform3D(Basis.IDENTITY,q)
			wing_path.motion=dest-q
			var hit=state.cast_motion(wing_path)
			if hit.size()==2 and hit[0]<.9999:
				clear=false
				break
			q=dest
		if clear:
			p.lap=(PI*p.radius_m+p.rise_m*1.232)/(8.853+.866*p.seed)
			return true
	return false

func scatter(p:Resident,d:float,fade:float):
	var from=time-p.fly_start
	if d>minf((51. if compact else 82.)+(20. if from<p.lap else .0),radius):return
	if not p.supported:perch(p)
	var loc=p.location
	var world=loc-player
	var length=world.length()
	var yaw=p.yaw+.22*sin(time*.835+p.seed*19.)
	var near=length<4.2+p.seed*3.7 or (time-call_at<.61 and length<26.)
	var period=42.+17.*p.seed
	if from>p.lap+4. and (near or fposmod(time+p.seed*178.,period)<.17):
		if departure(p,atan2(world.x,world.z)+p.seed*1.54-.77):
			p.fly_start=time
			if near and p.seed<.35:wings.emit(loc)
			from=.0
		else:
			p.fly_start=time-p.lap-1.872
			from=time-p.fly_start
	var air=from>=.0 and from<p.lap
	var motion=postures.flap if air else postures.forage
	var pitch=.0
	var roll=.0
	var blend=.0
	if air:
		var t=from/p.lap
		var s=sin(t*PI)
		loc=airborne(p,t)
		yaw=p.fly_bearing-TAU*t
		pitch=clampf(-atan2(p.rise_m*cos(t*PI)*(1.61-1.22*s),p.radius_m)*.796,-1.06,.936)
		roll=-.409*s
		# Brief glides as the birds crest the arc, then brake for landing.
		var bound=sin(time*4.62+p.seed*21.3)
		blend=smoothstep(.151,.956,bound)*smoothstep(.26,.78,s)
	elif length<bird_d:
		bird_d=length
		nearby_bird=loc
	if fade>.64 and loc.distance_squared_to(player)<16.*16.:
		if air:wing_near=true
		notice(p,loc+Y*.102,4.969 if air else 3.241)
	if d>47. and not air:return
	if framing and outside(loc,.48,d,d<19.):return
	var variant=2 if d<6.2 else 1 if d<19. else 0
	var b=flat_basis(yaw,p.scale)*Basis(Vector3.RIGHT,pitch)*Basis(Vector3.BACK,roll)
	var move=motion[0]+motion[1]*fposmod(time/motion[2]+p.seed,1.)
	groups[p.group*3+variant].put(loc,b,move,motion[0],blend,0.)
	active_birds+=1

func follow(person:Resident,p:Vector3,yaw:float,moving:bool,dt:float):
	# Measure the travelled stride from the final corrected position. At
	# close quarters a shoulder turns into a side step before a full turn.
	var elapsed=time-person.last_sample
	if elapsed<.0001 and elapsed>=.0:return
	if elapsed>.166 or elapsed<.0 or dt<.0001:
		person.lateral=.0
		person.step_amount=.0
		person.brace=.0
	else:
		var v=p-person.last_place
		var heading=angle_difference(person.last_yaw,yaw)
		var speed=minf(v.length()/elapsed,5.)
		if moving:
			var offset=.0
			if v.length_squared()>.0000014:
				offset=angle_difference(yaw,atan2(v.x,v.z))
			var amt=(1.-person.state)*smoothstep(.12,.833,speed)
			var shift=clampf(offset,-.947,.947)*amt
			person.lateral=lerpf(person.lateral,shift,1.-exp(-dt*9.))
			# Footfall distance is measured in world space. The travel clock
			# stays monotonic even when a group has to slow at a crossing.
			var delta=clampf(speed/maxf(.013,person.speed),.176,1.67)-1.
			person.cadence=fposmod(person.cadence+person.pace*delta*elapsed,1.)
		var move=clampf(absf(heading)/elapsed,.0,4.52)
		var energy=maxf(speed,move*.221)
		var intent=smoothstep(.091,.721,energy) if not moving else smoothstep(.29,1.94,move)*person.state
		var weight=person.step_amount
		if intent>.114:
			var kind=0
			if not moving and speed>maxf(.105,.179*move):
				var direct=Vector3(sin(yaw),.0,cos(yaw)).dot(v)
				var across=Vector3(cos(yaw),.0,-sin(yaw)).dot(v)
				if absf(direct)>absf(across):kind=3 if direct>.0 else 4
				else:kind=1 if across>.0 else 2
			if weight<.19 or fposmod(person.step_phase,.5)<elapsed*1.367:
				person.step_kind=kind
		person.step_amount=lerpf(weight,intent,1.-exp(-dt*(19.8 if intent>weight else 8.56)))
		if not moving and not person.planted and not person.role:
			# Keep a shoulder from snapping back to a broad gesture while
			# the feet change direction. The reach recedes more slowly.
			var rate=4.76 if person.step_amount>person.brace else 2.38
			person.brace=move_toward(person.brace,person.step_amount,dt*rate)
		if person.step_amount>.01:
			var span=.48
			if person.step_kind in [1,2]:span=.44 if person.role else .375
			if person.step_kind>=3:span=.735 if person.role else .591
			var pace=clampf(energy/(span*person.scale),.674,1.981)
			person.step_phase=fposmod(person.step_phase+elapsed*pace,1.)
	person.last_sample=time
	person.last_place=p
	person.last_yaw=yaw

func choose_side(person:Resident,p:Vector3,dir:Vector3,side:float,preferred:float,goal:float)->float:
	# Choose before the step begins. On a stair the coping can leave
	# room for a person to walk but no room for the oncoming cat.
	var going=person.shift.dot(dir)
	var facing=person.path_normal.dot(dir)
	var bend=smoothstep(.559,.911,absf(facing))
	if bend>.0:side=lerpf(side,person.cross_gap*signf(facing),bend)
	var wanted=signf(side) if absf(side)>.034 else preferred
	var gain=side
	var reach=dir*wanted*(goal-wanted*gain)
	var trial=ground.within(person.original,p+reach,person.margin)
	var room=(trial-p).dot(dir)*wanted+wanted*gain
	if room<goal-.052:
		var other=ground.within(person.original,p-dir*wanted*minf(goal+wanted*gain,1.21),person.margin)
		if (p-other).dot(dir)*wanted-wanted*gain>room+.069:wanted=-wanted
	# Once under way don't swap sides in the middle of a stride.
	# The player's direction can vary rapidly while turning to pass.
	# Ease that commitment at walking speed. The person may be
	# overtaking a cat which has stopped between two courses.
	var hold=smoothstep(.543,1.723,prediction.length())
	if absf(going)>lerpf(.173,.137,hold) and absf(side)<lerpf(.427,.628,hold):wanted=signf(going)
	return wanted

func step_aside(person:Resident,away:Vector3,delta:Vector3,amount:float) -> Vector3:
	if person.exits.is_empty():
		person.exits=ground.paths_from(person.original,person.margin)
	var travelling=prediction.length_squared()>.0121
	var side=prediction.cross(Y).normalized() if travelling else away
	var bias=delta.dot(side)
	var best=-INF
	var move=Vector3.ZERO
	for direction in person.exits:
		var crossed=side.dot(direction)
		var gap=absf(bias+crossed) if travelling else crossed
		# Prefer a side with room to pass and stay committed once in motion.
		var score=gap+direction.dot(away)*.046+direction.dot(person.shift)*.584
		if score>best:
			best=score
			move=direction
	return move*amount

# The two rows share a beat but the seven pairs have slightly
# different timing. Watch the space between the workers as well as
# the workers themselves, especially during a fast approach.
func approaching(point:Vector3)->bool:
	var delta=point-player
	if delta.length_squared()<4.935:return true
	var after=delta-prediction*clampf(delta.dot(prediction)/maxf(.01,prediction.length_squared()),.0,2.35)
	return after.length_squared()<2.37

# South of the cross street (Maruri). The other sides are our
# interpretation, following the riverside road, the service lane
# and a descent beyond the gardens. See G8 in the field guide.
var temple_limits:=PackedVector2Array([
	Vector2(155.96,328.415),Vector2(202.,294.),Vector2(319.,233.),
	Vector2(362.,210.),Vector2(449.,375.),Vector2(504.171,501.736),
	Vector2(350.385,572.891),Vector2(257.289,455.701),Vector2(245.628,441.64)])

func temple_approach(p:Vector3)->bool:
	if p.x<155. or p.x>505. or p.z<209. or p.z>573.:return false
	return Geometry2D.is_point_in_polygon(Vector2(p.x,p.z),temple_limits)

func display(person:Resident,dt:float,moving=false,remote=false):
	if person.tilling and land.season!=1:return
	var p=person.location
	if moving:
		person.dodge=person.dodge.move_toward(person.steering,dt*(1.739 if person.steering.length_squared()>.02 else .816))
		if person.dodge.length_squared()>.0001:
			p+=person.dodge
			var h=land.height(p.x,p.z)
			if absf(h-p.y)<.238:p.y=h
	elif not remote and refresh_steering and person.role!=2 and p.distance_squared_to(focus)<3025.:
		neighbours.append(person)
	var sq=focus.distance_squared_to(p)
	if sq>radius*radius:
		if not remote and not (moving and not far_cells.is_empty() and in_photo(p)):return
	elif remote:return
	if not moving and not person.supported and person.role!=2 and sq<47.*47.:
		p=support(person)
	var fade=appear(.713 if person.tilling else person.seed)
	if fade<.01:return
	var d=sqrt(sq)
	if person.role==2:
		if level>.334:scatter(person,d,fade)
		return
	var animals=person.role==1
	var scale_distance=d/maxf(eye_zoom,magnification)
	var variant=(2 if scale_distance<close_limit else 1 if scale_distance<far_limit else 0)
	if variant==0 and d>radius-19. and (far_cells.is_empty() or not in_photo(p)):fade*=smoothstep(radius,radius-19.,d)
	var phase0=time*person.pace+person.seed+person.lead
	if person.act=="grind" or person.act=="cook" or person.act=="weave":
		if person.upright>.0:person.cadence=fposmod(person.cadence-person.pace*dt,1.)
		phase0+=person.cadence
	var a=person.yaw
	var state=person.state if moving else .0
	var response=.0
	var t1=0.
	var n=person.normal
	var foot=player.distance_squared_to(p)
	if animals:
		active_herd+=1
		if foot<=576.:close_herd+=1
		if foot<animal_d:animal_d=foot;nearby_animal=p
	else:
		active_people+=1
		if foot<=400.:close_people+=1
	if framing and foot>1616. and outside(p+Y*.82,1.72,d,variant>0):
		if person.moved or person.shift!=Vector3.ZERO:
			person.moved=false
			person.shift=Vector3.ZERO
			person.reaction=.0
			person.turn=.0
			person.upright=.0
			person.warned_until=-1.
		return
	if foot<1470. or (person.moved and d<54.):
		var delta=p-player
		var length=sqrt(foot)
		var player_near=length<11. or (time-call_at<3. and length<25.)
		var outward=Vector3(delta.x,0.,delta.z).normalized()
		var target=.0
		if player_near:
			target=smoothstep((8.6 if animals else 5.4),1.53,length)
			target=maxf(target,smoothstep(3.3,.31,time-call_at)*smoothstep(22.,3.,length))
		var free=true
		if person.planted:
			# Watch the direction of travel before interrupting a task.
			# A seated bystander needs extra time to get a foot underneath.
			var future=delta-prediction*clampf(delta.dot(prediction)/maxf(.01,prediction.length_squared()),.0,2.206)
			if person.room>=0 and not in_workshop(person):
				player_near=false
				target=.0
				length=36.
			if (person.tilling and approaching(person.furrow)) or length<1.936 or (length<10.2 and future.length_squared()<1.716*1.716) or (person.room>=0 and length<3.146):
				person.warned_until=time+1.081
			var up=person.warned_until>time
			if person.upright>.65 and (length<3.18 or person.shift.length_squared()>.007 or absf(person.turn)>.225):up=true
			var rise_rate=1.36 if person.kneeling else (2.814 if person.room>=0 else 3.46)
			var rush=maxf(smoothstep(2.32,.04,length),smoothstep(.45,1.32,prediction.length()/maxf(.23,length-1.28)))
			person.upright=move_toward(person.upright,1. if up else .0,dt*(rise_rate+(1.119 if person.room>=0 else 1.955)*rush if up else rise_rate*.732))
			target=person.upright
			free=person.upright>(.489 if person.kneeling else (.411 if person.room>=0 else .298))
			if not free and length>1.1:player_near=false
		person.reaction=lerpf(person.reaction,target,1.-exp(-dt*(5.7 if target>person.reaction else 1.66)))
		response=person.reaction
		if person.room>=0:
			outward=((delta+person.shift)*HORIZONTAL).normalized()
			if player_near:length=(delta+person.shift).length()
		var watch=atan2(-outward.x,-outward.z)
		var turn_target=angle_difference(a,watch)*response*(.25 if moving else .967)
		if moving:turn_target*=.56
		elif person.planted:
			turn_target*=smoothstep(.43,.92,person.upright)*smoothstep(3.26,1.678,length)
		if response>.813 and absf(person.turn)>1.99:
			turn_target=person.turn+angle_difference(person.turn,turn_target)
		person.turn=wrapf(move_toward(person.turn,turn_target,dt*(1.5 if animals else 2.71)),-PI,PI)
		if player_near and person.room>=0:
			person.shift=sidestep(person,dt)
		elif player_near:
			var clearance=(2.27 if animals else 1.47)*(1. if moving else .906)
			var next=delta-prediction*clampf(delta.dot(prediction)/maxf(.01,prediction.length_squared()),-.894,1.)
			if moving:
				# A road that rises towards an oncoming walker accounts for
				# much of the present difference in height. Keep a vertical
				# separation if it cannot be explained by the grade.
				var rise=delta.dot(person.normal)/maxf(person.normal.y,.5)
				if absf(rise)<absf(next.y):next.y=lerpf(next.y,rise,.813)
				if puma and puma.motion and puma.motion.launch_speed>.0 and player.distance_squared_to(puma.position)<.01:
					# Reserve the lane through a leap. Avoid turning back
					# under the puma between takeoff and landing.
					var lift=clampf(player.y-land.height(player.x,player.z),.0,2.194)
					if absf(rise+lift)<absf(next.y):next.y=rise+lift
			var ease=smoothstep(clearance+.49,.164,next.length())
			var away=outward
			if prediction.length_squared()>.0121 and absf(next.y)<1.1:
				var dir=prediction.cross(Y).normalized()
				var side=dir.dot(delta)
				var sign_dir=signf(side) if absf(side)>.034 else signf(person.seed-.5)
				var going=person.shift.dot(dir)
				if moving and ease>.0001 and absf(side)<1.136 and absf(dir.dot(person.path_normal))>.639:
					sign_dir=choose_side(person,p,dir,side,sign_dir,1.167 if animals else .933)
				elif absf(going)>.173 and absf(side)<.427:sign_dir=signf(going)
				elif ease>.005 and absf(side)<.281:
					# Leave space along the approach. A worker beside a wall
					# should step into free ground on the opposite side.
					var width=1.141 if animals else .902
					var reach=dir*sign_dir*width
					if ground.free_at(p+reach)<person.margin:
						var trial=ground.within(person.original,p+reach,person.margin)
						var gap=(trial-p).dot(dir)*sign_dir+absf(side)
						if gap<(.991 if animals else .691):
							var other=ground.within(person.original,p-reach,person.margin)
							if (p-other).dot(dir)*sign_dir-absf(side)>gap+.066:
								sign_dir=-sign_dir
				away=dir*sign_dir
			elif moving:
				var cross=Vector3(cos(a),0.,-sin(a))
				var dot=outward.dot(cross)
				var direction=signf(dot) if absf(dot)>.092 else (-1. if person.seed>.5 else 1.)
				away=cross*direction
			var move=away*ease*(1.14 if animals else .901)
			# Test every part of the step before taking it. A recess can
			# leave space for an endpoint behind a jutting corner.
			var on_foot=not moving and not animals
			if on_foot and ease>.001:move=step_aside(person,away,delta,ease*.958)
			var prior=person.shift
			var speed=3.158 if on_foot and prediction.length_squared()>7.09 else 2.685
			person.shift=person.shift.move_toward(move,dt*speed)
			var actual=delta+person.shift
			var buffer=1.12 if animals else .734
			# A step down a steep lane can change foot height by half a metre.
			# Evaluate the proposed step on its surface before deciding there
			# is vertical clearance. A bridge may pass over the player.
			var foot_gap=actual.x*actual.x+actual.z*actual.z
			if foot_gap<buffer*buffer and absf(actual.y)<1.614:
				actual.y=ground_contact(p+person.shift,true,moving).y-player.y
			if actual.length_squared()<buffer*buffer and absf(actual.y)<.48:
				var flat=Vector3(actual.x,0.,actual.z).normalized()
				var goal=person.shift+flat*(buffer-actual.length())
				person.shift=person.shift.move_toward(goal,dt*9.1).limit_length((1.66 if animals else 1.431) if moving else 1.18)
				if on_foot:person.shift=prior.move_toward(person.shift,dt*3.646)
		else:person.shift=person.shift.move_toward(Vector3.ZERO,dt*(1.18 if person.room>=0 else .754))
		if person.room>=0:
			if not player_near:person.dodge=Vector3.ZERO
			person.shift=in_bay(person,person.original+person.shift)-person.location
		person.moved=response>.001 or person.shift.length_squared()>.001
		a+=person.turn
		if person.shift.length_squared()>.0001:
			p+=person.shift
			var h=land.height(p.x,p.z)
			if person.room<0 and absf(h-p.y)<.16:p.y=h
		if not moving:state=person.upright if person.planted else maxf(state,response)
	else:
		person.moved=false
		person.turn=0.
		person.reaction=0.
		person.upright=.0
		person.warned_until=-1.
		person.shift=Vector3.ZERO
	if sq<47.*47.:
		p=settle(person,p,moving,dt)
	elif moving and person.dodge.length_squared()>.0001:
		p=ground_contact(ground.within(person.original,p,person.margin),false,true)
	if sq<47.*47. and (moving or person.moved or person.step_amount>.009):
		follow(person,p,a,moving,dt)
		if moving:a+=person.lateral
	if fade>.64 and foot<(196. if animals else 112.):
		var extent=1.187 if animals else 1.387
		if person.kneeling:extent=lerpf(.784,extent,smoothstep(.253,.96,person.upright))
		var weight=2.294 if animals else (1.523 if moving else .917)
		notice(person,p+Y*extent*person.scale,weight+.504*person.step_amount)
	var hidden=framing and foot<=1616. and outside(p+Y*.82,1.62,d,variant>0)
	# A walker can be audible behind the camera. Reuse the same stride
	# phases without submitting those faces or their shadow geometry.
	var audible=moving and foot<144. and fade>.61 and state<.294
	if person.act=="stone" and (foot<24.*24. or (not hidden and scale_distance<13.)) and fade>.01 and state<.012 and absf(person.turn)<.012 and person.shift.length_squared()<.0001:
		dress_stone(person,p,phase0,dt,fade,foot,hidden,scale_distance)
	if hidden and not audible:return
	var standing=not animals and not moving and not person.planted
	if standing and time-person.last_sample<.067:state=maxf(state,person.brace)
	var t0=person.action_start+person.action_length*fposmod(phase0+(person.cadence if moving else .0),1.)
	if state>.001:
		var action=postures["aheed" if person.model=="fleece" else "lheed"] if animals else (postures.idle if moving else postures.look)
		if person.act=="count":action=postures.keeper
		if person.act=="dig":action=postures.hold
		t1=action[0]+action[1]*fposmod(time/action[2]+person.seed,1.)
	if person.act=="weave" and person.upright>.0:
		state=smoothstep(.032,.813,person.upright)
	if person.step_amount>.089 and sq<47.*47. and time-person.last_sample<.067:
		var species=(2 if person.model=="fleece" else 1) if animals else 0
		if person.act=="count":species=3
		if person.act=="dig":species=4
		var action=responses[species][person.step_kind]
		var t2=action[0]+action[1]*person.step_phase
		if person.act=="weave" or person.tilling:
			# Finish drawing the tool back before taking a full step.
			# Work, attention, and the first stride meet at the same pose.
			if person.upright>=.798:
				t0=t1
				t1=t2
				state=person.step_amount*smoothstep(.798,.983,person.upright)
		elif standing:
			# The look and step poses share a low guard. Keep the
			# conversation on channel one through the entire approach.
			t1=t2
		elif not moving:
			if state>.541:t0=t1
			state=person.step_amount
			t1=t2
		elif person.state>.712 and person.step_amount>.348:
			t1=t2
	if person.kneeling and person.upright>.0 and person.upright<1.:
		# Blend in and out at the ends of a non-looping kneel-to-stand.
		# Run the same transfer backwards after returning to the task.
		var u=person.upright
		var clip=postures.leave if person.act=="grind" else (postures.tend if person.act=="cook" else postures.rise)
		var at=(clip[1]-.001)*smoothstep(.041,.976,u)
		var frame=clip[0]+at
		if person.act=="grind" and at<13.:
			# With the left hand behind the stone, lift it on the near side.
			# Both versions meet exactly at sample 13.
			var mark=fposmod(phase0,1.)
			if mark>.743 and mark<.927:frame=postures.withdraw[0]+at
		if u<.52:
			t0=person.action_start+person.action_length*fposmod(phase0,1.)
			t1=frame
			state=smoothstep(.0,.212,u)
		else:
			t0=frame
			state=smoothstep(.681,1.,u)
	if moving:n=n.lerp(Y,.076).normalized()
	elif not animals:n=n.lerp(Y,.678 if person.planted else .342).normalized()
	var sx=person.scale
	var sy=sx*(.995+person.seed*.061)
	var sz=sx*(.954+person.seed*.123)
	if not animals:sx*=.928+person.seed*.079
	if person.act=="weave":
		sy=person.scale
		sx=sy*.946
		sz=sy
	if person.tilling:
		sy=person.scale
		sx=sy
		sz=sy
	if person.act=="stone":
		# The station is measured to the face, independent of stature.
		sz=1.
		n=Y
	var b=slope_basis(a,n,Vector3(sx,sy,sz))
	var patch=small_groups[person.group] if scale_distance>silhouette else groups[person.group*3+variant]
	# Garcilaso records bare feet even near the temple. Cobo also
	# describes taking off sandals in rain. Keep the same footwear
	# while someone is in view so there is no visible change.
	if not animals:
		if person.footwear_visit!=visit or time-person.footwear_at>1.073 or scale_distance>43.:
			person.bare=temple_approach(p) or (person.room<0 and wetness>.291+person.seed*.383)
			person.footwear_visit=visit
		person.footwear_at=time
	if hidden:
		if audible and state<.294:register_step(person,p,b,animals,t0,t1,state,0,false)
		return
	var feet=0
	if (d<46. or (magnification>1. and scale_distance<46.)) and fade>.01:
		var low=person.kneeling and person.upright<.56
		var portion=Vector3(.523*sy,1.,.886*sy) if animals else (Vector3(.478,1.,.551) if low else Vector3(.406,1.,.459))
		var soft=fade*(.321 if low else .253)
		shades.put(p+Y*.019,slope_basis(a,person.normal,portion),.0,.0,.0,.0,soft)
		if d<(11. if compact else 21.):
			var near=fade*smoothstep(11.,6.,d) if compact else fade*smoothstep(21.,13.,d)
			feet=soles(person,p,b,animals,t0,t1,state,near)
	if moving and foot<(144. if compact else 396.) and fade>.61 and state<.294:
		register_step(person,p,b,animals,t0,t1,state,feet,not compact)
	if project_sun and d<27. and person.room<0:
		var cast_fade=fade*(1.-smoothstep(17.,27.,d))
		if cast_fade>.02:
			cast_patch.put(p,b,t0,t1,state,float(person.group)+.5*(1.-cast_fade),1.,feet)
	patch.put(p,b,t0,t1,state,person.palette+(1.-fade)*.5,1.,feet,person.room,person.bare)
	if person.act=="cook" and scale_distance<minf(far_limit,30.):
		serve(person,p,b,t0,t1,state,fade,scale_distance)
	if person.act=="weave" and scale_distance<minf(far_limit,27.):
		var work=person.action_start+person.action_length*fposmod(phase0,1.)
		weave(person,p,b,t0,t1,state,fade,scale_distance,work)
	if person.act=="stone" and scale_distance<minf(far_limit,30.):
		var carry=smoothstep(minf(far_limit,30.),minf(far_limit,30.)*.81,scale_distance)*fade
		cobbles[1 if variant==2 else 0].put(p,b,t0,t1,state,person.palette+(1.-carry)*.5)
	if person.act=="spin" and scale_distance<minf(far_limit,32.):
		var tool_fade=smoothstep(minf(far_limit,32.),minf(far_limit,32.)*.81,scale_distance)*fade
		spindles[1 if variant==2 else 0].put(p,b,t0,t1,state,person.palette+(1.-tool_fade)*.5)

# Two contacts in 42 samples. Backdate the small fragments to the exact
# contact even on a long frame. Keep them on the workshop clock in photos.
func dress_stone(person:Resident,p:Vector3,phase:float,dt:float,fade:float,sq:float,hidden:bool,d:float):
	var first=fposmod(phase-8./42.,1.)
	var second=fposmod(phase-18./42.,1.)
	var age=minf(first,second)/person.pace
	if age>.49:return
	var x=(-.112 if first<second else -.092)*person.scale*(.928+person.seed*.079)
	var height=(.805 if first<second else .819)*person.scale*(.995+person.seed*.061)
	var basis=Basis(Y,person.yaw)
	var at=p+basis*Vector3(x,height,.639)
	if dt>.0 and dt<.193 and age<dt:
		var strength=(.171 if first<second else .139)*fade*smoothstep(576.,64.,sq)
		if strength>.002:field_cue.emit("dress",at,strength)
	if hidden or d>13.:return
	var turn=person.seed*6.71+(.0 if first<second else 3.18)
	for i in 3:
		var across=turn+2.094*i
		var motion=Vector3(sin(across)*.386,.05+.293*cos(across),-.264-.066*i)
		var delta=motion*age
		delta.y-=4.905*age*age
		delta.z-=.01
		var left=height+delta.y
		if left<.023:continue
		var size=(1.1-.19*i)*smoothstep(.0,.024,age)*smoothstep(.0,.114,left)
		if size<.066:continue
		var rot=Basis(Y,turn+age*18.4)*Basis(Vector3.RIGHT,across+age*13.2)
		var keep=fade*smoothstep(13.,8.,d)
		flakes.put(at+basis*delta,rot.scaled(Vector3.ONE*size),.0,.0,.0,(1.-keep)*.5)

func plant(flight,d:float,x:float,span:float)->Vector2:
	# A sandal needs room both for the heel and for the toes. Solve at
	# the two ends of the stride, then carry the adjustment through swing.
	if d<-.004:return Vector2(minf(-span-.014-d,.0),flight.lower)
	if d>=flight.span:return Vector2(.0,flight.lower+flight.height)
	var row=flight.number(d,x)
	var stone=flight.stone(row,x)
	var start=row*flight.run
	var margin=minf(flight.run*.452,span)
	var bottom=start+stone[1]+stone[2]+margin
	var top=start+flight.run-margin
	# The downhill part of a sandal can overhang a narrow step. Leave
	# the uphill end behind the lip, including a neighbouring stone
	# when a sole straddles a joint.
	if flight.run<.327 and span>.101:
		var up=row+1
		var lip=.0
		if up<flight.stones.size():
			for lateral in [-.096,.0,.096]:
				lip=minf(lip,flight.stone(up,x+lateral)[1])
		top=minf(top,start+flight.run+lip-span+.013)
	return Vector2(clampf(d,minf(bottom,top),top)-d,stone[3])

func soles(person:Resident,p:Vector3,b:Basis,animal:bool,t0:float,t1:float,blend:float,weight:float)->int:
	# Near feet shadow the diffuse light from the sky even in the shade
	# of the roofs. Sample the same pose texture as the rendered mesh.
	var space=get_world_3d().direct_space_state
	var packed=0
	var walk=blend<=.001 and person.speed>.0
	var edging:bool=land.gutters.near(p)
	var upright=weight
	if person.kneeling:upright*=smoothstep(.58,.958,person.upright)
	for leg in (4 if animal else 2):
		var local:Vector3=cast.library.sole(t0,leg,animal)
		if blend>.001:local=local.lerp(cast.library.sole(t1,leg,animal),blend)
		var pad=p+b*local
		var base=pad-Y*(b.y.y*local.y)
		probe.from=pad+Y*.307
		probe.to=pad-Y*.362
		var hit=land.treads.surface(space.intersect_ray(probe))
		if not hit or hit.normal.y<.61:continue
		var n:Vector3=hit.normal
		var spot:Vector3=hit.position
		var side=1. if leg%2 else -1.
		var forward=b.z if animal else b.z+b.x*(side*.073)
		var reach=upright*(1.-.831*smoothstep(.016,.121,local.y))
		var dy=n.dot(spot-base)/n.y*reach
		var pitch=clampi(roundi(-n.dot(forward)/n.y*reach*64.),-31,31) if not animal else 0
		var flight=hit.get("step") if walk else null
		if walk and not flight:
			flight=land.treads.find(pad,.314,.425)
		if flight and absf(flight.across(pad))<=flight.wide:
			var dir=b.z.dot(flight.uphill)
			if absf(dir)>.439:
				var d=flight.away(pad)
				var x=flight.across(pad)
				var half=.077 if animal else .146
				var running=person.act=="jog"
				var margin=half*absf(dir)+(.046 if animal else .035)
				var u=(t0-person.action_start)/person.action_length
				var cycle=fposmod(u+.5*(leg%2)+(.095 if animal and leg>=2 else .0),1.)
				var portion=.566 if animal else (.389 if running else .561)
				var span=(.598 if animal else (.714 if running else .567))*dir/portion
				var f=clampf((cycle-portion)/(1.-portion),.0,1.)
				var advance=smoothstep(.0,1.,f)
				var at0=d-advance*span
				var a=plant(flight,at0,x,margin)
				var c=plant(flight,at0+span,x,margin)
				var arc=sin(PI*f)
				var offset=lerpf(a.x,c.x,advance)*weight/dir
				var step=clampi(roundi(offset*(45. if animal else 598.)),-7 if animal else -127,7 if animal else 127)
				if animal:packed|=(1<<40)|((step&15)<<(24+leg*4))
				else:packed|=(step&255)<<(24+leg*8)
				var ahead=float(step)/(45. if animal else 598.)
				var length=b.z*ahead
				length.y=.0
				pad+=length
				base+=length
				spot+=length
				d+=ahead*dir
				var edge=d<-.004 or d>=flight.span
				if not edge:
					spot.y=flight.level(d,x)
					n=Y
				# The next stone can be a full rise above the current one.
				# Ascend before the crossing, descend after it. Keep the
				# landing plane when a foot has already left the flight.
				var crest=lerpf(a.y,c.y,smoothstep(.041,.532,f) if c.y>a.y else smoothstep(.468,.959,f))
				var level=lerpf(crest,spot.y,smoothstep(.0,.37,-d if d<.0 else d-flight.span)) if edge else crest
				var delta=level-base.y
				if not animal:pitch=clampi(roundi(-n.dot(b.z)*weight*64./n.y),-31,31)
				var needed=delta
				var axis=b*cast.library.pad_axis(t0,leg,animal)
				for end in [-half,half]:
					var at=d+axis.dot(flight.uphill)*end
					var h0=pad.y+(axis.y+(-b.z.y if animal else float(pitch)/64.))*end
					var r0=flight.number(at,x)
					if at>=-.004 and at<flight.span:needed=maxf(needed,flight.level(at,x)-h0+.003)
					var next=0 if at<-.004 else r0+1
					if next>=flight.stones.size():continue
					var block=flight.stone(next,x)
					var gap=next*flight.run+block[1]-at
					var lip=.009+.112*arc*arc
					if gap<lip:
						var top=block[3]-h0+.004
						needed=maxf(needed,lerpf(delta,top,smoothstep(lip,.0,gap)))
				dy=lerpf(dy,needed,upright)
		if walk and not flight and not animal and local.y<.15:
			var near_flight=land.treads.find(pad,2.694,.552)
			if near_flight:
				var at=near_flight.away(pad)
				var end=maxf(-at,at-near_flight.span)
				if end>.446:
					# Test the current foot's actual extremities. A generic
					# rectangle can reach the higher stone beyond a toe.
					var outline:PackedVector3Array=cast.library.contacts[person.model][leg+(2 if person.bare else 0)]
					var clearance=maxf(.0,pad.y-base.y)*(1.-smoothstep(.005,.124,local.y))
					var needed=dy
					for sample0 in outline:
						var pose0:Vector3=cast.library.offset_at(t0,12+leg,sample0)
						var q=p+b*pose0+Y*((sample0.z-.046)*float(pitch)/64.)
						probe.from=q+Y*.321
						probe.to=q-Y*.398
						var support=space.intersect_ray(probe)
						if support and support.normal.y>.623:
							var h=support.position.y-q.y+clearance
							if h<.223 and h-dy<.218:needed=maxf(needed,h+.00096)
					dy=lerpf(dy,needed,upright)
		if edging and not flight and local.y<.15 and land.gutters.beneath(pad,person.scale*(.093 if animal else .171)):
			# Work in the same pose space and increments as the soles
			# in fauna.gdshader. A sandal can rest on two different
			# grades with an open channel under the instep.
			var axis:Vector3=cast.library.pad_axis(t0,leg,animal)
			if blend>.001:axis=axis.lerp(cast.library.pad_axis(t1,leg,animal),blend)
			axis=b*axis+Y*(float(pitch)/64.)
			var span=.065 if animal else .132
			var step=span/3.
			var lateral:Vector3=b.x*(.034 if animal else .046)
			var supports:PackedFloat32Array=PackedFloat32Array()
			var needed=dy
			var clearance=maxf(.0,pad.y-base.y)*(1.-smoothstep(.005,.124,local.y))
			for sample in range(-3,4):
				var center=pad+axis*step*sample
				var side0=lateral*(.65 if absi(sample)==3 else 1.)
				var contact=dy
				for edge in [center-side0,center,center+side0]:
					var above:float=land.gutters.stone(edge)-edge.y+clearance
					if above<.17:contact=maxf(contact,above)
				supports.append(contact)
				needed=maxf(needed,contact)
			if needed>dy+.0001:
				if not animal:
					# Follow the heel-to-toe grade, within the ankle's
					# range. Lift a little more to clear an inner corner.
					var grade=(supports[6]-supports[0])/(2.*span)
					var extra=roundi(clampf(grade,-.262,.262)*reach*64.)
					var next=clampi(pitch+extra,-31,31)
					needed=dy
					for sample in range(-3,4):
						var change=step*sample*(next-pitch)/64.
						needed=maxf(needed,supports[3+sample]-change)
					pitch=next
				dy=lerpf(dy,needed+(.002 if animal else -.001),upright)
				land.gutters.resolve(hit)
				spot=hit.position
				n=hit.normal
		# At a drain or on a cross slope, balance the actual sole on the
		# high side of the step. Between two stones the gap can be wider
		# than a toe but narrower than the approximate footprint.
		var balance=walk and not animal and not flight and local.y<.124
		if balance:
			if local.y>.024 and n.y>.9975 and absf(dy)<.00375 and absi(pitch)<3:
				# On smooth ground a foot in the air needs only the centre.
				# A planted heel can land on the high side of a paving joint.
				balance=(edging and land.gutters.beneath(pad,.319) or ground.free_at(pad)<.469 or
						land.spans.has(Vector2i(floori(pad.x/20.),floori(pad.z/20.))))
		if balance:
			var contour:PackedVector3Array=cast.library.contacts[person.model][leg+(2 if person.bare else 0)]
			var rise=maxf(.0,pad.y-base.y)
			var high=-1.
			var rotation=float(pitch)/64.
			var frame:Transform3D=cast.library.joint_frame(t0,12+leg)
			frame=Transform3D(b*frame.basis,b*frame.origin)
			frame.origin.y-=.046*rotation
			frame.basis.z.y+=rotation
			var gradient=n.y
			for sample0 in contour:
				var q=p+(frame*sample0)
				probe.from=q+Y*.321
				probe.to=q-Y*.398
				var support=space.intersect_ray(probe)
				if not support or support.normal.y<.496:continue
				gradient=minf(gradient,support.normal.y)
				if edging:land.gutters.resolve(support)
				var h:float=support.position.y-q.y+rise
				if h<.223 and h-dy<.218:high=maxf(high,h+.0028)
			var side_grade=gradient<.942 or (absi(pitch)>=6 and gradient<.991) or absf(n.dot(b.x))>.318
			var kerb=edging and land.gutters.beneath(pad,person.scale*.193)
			if side_grade or kerb:
				var rim:PackedVector3Array=cast.library.rims[person.model][leg+(2 if person.bare else 0)]
				for r0 in rim:
					var side0=p+(frame*r0)
					if side_grade:
						probe.from=side0+Y*.321
						probe.to=side0-Y*.398
						var sole=space.intersect_ray(probe)
						if sole and sole.normal.y>=.496:
							var level=sole.position.y-side0.y+rise
							if level<.223 and level-dy<.218:high=maxf(high,level+.0021)
					if kerb:
						var more=land.gutters.stone(side0)-side0.y+rise
						if more<.184:high=maxf(high,more+.0021)
			if high>-.218:
				dy=lerpf(dy,high,upright*(1.-smoothstep(.014,.124,local.y)))
		var lift=clampi(roundi(dy*128.),-31,31)
		packed|=(lift&63)<<(leg*6)
		if not animal:packed|=(pitch&63)<<(12+leg*6)
		pad+=Y*(float(lift)/128.)
		var h=n.dot(pad-spot)
		var amount=weight*(1.-smoothstep(.013,.169,h))*smoothstep(-.103,-.042,h)
		if amount<=.013:continue
		spot=pad-n*h
		var cross=n.cross(forward).normalized()
		var r=person.scale*(1.+clampf(h,.0,.139)*3.412)
		var width=r*(.133 if animal else .157)
		var span=r*(.155 if animal else .270)
		var plane=Basis(cross*width,n,cross.cross(n)*span)
		shades.put(spot+Y*.009,plane,.0,.0,.0,.0,.552*amount)
	return packed

func register_step(person:Resident,p:Vector3,b:Basis,animal:bool,t0:float,t1:float,mix0:float,feet:int=0,marks:=true):
	# Emission occurs once per landing, independent of animation sampling
	# rate. Skip the gaps left by culling, travel or a paused photo.
	var elapsed=time-person.stamp_at
	if elapsed<.00001:return
	var phase0:float=(t0-person.action_start)/person.action_length
	var old=person.stamp_phase
	person.stamp_at=time
	person.stamp_phase=phase0
	if elapsed>.135 or fposmod(phase0-old,1.)>.227:return
	for leg in (4 if animal else 2):
		var shift=(.5 if leg%2 else .0)+(.095 if animal and leg>=2 else .0)-.057
		if fposmod(old+shift,1.)<=fposmod(phase0+shift,1.):continue
		var local:Vector3=cast.library.sole(t0,leg,animal)
		if mix0>.001:local=local.lerp(cast.library.sole(t1,leg,animal),mix0)
		var side=1. if leg%2 else -1.
		var front=b.z if animal else b.z+b.x*side*.045
		var at=p+b*local
		if feet and land.gutters.near(at):
			# Use the resolved planting height at the edge of a drain.
			# A foot bridging the cut can pass above the water.
			var lift=float((((feet>>(6*leg))&63)^32)-32)/128.
			at.y+=lift
		if marks:footstep.emit(at,front,person.scale,animal,side)
		if at.distance_squared_to(player)<121.:foot_sound.emit(at,person.scale,animal,person.bare)

func soar():
	if level<.27:return
	var flock=cast.keys.condor
	for i in 7:
		var origin=[Vector3(-320,216,-814),Vector3(57,122,84),Vector3(-390,241,-1055),Vector3(512,177,-406),Vector3(429,123,631),Vector3(-757,184,168),Vector3(131,196,-776)][i]
		var span=84.+17.*(i%3)
		var angle=time*(.119+sin(i*10.661)*.037)+i*1.226
		var lift=sin(angle*2.+i)
		var position0=origin+Vector3(sin(angle)*span,24.*lift,cos(angle)*span*1.347)
		position0.y=maxf(position0.y,land.height(position0.x,position0.z)+24.)
		var d=focus.distance_to(position0)
		if d>711.:continue
		if framing and outside(position0,2.48,d,d<193.):continue
		var wing=postures.swoop if fposmod(time+i*5.467,23.)<5.208 else postures.thermal
		var t0=wing[0]+wing[1]*fposmod(time/wing[2]+i*.663,1.)
		var b=flat_basis(atan2(cos(angle),-sin(angle)*1.347),.843+i*.024)*Basis(Vector3.BACK,-.365-.128*lift)*Basis(Vector3.RIGHT,-.21*cos(angle*2.+i))
		groups[flock*3+(1 if d>83. else 2)].put(position0,b,t0,0.,0.,.0)
		active_birds+=1
# Use the wrist from the actual blended pose. The shaft can slide
# through the hand as the tip travels around a pot of fixed height.
func weaver_hand(p:Vector3,b:Basis,t0:float,t1:float,blend:float,left:bool)->Vector3:
	var grip:Vector3=cast.library.grasp(t0,left)
	if blend>.001:grip=grip.lerp(cast.library.grasp(t1,left),blend)
	var up=b.transposed()*Y
	if up.x*up.x+up.z*up.z>.000042:
		grip=Quaternion(up.normalized(),Y)*(grip-Y*.227)+Y*.227
	return p+b*grip

static func along(axis:Vector3,width:Vector3)->Basis:
	var face=width.cross(axis).normalized()
	if face.length_squared()<.1:face=Y.cross(axis).normalized()
	return Basis(axis.cross(face).normalized(),axis,face)

func weave(person:Resident,p:Vector3,b:Basis,t0:float,t1:float,blend:float,fade:float,d:float,work:float):
	var band=3 if d<close_limit else 0
	var end=minf(far_limit,27.)
	var amount=fade*smoothstep(end,end*.816,d)
	var shade=person.palette+(1.-amount)*.5
	var u=person.upright
	var frame_scale=person.frame_scale
	var space=Basis(Y,person.yaw)
	var place=person.original
	# The frame stands 71.5 cm in front of the weaver. Its bottom sits
	# 14 mm below the clay. Sample at the foot of the posts once.
	place.y=person.beam
	var grip=weaver_hand(p,b,t0,t1,blend,false)
	var tip:Vector3=place+space*cast.library.offset_at(work,27)*frame_scale
	var hold=grip-tip
	var pull=smoothstep(.01,.196,u)
	var rest=space*cast.library.offset_at(work,28)
	var axis=hold.normalized().lerp(rest,pull).normalized()
	var body=b.orthonormalized()
	axis=axis.slerp(body*Vector3(.362,.91,-.202).normalized(),smoothstep(.176,.731,u))
	tip=grip-axis*lerpf(clampf(hold.length(),.124*frame_scale,.198*frame_scale),.159*frame_scale,pull)
	# At first contact the blended grip can still drive the tip a
	# fraction past the working edge. Let it slide along the warp.
	if u<.596:
		tip-=space.z*maxf(.0,(tip-place).dot(space.z)-.552*frame_scale)
		axis=(grip-tip).normalized()
	weaving[band].put(tip,along(axis,body.x)*frame_scale,.0,.0,.0,shade,1.,0,person.room)
	# Let the loose bundle of weft go. It remains tied to the top course.
	# Draw it back to the left hand on returning to the work.
	var edge=place+space*Vector3(.072,1.007,.55)*frame_scale
	var left=weaver_hand(p,b,t0,t1,blend,true)
	var loose=smoothstep(.054,.68,u)
	var fall=space*Vector3(.024*sin(PI*loose),-.266,-.034-.039*sin(PI*loose))*frame_scale
	var cord=(left-edge).limit_length(.354*frame_scale).lerp(fall,loose)
	var bundle=edge+cord
	var up=Y.lerp(space*Vector3(-.349,.879,.33),1.-loose).normalized()
	weaving[band+1].put(bundle,along(up,space.x)*frame_scale,.0,.0,.0,shade,1.,0,person.room)
	var last=edge
	var bend=space*Vector3(.022,-.041,-.019)*(1.-loose)*frame_scale
	for i in range(1,5):
		var part=i*.25
		var next=edge+cord*part+bend*(4.*part*(1.-part))
		var link=next-last
		if link.length_squared()>.000001:
			weaving[band+2].put(last,along(link,space.x),.0,.0,.0,shade,1.,0,person.room)
		last=next

func serve(person:Resident,p:Vector3,b:Basis,t0:float,t1:float,blend:float,fade:float,d:float):
	var paste=person.kettle
	if paste.w<.01:return
	var anchor:Vector3=cast.library.grasp(t0)
	if blend>.001:anchor=anchor.lerp(cast.library.grasp(t1),blend)
	# Match the upper-body slope correction in fauna.gdshader.
	var up=b.transposed()*Y
	if up.x*up.x+up.z*up.z>.000042:
		var turn=Quaternion(up.normalized(),Y)
		anchor=anchor.lerp(turn*(anchor-Y*.227)+Y*.227,smoothstep(.142,.756,anchor.y))
	var hand=p+b*anchor
	var center=Vector3(paste.x,paste.y,paste.z)
	var phase=TAU*fposmod(time*person.pace+person.seed+person.cadence,1.)
	var around=2.*phase
	var u=person.upright
	var space=b.orthonormalized()
	var mouth=center+space*Vector3(.037*cos(around),.337,-.017+.032*sin(around))*paste.w
	var tip_y=center.y+(.254+.017*sin(around+.21))*paste.w
	var factor=clampf((hand.y-tip_y)/maxf(.03,hand.y-mouth.y),.64,1.641)
	var tip=hand+(mouth-hand)*factor
	if u>.0:
		var lift=smoothstep(.0,.125,u)
		tip.x=lerpf(tip.x,center.x,lift*.495)
		tip.z=lerpf(tip.z,center.z,lift*.495)
		tip.y+=.207*lift
		# Draw the paddle up, then carry it to the outside elbow.
		var scoop=Vector3(-.129,-.193,.372)
		scoop=scoop.slerp(Vector3(-.275,-.286,.246),smoothstep(.265,.477,u))
		scoop=scoop.slerp(Vector3(-.334,-.296,-.164),smoothstep(.424,.668,u))
		scoop=scoop.slerp(Vector3(-.118,-.284,-.354),smoothstep(.628,.912,u))
		tip=tip.lerp(hand+space*scoop,smoothstep(.1,.288,u))
	var shaft=hand-tip
	var axis=shaft.normalized()
	var side=space.x
	var front=side.cross(axis).normalized()
	side=axis.cross(front).normalized()
	var orient=Basis(side,axis,front)
	var end=minf(far_limit,30.)
	var amount=fade*smoothstep(end,end*.836,d)
	ladles[1 if d<close_limit else 0].put(tip,orient,.0,.0,.0,person.palette+(1.-amount)*.5)

# Leave the equipment at the work site, including while its operator is
# standing aside, after dusk and when the population has been disabled.
# Test an interval of animation time. The row spends more than one
# render frame in contact with the ground even in the low detail mode.
func end_phrase():
	if field_phrase>=.0:
		field_phrase=-1.
		cast.library.shader.set_shader_parameter("sung",Vector3.ZERO)

func draw_soil(dt:float):
	if not enabled or land.season!=1:
		end_phrase()
		return
	var full=appear(.713)
	var limit=minf(far_limit,31.)
	var voices=0
	var centre=Vector3.ZERO
	for person:Resident in cast.fieldwork:
		var p=person.location
		var distance=p.distance_to(focus)
		var d=distance/maxf(eye_zoom,magnification)
		var fade=smoothstep(limit,limit*.774,d)
		var ready=full*smoothstep(.51,.0,person.upright)
		var phase0=person.seed+person.lead+time*person.pace
		if ready>.69 and dt>.0 and dt<.176:
			voices+=1
			centre+=person.furrow
			var loud=ready*smoothstep(26.,8.,p.distance_to(player))
			if loud>.01:
				if fposmod(phase0-.341,1.)<dt*person.pace:
					field_cue.emit("dig",person.furrow,.193*loud)
				elif fposmod(phase0-.682,1.)<dt*person.pace:
					field_cue.emit("sod",person.furrow,.155*loud)
		if d>=limit or (distance>radius and not in_photo(p)):continue
		var b=flat_basis(person.yaw,person.scale)
		var far=1 if d<close_limit else 0
		furrows[far].put(p,b,.0,.0,.0,(1.-fade)*.5)
		var lifting=fade*ready
		if lifting<.01:continue
		var at=person.action_start+person.action_length*fposmod(phase0,1.)
		clods[far].put(p,b,at,.0,.0,(1.-lifting)*.5)
	if voices>=4:
		centre/=voices
		var d=centre.distance_to(player)
		var span:float=postures.dig[2]
		var cycle=int(time/span)%8
		if d<38. and fposmod(time/span-.104,1.)<dt/span and cycle in [0,1,4,6]:
			field_phrase=.0
			field_cue.emit("row",centre+Y*1.075,.237*smoothstep(38.,9.,d)*voices/7.)
	if field_phrase>=.0:
		# Share the onset with the voices. Only these two contiguous
		# working clips are sung. A worker setting the pole aside stops.
		if field_phrase>1.44:
			end_phrase()
		else:
			cast.library.shader.set_shader_parameter("sung",Vector3(postures.dig[0],postures.invert[0]+postures.invert[1],field_phrase))
			field_phrase+=dt

func draw_stones(dt:float):
	var limit=26. if compact else 53.
	var reach=limit*maxf(eye_zoom,magnification)
	for person:Resident in cast.grinding:
		var sq=person.location.distance_squared_to(focus)
		if sq>=reach*reach or (sq>radius*radius and not in_photo(person.location)):continue
		var p=person.location
		if not person.supported and sq<47.*47.:p=support(person)
		if framing and outside(p+Y*.35,1.31,sqrt(sq),true):continue
		var size=person.scale
		var sy=size*(.995+person.seed*.061)
		var sz=size*(.954+person.seed*.123)
		var sx=size*(.928+person.seed*.079)
		var n=person.normal.lerp(Y,.678).normalized()
		var b=slope_basis(person.yaw,n,Vector3(sx,sy,sz))
		var d=sqrt(sq)/maxf(eye_zoom,magnification)
		var fade=smoothstep(limit,limit*.791,d)
		# While both hands are holding the stone use the exact same pose
		# and phase as the worker. Slow to rest after the hands let go.
		var t=fposmod(time*person.pace+person.seed+person.cadence,1.)
		var pose=person.action_start+person.action_length*t
		var attendance=appear(person.seed) if enabled else .0
		var progress=maxf(1.-attendance,smoothstep(.163,.596,person.upright))
		if progress>.0001:
			var angle=sin(TAU*3.25*minf(1.,t/.714))*(.962+.038*cos(TAU*minf(1.,t/.714)))
			angle*=(1.-smoothstep(.936,1.,t))*(1.-progress)
			pose=postures.resting[0]+postures.resting[1]*(.5+.5*angle)
		stones[1 if d<close_limit else 0].put(p,b,pose,.0,.0,person.palette+(1.-fade)*.5)
		var pad=p+b.z*.679+Y*.014
		shades.put(pad,slope_basis(person.yaw,n,Vector3(.466*sx,1.,.27*sz)),.0,.0,.0,.0,.417*fade)

func advance(dt:float,observer:Vector3,hero:Vector3,hour:float,rain:float):
	if not cast:return
	var start=Time.get_ticks_usec()
	active_people=0
	active_herd=0
	active_birds=0
	close_people=0
	close_herd=0
	wing_near=false
	subjects.clear()
	sight_points.clear()
	bird_d=INF
	animal_d=INF
	cast_light()
	set_frame()
	var shifted=focus.distance_squared_to(observer)>24.*24.
	focus=observer
	player=hero
	if dt>.001 and not shifted and (hero-old_hero).length_squared()<64.:
		var heading=(hero-old_hero)/dt
		heading.y=.0
		prediction=prediction.lerp(heading.limit_length(12.)*.367,1.-exp(-dt*14.))
	elif dt>.0:prediction=Vector3.ZERO
	old_hero=hero
	steer_delay-=dt
	refresh_steering=shifted or steer_delay<=.0
	if refresh_steering:
		steer_delay=.112
		neighbours.clear()
		moving_near.clear()
	time+=dt
	if dt>.0:wetness=rain
	num_settled=0
	land.jars.worker=Vector3.INF
	waiting.clear()
	if enabled:
		if dt>.0:
			level=.105+.964*smoothstep(4.91,7.15,hour)*smoothstep(20.224,17.123,hour)-.196*rain
			level=maxf(.084,level)
		var x=floori(observer.x/CELL)
		var z=floori(observer.z/CELL)
		var reach=ceili(radius/CELL)
		for xi in range(x-reach,x+reach+1):
			for zi in range(z-reach,z+reach+1):
				var index=Vector2i(xi,zi)
				if cast.sections.has(index):
					for p in cast.sections[index]:display(p,dt)
		var pos_rect=Rect2(observer.x-radius,observer.z-radius,2.*radius,2.*radius)
		for road in cast.routes:
			if not pos_rect.intersects(road.bounds) and not far_roads.has(road):continue
			for p in road.actors:
				if travel(p,road):waiting.append(p)
		for person in far_people:display(person,dt,false,true)
		if refresh_steering:steer()
		for p in waiting:display(p,dt,true)
		soar()
	for patch in groups:patch.emit_all()
	for patch in small_groups:patch.emit_all()
	draw_soil(dt)
	for patch in clods:patch.emit_all()
	for patch in furrows:patch.emit_all()
	draw_stones(dt)
	for patch in stones:patch.emit_all()
	for patch in weaving:patch.emit_all()
	for patch in ladles:patch.emit_all()
	for patch in spindles:patch.emit_all()
	for patch in cobbles:patch.emit_all()
	flakes.emit_all()
	cast.hummingbirds.animate(dt,self,hour,rain)
	cast.cavies.animate(dt,self,cuyes,greens,hour)
	cast.dogs.animate(dt,self,dogs,hour)
	for patch in dogs:patch.emit_all()
	for patch in cuyes:patch.emit_all()
	greens.emit_all()
	shades.emit_all()
	cast_patch.emit_all()
	seen=active_people+active_herd+active_birds
	animal_d=sqrt(animal_d)
	total_time=Time.get_ticks_usec()-start
