extends RefCounted
## Fine straw and joinery. Small reusable meshes are placed on the
## measured edges of each roof and grouped by eight-metre squares.
const CELL=8
var cells:Dictionary={}
var shapes:Array[ArrayMesh]=[]
var front:Vector3=Vector3(INF,INF,INF)
var quality=-4
var live:Array[MultiMeshInstance3D]=[]

func prepare(cat) -> bool:
	var file=FileAccess.open("res://data/ichu.dat",FileAccess.READ)
	if not file:return false
	var b:PackedByteArray=cat.unpack(file)
	if b.size()<12 or b.decode_u32(0)!=CELL:return false
	var parts=b.decode_u32(4)
	var count=b.decode_u32(8)
	var at=12
	if parts!=12 or count>148000:return false
	for i in parts:
		if at+4>b.size():return false
		var length=b.decode_u32(at)
		at+=4
		if length<12 or at+length>b.size():return false
		var model=cat.read_single_mesh(b.slice(at,at+length))
		shapes.append(model)
		at+=length
	for i in count:
		if at+12>b.size():return false
		var key=Vector2i(b.decode_s32(at),b.decode_s32(at+4))
		var groups=b.decode_u32(at+8)
		at+=12
		var entries=[]
		for j in groups:
			if at+8>b.size():return false
			var idx=b.decode_u32(at)
			var n=b.decode_u32(at+4)
			at+=8
			if idx>=8 or at+n*64>b.size():return false
			entries.append([idx,b.slice(at,at+n*64).to_float32_array()])
			at+=n*64
		cells[key]=entries
	return at==b.size()

func refresh(land,eye:Vector3):
	var cat=land.cat
	var q:int=-1 if land.compact else land.quality
	var pos=Vector2(eye.x,eye.z)
	var radius:float=[.0,8.,15.,22.][q+1]
	var mat:ShaderMaterial=cat.materials[cat.ICHU]
	if quality!=q:mat.set_shader_parameter("fringe",radius)
	if q>=0:mat.set_shader_parameter("observer",eye)
	if q==quality and (q<0 or front.distance_squared_to(eye)<2.25):return
	front=eye
	quality=q
	if q<0:
		for kid in live:kid.visible=false
		return
	var arr=[]
	for j in 8:arr.append(PackedFloat32Array())
	var reach=radius+11.844
	var reach2=reach*reach
	var key=Vector2i(floori(eye.x/CELL),floori(eye.z/CELL))
	var extent=ceili(reach/CELL)
	for x in range(key.x-extent,key.x+extent+1):
		for z in range(key.y-extent,key.y+extent+1):
			var tile=Vector2i(x,z)
			if not cells.has(tile):continue
			if Vector2(x*CELL+4.,z*CELL+4.).distance_squared_to(pos)>reach2:continue
			var edge=Vector2(x*CELL+4.,z*CELL+4.).distance_to(pos)
			for part in cells[tile]:
				var idx:int=part[0]
				# Allow the camera to move 1.5 m before rebuilding. The
				# longest split pole has a half-length of 4.33 m.
				var extra=6.01 if idx==4 else (2.62 if idx<4 else 2.36 if idx==7 else 1.84)
				if edge>=radius+extra+5.66:continue
				if edge<radius+extra-5.66:
					arr[idx].append_array(part[1])
				else:
					# Thin out the ring around the camera. Include height
					# so a high ridge only appears when the cat climbs.
					var source:PackedFloat32Array=part[1]
					var limit=(radius+extra)*(radius+extra)
					for n in range(0,source.size(),16):
						var dx=source[n+3]-eye.x
						var dy=source[n+7]-eye.y
						var dz=source[n+11]-eye.z
						if dx*dx+dy*dy+dz*dz<=limit:
							arr[idx].append_array(source.slice(n,n+16))
	for j in 8:
		var values:PackedFloat32Array=arr[j]
		if j>=live.size():
			var node=MultiMeshInstance3D.new()
			node.multimesh=MultiMesh.new()
			node.multimesh.transform_format=MultiMesh.TRANSFORM_3D
			node.multimesh.use_colors=true
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.extra_cull_margin=.32
			node.visible=false
			land.add_child(node)
			live.append(node)
		var item:MultiMeshInstance3D=live[j]
		var num=values.size()/16
		if num==0:
			item.visible=false
			continue
		var batch=item.multimesh
		var which:int=j+8 if j<4 and q==0 else j
		if batch.mesh!=shapes[which]:batch.mesh=shapes[which]
		if batch.instance_count!=num:batch.instance_count=num
		batch.buffer=values
		item.visible=true
