extends RefCounted
## Blend the lens, pelt and individual bone poses only for display. The
## physical body, movement history and exploration state always run at 60 Hz.
## Discard both samples on a camera cut or a change of scene.
class Sample:
	var lapping:=false
	var lip:Transform3D
	var curl:PackedVector4Array
	var view:Transform3D
	var fov:float
	var body:Transform3D
	var source:Vector4
	var shape:PackedVector4Array
	var bones:Array[Transform3D]=[]
	func read_from(lens:Camera3D,mesh:Skeleton3D,traces,tongue):
		lapping=tongue!=null and tongue.actual
		if lapping:
			lip=tongue.global_transform
			curl=tongue.ribbon
		source=traces.shadow_source if traces.shadow_on else Vector4.ZERO
		if source.w>0.:shape=traces.proxy
		view=lens.global_transform
		fov=lens.fov
		body=mesh.global_transform
		if bones.size()!=mesh.get_bone_count():bones.resize(mesh.get_bone_count())
		for i in bones.size():bones[i]=mesh.get_bone_pose(i)

var past=Sample.new()
var now=Sample.new()
var active=false
var available=0
var displayed=false
var camera:Camera3D
var tongue
var ribbon:=PackedVector4Array()
var rig:Skeleton3D
var shadow
var proxy:=PackedVector4Array()
var marks:ShaderMaterial
var pivots=PackedVector3Array()
var jitter=Engine.physics_jitter_fix
var fraction=1.

func bind(lens:Camera3D,cat,traces):
	shadow=traces
	proxy.resize(32)
	camera=lens
	rig=cat.rig
	tongue=cat.lap_draw
	if tongue:ribbon.resize(tongue.ribbon.size())
	marks=traces.marks.multi.mesh.material
	pivots=PackedVector3Array([Vector3(0.,.549,.331),Vector3(0.,.535,.0),
		Vector3(0.,.537,-.326),cat.neck,cat.head,cat.ear,
		cat.ear*Vector3(-1.,1.,1.),cat.eye,cat.eye])
	for limb in cat.legs:
		for i in 4:pivots.push_back(limb[i])
	for i in cat.vertebrae.size()-1:pivots.push_back(cat.vertebrae[i])
	pivots.push_back(Vector3(.0,.633,-.639))

func configure(enabled:bool):
	if enabled==active:return
	clear()
	active=enabled and rig and rig.get_bone_count()==pivots.size()
	Engine.physics_jitter_fix=.0 if active else jitter

func clear():
	restore()
	available=0

func sample():
	if not active:return
	var swap=past
	past=now
	now=swap
	now.read_from(camera,rig,shadow,tongue)
	available=mini(2,available+1)
	if available>1:
		if past.body.origin.distance_squared_to(now.body.origin)>.52 or past.view.origin.distance_squared_to(now.view.origin)>2.25:
			available=1

func restore():
	if not displayed:return
	if now.source.w>.0:shadow.place_shadow(now.source,now.shape)
	shadow.runoff.restore()
	displayed=false
	fraction=1.
	rig.transform=Transform3D.IDENTITY
	for i in now.bones.size():rig.set_bone_pose(i,now.bones[i])
	if now.lapping:
		tongue.global_transform=now.lip
		tongue.shade.set_shader_parameter("spine",now.curl)
	camera.global_transform=now.view
	camera.fov=now.fov
	marks.set_shader_parameter("contact_shift",Vector3.ZERO)

func draw(weight:float):
	if not active or available<2:return
	var u=clampf(weight,.0,1.)
	displayed=true
	fraction=u
	if shadow.runoff.pending_water:shadow.runoff.blend(u)
	camera.global_transform=past.view.interpolate_with(now.view,u)
	camera.fov=lerpf(past.fov,now.fov,u)
	var body=past.body.interpolate_with(now.body,u)
	rig.global_transform=body
	marks.set_shader_parameter("contact_shift",body.origin-now.body.origin)
	if now.source.w>.0 and past.source.w>.0:
		for j in 32:proxy[j]=past.shape[j].lerp(now.shape[j],u)
		shadow.place_shadow(past.source.lerp(now.source,u),proxy)
	for j in pivots.size():
		# Interpolate around the physical joint. A straight interpolation
		# of the matrix offsets alone can make a tightly bent tail shrink.
		var a=past.bones[j]
		var b=now.bones[j]
		var pivot=pivots[j]
		var result=a.interpolate_with(b,u)
		result.origin=(a*pivot).lerp(b*pivot,u)-result.basis*pivot
		rig.set_bone_pose(j,result)
	if now.lapping:
		# Keep the root on the jaw through the turn. Blend the swept
		# surfaces for presentation without moving a contact event.
		var p=now.lip
		if past.lapping:
			p=past.lip.interpolate_with(now.lip,u)
			for i in ribbon.size():ribbon[i]=past.curl[i].lerp(now.curl[i],u)
			tongue.shade.set_shader_parameter("spine",ribbon)
		p.origin=body*rig.get_bone_pose(4)*preload("res://scripts/lapping.gd").LIP
		tongue.global_transform=p
