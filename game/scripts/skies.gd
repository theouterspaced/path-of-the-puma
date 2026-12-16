extends Node3D

var env:Environment
var sun:DirectionalLight3D
var sky_shader: ShaderMaterial
var cat
var hours:=16.25
var season:=0
var selected_day:=-1
var moon_phase:=1.
var direct_light:=1.
var earth_shadow=Vector4.ZERO
var shadow_widths=Vector2.ZERO
var previous_season:=-1
var projection:Vector4
# More samples near the low-altitude paths of the Sun and Moon in 1450.
# Match tools/relight.py, positive angles point south.
const BEARINGS=[-55.0, -49.0, -44.0, -40.0, -37.0, -35.0, -33.0, -31.0, -30.0, -29.0, -28.0, -27.0, -26.0, -25.0, -24.0, -23.0, -22.0, -21.0, -20.0, -19.0, -18.0, -17.0, -16.0, -15.0, -14.0, -13.0, -12.0, -11.0, -10.0, -9.0, -8.0, -7.0, -6.0, -5.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 28.0, 29.0, 31.0, 34.0]
# The northern celestial pole stays nearly perpendicular to the Sun
# and Moon. Noon close to zenith then has a continuous shadow basis.
const POLAR=Vector3(.0,-.233726,-.972303)
var progress:=0.0
var weather_origin:=.0
var rain:=0.0
var night:=0.0
var daylight:=1.0
var quality:=1
var sun_direction=Vector3.UP
var moon_direction=Vector3.UP
var moon_rotation=Basis.IDENTITY
var planets=PackedVector4Array()
var radii:=Vector2(.00465,.0045)
var wind:=1.0
var cloudiness=.07
var ambient_level:=.45
var adaptation:=0.

var shade:MeshInstance3D
var bounce:ShaderMaterial
# The opaque depth copy used by the river also supplies a small
# contact shadow. Run this before the water, spray and paw marks.
func close_shade():
	shade=MeshInstance3D.new()
	var tile=QuadMesh.new()
	tile.size=Vector2(2.,2.)
	shade.mesh=tile
	shade.name="ContactLight"
	bounce=ShaderMaterial.new()
	bounce.shader=preload("res://materials/oblique.gdshader")
	bounce.render_priority=-124
	shade.material_override=bounce
	shade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shade.ignore_occlusion_culling=true
	# Vertices are in clip space and should be visible from every camera.
	shade.custom_aabb=AABB(Vector3(-6500.,-6500.,-6500.),Vector3(13000.,13000.,13000.))
	add_child(shade)

func setup(c):
	cat=c
	env=Environment.new()
	env.background_mode=Environment.BG_SKY
	env.sky=Sky.new()
	env.sky.process_mode=Sky.PROCESS_MODE_REALTIME
	env.sky.radiance_size=Sky.RADIANCE_SIZE_64
	sky_shader=ShaderMaterial.new()
	sky_shader.shader=preload("res://materials/sky.gdshader")
	sky_shader.set_shader_parameter("field",cat.cloud)
	sky_shader.set_shader_parameter("stars",c.firmament)
	sky_shader.set_shader_parameter("vapour",c.vapour)
	sky_shader.set_shader_parameter("lunar",c.lunar_albedo)
	planets.resize(5)
	env.sky.sky_material=sky_shader
	env.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_sky_contribution=0.
	env.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled=true
	env.fog_sky_affect=0.023
	env.fog_sun_scatter=.055
	env.fog_aerial_perspective=.15
	var node:=WorldEnvironment.new()
	node.environment=env
	add_child(node)
	sun=DirectionalLight3D.new()
	sun.directional_shadow_blend_splits=true
	sun.shadow_enabled=true
	sun.shadow_bias=.046
	sun.shadow_normal_bias=1.93
	sun.light_angular_distance=.28
	add_child(sun)
	close_shade()
	set_quality(quality)
	refresh()

func set_quality(q):
	cat.materials[1].set_shader_parameter("direct_aperture",q<0)
	cat.materials[19].set_shader_parameter("direct_aperture",q<0)
	cat.materials[9].set_shader_parameter("direct_aperture",q<0)
	cat.materials[9].set_shader_parameter("stone_detail",float(q))
	if cat.materials.has(102):cat.materials[102].set_shader_parameter("direct_aperture",q<0)
	if cat.materials.has(102):cat.materials[102].set_shader_parameter("stone_detail",float(q))
	shade.visible=q>0
	bounce.set_shader_parameter("pairs",10 if q<2 else 16)
	sun.shadow_enabled=q>=0
	# A foreground water surface can borrow the opaque pass for
	# transmission and reflection. The low profile needs no copy at all.
	var basin:ShaderMaterial=cat.materials[7]
	var water=preload("res://materials/pool.gdshader") if q>0 else preload("res://materials/water.gdshader")
	if basin.shader!=water:
		basin.shader=water
		basin.set_shader_parameter("cloud",cat.cloud)
		basin.render_priority=-8 if q>0 else 0
	basin.set_shader_parameter("optics",float(q))
	sky_shader.set_shader_parameter("samples",([0,5,10,18][clampi(q+1,0,3)] if cat.vapour else 0))
	q=clampi(q,0,2)
	quality=q
	cat.materials[4].set_shader_parameter("quality",float(q))
	cat.materials[6].set_shader_parameter("quality",float(q))
	cat.materials[1].set_shader_parameter("stone_detail",float(q))
	cat.materials[19].set_shader_parameter("stone_detail",float(q))
	sun.directional_shadow_max_distance=[67.,129.,192.][q]
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q==0 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_split_1=0.081 if q>0 else .23
	sun.directional_shadow_split_2=.22
	sun.directional_shadow_split_3=.52
	sun.shadow_blur=1.15
	RenderingServer.directional_shadow_atlas_set_size([1536,3072,4096][q],true)
	update_distance()

var cast_axis:=Vector3.ZERO
func update_distance():
	var limit=sun.directional_shadow_max_distance if sun.shadow_enabled else -1.
	var along=Vector4(cast_axis.x,cast_axis.y,cast_axis.z,limit)
	cat.materials[cat.HORIZON].set_shader_parameter(&"beyond",along)
	if not cat.canopy:return
	for key in [cat.GROUND,cat.SIMPLE,cat.OPAQUE,cat.FAR]:
		cat.materials[key].set_shader_parameter(&"beyond",along)

func tint(a:String,b:String,c:String):
	var tone=Color(a).lerp(Color(b),smoothstep(.03,.59,sun_direction.y))
	return tone.lerp(Color(c),night)

static func orbital_position(a,b,index:int,t:float) -> Vector3:
	return Vector3(a[index],a[index+1],a[index+2]).lerp(Vector3(b[index],b[index+1],b[index+2]),t)

func refresh():
	var hour=fposmod(hours,24.)
	var p
	var q
	var f:=.0
	var next
	var start
	var lag:=.0
	var meridian:=.0
	var day:int=selected_day
	if day<0:
		# The four seasonal presets loop the same night. Carry the
		# midnight offset in the equatorial frame and let it decay by day.
		day=cat.year.PRESETS[season]
		var orbit=cat.ephemeris.sites[season]
		var phase=hour*4.
		var i=mini(95,floori(phase))
		p=orbit.frames[i]
		q=orbit.frames[i+1]
		f=phase-i
		next=orbit.frames[96]
		start=orbit.frames[0]
		lag=smoothstep(10.,7.,hour)
		meridian=orbit.lst+(hour-12.)*PI/12.
	else:
		# A Julian date runs forward through the year. The first and
		# last samples of consecutive days meet at local midnight.
		p=cat.year.sample_orbit(day,hour)
		q=p
		next=p
		start=p
		meridian=p[6]
	var transport=Basis(POLAR.normalized(),-hour*PI/12.).scaled(Vector3.ONE*lag)
	sun_direction=orbital_position(p,q,0,f).normalized()
	moon_direction=(orbital_position(p,q,3,f)+transport*(orbital_position(next,next,3,.0)-orbital_position(start,start,3,.0))).normalized()
	var pole=(orbital_position(p,q,13,f)+transport*(orbital_position(next,next,13,.0)-orbital_position(start,start,13,.0))).normalized()
	var prime=orbital_position(p,q,10,f)+transport*(orbital_position(next,next,10,.0)-orbital_position(start,start,10,.0))
	var east=pole.cross(prime).normalized()
	moon_rotation=Basis(east.cross(pole),east,pole)
	radii=Vector2(lerpf(p[9],q[9],f),lerpf(p[8],q[8],f)+lag*(next[8]-start[8]))
	for k in 5:
		var base=k*4+16
		var pos=(orbital_position(p,q,base,f)+transport*(orbital_position(next,next,base,.0)-orbital_position(start,start,base,.0))).normalized()
		planets[k]=Vector4(pos.x,pos.y,pos.z,lerpf(p[base+3],q[base+3],f)+lag*(next[base+3]-start[base+3]))
	sky_shader.set_shader_parameter("planets",planets)
	sky_shader.set_shader_parameter("apparent",radii)
	sky_shader.set_shader_parameter("moon",moon_direction)
	sky_shader.set_shader_parameter("libration",moon_rotation)
	sky_shader.set_shader_parameter("meridian",meridian)
	moon_phase=clampf(.01*(lerpf(p[7],q[7],f)+lag*(next[7]-start[7])),.0,1.)
	var pen:Vector3=cat.year.shadow(day,hour)
	var dim=Vector3.ZERO
	if pen.z<1.:
		var celestial_east=POLAR.cross(moon_direction).normalized()
		var celestial_north=moon_direction.cross(celestial_east)
		dim=celestial_east*pen.x+celestial_north*pen.y
		shadow_widths=cat.year.shadow_size(day)
	else:shadow_widths=Vector2.ZERO
	earth_shadow=Vector4(dim.x,dim.y,dim.z,shadow_widths.x)
	# Preserve visual adaptation on moonless nights. Only the directional
	# beam, the lunar disc and its halo follow the full loss of light.
	direct_light=clampf(pen.z*pow(moon_phase,1.77),.0,1.)
	sky_shader.set_shader_parameter("shadow_axis",earth_shadow)
	sky_shader.set_shader_parameter("penumbra",shadow_widths.y)
	sky_shader.set_shader_parameter("moon_flux",direct_light)
	var alt=sun_direction.y
	night=1.0-smoothstep(-.204,.02,alt)
	daylight=smoothstep(-.10,.18,alt)
	var moon=Vector3(moon_direction.x,maxf(.05,moon_direction.y),moon_direction.z).normalized()
	var lunar=alt<-.063
	var light_dir=moon if lunar else Vector3(sun_direction.x,maxf(.052,alt),sun_direction.z).normalized()
	sun.look_at(sun.global_position-light_dir,POLAR.normalized())
	var natural=moon_direction if lunar else sun_direction
	var v=Vector2(natural.x,natural.z)
	var slope=natural.y/maxf(.0001,v.length())
	var tangent=v.normalized()
	cast_axis=Vector3(tangent.x,tangent.y,slope)
	update_distance()
	var side=BEARINGS.size() if natural.x<0. else 0
	var theta=rad_to_deg(atan2(natural.z,absf(natural.x)))
	var j=clampi(BEARINGS.bsearch(theta)-1,0,BEARINGS.size()-2)
	var az=j+clampf(inverse_lerp(BEARINGS[j],BEARINGS[j+1],theta),.0,1.)
	projection=Vector4(side+floori(az),side+mini(BEARINGS.size()-1,floori(az)+1),fposmod(az,1.),slope)
	for slot in [1,3,4,6,7,8,9,14,15,16,17,18,19,20,100,101,102,103]:
		if not cat.materials.has(slot):continue
		var surface=cat.materials[slot]
		if surface.get_shader_parameter(&"horizons")==null:
			surface.set_shader_parameter(&"horizons",cat.horizons)
		surface.set_shader_parameter(&"terrain_sun",projection)
	# Only one directional shadow atlas is live. Keep the handover
	# in astronomical shade, with the two beams fading independently.
	var source_color=tint("ff9c5f","ffedd3","87ade1")
	var sunlight=(1.08-.42*clampf(alt,0.,1.))*daylight*smoothstep(-.047,-.013,alt)
	var moonlight=.342*direct_light*night*smoothstep(-.05,.32,moon_direction.y)*(1.-smoothstep(-.151,-.074,alt))
	sun.light_color=Color("87ade1") if lunar else source_color
	sun.light_energy=(moonlight if lunar else sunlight)*(1.0-.77*rain)
	sun.shadow_opacity=1.-.43*rain
	var horizon=tint("ffbb83","cdd9d9","233247").lerp(Color("9da6ae").lerp(Color("1c2430"),night),rain*.92)
	var middle=tint("9b94a9","438aca","152439").lerp(Color("8493a4").lerp(Color("142030"),night),rain*.93)
	var top=tint("444f77","123d70","061022").lerp(Color("415365").lerp(Color("0d192b"),night),rain*.88)
	var light=tint("ffb470","fbf4e6","536075").lerp(Color("c9cdd2").lerp(Color("303949"),night),rain*.75)
	var shade=tint("796675","70849c","1d293c").lerp(Color("515f73").lerp(Color("19202d"),night),rain)
	env.ambient_light_color=tint("aab7d4","c7defb","879cbe").lerp(Color("b6c6d3").lerp(Color("627c9f"),night),rain)
	ambient_level=(.427+.025*daylight-.179*night+.019*smoothstep(-.152,.019,alt)*(1.-smoothstep(.06,.369,alt)))+.12*rain
	env.ambient_light_energy=ambient_level+adaptation*(.104+.056*daylight)
	cat.materials[1].set_shader_parameter("daylight",daylight)
	cat.materials[19].set_shader_parameter("daylight",daylight)
	cat.materials[9].set_shader_parameter("daylight",daylight)
	if cat.materials.has(102):
		cat.materials[102].set_shader_parameter("daylight",daylight)
		cat.materials[102].set_shader_parameter("sun",light_dir)
	if cat.materials.has(101):
		cat.materials[101].set_shader_parameter("daylight",daylight)
		cat.materials[101].set_shader_parameter("key_light",light_dir)
	cat.materials[1].set_shader_parameter("sun",light_dir)
	cat.materials[19].set_shader_parameter("sun",light_dir)
	cat.materials[9].set_shader_parameter("sun",light_dir)
	var sunset=smoothstep(-.225,-.097,alt)*(1.-smoothstep(.03,.342,alt))
	var dry=(1.-rain)*sunset
	var haze=Color("182944").lerp(Color("a3bdd5"),smoothstep(-.198,.169,alt))
	env.fog_light_color=middle.lerp(horizon,.35).lerp(haze,dry*.644)
	env.fog_sun_scatter=.055+.285*dry
	env.fog_light_energy=.98
	env.fog_density=.000137+.00015*night+.00115*rain
	var sky_cover=minf(1.,rain+.09+cloudiness)
	var slant=Vector2(natural.x,natural.z)/sqrt(natural.y*natural.y+.032*.032)
	var projected=Vector4(slant.x,slant.y,sky_cover,weather_origin)
	var soft=smoothstep(.058,.337,natural.y)*(.182-.064*rain)*(.516+.484*daylight)
	for pair in [["top_color",top],["middle_color",middle],["horizon_color",horizon],["sun_tint",source_color],["cloud_light",light],["cloud_dark",shade],["night",night],["day",daylight],["sun",sun_direction],["coverage",sky_cover]]:
		sky_shader.set_shader_parameter(pair[0],pair[1])
		if cat.materials.has(21):cat.materials[21].set_shader_parameter(pair[0],pair[1])
	if cat.materials.has(21):
		cat.materials[21].set_shader_parameter("haze",env.fog_light_color)
		cat.materials[21].set_shader_parameter("luminous",moonlight)
	cat.materials[7].set_shader_parameter("sky_tint",middle)
	cat.materials[7].set_shader_parameter("sky_horizon",horizon)
	cat.materials[7].set_shader_parameter("sky_high",top)
	cat.materials[7].set_shader_parameter("sun_tint",sun.light_color)
	cat.materials[7].set_shader_parameter("daylight",daylight)
	cat.materials[7].set_shader_parameter("sun",light_dir)
	cat.materials[7].set_shader_parameter("sky_sun",sun_direction)
	if previous_season!=season:
		previous_season=season
		cat.season=season
		wind=[.931,1.027,1.094,.862][season]
		for slot in [4,6,8,14,20,100]:
			cat.materials[slot].set_shader_parameter("season",float(season))
	for key in cat.materials:
		var mat=cat.materials[key]
		mat.set_shader_parameter("projected_sky",projected)
		mat.set_shader_parameter("cloud_shade",soft)
		mat.set_shader_parameter("wind_rate",wind+rain*1.9)
		mat.set_shader_parameter("rain",rain)

func sync_weather(seconds:float):
	# Resume the previous cloud bank without advancing local animations.
	weather_origin=fposmod(seconds,1000./.000486)-progress
	run(.0)

func run(dt):
	progress+=dt
	cat.water_skin.seconds=progress
	sky_shader.set_shader_parameter("time_of_sky",progress+weather_origin)
	for key in cat.materials:
		cat.materials[key].set_shader_parameter("game_time",progress)

func adapt(shelter:float,dt:float,resetting:bool):
	# A slow, modest lift in shadow detail as the eye adjusts to interiors.
	adaptation=lerpf(adaptation,shelter,1. if resetting else 1.-exp(-dt*(1.7 if shelter>.5 else 3.1)))
	env.ambient_light_energy=ambient_level+adaptation*(.104+.056*daylight)
