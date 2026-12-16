extends RefCounted
## Split the metre grid along existing triangle edges. A short cascade or
## an alley view needs only the sections under its own footprint.
const PARTS=3
const WIDTH=96/PARTS
var pieces:Array[ArrayMesh]=[]
var heights:Dictionary={}

func prepare(source:ArrayMesh):
	var original:=source.surface_get_arrays(0)
	var positions:PackedVector3Array=original[Mesh.ARRAY_VERTEX]
	var order:PackedInt32Array=original[Mesh.ARRAY_INDEX]
	var bins:Array[PackedInt32Array]=[]
	for i in PARTS*PARTS:bins.append(PackedInt32Array())
	# Each triangle belongs to the section containing its centroid.
	# Include the four skirts of the original grid. No internal skirts.
	for i in range(0,order.size(),3):
		var p:Vector3=positions[order[i]]+positions[order[i+1]]+positions[order[i+2]]
		var key=mini(PARTS-1,int(p.z)/(3*WIDTH))*PARTS+mini(PARTS-1,int(p.x)/(3*WIDTH))
		bins[key].append(order[i])
		bins[key].append(order[i+1])
		bins[key].append(order[i+2])
	for subset in bins:
		var remap:=PackedInt32Array()
		remap.resize(positions.size())
		remap.fill(-1)
		var pos:=PackedVector3Array()
		for j in subset.size():
			var src=subset[j]
			if remap[src]==-1:
				remap[src]=pos.size()
				pos.append(positions[src])
			subset[j]=remap[src]
		var data=[]
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX]=pos
		data[Mesh.ARRAY_INDEX]=subset
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		mesh.surface_set_material(0,source.surface_get_material(0))
		pieces.append(mesh)

func sections(k:Vector2i,cat)->Array:
	if heights.has(k):return heights[k]
	var blocks=[]
	var origin=k*cat.tile_size+Vector2i.ONE*cat.half
	for i in pieces.size():
		var base:=Vector2i(i%PARTS,i/PARTS)*WIDTH
		var rect:=Rect2i(origin+base,Vector2i.ONE*(WIDTH+1))
		var values:PackedFloat32Array=cat.dem.get_region(rect).get_data().to_float32_array()
		var low:=INF
		var high:=-INF
		for h:float in values:
			low=minf(low,h)
			high=maxf(high,h)
		var edge:float=cat.LAND_BORDER
		var box:=AABB(Vector3(base.x,low-edge,base.y),Vector3(WIDTH,high-low+edge,WIDTH))
		blocks.append(box.grow(.13))
	heights[k]=blocks
	return blocks

func show(land,k:Vector2i):
	if land.divided.has(k):return
	if pieces.is_empty():prepare(land.cat.steps[0])
	var source=land.grids[k]
	var bounds=sections(k,land.cat)
	var blocks=[]
	for i in pieces.size():
		var mi=land.mesh_node(pieces[i],true)
		mi.position=source.position
		mi.custom_aabb=bounds[i]
		land.add_child(mi)
		blocks.append(mi)
	land.divided[k]=blocks
	source.visible=false
