extends RefCounted
## GPU skinning in rest space. Each independent bone receives its absolute
## deformation from the quadruped solver in puma.gd.
static var fibers:ImageTexture
var skin:Skin
var mesh:ArrayMesh
var rig:Dictionary
var count:int
var material:ShaderMaterial
static func coat_texture()->ImageTexture:
	if not fibers:
		var f=FileAccess.open("res://data/fibers.dat",FileAccess.READ)
		if not f or f.get_length()!=1048576:return null
		var raw=f.get_buffer(1048576)
		if raw.size()!=1048576:return null
		var img=Image.create_from_data(1024,1024,false,Image.FORMAT_L8,raw)
		img.generate_mipmaps()
		fibers=ImageTexture.create_from_image(img)
	return fibers

static func joint(p)->bool:
	if not p is Array or p.size()!=3:return false
	for v in p:
		if not (v is float or v is int) or not is_finite(v) or absf(v)>4.:return false
	return true

static func chain(positions,length0:int)->bool:
	if not positions is Array or positions.size()!=length0:return false
	var prior:=Vector3.ZERO
	for i in length0:
		var p=positions[i]
		if not joint(p):return false
		var here:=Vector3(p[0],p[1],p[2])
		if i>0 and here.distance_squared_to(prior)<.000001:return false
		prior=here
	return true

static func valid_skeleton(shape)->bool:
	if not shape is Dictionary or not shape.get("count") is float or shape.count!=37.:return false
	if not shape.get("sha256") is String or shape.sha256.length()!=64:return false
	if not shape.get("legs") is Array or shape.legs.size()!=4:return false
	for row in shape.legs:
		if not chain(row,5):return false
	if not chain(shape.get("tail"),12):return false
	for key in ["neck","head","ear","eye"]:
		if not joint(shape.get(key)):return false
	return true

# Check the file against its companion rig before decompressing any data.
# Publish the mesh and skeleton together, after all ranges have been checked.
func load_data(name:String,shader:Shader,noise:Texture2D,folder:="res://data/")->bool:
	var path=folder+name
	var meta=FileAccess.open(path+".json",FileAccess.READ)
	if not meta or meta.get_length()>16384:return false
	var reader:=JSON.new()
	if reader.parse(meta.get_as_text())!=OK or not valid_skeleton(reader.data):return false
	var shape:Dictionary=reader.data
	var f=FileAccess.open(path+".puma",FileAccess.READ)
	if not f or f.get_length()<20 or f.get_length()>16777216:return false
	var bytes:=f.get_buffer(f.get_length())
	if bytes.size()!=f.get_length() or bytes.decode_u32(4)!=0xfd2fb528:return false
	var size:=bytes.decode_u32(0)
	if size<128 or size>25165824:return false
	var sha:=HashingContext.new()
	if sha.start(HashingContext.HASH_SHA256)!=OK or sha.update(bytes)!=OK:return false
	if sha.finish().hex_encode()!=shape.get("sha256",""):return false
	shape.erase("sha256")
	var b:=bytes.slice(4).decompress(size,FileAccess.COMPRESSION_ZSTD)
	if b.size()!=size or b.decode_u32(8)!=37:return false
	var n:=b.decode_u32(0)
	var idx:=b.decode_u32(4)
	if n<3 or idx<3 or idx%3 or size!=12+88*n+4*idx:return false
	var arrays=preload("res://scripts/catalog.gd").read_arrays(b,12,n,idx)
	var at=12+56*n+4*idx
	var bones=b.slice(at,at+16*n).to_int32_array()
	var weights=b.slice(at+16*n).to_float32_array()
	for t:int in arrays[Mesh.ARRAY_INDEX]:
		if t<0 or t>=n:return false
	for j:int in bones:
		if j<0 or j>=37:return false
	for w:float in weights:
		if not is_finite(w) or w<0. or w>1.00001:return false
	for v:Vector3 in arrays[Mesh.ARRAY_VERTEX]:
		if not v.is_finite():return false
	arrays[Mesh.ARRAY_BONES]=bones
	arrays[Mesh.ARRAY_WEIGHTS]=weights
	var comb=coat_texture()
	if not comb:return false
	var body=ArrayMesh.new()
	body.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	if body.get_surface_count()!=1:return false
	var binds=Skin.new()
	for j in 37:binds.add_bind(j,Transform3D.IDENTITY)
	var mat=ShaderMaterial.new()
	mat.shader=shader
	mat.set_shader_parameter("cloud",noise)
	mat.set_shader_parameter("fibers",comb)
	body.surface_set_material(0,mat)
	rig=shape
	mesh=body
	count=37
	skin=binds
	material=mat
	return true

func spawn(p:Node3D)->Skeleton3D:
	var bones=Skeleton3D.new()
	bones.name="Joints"
	p.add_child(bones)
	for i in count:
		bones.add_bone("body_"+str(i))
		bones.set_bone_rest(i,Transform3D.IDENTITY)
	var body=MeshInstance3D.new()
	body.name="Coat"
	body.mesh=mesh
	body.skin=skin
	body.skeleton=NodePath("..")
	body.custom_aabb=AABB(Vector3(-1.6,-.7,-1.75),Vector3(3.2,2.75,3.5))
	bones.add_child(body)
	return bones

# The light only needs a silhouette. Share the same deforming skeleton
# and bind table across all grades, keeping individual guard hairs in
# the colour pass. There is no extra draw in the software profile.
func fit(bones:Skeleton3D,outline:ArrayMesh):
	var body:=bones.get_node("Coat") as MeshInstance3D
	var caster:=bones.get_node_or_null("Silhouette") as MeshInstance3D
	if body.mesh!=mesh:body.mesh=mesh
	if not outline or outline==mesh:
		if caster:caster.visible=false
		body.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		return
	if not caster:
		caster=MeshInstance3D.new()
		caster.name="Silhouette"
		caster.skin=body.skin
		caster.skeleton=NodePath("..")
		caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		caster.material_override=StandardMaterial3D.new()
		caster.custom_aabb=body.custom_aabb
		bones.add_child(caster)
	if caster.mesh!=outline:caster.mesh=outline
	caster.visible=true
	body.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
