extends SceneTree
## Offline compiler for the reusable household objects and vegetation.
## Write index lists only. Every level uses the original positions, UVs,
## normals and vertex colours. The renderer chooses by projected error.
const MODELS="res://data/models.dat"
const DEST="res://data/levels.dat"
var cat=preload("res://scripts/catalog.gd").new()
var count=0
var tiers=0
var packed=PackedByteArray()
var total=0
func _init():
	for i in range(1,19):cat.materials[i]=StandardMaterial3D.new()
	if not cat.read_models(MODELS,false):
		push_error("Could not load object library")
		quit(1)
		return
	for id in cat.vegetation:
		var model=cat.vegetation[id]
		for j in model.get_surface_count():
			if not simplify(id,j,model.surface_get_arrays(j)):
				push_error("Invalid reduction for model %d surface %d"%[id,j])
				quit(1)
				return
	var signature=FileAccess.get_sha256(MODELS)
	var part=packed.compress(FileAccess.COMPRESSION_ZSTD)
	var hash=HashingContext.new()
	hash.start(HashingContext.HASH_SHA256)
	hash.update(part)
	var file=FileAccess.open(DEST+".tmp",FileAccess.WRITE)
	if signature.length()!=64 or not file or not count or part.is_empty():
		quit(1)
		return
	file.store_buffer("QLD1".to_ascii_buffer())
	file.store_buffer(signature.hex_decode())
	file.store_32(count)
	file.store_32(packed.size())
	file.store_buffer(hash.finish())
	file.store_buffer(part)
	file.flush()
	var valid=file.get_error()==OK and file.get_position()==part.size()+76
	file.close()
	if not valid or cat.read_levels(MODELS,DEST+".tmp").size()!=count:
		push_error("Distance levels failed readback")
		quit(1)
		return
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(DEST+".tmp"),ProjectSettings.globalize_path(DEST))!=OK:
		push_error("Cannot commit object levels")
		quit(1)
		return
	print("Object levels ",count," surfaces, ",tiers," levels, ",total," triangles, ",part.size()+76," bytes")
	quit()
func simplify(id:int,j:int,original:Array)->bool:
	var n=original[Mesh.ARRAY_VERTEX].size()
	var length=original[Mesh.ARRAY_INDEX].size()
	if length<=108:return true
	var item=ImporterMesh.new()
	item.add_surface(Mesh.PRIMITIVE_TRIANGLES,original)
	item.generate_lods(54.,57.,[])
	var updates=item.get_surface_arrays(0)
	if updates[Mesh.ARRAY_VERTEX]!=original[Mesh.ARRAY_VERTEX]:return false
	var seq=[]
	var last=.0
	var prev=length
	for k in item.get_surface_lod_count(0):
		var size=item.get_surface_lod_size(0,k)
		var indices=item.get_surface_lod_indices(0,k)
		if not is_finite(size) or size<.0 or indices.size()%3!=0:return false
		# Some planar surfaces simplify losslessly. Avoid a zero key
		# and reserve the authored mesh for close inspection.
		size=maxf(.00137 if id in [131,151,152] or (id>=220 and id<=224) else .0215,size)
		if size<=last or indices.size()>=prev or indices.size()<3:continue
		for i in indices:
			if i<0 or i>=n:return false
		last=size
		prev=indices.size()
		seq.append([size,indices])
	if seq.is_empty():return true
	var at=packed.size()
	packed.resize(at+16)
	packed.encode_u32(at,id*32+j)
	packed.encode_u32(at+4,n)
	packed.encode_u32(at+8,length)
	packed.encode_u32(at+12,seq.size())
	for row in seq:
		at=packed.size()
		packed.resize(at+8)
		packed.encode_float(at,row[0])
		packed.encode_u32(at+4,row[1].size())
		packed.append_array(row[1].to_byte_array())
		tiers+=1
		total+=row[1].size()/3
	count+=1
	return true
