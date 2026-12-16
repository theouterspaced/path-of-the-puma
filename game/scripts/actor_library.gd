extends RefCounted
## Per-species models and global animation texture. One matrix per joint per
## frame. Actors at different phases share a mesh and a material.
const Catalog=preload("res://scripts/catalog.gd")
var meshes={}
var contacts={}
var rims={}
var actions={}
var shader:ShaderMaterial
var textures=[]
var info={}
var joint_data:PackedFloat32Array

func bone_at(at:int,p:Vector3)->Vector3:
	# The shader's matrix rows are three adjacent RGBA texels.
	var m=joint_data
	return Vector3(m[at]*p.x+m[at+1]*p.y+m[at+2]*p.z+m[at+3],
		m[at+4]*p.x+m[at+5]*p.y+m[at+6]*p.z+m[at+7],
		m[at+8]*p.x+m[at+9]*p.y+m[at+10]*p.z+m[at+11])

func grasp(t:float,left:bool=false)->Vector3:
	return offset_at(t,19 if left else 18,Vector3(.208 if left else -.208,.756,.095))

func offset_at(t:float,joint:int,point:Vector3=Vector3.ZERO)->Vector3:
	# Read a hand socket or prop marker with the same frame resolution as a patch.
	t=roundf(t*32.)/32.
	var row=clampi(floori(t),0,joint_data.size()/384-1)
	var at:int=row*384+joint*12
	var v=bone_at(at,point)
	if at+395>=joint_data.size():return v
	return v.lerp(bone_at(at+384,point),t-floorf(t))

# Evaluate the shared joint once when fitting the full edge of the foot.
# Interpolate matrix components as the vertex shader does. Interpolating
# decomposed transforms here changes the length of the foot in a turn.
func joint_frame(t:float,joint:int)->Transform3D:
	t=roundf(t*32.)/32.
	var row=clampi(floori(t),0,joint_data.size()/384-1)
	var at=row*384+joint*12
	var m=joint_data
	var delta=384 if at+395<m.size() else 0
	var f=t-floorf(t)
	var xf=Transform3D.IDENTITY
	for j in 4:
		var v=Vector3(lerpf(m[at],m[at+delta],f),lerpf(m[at+4],m[at+4+delta],f),lerpf(m[at+8],m[at+8+delta],f))
		if j<3:xf.basis[j]=v
		else:xf.origin=v
		at+=1
	return xf

func sole(t:float,index:int,camelid:bool)->Vector3:
	# Contact at the centre of a hide sole, or under the soft pad
	# where the two toes separate. Interpolate as in fauna.gdshader.
	var side=1. if index%2 else -1.
	var joint=11+4*index if camelid else 12+index
	var p=Vector3(.131*side,.001,.443 if index<2 else -.302) if camelid else Vector3(.086*side,.004,.046)
	var row=clampi(floori(t),0,joint_data.size()/384-1)
	var at:int=row*384+joint*12
	if at+395>=joint_data.size():return bone_at(at,p)
	return bone_at(at,p).lerp(bone_at(at+384,p),t-floorf(t))

func pad_axis(t:float,index:int,camelid:bool)->Vector3:
	var joint=11+4*index if camelid else 12+index
	var row=clampi(floori(t),0,joint_data.size()/384-2)
	var at:int=row*384+joint*12+2
	var m=joint_data
	return Vector3(m[at],m[at+4],m[at+8]).lerp(Vector3(m[at+384],m[at+388],m[at+392]),t-floorf(t))

func bundle(path:String)->Dictionary:
	return read_book("res://data/"+path+".art")

func read_book(path:String)->Dictionary:
	info={}
	var file=FileAccess.open(path,FileAccess.READ)
	if not file or file.get_length()<16:return {}
	var count=file.get_32()
	var length=file.get_32()
	if count<1 or count>256 or length<8 or length>65536 or file.get_length()<8+length+count*9:return {}
	var header=JSON.new()
	if header.parse(file.get_buffer(length).get_string_from_utf8())!=OK:return {}
	var hdr=header.data
	if not hdr is Dictionary or not hdr.get("entries") is Dictionary or hdr.entries.size()!=count:return {}
	var data=[]
	var heap=0
	for i in count:
		if file.get_position()+8>file.get_length():return {}
		var compressed=file.get_32()-4
		var size=file.get_32()
		heap+=size
		if size<=0 or size>16777216 or heap>67108864 or compressed<1 or compressed>16777216:return {}
		if file.get_position()+compressed>file.get_length():return {}
		var blob=file.get_buffer(compressed).decompress(size,FileAccess.COMPRESSION_ZSTD)
		if blob.size()!=size:return {}
		data.append(blob)
	if file.get_position()!=file.get_length():return {}
	var d={}
	for label in hdr.entries:
		var slot=hdr.entries[label]
		if not slot is float or slot!=floorf(slot) or slot<0. or slot>=count:return {}
		var index=int(slot)
		if data[index]==null:return {}
		d[label]=data[index]
		data[index]=null
	info=hdr
	return d

func valid_motion(clips:Dictionary)->bool:
	var rows=info.get("rows")
	if not rows is float or rows<2. or rows>4096. or rows!=floorf(rows):return false
	if not info.get("actions") is Dictionary or not clips.has_all(["joints","dyes"]):return false
	if clips.joints.size()!=384*4*int(rows) or clips.dyes.size()!=32*256*3:return false
	for name0 in info.actions:
		var v=info.actions[name0]
		if not v is Array or v.size()!=4 or not v[3] is bool:return false
		for k in 3:
			if not v[k] is float or not is_finite(v[k]):return false
		if v[0]!=floorf(v[0]) or v[1]!=floorf(v[1]):return false
		if v[0]<.0 or v[1]<1. or v[2]<=.0 or v[0]+v[1]>=rows:return false
	return info.actions.has("bind")

func prepare(mat,assets=["people"]):
	shader=mat
	var clips=bundle("moves")
	if not valid_motion(clips):return false
	actions=info.actions
	joint_data=clips.joints.to_float32_array()
	var tex=Image.create_from_data(96,int(info.rows),false,Image.FORMAT_RGBAF,clips.joints)
	var frames=ImageTexture.create_from_image(tex)
	tex=Image.create_from_data(32,256,false,Image.FORMAT_RGB8,clips.dyes)
	var colors=ImageTexture.create_from_image(tex)
	shader.set_shader_parameter("palette",colors)
	shader.set_shader_parameter("poses",frames)
	shader.set_shader_parameter("frame_height",1./float(info.rows))
	textures=[frames,colors]
	var cloth=bundle("handwoven")
	if cloth.size()!=24 or not info.get("resolution") is float or info.resolution!=512.:return false
	var layers:Array[Image]=[]
	for i in cloth.size():
		if not cloth.has(str(i)) or cloth[str(i)].size()!=512*512*3:return false
		var layer=Image.create_from_data(int(info.resolution),int(info.resolution),false,Image.FORMAT_RGB8,cloth[str(i)])
		if layer==null or layer.generate_mipmaps()!=OK:return false
		layers.append(layer)
	var patterns=Texture2DArray.new()
	if patterns.create_from_images(layers)!=OK:return false
	shader.set_shader_parameter("woven",patterns)
	if actions.has("chat"):
		var chat=actions.chat
		var lesson=actions.get("count",chat)
		shader.set_shader_parameter("talking",Vector4(chat[0],chat[0]+chat[1],lesson[0],lesson[0]+lesson[1]))
	textures.append(patterns)
	return add_models(mat,assets)

# The fitted sole and the underside of the foot give different support
# points at each end, especially at the short outer toes. Order is right
# and left shod, followed by right and left bare, in 10 micrometre units.
func read_contacts(header:Dictionary,models:Dictionary)->bool:
	return _read_outline(header.get("contacts"),models,contacts,3,32) and _read_outline(header.get("rims"),models,rims,8,96)

func _read_outline(items,models:Dictionary,outline:Dictionary,least:int,most:int)->bool:
	if not items is Dictionary or items.is_empty():return false
	for key in items:
		if outline.has(key) or not models.has(key+"2"):return false
		if not items[key] is Array or items[key].size()!=4:return false
		var contours=[]
		for row in items[key]:
			if not row is Array or row.size()<least*3 or row.size()>most*3 or row.size()%3:return false
			for n in row:
				if not n is float or not is_finite(n) or absf(n)>27000.:return false
			var pts=PackedVector3Array()
			for k in range(0,row.size(),3):
				pts.append(Vector3(row[k],row[k+1],row[k+2])*.00001)
			contours.append(pts)
		outline[key]=contours
	for name0 in models:
		if name0.begins_with("p") and name0.ends_with("2"):
			var stem=name0.left(-1)
			if stem.substr(1).is_valid_int() and not items.has(stem):return false
	return true

func add_models(mat,assets:Array)->bool:
	for path in assets:
		var models=bundle(path)
		if models.is_empty():return false
		if path in ["people","ages"] and not read_contacts(info,models):return false
		for key in models:
			var b:PackedByteArray=models[key]
			if meshes.has(key) or b.size()<12 or b.decode_u32(0)!=Catalog.FAUNA:return false
			var n=b.decode_u32(4)
			var faces=b.decode_u32(8)
			if n<3 or faces<3 or faces%3 or b.size()!=12+56*n+4*faces:return false
			var current=ArrayMesh.new()
			# Free the instance colour for the subframe and foot data.
			# Surface tone and material number stay in a separate stream.
			var arrays=Catalog.read_arrays(b,12,n,faces)
			arrays[Mesh.ARRAY_CUSTOM0]=arrays[Mesh.ARRAY_COLOR].to_byte_array().to_float32_array()
			arrays[Mesh.ARRAY_COLOR]=null
			current.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},Mesh.ARRAY_CUSTOM_RGBA_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
			if current.get_surface_count()!=1:return false
			current.surface_set_material(0,mat)
			meshes[key]=current
	return true

func anim(label:String,phase:float):
	var a=actions.get(label,actions.bind)
	return a[0]+(fposmod(phase,1.) if a[3] else clampf(phase,0.,1.))*a[1]

func table(key:String,n:int):
	var data=MultiMesh.new()
	data.transform_format=MultiMesh.TRANSFORM_3D
	data.use_custom_data=true
	data.use_colors=true
	data.mesh=meshes[key]
	data.instance_count=n
	return data
