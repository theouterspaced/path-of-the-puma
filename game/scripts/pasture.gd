extends RefCounted
## Eight-metre patches fill bare slopes near the camera. A patch holds several
## hundred small plants, all in the same draw. Its surveyed bounds include
## the actual slope so the renderer can reject hidden parts of a hill.
var visible={}
var pool=[]
var last=Vector3(INF,INF,INF)
var current_grade=-3

func refresh(land,eye:Vector3):
	var cat=land.cat
	var q:int=-1 if land.compact else land.quality
	var mat=cat.materials[cat.MEADOW]
	mat.set_shader_parameter(&"eye",eye)
	if q==current_grade and last.distance_squared_to(eye)<3.24:return
	var reach:Vector2=[Vector2(.01,6.91),Vector2(6.5,13.),Vector2(11.6,22.),Vector2(16.8,31.1)][q+1]
	if q!=current_grade:mat.set_shader_parameter(&"radii",reach)
	current_grade=q
	last=eye
	var stride:int=cat.grass_step
	var n:int=cat.grass_side
	var probe=Vector2(eye.x,eye.z)
	var take={}
	var area=ceili((reach.y+2.)/stride)+1
	var px=floori(eye.x/stride)+n/2
	var pz=floori(eye.z/stride)+n/2
	for z in range(maxi(0,pz-area),mini(n,pz+area+1)):
		for x in range(maxi(0,px-area),mini(n,px+area+1)):
			var box:Vector3=cat.grass_limits[z*n+x]
			if box.z<12.:continue
			var delta=(Vector2((x+.5-n/2)*stride,(z+.5-n/2)*stride)-probe).abs()
			var flat=(delta-Vector2.ONE*stride*.5).max(Vector2.ZERO)
			var distance=Vector3(flat.x,maxf(.0,maxf(box.x-eye.y,eye.y-box.y)),flat.y).length()
			if distance<reach.y+2.:take[Vector3i(x,z,1)]=box
			if q>=0 and distance<reach.x+2.:take[Vector3i(x,z,0)]=box
	for key in visible.keys():
		if take.has(key):continue
		var node=visible[key]
		node.visible=false
		pool.append(node)
		visible.erase(key)
	for key in take:
		if visible.has(key):continue
		var block:MeshInstance3D
		# Keep the root shadows in the ground material aligned on every
		# detail grade. The two layers deliberately share the same turn.
		var random=(271*key.x+643*key.y+13*key.x*key.y)%2081
		var angle=float((random>>2)%4)*PI*.5
		if not pool.is_empty():
			block=pool.pop_back()
		else:
			block=MeshInstance3D.new()
			block.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			land.add_child(block)
		block.mesh=cat.vegetation[340+key.z*4+(random&3)]
		block.position=Vector3((key.x+.5-n/2)*stride,.0,(key.y+.5-n/2)*stride)
		block.rotation.y=angle
		var b:Vector3=take[key]
		block.custom_aabb=AABB(Vector3(-4.7,b.x,-4.7),Vector3(9.4,b.y-b.x,9.4))
		block.visible=true
		visible[key]=block
