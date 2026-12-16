extends Node3D
## Local weather, smoke trails and light from active hearths.
const Tracks=preload("res://scripts/traces.gd")
const Y=Vector3.UP
var terrain
var player
var time:=0.
var rainfield:MultiMeshInstance3D
var rainmat:ShaderMaterial
var firemat:ShaderMaterial
var heat
var fires:Dictionary={}
var runoff
var spouts:Array[Vector3]=[]
var lights=[]
var bounce:Array[OmniLight3D]=[]
var gains:Array[float]=[]
var nearby=[]
var quality=1
var refresh=0.
var shelter_seconds=0.
var wetness=0.
var indoor=0.
var outdoors=1.
var last_camera=Vector3(0.,2000.,0.)
var river:Vector4
var river_pos:Vector3
var distance_river=INF
var hearth_pos:Vector3
var distance_hearth=INF
var hearth_gain=1.
var reduced=false
const COVER=110.
const MAXIMUM=5350
const LIGHTS=5
class Fire:
	var point:Vector3
	var exposed:bool
	var kept=false
	var seats:=0
	var mouth:=Vector3.ZERO
	var outward:=Vector3.ZERO
	var vents:=PackedVector3Array()
	var potted:=false
	var pot:=Vector3.ZERO
	var scale:=1.
	var size:float
	var seed:float
	var near:float
	func _init(row,r):
		point=Vector3(row[1],row[2],row[3])
		exposed=bool(row[4])
		kept=row[0]=="nina"
		size=row[5]
		if row.size()>=10 and row[9]>.0:
			potted=true
			pot=Vector3(row[6],row[7],row[8])
			scale=row[9]
		if row.size()==13 and row[10]>=1 and row[10]<=3:
			seats=int(row[10])
			var along=Vector3(row[11],.0,row[12])
			outward=along.cross(Vector3.UP)
			var depth=[.303,.304,.407][seats-1]
			mouth=point+(outward*(depth-.043)-Vector3.UP*.164)*size
			# Same sockets as the fired clay model. Steam comes
			# from the vessel, flame from the unoccupied sockets.
			var holes=[[Vector2.ZERO],[Vector2(-.204,.0),Vector2(.215,.0)],
				[Vector2(.0,-.124),Vector2(-.344,.106),Vector2(.344,.106)]][seats-1]
			for j in range(int(potted),seats):
				var v=holes[j]
				vents.append(point+(v.x*along+v.y*outward)*size)
		seed=r.randf()

func prepare(p,c):
	terrain=c
	player=p
	var r=RandomNumberGenerator.new()
	r.seed=1472
	rainmat=ShaderMaterial.new()
	rainmat.shader=preload("res://materials/rain.gdshader")
	rainmat.set_shader_parameter("ground",c.height_tex)
	var sheet=MultiMesh.new()
	sheet.transform_format=MultiMesh.TRANSFORM_3D
	sheet.use_custom_data=true
	var mesh=QuadMesh.new()
	mesh.size=Vector2.ONE
	mesh.material=rainmat
	sheet.mesh=mesh
	sheet.instance_count=MAXIMUM
	for k in MAXIMUM:
		sheet.set_instance_transform(k,Transform3D.IDENTITY)
		sheet.set_instance_custom_data(k,Color(r.randf(),r.randf(),r.randf(),r.randf()))
	sheet.custom_aabb=AABB(Vector3.ONE*(-18.),Vector3.ONE*36.)
	rainfield=MultiMeshInstance3D.new()
	rainfield.name="Shower"
	rainfield.multimesh=sheet
	rainfield.visible=false
	rainfield.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(rainfield)
	firemat=ShaderMaterial.new()
	firemat.shader=preload("res://materials/particle.gdshader")
	firemat.set_shader_parameter("cloud",c.cloud)
	heat=Tracks.pool(self,firemat,"Hearths",false)
	for i in LIGHTS:
		var torch_light=OmniLight3D.new()
		torch_light.visible=false
		torch_light.light_color=Color("ff933e")
		torch_light.omni_range=5.39
		torch_light.omni_attenuation=1.82
		torch_light.light_specular=.36
		torch_light.light_size=.143
		torch_light.shadow_enabled=false
		lights.append(torch_light)
		add_child(torch_light)
	for row in c.records.effects:
		if row[0]=="lightwell":
			var lamp=OmniLight3D.new()
			lamp.visible=false
			lamp.light_color=Color("ffdfae")
			lamp.omni_range=row[4]
			lamp.omni_attenuation=1.574
			lamp.light_size=1.73
			lamp.light_specular=.481
			lamp.shadow_enabled=false
			lamp.position=Vector3(row[1],row[2],row[3])
			add_child(lamp)
			bounce.append(lamp)
			gains.append(row[5])
		if row[0]=="spout":spouts.append(Vector3(row[1],row[2],row[3]))
		if row[0]!="hearth" and row[0]!="nina":continue
		var item=Fire.new(row,r)
		var around=Vector2i(floori(row[1]/COVER),floori(row[3]/COVER))
		if not fires.has(around):fires[around]=[]
		fires[around].append(item)
func set_quality(q):
	quality=q
func reset():
	refresh=.0
	shelter_seconds=.0
	last_camera=Vector3(0.,2000.,0.)
func scan(eye):
	nearby.clear()
	var x=floori(eye.x/COVER)
	var z=floori(eye.z/COVER)
	var range0=[47.,83.,104.][quality]
	for j in range(x-1,x+2):
		for k in range(z-1,z+2):
			var idx=Vector2i(j,k)
			if not fires.has(idx):continue
			for fire:Fire in fires[idx]:
				fire.near=eye.distance_to(fire.point)
				if fire.near<(range0 if fire.exposed else 32.):nearby.append(fire)
	nearby.sort_custom(func(a,b):return a.near<b.near)
func weather(dt,eye:Vector3,sun,resetting:bool):
	# Suppress camera particles under a roof, while keeping exterior light
	# and audible rainfall. The world footprint remains dry indoors.
	shelter_seconds-=dt
	if shelter_seconds<=0. or resetting:
		shelter_seconds=.113
		var ctr=player.global_position+Y*.671
		var sky=player.cast(ctr,ctr+Y*23.)
		indoor=1. if sky else .0
		if sun.rain>.018:
			var hit=player.cast(eye,eye+Y*20.)
			outdoors=.0 if hit else 1.
		else:outdoors=1.
		river=terrain.river(ctr)
		river_pos=Vector3(river.x,river.y,river.z)
		distance_river=sqrt(pow(maxf(.0,river.w),2.)+pow(ctr.y-river.y,2.))
		for spout in spouts:
			var distance=ctr.distance_to(spout)*1.43
			if distance<distance_river:
				distance_river=distance
				river_pos=spout
		distance_hearth=INF
		hearth_gain=1.
		for item:Fire in nearby:
			var d=ctr.distance_to(item.point)
			if d<distance_hearth:
				# A faint fire may carry through a wall, though a slightly
				# more distant, unobstructed hearth can be louder.
				var behind=d<14. and d>1.17 and not player.cast(ctr,item.point+Y*.324).is_empty()
				var cost=d+5.4 if behind else d
				if cost<distance_hearth:
					distance_hearth=cost
					hearth_gain=.325 if behind else 1.
					hearth_pos=item.point
	wetness=lerpf(wetness,outdoors,1. if resetting else 1.-exp(-dt*13.))
	if sun.rain>.014 and wetness>.017:
		var scale0=[.35,.713,1.][quality]
		if reduced:scale0*=.4
		rainfield.visible=true
		rainfield.position=eye
		rainfield.multimesh.visible_instance_count=clampi(int(MAXIMUM*scale0*(.145+.855*sun.rain)),1,MAXIMUM)
		rainmat.set_shader_parameter("day",sun.daylight)
		rainmat.set_shader_parameter("cloudburst",wetness*(.34+.66*sun.rain))
		rainmat.set_shader_parameter("game_time",time)
	else:rainfield.visible=false

func droplets(eye:Vector3):
	if reduced:return
	for outlet in spouts:
		var d=eye.distance_to(outlet)
		if d>13.:continue
		var intensity=1.-smoothstep(7.,13.,d)
		if runoff:
			intensity*=runoff.reach(outlet)
			if intensity<.011:continue
		var n=28 if quality<=0 else 51
		for j in n:
			var seed=fposmod(43.213*j,1.)
			var v=1.131+.927*seed
			var fraction=fposmod(time*4.905/v+float(j)*.839,1.)
			var duration=fraction*v/4.905
			var azimuth=fposmod(j*2.3999632,TAU)
			var axis=Vector3(sin(azimuth),0.,cos(azimuth))
			var speed=axis*(.25+.497*fposmod(9.13*j,1.))
			var origin=outlet-Y*.091+axis*.042
			var pos=origin+speed*duration+Y*(duration*(v-4.905*duration))
			var velocity=speed+Y*(v-9.81*duration)
			var w=.006+.015*fposmod(j*.618034,1.)
			var b=Basis(Quaternion(Y,velocity.normalized()))*Basis.from_scale(Vector3(w,velocity.length()*.005,w))
			heat.put(pos,b,fraction,intensity*1.51,1.,seed)
func hearths(eye:Vector3,sun):
	droplets(eye)
	var lit=0
	var allowed=[1,3,5][quality]
	var depth=1.-sun.daylight
	for item:Fire in nearby:
		var p=item.point
		var seed=item.seed
		var delay=seed*488.+time
		var h=item.size
		var flicker=.87+.095*sin(9.73*delay)+.064*sin(7.82*delay+.662)+.054*sin(16.41*delay+.259)
		if reduced:flicker=.904
		var fire=.981-(sun.rain*(.551 if item.kept else .96) if item.exposed else .0)
		var d=eye.distance_to(p)
		if lit<allowed and d<=26. and fire>.065:
			var light=lights[lit]
			light.visible=true
			light.position=item.pot+Y*.141*item.scale if item.potted else p+Y*.363
			light.light_energy=(.733+.601*depth)*(.611 if item.potted else 1.)*h*flicker*fire*smoothstep(26.,15.,d)
			light.omni_range=5.39
			light.omni_attenuation=1.82
			if item.seats:
				light.position=item.mouth+(.101*item.outward+.028*Y)*h
				light.omni_range=2.61
				light.omni_attenuation=1.22
				light.light_energy=(.152+.123*depth)*h*flicker*smoothstep(23.,13.,d)
			lit+=1
		if fire>.052:
			if item.seats:
				var throat=Vector3(.18,.132*flicker,1.)*h
				heat.put(item.mouth,Basis.IDENTITY.scaled(throat),.0,.872,4.,seed)
				for j in item.vents.size():
					var plume=Vector3(.165,(.21+.041*sin(6.43*delay+.56*j))*flicker,1.)*h
					heat.put(item.vents[j]+Y*.054*h,Basis.IDENTITY.scaled(plume),.0,.917,4.,seed+.153*j)
			elif item.potted:
				# The base sits over the coals. Three shallow tongues of
				# flame lick the outside of the wall, below the widest part.
				var turns=6 if quality>0 and d<12. else 4
				for j in turns:
					var a=TAU*(seed+float(j)/turns)+.078*sin(delay+j)
					var foot=item.pot+Vector3(sin(a)*.219,.051,cos(a)*.219)*item.scale
					var flare=Vector3(.183,(.322+.087*sin(delay*4.+j))*flicker,1.)*item.scale
					heat.put(foot,Basis.IDENTITY.scaled(flare),.0,fire,4.,seed+.27*j)
			else:
				var scale0=Vector3(.73,.61*flicker,1.)*h
				heat.put(p+Y*.168*h,Basis.IDENTITY.scaled(scale0),0.,fire,4.,seed)
				if d<11. and quality>0:
					for j in 4:
						var a=delay*.28+float(j)*1.54
						var drift=Vector3(sin(a),0.,cos(a))*.091*h
						scale0=Vector3(.288,.384*flicker,1.)*h
						heat.put(p+Y*.11*h+drift,Basis.IDENTITY.scaled(scale0),0.,fire,4.,seed+.31*j)
			if not item.seats and d<14. and not reduced and quality>0:
				for j in 3:
					var frac=fposmod(delay*.873+float(j)*.67,1.)
					var loc=p+Vector3(.098*sin(delay*1.37+j)+.184*frac,.089+frac*.946,.13*cos(delay+j))
					if item.potted:
						var spin=seed*TAU+float(j)*2.137+.442*sin(delay*.8)
						var span=.274+.111*frac
						loc=item.pot+Vector3(sin(spin)*span,.014+.675*frac,cos(spin)*span)*item.scale
					heat.put(loc,Basis.IDENTITY.scaled(Vector3(.012,.022,1.)),frac,.816*fire,2.,seed)
			if item.potted and d<18.:
				var mist=3 if reduced or quality==0 or d>=8. else 6
				for j in mist:
					var a=fposmod(delay*.511+float(j)/mist,1.)
					var wave=seed*TAU+float(j)*2.148+2.4*a
					var q=item.scale*(.092+.194*a)
					var pos=item.pot+Vector3(.053*sin(wave)+.114*a*a*sun.wind,.318+.486*a,.057*cos(wave))*item.scale
					var density=smoothstep(18.,12.,d)*(.472 if reduced else 1.)*fire
					heat.put(pos,Basis.IDENTITY.scaled(Vector3(q,q*1.74,1.)),a,density,5.,seed+float(j)*.173)
		var far=item.exposed
		if reduced and d>32.:continue
		var turns=6 if far and quality>=1 else 4
		if d>43.:turns=4
		for j in turns:
			var age=fposmod(delay*(.189 if far else .341)+float(j)/turns,1.)
			var t=age*(6.44 if far else 2.418)
			var pos=p+Y*t+Vector3((.122*sin(delay*1.17-t)+.247*age*sun.wind)*t,.0,.16*cos(delay*.75-t)*t)
			var dimension=(.378+t*.467)*h
			if item.seats:
				var source=item.vents[j%item.vents.size()] if not item.vents.is_empty() else item.mouth+item.outward*.146*h
				pos+=source-p
				dimension*=.729
			elif item.potted:
				var bend=seed*TAU+float(j)*2.799
				pos+=Vector3(.307*sin(bend),.0,.307*cos(bend))*h
			var intensity=(.751+.71*depth)*(1.-sun.rain*.571)
			if not far:intensity*=.312 if item.seats else .651
			heat.put(pos,Basis.IDENTITY.scaled(Vector3(dimension,dimension*1.41,1.)),age,intensity,3.,seed+j*.31)
	for i in range(lit,LIGHTS):lights[i].visible=false
	heat.emit_all()
func advance(dt:float,eye:Vector3,sun):
	var jump=eye.distance_squared_to(last_camera)>100.
	last_camera=eye
	refresh-=dt
	time+=dt
	if refresh<.0 or jump:
		refresh=.326
		scan(eye)
	weather(dt,eye,sun,jump)
	sun.adapt(indoor,dt,jump)
	for i in bounce.size():
		var lamp=bounce[i]
		var d=eye.distance_to(lamp.position)
		lamp.visible=d<28. and sun.daylight>.01
		if lamp.visible:
			lamp.light_energy=gains[i]*sun.daylight*(1.-.315*sun.rain)*smoothstep(28.,17.,d)
	firemat.set_shader_parameter("game_time",time)
	firemat.set_shader_parameter("light",sun.daylight)
	hearths(eye,sun)
