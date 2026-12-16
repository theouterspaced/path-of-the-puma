extends MeshInstance3D
## A short sequence of rim samples. Each ring in the mesh is water that
## struck the coat at a different time. It keeps its launch direction
## as the cat walks away, breaking into smaller streamlets as it falls.
const STEPS=31
const EDGES=88
const Y=Vector3.UP
var rows=PackedVector4Array()
var spray:ShaderMaterial
var cursor:=0
var touched:=-1
var remaining:=0
var frame:=.0
var normal:=Vector3.UP
var along:=Vector3.FORWARD
var slide:=Vector3.ZERO
var flow:=.0
var lip:=Vector3.ZERO
var time:=.0

func build(noise,uid:int):
	name="Cascade"+str(uid)
	visible=false
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rows.resize(STEPS*4)
	var verts=PackedVector3Array()
	var faces=PackedInt32Array()
	for k in STEPS:
		for j in EDGES+1:
			verts.append(Vector3(float(j)/EDGES*TAU,k,.0))
			if k==STEPS-1 or j==EDGES:continue
			var a=(EDGES+1)*k+j
			var b=a+EDGES+1
			faces.append_array(PackedInt32Array([a,a+1,b,a+1,b+1,b]))
	var data=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=verts
	data[Mesh.ARRAY_INDEX]=faces
	var curtain=ArrayMesh.new()
	curtain.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	spray=ShaderMaterial.new()
	spray.shader=preload("res://materials/cascade.gdshader")
	spray.set_shader_parameter("cloud",noise)
	spray.render_priority=3
	curtain.surface_set_material(0,spray)
	mesh=curtain
	custom_aabb=AABB(Vector3(-2.72,-.53,-2.72),Vector3(5.44,4.3,5.44))

func reset():
	touched=-1
	visible=false
	remaining=0
	flow=.0

func write_row(idx:int,center:Vector3,r:float,speed:float,amount:float):
	rows[4*idx]=Vector4(center.x,center.y,center.z,r)
	rows[4*idx+1]=Vector4(normal.x,normal.y,normal.z,amount)
	rows[4*idx+2]=Vector4(along.x,along.y,along.z,speed)
	rows[4*idx+3]=Vector4(slide.x,slide.y,slide.z,time)

func next(step:float,light:float):
	cursor=(cursor+STEPS-1)%STEPS
	frame=step
	time+=step
	spray.set_shader_parameter("light",light)

func transfer():
	spray.set_shader_parameter("rows",rows)
	spray.set_shader_parameter("dt",frame)
	spray.set_shader_parameter("start",cursor)
	visible=true

func break_at(id:int,contact,player,step:float,light:float):
	var fresh=id!=touched or remaining<STEPS-3
	touched=id
	remaining=STEPS
	next(step,light)
	var n:Vector3=contact.tip
	var m=player.coat.global_basis
	var site:Vector3=contact.center
	var first=contact.first
	# Avoid jumpy normals where a shoulder meets the spine. Preserve
	# the momentum along the tangent plane at the instant of impact.
	site=site.lerp(first.point,.192)
	var alpha=1. if fresh else 1.-exp(-32.*step)
	normal=n if fresh else normal.slerp(n,alpha).normalized()
	var axis=m.z.slide(normal)
	if axis.length_squared()<.022:axis=m.x.slide(normal)
	axis=axis.normalized()
	if not fresh and along.dot(axis)<.0:axis=-axis
	along=axis
	var speed:float=clampf(-normal.dot(contact.axis)*contact.speed,.28,5.)
	var tangent:Vector3=(contact.axis*contact.speed).slide(normal)
	var drift=tangent*.593+player.velocity.limit_length(6.)*.24
	slide=slide.lerp(drift,alpha)
	flow=lerpf(flow,contact.amount,alpha)
	var reach=first.point.distance_to(first.center)
	var radius=clampf(maxf(reach,contact.stream.radius*.582)*sqrt(flow),.012,.12)
	global_position=contact.stream.bottom
	lip=site-global_position+normal*.0081
	if fresh:
		for i in STEPS:write_row(i,lip,radius,speed,.0)
	write_row(cursor,lip,radius,speed,flow)
	transfer()

func fade(step:float,light:float):
	if touched<0:return
	remaining-=1
	if remaining<=0:
		reset()
		return
	next(step,light)
	write_row(cursor,lip,.01,.32,.0)
	transfer()
