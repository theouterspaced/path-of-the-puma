extends Node3D
## Finite pools of footprints, displaced dust and disturbed water.
## Particles use the same clock as the gait so they freeze for photographs.
const Patch=preload("res://scripts/crowd.gd").Patch
const Y=Vector3.UP
var player
var runoff=preload("res://scripts/runoff.gd").new()
var land
var marks
var dust
var trails=[]
var crossings:Array[Impression]=[]
var cloud=[]
var touched=[]
var state:=RandomNumberGenerator.new()
var quality=1
var light=1.
var weather=0.
var time=0.
var airborne_material:ShaderMaterial
var ink:ShaderMaterial
var last_bevel=Vector4.ZERO
var last_contact=-1.
var audio
var reduced=false
var active=true
var count=0
var passing=false
var splashes=PackedVector4Array()
var wake_visible=false
var small_wakes:=PackedVector4Array()
var rill_visible=false
var soak:=.0
var painted:=Vector4.ZERO
var pads:=PackedFloat32Array([.0,.0,.0,.0])
signal sluice(point,volume)
signal drink
signal step_sound(p,speed,surface,amount)

class Impression:
	var pos:Vector3
	var axes:Basis
	var age:float
	var last:float
	var strength:float
	var water:bool
	var rill:bool
	var side:float
	var shape:float
class Puff:
	var p:Vector3
	var velocity:Vector3
	var age:float
	var lifespan:float
	var size:float
	var seed:float
	var kind:int
	var strength:float

static func pool(parent,mat:Material,label0:String,flat=false):
	var obj=MultiMesh.new()
	obj.transform_format=MultiMesh.TRANSFORM_3D
	obj.use_custom_data=true
	obj.use_colors=true
	var m
	if flat:
		m=PlaneMesh.new()
		m.size=Vector2.ONE
	else:
		m=QuadMesh.new()
		m.size=Vector2.ONE
	m.material=mat
	obj.mesh=m
	return Patch.new(parent,obj,label0,false)

func prepare(p,c):
	player=p
	land=c
	state.seed=9143
	runoff.init(c.falls,c.materials[7])
	runoff.attach(self,c)
	splashes.resize(12)
	small_wakes.resize(8)
	ink=ShaderMaterial.new()
	ink.shader=preload("res://materials/imprints.gdshader")
	ink.set_shader_parameter(&"earth",c.grit)
	airborne_material=ShaderMaterial.new()
	airborne_material.shader=preload("res://materials/particle.gdshader")
	airborne_material.set_shader_parameter("cloud",c.cloud)
	marks=pool(self,ink,"Prints",true)
	dust=pool(self,airborne_material,"Particles",false)
	player.motion.footfall=touch
	player.impact.connect(fall)
	player.leap.connect(spring)
	player.rescue.connect(reset)
func reset():
	runoff.clear()
	player.spray_wet=.0
	player.motion.mat.set_shader_parameter("runoff_count",0)
	pads.fill(.0)
	soak=.0
	if painted!=Vector4.ZERO:
		painted=Vector4.ZERO
		player.motion.mat.set_shader_parameter("wet_feet",painted)
	if rill_visible:
		land.materials[1].set_shader_parameter("rill_count",0)
		rill_visible=false
	cloud.clear()
	trails.clear()
	crossings.clear()
	touched.clear()
	last_contact=-1.
	passing=false
func touch(j,speed):
	touched.append([j,speed,0.])
func spring():
	touched.append([2,6.8,.31])
func fall(impact):
	touched.append([0,maxf(impact,4.7),clampf(impact*.094,.5,1.7)])
func puff(p:Vector3,v:Vector3,span:float,width:float,energy:float,kind:int):
	if cloud.size()>=172:cloud.pop_front()
	var dot0=Puff.new()
	dot0.p=p
	dot0.velocity=v
	dot0.age=.0
	dot0.lifespan=span
	dot0.size=width
	dot0.strength=energy
	dot0.kind=kind
	dot0.seed=state.randf()
	cloud.append(dot0)
func settle_print(pool:Array,mark:Impression,limit:int,radius:float):
	# A second step in the same place displaces the earlier sand.
	# Drawing both depressions there accumulates a bright raised edge.
	if not mark.water:
		var threshold=radius*radius
		for i in range(pool.size()-1,-1,-1):
			var older:Impression=pool[i]
			if older.water or mark.pos.distance_squared_to(older.pos)>threshold:continue
			mark.strength=maxf(mark.strength,older.strength*.92)
			pool.remove_at(i)
	while pool.size()>=limit:pool.pop_front()
	pool.append(mark)
# Only the pads that actually dip beneath the running surface leave a
# short trail of damp prints. The shallow water never triggers swimming.
func skim(leg:int,loc:Vector3)->Vector3:
	var basis=player.coat.global_basis*player.motion.rig.get_bone_pose(12+4*leg).basis
	var result=Vector3.INF
	var best=.0
	var map0=land.gutters
	for mark:Vector3 in [Vector3.ZERO,Vector3(.0,.0,-.028),Vector3(-.035,.001,-.017),Vector3(.035,.001,-.017),Vector3(.0,.001,.019)]:
		var p=loc+basis*mark
		var i:int=map0.find(p,true)
		if i<0 or i>=map0.water_end:continue
		var top:float=map0.level(i,p)
		var depth=top-p.y
		if depth<-.001 or depth>.115:continue
		var weight=.026+depth-mark.length()*.283
		if weight>best:
			result=Vector3(p.x,top,p.z)
			best=weight
	return result

func whole_print(at:Vector3,axes:Basis)->bool:
	for delta:Vector3 in [axes.x*.346,-axes.x*.346,axes.z*.388,-axes.z*.388]:
		var p:=at+delta
		var height:float=land.gutters.stone(p)
		if absf(height-p.y)>.006:return false
	return true

func hit_surface(leg:int,speed:float,force:float):
	var loc=player.coat.global_transform*player.motion.prints[leg]
	var hit=player.paw_cast(loc+Y*.324,loc-Y*.537)
	if not hit:return
	var at=hit.position
	if hit.normal.y<.56:return
	var water=false
	if player.in_water or player.water_level>at.y-.31:
		var nearest=land.river(at)
		if nearest.w<.0 and nearest.y>at.y-.054:
			at.y=nearest.y
			water=true
	var rill=false
	if not water and player.near_channel and not hit.has("step") and not hit.has("mat"):
		var place=skim(leg,loc)
		if place.is_finite():
			at=place
			rill=true
			water=true
			pads[leg]=.732
	var wet=maxf(player.wet_paws,pads[leg])
	var terrain:Color=land.mask_cpu.get_pixel(clampi(roundi(at.x)+land.half,0,land.half*2),clampi(roundi(at.z)+land.half,0,land.half*2))
	var sandy=terrain.b>.33
	var timber=not water and land.timber_at(at)
	var made=hit.has("channel") or timber or hit.has("step") or terrain.g>.52 or at.y>land.height(at.x,at.z)+.167
	var surface="rill" if rill else "wool" if hit.has("mat") else "water" if water else ("timber" if timber else "stone" if made else "sand" if sandy else "grass" if terrain.r<.35 else "earth")
	if time-last_contact>.039 or force>.48:
		step_sound.emit(at,speed,surface,force)
		last_contact=time
	count+=1
	if hit.has("mat"):return
	var dirty=not made and (sandy or terrain.r>.37 or terrain.a>.3)
	var strength=clampf(speed/6.23,.2,1.36)*(1.-player.ctrl*.43)
	if dirty or water or weather>.465 or wet>.02:
		var imp=Impression.new()
		imp.water=water
		imp.rill=rill
		imp.age=.0
		imp.side=1. if leg%2==0 else -1.
		# Preserve the physical tangent plane. The two small channels
		# encode substrate, front or hind paw, and the force of the step.
		if not water:
			var depth=clampf(.221+speed*.071+force*.451-player.ctrl*.128,.091,1.)
			imp.side*=1.+.4*depth
			imp.shape=.005+(.0 if dirty and sandy else (.117 if dirty else .234))+(.046 if leg>=2 else .0)
		imp.strength=.37 if sandy else (.227 if dirty else .132)
		imp.last=19. if sandy else (13. if dirty else 3.76)
		imp.pos=at+Y*(.009 if water else .006)
		var n=hit.normal if not water else Y
		var foot:Transform3D=player.motion.rig.get_bone_pose(12+leg*4)
		var heading:Vector3=player.coat.global_basis*(-foot.basis.z)
		if absf(heading.dot(n))>.923:heading=player.forward()
		var side=heading.cross(n).normalized()
		imp.axes=Basis(side,n,side.cross(n)).scaled(Vector3.ONE*.147)
		if wet>.0 and not water:
			imp.strength=maxf(imp.strength,.433*wet)
			if not dirty:imp.last=4.11
		if rill:
			imp.strength=.657+.267*strength
			imp.last=.491
		elif water:
			imp.strength=.81+.19*strength
			imp.last=.756
		if water or not hit.has("channel") or whole_print(at,imp.axes):
			settle_print(trails,imp,83,.048)
	var backwards=-player.forward()
	if rill:
		for j in 3+int(force*2.):
			var vel=backwards.rotated(Y,state.randf_range(-2.54,2.54))*state.randf_range(.127,.693)
			vel+=Y*state.randf_range(.62,1.534)
			puff(at,vel,vel.y*.19,state.randf_range(.009,.021),strength+.213,1)
	elif water:
		for j in 5+roundi(3.*force):
			var vel=backwards.rotated(Y,state.randf_range(-2.25,2.25))*state.randf_range(.33,2.31)
			vel+=Y*state.randf_range(.86,2.94)
			puff(at,vel,.563,state.randf_range(.018,.057),strength+.31,1)
	elif (dirty or force>.46) and weather<.71 and wet<.37:
		for j in (1+int(force*2.)):
			var vel=backwards.rotated(Y,state.randf_range(-1.68,1.68))*state.randf_range(.24,.624)
			vel+=Y*state.randf_range(.174,.414)
			puff(at+Y*.074,vel,state.randf_range(.43,.93),state.randf_range(.105,.211),strength*(1.-weather),0)
var proxy:=PackedVector4Array()
var shadow_on:=false
var shadow_source:=Vector4.ZERO
var exposure:=1.
const SHADOW_MATS=[1,100,7,19]
func project_point(j:int,rot:Transform3D,p:Vector3,radius:float):
	var q=rot*p
	proxy[j]=Vector4(q.x,q.y,q.z,radius)
func hide_shadow():
	if not shadow_on:return
	for m in SHADOW_MATS:land.materials[m].set_shader_parameter("puma_source",Vector4.ZERO)
	shadow_on=false
func projected_shadow(sun,dt):
	if quality>=0 or not player.visible or not sun or not sun.sun:
		if exposure<1.:
			exposure=1.
			player.motion.mat.set_shader_parameter("exposure",1.)
		hide_shadow()
		return
	var z:Vector3=sun.sun.global_basis.z
	var power=.525*smoothstep(.021,.255,z.y)*(1.-sun.rain*.83)*clampf(sun.daylight+.365*sun.night,.0,1.)
	# A roof, wall or high terrace can block the real sun. Take three
	# samples across the back so a doorway admits a slender patch of light.
	var through=0.
	if power>.01:
		for offset in [-.326,.0,.339]:
			var source=player.coat.global_transform*Vector3(0.,.52,offset)
			if not player.cast(source,source+z*47.):through+=1./3.
	else:through=1.
	var strength=lerpf(exposure,through,1.-exp(-23.*dt)) if dt>0. else through
	if absf(strength-through)<.006:strength=through
	if exposure!=strength:
		exposure=strength
		player.motion.mat.set_shader_parameter("exposure",1.-(1.-exposure)*power*.59)
	power*=exposure
	if power<.009:
		hide_shadow()
		return
	var x=z.cross(Y if absf(z.y)<.97 else Vector3.RIGHT).normalized()
	var light=Basis(x,z.cross(x),z).transposed()
	var rot=Transform3D(light*player.coat.global_basis,Vector3.ZERO)
	var p=player.coat.global_position
	var pose=player.motion
	var skin:Skeleton3D=pose.rig
	if proxy.size()!=32:proxy.resize(32)
	project_point(0,rot,skin.get_bone_pose(0)*Vector3(0.,.527,.344),.168)
	project_point(1,rot,skin.get_bone_pose(2)*Vector3(0.,.505,-.305),.183)
	project_point(2,rot,skin.get_bone_pose(3)*Vector3(0.,.653,-.493),.127)
	project_point(3,rot,skin.get_bone_pose(4)*Vector3(0.,.723,-.654),.121)
	project_point(4,rot,skin.get_bone_pose(4)*Vector3(0.,.658,-.778),.066)
	for i in 4:
		var start=5+i*5
		var limb=pose.legs[i]
		var upper=9+i*4
		project_point(start,rot,skin.get_bone_pose(upper)*limb[0],.119 if i<2 else .127)
		project_point(start+1,rot,skin.get_bone_pose(upper+1)*limb[1],.061 if i<2 else .082)
		project_point(start+2,rot,skin.get_bone_pose(upper+2)*limb[2],.043)
		project_point(start+3,rot,skin.get_bone_pose(upper+3)*limb[3],.046)
		project_point(start+4,rot,skin.get_bone_pose(upper+3)*(limb[3]+Vector3(.0,-.018,-.067)),.047)
	for i in 7:
		var b=mini(11,2*i)
		project_point(25+i,rot,skin.get_bone_pose(25+mini(10,b))*pose.vertebrae[b],.044 if i<2 else .032)
	shadow_source=Vector4(p.x,p.y,p.z,power)
	for m in SHADOW_MATS:land.materials[m].set_shader_parameter("puma_light",light)
	place_shadow(shadow_source,proxy)
	shadow_on=true
func place_shadow(source:Vector4,shape:PackedVector4Array):
	for m in SHADOW_MATS:
		var mat:ShaderMaterial=land.materials[m]
		mat.set_shader_parameter("puma_source",source)
		mat.set_shader_parameter("puma_shape",shape)

func contact(center:Vector3,width:float,length0:float,opacity:float,falloff:float,focus:Vector3):
	# Trace a local surface for each joint. This also handles the lip at
	# the foot of a doorway and the still feet during a posed photograph.
	var hit=player.paw_cast(center+Y*.105,center-Y*(falloff+.093),true)
	if not hit or hit.normal.y<.58:return
	var strength=opacity*(1.-smoothstep(.026,falloff,center.y-hit.position.y))
	if strength<.02:return
	var n:Vector3=hit.normal
	var s=focus.cross(n).normalized()
	marks.put(hit.position+Y*.013,Basis(s*width,n,s.cross(n)*length0),.0,strength,1.,1.)
func contact_shadow():
	if player.in_water or player.air>.32:return
	var f=player.forward()
	var body=player.coat.global_transform
	var pose=player.motion
	var skin:Skeleton3D=pose.rig
	var base=body*(skin.get_bone_pose(0)*Vector3(.0,.389,.313))
	var front=body*(skin.get_bone_pose(2)*Vector3(.0,.348,-.294))
	contact(base,.87,1.03,.467,.863,f)
	contact(front,.953,1.12,.457,.843,f)
	for j in 4:
		var foot=body*(skin.get_bone_pose(12+4*j)*(pose.legs[j][3]+Vector3(0.,-.038,-.029)))
		contact(foot,.271,.372,.521,.183,f)
	var last=body*(skin.get_bone_pose(25)*pose.vertebrae[0])
	for j in [3,6,9,11]:
		var pt=body*(skin.get_bone_pose(25+mini(10,j))*pose.vertebrae[j])
		var delta=pt-last
		if absf(delta.x)+absf(delta.z)>.011:
			contact((last+pt)*.5,.226,delta.length()*1.8+.084,.433,.275,delta.normalized())
		last=pt
var last_hall:=Vector2i(-2,-2)
var last_mode:=999
func hall_light():
	var room=land.halls.closest(player.global_position)
	if room!=last_hall:
		last_hall=room
		land.halls.light(player.motion.mat,room)
	if quality!=last_mode:
		last_mode=quality
		player.motion.mat.set_shader_parameter(&"direct_aperture",quality<0)

func match_pose(sun,dt=0.):
	if not marks:return
	if sun and dt==.0:
		for sheet in runoff.sheets:
			if sheet.visible:sheet.spray.set_shader_parameter("light",sun.daylight)
	hall_light()
	projected_shadow(sun,dt)
	if sun:
		var source:Vector3=sun.sun_direction
		var t=Vector4(source.x,source.y,source.z,sun.daylight*(1.-.746*sun.rain))
		if t!=last_bevel:
			last_bevel=t
			ink.set_shader_parameter("bevel",t)
	paint()
func crossing(at:Vector3,direction:Vector3,scale_m:float,camelid:bool,side:float):
	if not active or not visible:return
	# A passing sandal or one of the two-toed pads can stir the same
	# shallow film. Avoid marking a crossing slab or a deck above it.
	if land.gutters.near(at):
		var i:int=land.gutters.find(at,true)
		if i>=0:
			if i<land.gutters.water_end:
				var top:float=land.gutters.level(i,at)
				if at.y<top+.005 and at.y>top-.102:
					var ring=Impression.new()
					ring.pos=Vector3(at.x,top,at.z)
					ring.water=true
					ring.rill=true
					ring.last=.477
					ring.strength=clampf((.57 if camelid else .671)*scale_m,.387,.793)
					settle_print(trails,ring,83,.048)
			return
	var x=roundi(at.x)+land.half
	var z=roundi(at.z)+land.half
	if x<0 or z<0 or x>land.half*2 or z>land.half*2:return
	var surface:Color=land.mask_cpu.get_pixel(x,z)
	var sand=surface.b>.39
	if surface.g>.269 or (not sand and surface.r<.62):return
	# Reject marks on raised paving, on bridges or in channels. Seat
	# them on the same collision surface as a paw, even on a grade.
	var hit:Dictionary=player.cast(at+Y*.236,at-Y*.369)
	if not hit or absf(hit.position.y-at.y)>.114 or hit.normal.y<.885:return
	if absf(hit.position.y-land.height(at.x,at.z))>.087:return
	var flow=land.river(at)
	if flow.w<.09 and flow.y>hit.position.y-.09:return
	var forward=direction.slide(hit.normal).normalized()
	if forward.length_squared()<.98:return
	var right=forward.cross(hit.normal)
	var item=Impression.new()
	item.age=.0
	item.pos=hit.position+Y*.0056
	item.shape=4. if camelid else 3.
	item.side=side
	item.last=(12.45 if sand else 8.37)*(1.-.48*weather)
	item.strength=(.249 if sand else .196)*(1.-.093*weather)*(1.229 if camelid else 1.)
	var width=.119 if camelid else .147
	var length=.169 if camelid else .341
	item.axes=Basis(right*(scale_m*width),hit.normal,-forward*(scale_m*length))
	var limit=72 if quality==0 else (148 if quality==1 else 214)
	settle_print(crossings,item,limit,.063)

func paint():
	contact_shadow()
	var ripples=0
	var rings=0
	for i in range(trails.size()-1,-1,-1):
		var item:Impression=trails[i]
		var t=item.age/item.last
		if t>=1.:
			trails.remove_at(i)
			continue
		if item.rill:
			if rings<small_wakes.size():
				small_wakes[rings]=Vector4(item.pos.x,item.pos.z,t,item.strength)
				rings+=1
		elif item.water:
			if ripples<splashes.size():
				splashes[ripples]=Vector4(item.pos.x,item.pos.z,t,item.strength)
				ripples+=1
		else:
			marks.put(item.pos,item.axes,t,item.strength,item.shape,item.side)
	for i in range(crossings.size()-1,-1,-1):
		var step:Impression=crossings[i]
		var age=step.age/step.last
		var dist=step.pos.distance_squared_to(player.position)
		if age>=1. or dist>1936.:
			crossings.remove_at(i)
		elif dist<625.:
			var alpha=step.strength*(1.-smoothstep(256.,625.,dist))
			marks.put(step.pos,step.axes,age,alpha,step.shape,step.side)
	marks.emit_all()
	if rings>0 or rill_visible:
		var paving=land.materials[1]
		paving.set_shader_parameter("rill_count",rings)
		if rings>0:paving.set_shader_parameter("rill_steps",small_wakes)
		rill_visible=rings>0
	if player.in_water or ripples or wake_visible:
		var water=land.materials[7]
		wake_visible=player.in_water or ripples>0
		var p=player.global_position
		var dir=player.forward()
		var immersed=clampf((player.water_level-p.y)*2.84,.0,1.) if player.in_water else .0
		water.set_shader_parameter("splash_count",ripples)
		water.set_shader_parameter("paws",splashes)
		water.set_shader_parameter("chest",Vector4(p.x,p.y,p.z,immersed))
		water.set_shader_parameter("stroke",Vector3(dir.x,dir.z,clampf(player.real_speed/4.523,.0,1.)))
func spread():
	for i in range(cloud.size()-1,-1,-1):
		var particle:Puff=cloud[i]
		var t=particle.age/particle.lifespan
		if t>=1.:
			cloud.remove_at(i)
			continue
		var loc=particle.p+particle.velocity*particle.age
		var scale0=particle.size
		var basis0=Basis.IDENTITY
		if particle.kind==1:
			loc.y-=4.905*particle.age*particle.age
			scale0*=.709-t*.274
			var v=particle.velocity-Y*9.81*particle.age
			if v.length()>.01:
				basis0=Basis(Quaternion(Y,v.normalized()))*Basis.from_scale(Vector3(scale0,.0041*v.length(),scale0))
			else:basis0=Basis.from_scale(Vector3.ONE*scale0)
		else:basis0=Basis.from_scale(Vector3.ONE*scale0*(1.+t*2.33))
		dust.put(loc,basis0,t,particle.strength,particle.kind,particle.seed)
func spray():
	# Emit on the travelling wave of each turn. Speeds at the tips of
	# the ears are greater than near the shoulders.
	var animal=player.motion
	var scale0=animal.shake_wave
	if scale0<.091 or reduced:return
	var side=1. if animal.shake_turn>.0 else -1.
	var body=player.coat.global_transform
	var frames=animal.rig
	for j in range(1+roundi(5.*scale0)):
		var along=state.randf_range(-.694,.399)
		var bone=4 if along<-.536 else 2 if along<-.187 else 1 if along<.182 else 0
		var lateral=side if state.randf()>.35 else -side
		var radius=.116 if bone==4 else .164
		var angle=state.randf_range(-.41,1.78)
		var off=Vector3(lateral*radius*cos(angle),(.687 if bone==4 else .52)+radius*sin(angle),along)
		var source=body*(frames.get_bone_pose(bone)*off)
		var speed=state.randf_range(1.13,3.41)*(.8+.2*scale0)
		var v=body.basis*Vector3(speed*lateral,state.randf_range(-.54,2.59),state.randf_range(-.76,.749))
		puff(source,v,state.randf_range(.213,.497),state.randf_range(.008,.028),state.randf_range(.63,1.69)*scale0,1)

func advance(dt:float,sun):
	time+=dt
	light=sun.daylight
	weather=sun.rain
	airborne_material.set_shader_parameter("light",light)
	airborne_material.set_shader_parameter("game_time",time)
	for leg in 4:
		if pads[leg]>.0:pads[leg]=maxf(.0,pads[leg]-dt*(.216+.024*player.real_speed))
	for item in trails:item.age+=dt
	for step in crossings:step.age+=dt
	for part in cloud:part.age+=dt
	if dt>.0:runoff.step(player,self,dt)
	var lap=player.motion.lap_draw
	if lap and lap.visible:
		lap.shade.set_shader_parameter("light",light)
		if lap.touch and dt>.0:
			var ring=Impression.new()
			ring.water=true
			ring.age=.0
			ring.pos=lap.contact
			ring.last=.623
			ring.strength=-.559
			settle_print(trails,ring,83,.0)
			if active:drink.emit()
	if active:
		if player.motion.shake>=.0:spray()
		for data in touched:hit_surface(data[0],data[1],data[2])
	touched.clear()
	# A standing paw can remain in the stream even without a new step.
	soak-=dt
	if soak<=.0 and player.near_channel and player.is_on_floor() and player.real_speed<.35:
		soak=.128
		for leg in 4:
			var at=player.coat.global_transform*player.motion.prints[leg]
			if skim(leg,at).is_finite():pads[leg]=.732
	var fresh=Vector4(pads[0],pads[1],pads[2],pads[3])
	if fresh!=painted:
		player.motion.mat.set_shader_parameter("wet_feet",fresh)
		painted=fresh
	match_pose(sun,dt)
	if not reduced:spread()
	dust.emit_all()
