extends SceneTree
var data=preload("res://scripts/residents.gd").new()
var crowd=preload("res://scripts/crowd.gd").new()
var lens=preload("res://scripts/telephoto.gd").new()
var living=false
var fx=preload("res://scripts/atmosphere.gd").new()
var traces=preload("res://scripts/traces.gd").new()
var use_effects=false
var cat=preload("res://scripts/catalog.gd").new()
var land=preload("res://scripts/landscape.gd").new()
var sun=preload("res://scripts/skies.gd").new()
var camera=Camera3D.new()
func _init():
	call_deferred("go")
func go():
	RenderingServer.render_loop_enabled=false
	cat.build()
	if not cat.valid:
		push_error(cat.failure)
		quit(1)
		return
	living=OS.has_environment("CROWD")
	if living:
		data.prepare(cat)
		root.add_child(crowd)
		crowd.setup(data,cat)
		crowd.set_quality(OS.get_environment("GRADE").to_int())
	else:crowd.free()
	print("Prepared ",cat.valid," ",cat.load_time)
	root.add_child(sun)
	sun.setup(cat)
	if OS.has_environment("GRADE"):sun.set_quality(OS.get_environment("GRADE").to_int())
	root.msaa_3d=OS.get_environment("AA").to_int()
	root.add_child(land)
	use_effects=OS.has_environment("FX")
	land.setup(cat,use_effects)
	var hero=preload("res://scripts/runner.gd").new()
	if use_effects:
		root.add_child(hero)
		hero.query=PhysicsRayQueryParameters3D.create(Vector3.ZERO,Vector3.UP,1)
		root.add_child(fx)
		fx.prepare(hero,cat)
		traces.free()
	else:
		fx.free()
		hero.free()
		traces.free()
	root.add_child(camera)
	camera.fov=53
	camera.far=32000
	camera.near=.054
	var args=OS.get_cmdline_user_args()
	var shots=[["town",0,50,2.5,-120,-320,42,16.4],["hill",-343,-756,10,246,426,53,9.25]]
	if args.size()>0:shots=JSON.parse_string(args[0])
	if shots == null:
		quit(1)
		return
	seed(10917)
	for info in shots:
		var pos=Vector3(info[1],cat.height(info[1],info[2])+info[3],info[2])
		var target=Vector3(info[4],info[6],info[5])
		if living:lens.retract(land,sun,crowd,camera)
		camera.position=pos
		camera.look_at(target)
		land.place(pos)
		camera.fov=info[9] if info.size()>9 else 53.
		sun.hours=info[7]
		sun.season=int(info[13]) if info.size()>13 else 0
		if info.size()>8:sun.rain=info[8]
		if living:
			await physics_frame
			await physics_frame
			crowd.arrive(info[10] if info.size()>10 else 125.,pos)
			for z1 in 12:crowd.advance(.035,pos,Vector3(6000.,.0,.0),sun.hours,sun.rain)
		sun.run(.43)
		sun.refresh()
		# At this distance the blossom and the head both move in the wind.
		# Set the time of the approach and use the eye as the camera reference.
		var on_flower=info[0]=="plates/kantuta" and living
		var saved_time=sun.progress
		var saved_season=sun.season
		if on_flower:
			sun.season=1
			sun.progress=3.196
			sun.run(.0)
			sun.refresh()
			var bird=data.hummingbirds.visits[0]
			bird.clock=bird.period*.177
			bird.phase=TAU*.867
			bird.leave=.0
			bird.flying=false
			bird.started=true
			bird.position_at(sun.progress,sun.wind)
			pos=bird.root+Vector3(-.698,-.13,-.107)
			target=bird.root-Vector3.UP*.017
			target+=Vector3.UP.cross(pos-target).normalized()*(-.015)
			cat.visitor_visible(false)
			camera.near=.015
			land.place(pos)
			crowd.time=46.
			crowd.advance(.0,pos,Vector3(6000.,.0,.0),sun.hours,sun.rain)
		if info.size()>11 and info[11]>0:
			cat.visitor_position(pos)
			sun.adapt(1.,1.,true)
		sun.env.tonemap_exposure=info[12] if info.size()>12 else 1.
		camera.position=pos
		camera.look_at(target)
		if living and not on_flower:
			lens.update(land,sun,crowd,camera,Vector3(6000.,.0,.0),.0,true)
			crowd.reframe()
		land._process(.0)
		if use_effects:
			hero.position=pos-Vector3.UP
			await physics_frame
			fx.time=8.76
			fx.advance(.1,pos,sun)
		RenderingServer.render_loop_enabled=true
		for i in (2 if info[0]==shots[0][0] else 1):
			await RenderingServer.frame_post_draw
		var img=get_root().get_texture().get_image()
		RenderingServer.render_loop_enabled=false
		print("render ",info[0]," ",pos," draws ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," tris ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)," time ",Time.get_ticks_msec())
		var frame_dir=OS.get_environment("PLATES")
		assert(not frame_dir.is_empty())
		if img.save_png(frame_dir+"/"+info[0]+".png")!=OK:
			quit(2)
			return
		if on_flower:
			cat.visitor_visible(false)
			camera.near=.054
			sun.season=saved_season
			sun.progress=saved_time
			sun.run(.0)
			sun.refresh()
	quit()
