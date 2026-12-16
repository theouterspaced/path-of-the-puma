extends Node3D
## The camera never waits for the whole city. Nearby cells replace a coarse
## silhouette first, then gain small details. Collision always has priority.
var cat
var grids:Dictionary[Vector2i,MeshInstance3D]={}
var divided={}
var sources=[]
var read_failed:=false
var locations={}
var drawn=[{},{},{},{}]
var pending=[]
var center=Vector2(INF,INF)
var quality=1
var compact=false
var mountains=[]
var passes:Array[MeshInstance3D]=[]
var long_range=false
var distant={}
var shown={}
var changed=false
var hills_grade=-1
var changing=false
var initialized=false
var last_grade=-1
var local_physics=true
var collision_test_only=false
var active_count=0
var ground_bounds:Dictionary[Vector2i,AABB]={}
var close_ground=preload("res://scripts/ground_sections.gd").new()
var blocks:Array[GroundBlock]=[]
var time_prepared=0
var pastures=preload("res://scripts/pasture.gd").new()
var interiors=preload("res://scripts/interiors.gd").new()
var farm=preload("res://scripts/fields.gd").new()

func _process(_dt):
	if not initialized or collision_test_only:return
	flush_mask()
	var observer=get_viewport().get_camera_3d()
	if not observer:return
	var magnify=observer.fov<35.
	if magnify!=long_range:
		long_range=magnify
		for j in passes.size():passes[j].visible=long_range==(j<2)
	if not cat.contours.next_tiles.is_empty() and pending.is_empty():cat.contours.warm(cat.materials[cat.GROUND])
	var p:Vector3=observer.global_position
	cat.materials[cat.FLOWER].set_shader_parameter("crop_eye",p)
	cat.materials[cat.SPROUT].set_shader_parameter("crop_eye",p)
	cat.materials[cat.BRANCH].set_shader_parameter("crop_eye",p)
	cat.materials[cat.FAUNA].set_shader_parameter("crop_eye",p)
	interiors.refresh(cat.halls.data,p,-observer.global_basis.z)
	farm.refresh(self,p)
	pastures.refresh(self,p)
	cat.roofs.refresh(self,p)

func set_detail(q:int):
	var was=compact
	compact=q<0
	quality=clampi(q,0,2)
	last_grade=-1
	if not initialized:return
	refresh_ridges()
	if was!=compact:
		for k in divided:
			grids[k].visible=true
			for patch in divided[k]:
				patch.visible=false
				patch.queue_free()
		divided.clear()
		for mi in grids.values():mi.material_override=cat.materials[cat.SIMPLE] if compact else null
		for area in blocks:area.node.material_override=cat.materials[cat.SIMPLE] if compact else null
		# Keep the same walls, roofs and collision on a quality switch.
		# Only low ground cover and agricultural rows change density.
		for lod in 3:
			for cell in drawn[lod].values():
				for part in cell.get_children():
					if part.has_meta(&"plant_model"):part.visible=not compact
		changing=true

func refresh_ridges():
	var grade=quality
	if hills_grade==grade:return
	hills_grade=grade
	for old in mountains:old.queue_free()
	mountains.clear()
	var ranges=cat.hills[grade]
	for m in ranges:
		var ridge=mesh_node(m,false)
		mountains.append(ridge)
		add_child(ridge)

func setup(catalog, physics:=true):
	cat=catalog
	local_physics=physics
	if not collision_test_only and (not cat.city_indices.is_empty() or not cat.screen_indices.is_empty()):
		get_viewport().use_occlusion_culling=true
		if not cat.screen_indices.is_empty():
			occluder(self,cat.screen_vertices,cat.screen_indices)
		if not cat.city_indices.is_empty():
			occluder(self,cat.city_vertices,cat.city_indices)
	initialized=true
	refresh_ridges()
	for m in cat.sierra:
		var segment=mesh_node(m,false)
		segment.visible=passes.size()>=2
		passes.append(segment)
		add_child(segment)
	# Set the custom bounds from the height field so the renderer can cull
	# behind-camera and below-horizon portions of the terrain.
	var half:int=cat.half
	var tile:int=cat.tile_size
	for zi in range(-half,half,tile):
		for xi in range(-half,half,tile):
			var k:=Vector2i(xi/tile,zi/tile)
			var ps=Vector3(xi,0,zi)
			var mi=mesh_node(cat.steps[2],false)
			if compact:mi.material_override=cat.materials[cat.SIMPLE]
			mi.position=ps
			var ymin:=5000.0
			var ymax:=-5000.0
			for z in range(zi,zi+tile+1,12):
				for x in range(xi,xi+tile+1,12):
					var hh:float=cat.dem.get_pixel(x+half,z+half).r
					ymin=minf(ymin,hh)
					ymax=maxf(ymax,hh)
			var bounds=AABB(Vector3(-.1,ymin-21.,-.1),Vector3(tile+.2,ymax-ymin+36.,tile+.2))
			mi.custom_aabb=bounds
			grids[k]=mi
			ground_bounds[k]=bounds
			add_child(mi)
	if not collision_test_only and cat.steps.size()>=8:
		close_ground.prepare(cat.steps[0])
		cluster_ground(half/tile)
	sources=cat.districts.sources
	locations=cat.districts.locations
	if not collision_test_only:
		cat.loaded_mask.fill(Color.BLACK)
		cat.near_cells.update(cat.loaded_mask)
		for key in cat.long_view:
			var outer=Node3D.new()
			for model in cat.long_view[key][1]:
				var part=mesh_node(model,false)
				part.extra_cull_margin=8.
				outer.add_child(part)
			add_child(outer)
			shown[key]=0
			distant[key]=outer
	time_prepared=Time.get_ticks_msec()

func occluder(parent,points:PackedVector3Array,indices:PackedInt32Array):
	var geom=ArrayOccluder3D.new()
	geom.set_arrays(points,indices)
	var obj=OccluderInstance3D.new()
	obj.occluder=geom
	parent.add_child(obj)

func mesh_node(mesh,shadows:bool):
	var mi:=MeshInstance3D.new()
	mi.mesh=mesh
	if not shadows:mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

# The hanging flowers use two meshes at the same positions. Split
# individual shrubs by distance to the lens. Keep the original colours
# and transforms on both, with no duplicate blossoms during a change.
class KantutaRow extends MultiMeshInstance3D:
	var owner_land
	var detailed:MultiMesh
	var source:PackedFloat32Array
	var anchors:=PackedVector3Array()
	var selected:=PackedByteArray()
	var lens:=Vector3(INF,INF,INF)
	var grade:=-3
	var near_rows:=PackedFloat32Array()
	var far_rows:=PackedFloat32Array()

	func create(land,basic:MultiMesh,close:Mesh,rows:PackedFloat32Array):
		owner_land=land
		multimesh=basic
		source=rows
		var count=basic.instance_count
		detailed=MultiMesh.new()
		detailed.transform_format=MultiMesh.TRANSFORM_3D
		detailed.use_colors=true
		detailed.mesh=close
		detailed.instance_count=count
		detailed.visible_instance_count=0
		selected.resize(count)
		near_rows=rows.duplicate()
		far_rows=rows.duplicate()
		var second:=MultiMeshInstance3D.new()
		second.multimesh=detailed
		add_child(second)
		for i in count:
			var p=i*16
			anchors.append(Vector3(rows[p+3],rows[p+7]+1.75*rows[p+5],rows[p+11]))

	func _process(_dt):
		var eye=get_viewport().get_camera_3d()
		if eye:split(eye.global_position,-1 if owner_land.compact else owner_land.quality)

	func split(at:Vector3,q:int):
		if q==grade and lens.distance_squared_to(at)<.021:return
		lens=at
		grade=q
		var update=false
		var reach:float=[2.21,2.98,4.11,5.67][clampi(q,-1,2)+1]
		for i in anchors.size():
			var r=reach+float(selected[i])*.61
			var chosen=int(anchors[i].distance_squared_to(at)<r*r)
			if selected[i]!=chosen:
				selected[i]=chosen
				update=true
		if not update:return
		var near_n=0
		var far_n=0
		for i in anchors.size():
			if selected[i]:
				for j in 16:near_rows[near_n*16+j]=source[i*16+j]
				near_n+=1
			else:
				for j in 16:far_rows[far_n*16+j]=source[i*16+j]
				far_n+=1
		if near_n:detailed.buffer=near_rows
		if far_n:multimesh.buffer=far_rows
		detailed.visible_instance_count=near_n
		multimesh.visible_instance_count=far_n

func built_node(packed:Array,parent:Node3D,lod:int,key:=Vector2i.ZERO):
	match packed[0]:
		cat.TRIANGLES:
			var shape:=ConcavePolygonShape3D.new()
			shape.backface_collision=true
			shape.set_faces(packed[1])
			var geom:=CollisionShape3D.new()
			geom.shape=shape
			parent.add_child(geom)
		cat.INSTANCES:
			if not cat.vegetation.has(packed[1]):return
			var m=MultiMesh.new()
			m.transform_format=MultiMesh.TRANSFORM_3D
			m.use_colors=true
			m.mesh=cat.vegetation[packed[1]]
			m.instance_count=packed[2]
			m.buffer=packed[3]
			if packed[1]>=198 and packed[1]<=200 and cat.vegetation.has(packed[1]+3):
				var flowers=KantutaRow.new()
				flowers.create(self,m,cat.vegetation[packed[1]+3],packed[3])
				parent.add_child(flowers)
				return
			if packed[1]>=50 and packed[1]<=52:
				farm.collect(key,lod,packed[1],packed[3])
			var node=MultiMeshInstance3D.new()
			node.multimesh=m
			if (packed[1]>=128 and packed[1]<=160) or (packed[1]>=220 and packed[1]<=224):
				interiors.collect(key,lod,node,packed[3])
			var low_plants=packed[1]>=64 and packed[1]<128
			if low_plants or (packed[1]>=50 and packed[1]<=52):
				node.set_meta(&"plant_model",packed[1])
				node.visible=not compact
			if lod==0 or low_plants:node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			parent.add_child(node)
		_:
			parent.add_child(mesh_node(packed[1],lod!=0 and packed[0]!=cat.WATER and packed[0]!=cat.CONTACT))

func emit_cell(k:Vector2i,lod:int):
	if drawn[lod].has(k):return
	var parent:Node3D
	if lod==3:
		parent=StaticBody3D.new()
		parent.collision_layer=1
		parent.collision_mask=0
		if grids.has(k):
			var s=cat.tile_size
			var ys=cat.dem.get_region(Rect2(k.x*s+cat.half,k.y*s+cat.half,s+1,s+1)).get_data().to_float32_array()
			var field=HeightMapShape3D.new()
			field.map_width=s+1
			field.map_depth=s+1
			field.map_data=ys
			var geo=CollisionShape3D.new()
			geo.shape=field
			geo.position=Vector3(k.x*s+s*.5,0,k.y*s+s*.5)
			parent.add_child(geo)
	else:parent=Node3D.new()
	if locations.has(k):
		for entry in locations[k][lod]:
			var f:FileAccess=sources[entry[0]]
			f.seek(entry[1])
			var bytes:=f.get_buffer(entry[2])
			var raw:=PackedByteArray()
			if bytes.size()==entry[2] and bytes.decode_u32(0)==0xfd2fb528:
				raw=bytes.decompress(entry[3],FileAccess.COMPRESSION_ZSTD)
			if raw.size()!=entry[3]:
				interiors.remove(k,lod)
				if lod in [1,2]:farm.remove(k,lod)
				parent.free()
				pending.clear()
				read_failed=true
				return
			for item in cat.streams(raw):
				built_node(item,parent,lod,k)
	drawn[lod][k]=parent
	if lod<2:show_near(k,true)
	if lod==0:parent.visible=not drawn[1].has(k)
	if lod==1 and drawn[0].has(k):drawn[0][k].visible=false
	add_child(parent)
	active_count+=1

func drop_cell(k:Vector2i,lod:int):
	if not drawn[lod].has(k):return
	var e=drawn[lod][k]
	drawn[lod].erase(k)
	interiors.remove(k,lod)
	if lod in [1,2]:farm.remove(k,lod)
	if lod==1 and drawn[0].has(k):drawn[0][k].visible=true
	if lod<2:
		e.visible=false
		show_near(k,drawn[0].has(k) or drawn[1].has(k))
	e.queue_free()
	active_count-=1

# Occupancy changes only when switching between skyline and street
# meshes. One 1 KiB texture records boundary cells for both materials.
func show_near(k:Vector2i,on:bool):
	if not distant:return
	var size:int=cat.overview_step
	var pos=k+Vector2i(16,16)
	var bin=pos/size
	if not distant.has(bin):return
	var flag=1<<((pos.x%size)+size*(pos.y%size))
	var mask:int=cat.long_view[bin][0]
	if not (mask&flag) or bool(shown[bin]&flag)==on:return
	shown[bin]=shown[bin]^flag
	distant[bin].visible=shown[bin]!=mask
	cat.loaded_mask.set_pixelv(pos,Color.WHITE if on else Color.BLACK)
	changed=true

func flush_mask():
	if changed:
		cat.near_cells.update(cat.loaded_mask)
		changed=false

# Adjacent patches at the same distant resolution share a single draw.
# The vertex/height lookup, border skirts and exact tile positions are
# unchanged. Only rejoin a block after its last near tile has receded.
class GroundBlock:
	var node:MultiMeshInstance3D
	var cells:Array[Vector2i]=[]
	var patches:Array[MeshInstance3D]=[]
	var bounds:AABB

	func include_tile(key:Vector2i,part:MeshInstance3D):
		var box:=part.transform*part.custom_aabb
		bounds=box if cells.is_empty() else bounds.merge(box)
		cells.append(key)
		patches.append(part)

	func install(land,mat):
		node=MultiMeshInstance3D.new()
		node.visible=false
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		batch.instance_count=cells.size()
		for i in patches.size():
			batch.set_instance_transform(i,patches[i].transform)
		batch.mesh=patches[0].mesh
		batch.custom_aabb=bounds
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.material_override=mat
		node.multimesh=batch
		node.custom_aabb=bounds
		land.add_child(node)

	func refresh(grid:Mesh,border:Mesh,splits:Dictionary):
		var first=patches[0].mesh
		var group:bool=first==grid or first==border
		if group:
			for patch in patches:
				if patch.mesh!=first:
					group=false
					break
		if group and node.multimesh.mesh!=first:node.multimesh.mesh=first
		if group==node.visible:return
		node.visible=group
		for i in patches.size():
			patches[i].visible=not group and not splits.has(cells[i])

func cluster_ground(radius:int):
	const WIDTH=3
	var areas={}
	var high=2*radius-1
	for k in grids:
		# Isolate the perimeter with its vertical skirt.
		var loc=k+Vector2i(radius,radius)
		var x=-1 if loc.x==0 else (high if loc.x==high else (loc.x-1)/WIDTH)
		var z=-1 if loc.y==0 else (high if loc.y==high else (loc.y-1)/WIDTH)
		var key:=Vector2i(x,z)
		if not areas.has(key):areas[key]=GroundBlock.new()
		areas[key].include_tile(k,grids[k])
	for area in areas.values():
		if area.patches.size()<2:continue
		area.install(self,cat.materials[cat.SIMPLE] if compact else null)
		blocks.append(area)

func refine(k:Vector2i,here:Vector2):
	# Within stepping distance retain the one-metre field and diagonals
	# from the Jolt height map, including at a four-tile corner.
	if not divided.has(k):
		var quadrants=[]
		var source=grids[k]
		var bounds=ground_bounds[k]
		bounds.size.x=24.2
		bounds.size.z=24.2
		for row in 4:
			for column in 4:
				var mi=mesh_node(cat.quadrants[2],false)
				mi.material_override=cat.materials[cat.SIMPLE]
				mi.position=source.position+Vector3(column*24.,0.,row*24.)
				mi.custom_aabb=bounds
				add_child(mi)
				quadrants.append(mi)
		divided[k]=quadrants
		source.visible=false
	for i in divided[k].size():
		var mi:MeshInstance3D=divided[k][i]
		var delta=(Vector2(mi.position.x+12.,mi.position.z+12.)-here).abs()
		var nearest=(delta-Vector2.ONE*12.).max(Vector2.ZERO).length()
		var idx=0 if nearest<18. else (1 if nearest<39. else 2)
		var mesh:Mesh=cat.quadrants[idx]
		if idx>0:mesh=cat.contours.quadrant(k,i,mesh,cat.materials[cat.GROUND])
		elif nearest>=6.5 and not cat.contours.records.is_empty():cat.contours.next_quadrant(k,i)
		if mi.mesh!=mesh:mi.mesh=mesh

const QUEUE_BIAS=[62.,-50.,18.]
func prioritize(p: Vector3,force:=false):
	if read_failed:return
	var here:=Vector2(p.x,p.z)
	if not force and center.distance_squared_to(here)<81.0 and last_grade==quality:return
	center=here
	var switching:bool=last_grade!=quality
	last_grade=quality
	pending.clear()
	var extent:float=cat.tile_size
	var range_m:float=625. if compact else [850.,1320.,1850.][quality]
	var middle:float=131. if compact else [207.,304.,422.][quality]
	var close:float=96. if compact else [101.,139.,184.][quality]
	var limits:Array[float]=[range_m,middle,close,131.]
	# Leave a margin of one full tile past the last resolution change,
	# and retain the four margins that meet the detailed outer valley.
	var level_end:float=211.+extent*.708 if compact else [320.,672.,middle+145.][quality]
	var extent_end:float=cat.half-extent
	var open_grid:float=level_end+extent
	var detailed={}
	var steps:Array=cat.steps
	var plains:Array=cat.plains
	var many:=steps.size()>7
	var high_reach:float=[191.,364.,492.][quality]
	var has_pairs:bool=cat.quadrants.size()==3
	var buffer:=.0 if switching else 32.
	var fitted:bool=many and not collision_test_only and not cat.contours.records.is_empty()
	if fitted:cat.contours.advance()
	var near:float=93. if quality==0 else close+38.
	var mid:float=middle+145.
	var cliff_end:float=490. if compact else (582. if quality==0 else 672.)
	for k:Vector2i in grids:
		var d:Vector2=(Vector2(k)+Vector2(.5,.5))*extent-here
		var distance:float=d.length()
		var grid:MeshInstance3D=grids[k]
		var old:Mesh=grid.mesh
		var idx:int=0 if distance<close+38 else (1 if distance<middle+145 else 2)
		var nearest:=.0
		if many:
			if compact:
				nearest=(d.abs()-Vector2.ONE*extent*.5).max(Vector2.ZERO).length()
				if nearest<21. and has_pairs:
					detailed[k]=true
					refine(k,here)
				idx=4 if nearest<83. else (5 if nearest<211. else 7)
			elif quality==0:
				idx=0 if distance<93. else (3 if distance<176. else (4 if distance<320. else 6))
			elif quality==1 and distance>672.:
				idx=5
			# A coarse diagonal cut across a tall bench can break through
			# the masonry. Keep the intermediate grid over high relief.
			if not compact and idx!=0 and ground_bounds[k].size.y>52.0:
				if distance<high_reach:idx=3
		if not compact and idx==0 and not collision_test_only:
			detailed[k]=true
			close_ground.show(self,k)
		var tile_center:Vector2=d+here
		var same:bool=distance>open_grid and maxf(absf(tile_center.x),absf(tile_center.y))<extent_end
		# Follow the steep retaining courses above Chukipampa from
		# across the esplanade. The margin keeps skirts on neighbours.
		var tier:=-1
		if fitted:
			var escarpment:float=.0
			if -7<=k.x and k.x<=-1 and -11<=k.y and k.y<=-8 and distance<cliff_end+extent:
				same=false
				if -6<=k.x and k.x<=-2 and -10<=k.y and k.y<=-9:escarpment=cliff_end
			if compact:
				if distance<maxf(309.,escarpment+12.):cat.contours.approach(k,distance,nearest,escarpment)
				if not detailed.has(k):
					if idx==4 or distance<escarpment:tier=1
					elif idx==5:tier=3
			elif distance<=maxf(level_end,escarpment)+12.:
				var high:=high_reach if ground_bounds[k].size.y>52.0 else (176. if quality==0 else .0)
				tier=cat.contours.band(k,distance,quality,near,high,mid,level_end,escarpment)
		var replacement:Mesh=plains[idx] if same else steps[idx]
		if tier>=0:replacement=cat.contours.resolve(k,tier,replacement,cat.materials[cat.GROUND])
		if old!=replacement:
			grid.mesh=replacement
			grid.custom_aabb=ground_bounds[k]
			grid.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if idx>0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if local_physics:
			if distance<=limits[3]:
				if not drawn[3].has(k):pending.append([distance-1800.,k,3])
			elif distance>limits[3]+29:drop_cell(k,3)
	for k in divided.keys():
		if detailed.has(k):continue
		grids[k].visible=true
		for mi in divided[k]:
			mi.visible=false
			mi.queue_free()
		divided.erase(k)
	if collision_test_only:return
	if not blocks.is_empty():
		var farthest:int=7 if compact else [6,5,2][quality]
		var grid_far:Mesh=plains[farthest]
		var grouped_edge:Mesh=steps[farthest]
		for area in blocks:area.refresh(grid_far,grouped_edge,divided)
	for k:Vector2i in locations:
		var d:float=((Vector2(k)+Vector2(.5,.5))*extent-here).length()
		var levels:Array=locations[k]
		for lod in 3:
			if levels[lod].is_empty():continue
			if d<=limits[lod]:
				if not drawn[lod].has(k):pending.append([d+QUEUE_BIAS[lod],k,lod])
			elif d>limits[lod]+buffer:drop_cell(k,lod)
	pending.sort_custom(func(a,b):return a[0]>b[0])

func pump(budget:=3000):
	var t:=Time.get_ticks_usec()
	while not pending.is_empty():
		var task=pending.pop_back()
		emit_cell(task[1],task[2])
		if Time.get_ticks_usec()-t>budget:break
	flush_mask()

func place(p:Vector3):
	prioritize(p,true)
	while not pending.is_empty():pump(100000)
	flush_mask()
