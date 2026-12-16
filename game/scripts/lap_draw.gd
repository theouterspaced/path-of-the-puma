extends MeshInstance3D
## The tongue emerges along the opening in the jaw, then curls its
## dorsal surface down to the water. The last rings turn back towards
## the chin. The same shape drives the point of contact and its wake.
const Y=Vector3.UP
const SIDES=16
var ribbon:=PackedVector4Array()
var shade:ShaderMaterial
var contact:=Vector3.ZERO
var touch:=false
var reached:=false
var actual:=false
var extension:=.0
var bridge:=.0
var lowest:=.0
var span:=.0

func prepare():
	name="Lap"
	visible=false
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ribbon.resize(42)
	var positions:=PackedVector3Array()
	var faces:=PackedInt32Array()
	for k in 42:
		for j in SIDES:
			var a=j*TAU/SIDES
			positions.append(Vector3(cos(a),sin(a),k))
			if k==23 or k==41:continue
			var x=k*SIDES+j
			var z=k*SIDES+(j+1)%SIDES
			faces.append_array(PackedInt32Array([x,z,x+SIDES,z,z+SIDES,x+SIDES]))
	var a=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=positions
	a[Mesh.ARRAY_INDEX]=faces
	var strips=ArrayMesh.new()
	strips.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	shade=ShaderMaterial.new()
	shade.shader=preload("res://materials/sip.gdshader")
	shade.set_shader_parameter("spine",ribbon)
	strips.surface_set_material(0,shade)
	mesh=strips
	custom_aabb=AABB(Vector3(-.13,-.23,-.14),Vector3(.26,.44,.35))

func knot(i:int,p:Vector3,width:float):
	ribbon[i]=Vector4(p.x,p.y,p.z,width)

func clear():
	actual=false
	visible=false
	touch=false
	reached=false
	extension=.0
	bridge=.0

func draw_sip(actor,lap,dt:float):
	touch=false
	var catching=not lap.ready and actual and extension>.0
	if not catching and (not lap.ready or lap.amount<.968 or lap.phase<.121 or lap.phase>.942):
		clear()
		return
	var t:float=lap.phase
	var transform0:Transform3D=actor.coat.global_transform
	var skull:Transform3D=transform0*actor.motion.rig.get_bone_pose(4)
	var lip:Vector3=skull*lap.LIP
	var forward=-skull.basis.z.slide(Y).normalized()
	var frame=Transform3D(Basis(forward.cross(Y),Y,-forward),lip)
	var where=lip+forward*.018
	var skin=actor.cat.water_skin
	var level:float=lip.y-span if catching else skin.sample(where,lap.time)
	var h=lip.y-level
	span=h
	if h<.036 or h>.107:
		clear()
		return
	global_transform=frame
	var to_frame=frame.affine_inverse()*skull
	# The shaft first slides out between the canines. Its smooth
	# end bends backwards as it completes the reach.
	# On a sudden start, draw back over the first part of the head
	# lift. Stay relative to the jaw even during a jump or a hard turn.
	if catching:extension=move_toward(extension,.0,dt*11.771)
	else:extension=smoothstep(.121,.447,t)*(1.-smoothstep(.498,.823,t))
	var root=to_frame*Vector3(.0,.581,-.753)
	var inside=to_frame*Vector3(.0,.581,-.781)
	var lip_edge=to_frame*Vector3(.0,.582,-.806)
	var arc=Vector3(.0,.0177-h,-.018)
	var swing=Vector3(.0,arc.y,-.031)
	var a=lip_edge-(to_frame.basis.z+Y*.034)*.017
	var b=swing+Y*minf(h*.22,.019)
	var slide=smoothstep(.0,.617,extension)
	var initial=inside.lerp(lip_edge,slide)
	for i in 7:
		var w=float(i)/6.
		var loc=root.lerp(initial,w)
		var radius=lerpf(.021,.0181,w)*smoothstep(-.03,.25,w)
		knot(i,loc,radius)
	for i in range(7,14):
		var w=float(i-6)/7.
		var p=lip_edge.bezier_interpolate(a,b,swing,w)
		var q=initial+Vector3(.0,-.0032,-.0024)*w
		knot(i,q.lerp(p,extension),lerpf(.0181,.0166,w))
	for i in range(14,24):
		var u=(i-13)*PI/12.
		var loc=arc+Vector3(.0,-sin(u),-cos(u))*.013
		var taper=sqrt(1.-pow(smoothstep(19.,23.,float(i)),2.))
		var q=initial+Vector3(.0,-.0032,-.0024)+Vector3(.0,-sin(u),1.-cos(u))*.0021
		knot(i,q.lerp(loc,extension),lerpf(.0166,.0157,(i-14)*.111)*taper)
	contact=Vector3(where.x,level,where.z)
	lowest=h+ribbon[19].y-ribbon[19].w*.314
	if not catching and extension>.991 and not reached:
		touch=true
		reached=true
	column(t,h)
	shade.set_shader_parameter("spine",ribbon)
	actual=true
	visible=true

func column(t:float,h:float):
	# The meniscus follows the rising tip and thins from the middle.
	# At the pinch the upper part disappears between the lips while
	# the remaining water falls back under gravity.
	var p=ribbon[19]
	var top=Vector3(p.x,p.y,p.z)
	var base=Vector3(.0,-h,-.018)
	bridge=maxf(.0,top.y-base.y)
	var amount=smoothstep(.44,.537,t)*(1.-smoothstep(.814,.918,t))
	var split=smoothstep(.622,.764,t)
	var fall=maxf(.0,t-.704)/2.59
	var target=top.lerp(base,split*.38)-Y*(4.905*fall*fall)
	if target.y<base.y:target.y=base.y
	for i in range(24,42):
		var u=float(i-24)/17.
		var loc=(base-Y*.004).lerp(target,u)
		var neck=.0051*pow(maxf(.0,1.-u*3.16),2.)
		neck+=.00278*pow(maxf(.0,u*3.16-2.16),2.)
		var radius=.00512+neck-.00261*smoothstep(.012,.047,bridge)
		radius*=1.-smoothstep(.094,.397,u)*smoothstep(.314,.922,u)*split
		radius*=1.-smoothstep(.57,1.,u)*split*split
		knot(i,loc,radius*amount)
