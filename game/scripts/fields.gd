extends RefCounted
## Large groups of plants share one mesh for the distant view. The near rows
## are built from those very same transforms. Break up newly resident areas
## once, then copy only the few small boxes around the moving lens.
var areas={}
var live=[]
var last=Vector2(INF,INF)
var grade=-4
var calendar=-1
var changed=true

func collect(key:Vector2i,level:int,id:int,values:PackedFloat32Array):
	var name=Vector3i(key.x,key.y,level)
	if not areas.has(name):areas[name]={}
	var cells:Dictionary=areas[name]
	# Each key is an eight-metre square, species and growth form.
	for i in range(0,values.size(),16):
		var bin=Vector3i(floori(values[i+3]/8.),floori(values[i+11]/8.),(id-50)*3+(i/16)%3)
		if not cells.has(bin):cells[bin]=PackedFloat32Array()
		var instance:PackedFloat32Array=values.slice(i,i+16)
		# The full model only uses RGB. Reuse the spare channel on the
		# simplified row for its last visible distance, divided by 100.
		instance[15]=Vector3(.736,.376,.216)[bin.z%3]
		cells[bin].append_array(instance)
	changed=true

func remove(key:Vector2i,level:int):
	if areas.erase(Vector3i(key.x,key.y,level)):changed=true

func refresh(land,eye:Vector3):
	var cat=land.cat
	var q:int=-1 if land.compact else land.quality
	var lens=Vector2(eye.x,eye.z)
	var season:int=cat.season
	if q==grade and season==calendar and not changed and last.distance_squared_to(lens)<4.:return
	var radius:float=[-10.,12.,22.,31.][q+1]
	# Use a fixed centre during both the light and camera passes.
	# A small, stable offset at each root staggers the detail transition.
	if q!=grade:
		cat.materials[cat.FLOWER].set_shader_parameter("crop_radius",radius)
	grade=q
	calendar=season
	last=lens
	changed=false
	if q<0:
		compact_rows(land,lens)
		return
	var batches=[]
	for j in 9:batches.append(PackedFloat32Array())
	var reach:float=(radius+11.)*(radius+11.)
	for k in areas:
		if absf(lens.x-(k.x*96.+48.))>radius+56. or absf(lens.y-(k.y*96.+48.))>radius+56.:continue
		var blocks:Dictionary=areas[k]
		for b in blocks:
			if Vector2(b.x*8.+4.,b.y*8.+4.).distance_squared_to(lens)>reach:continue
			batches[b.z].append_array(blocks[b])
	draw(land,batches,season)

func compact_rows(land,lens:Vector2):
	# Three growth forms are interleaved over a strip of planted ground.
	# Fade in one form at a time. An eight-metre margin covers the half
	# diagonal of a patch, the camera step and the small root offsets.
	var batches=[PackedFloat32Array(),PackedFloat32Array(),PackedFloat32Array()]
	var sizes=Vector3(82.,46.,30.)
	for k:Vector3i in areas:
		if absf(lens.x-(k.x*96.+48.))>136. or absf(lens.y-(k.y*96.+48.))>136.:continue
		var blocks:Dictionary=areas[k]
		for b:Vector3i in blocks:
			var limit=sizes[b.z%3]
			if Vector2(b.x*8.+4.,b.y*8.+4.).distance_squared_to(lens)>limit*limit:continue
			batches[b.z/3].append_array(blocks[b])
	draw(land,batches,-1)

func draw(land,batches:Array,season:int):
	var cat=land.cat
	var used=0
	for i in batches.size():
		var array:PackedFloat32Array=batches[i]
		if array.is_empty():continue
		if used>=live.size():
			var node=MultiMeshInstance3D.new()
			node.multimesh=MultiMesh.new()
			node.multimesh.transform_format=MultiMesh.TRANSFORM_3D
			node.multimesh.use_colors=true
			land.add_child(node)
			live.append(node)
		var child:MultiMeshInstance3D=live[used]
		used+=1
		var multi:MultiMesh=child.multimesh
		multi.mesh=cat.sprouts[50+i] if season<0 else cat.vegetation[300+season*9+i]
		var number=array.size()/16
		if multi.instance_count!=number:multi.instance_count=number
		multi.buffer=array
		child.visible=true
	for j in range(used,live.size()):live[j].visible=false

static func single(planes:Array,bounds:AABB,material:Material)->Mesh:
	# The texture on the first face was rendered from the physical row.
	# Use it from all angles when running on a software rasterizer.
	var a=[]
	a.resize(Mesh.ARRAY_MAX)
	for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
		if planes[k]==null or planes[k].size()<4:return null
		a[k]=planes[k].slice(0,4)
	for j in 4:
		a[Mesh.ARRAY_NORMAL][j]=Vector3.UP
		a[Mesh.ARRAY_VERTEX][j].z=.0
	a[Mesh.ARRAY_INDEX]=PackedInt32Array([0,2,1,0,3,2])
	var model=ArrayMesh.new()
	model.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	model.surface_set_material(0,material)
	model.custom_aabb=bounds.grow(.42)
	return model
