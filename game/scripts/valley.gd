extends Node3D
## Qosqo • Path of the Puma
## One continuous metric world. Simulation is suspended in every full screen
## menu. No actor, weather clock, or time limit keeps running behind a page.
const Book=preload("res://scripts/archive.gd")
const Journey=preload("res://scripts/journey.gd")
const Wayfinding=preload("res://scripts/wayfinding.gd")
const Controls=preload("res://scripts/controls.gd")
const FADE_IN=.49
const DAY_SECONDS=[0.,1800.,3600.,7200.,86400.]
const LIMITS=[30,60,90,120,0]
const DEVICES=["Software","Low","Balanced","High"]
var book=Book.new()
var file=Journey.new()
var nav=Wayfinding.new()
var input=Controls.new()
var land=preload("res://scripts/landscape.gd").new()
var sun=preload("res://scripts/skies.gd").new()
var optics=preload("res://scripts/telephoto.gd").new()
var player=preload("res://scripts/runner.gd").new()
var frames=preload("res://scripts/presentation.gd").new()
var camera=preload("res://scripts/orbit.gd").new()
var crowd=preload("res://scripts/crowd.gd").new()
var fx=preload("res://scripts/atmosphere.gd").new()
var traces=preload("res://scripts/traces.gd").new()
var sound=preload("res://scripts/soundscape.gd").new()
var screen=preload("res://ui/interface.gd").new()
var mode="title"
var history=[]
var s={}
var headless=false
var visual=true
var quitting=false
var integrated=false
var initiated=false
var prepared=false
var travelling=false
var controls_enabled=true
var quality=-99
var paused_image
var save_wait=.0
var save_soon=.0
var apply_soon=.0
var light_check=.0
var crowd_check=.0
var last_load_pos=Vector3.ZERO
var demand=-2
var queue_total=0
var warmup=-1
var draws_ready=0
var transition=0.
var travel_clock=0.
var last_screen="title"
var file_position=Vector3.ZERO
var arrival=[]
var progress=0.
var exit_after:=0
var drained_frames:=0
var safe_mode=false
var main_started=false
var fresh_start=false
var no_capture=false
var using_focus=true
var freeze_image=false
var boot_time=0
var adapted_time=.0
var held_zoom=0.
var show_hud=true
var photo_prefs={}
var photo_hud=true
var photo_grid=0
var photo_weather=0
var photo_season=0
var photo_date=-1
var moon_lock=false
var prior_fov=62.
var prior_frame=Basis.IDENTITY
var test_horizon=false
var photo_roll=0.
var photo_pose=0
var pose_available=false
var shutter=false
var photograph_name=""
var captures=0
var msg_time=.0
var quit_error=0
signal mode_changed(value)
signal started
signal stopped

func _ready():
	boot_time=Time.get_ticks_msec()
	get_tree().auto_accept_quit=false
	headless=DisplayServer.get_name()=="headless"
	visual=not headless
	var args=OS.get_cmdline_user_args()
	no_capture=headless or "--free-mouse" in args
	safe_mode="--safe-mode" in args
	file.prepare("--guest" in args or safe_mode)
	s=file.settings
	if safe_mode:
		s.quality=-1
		s.scale=50
		s.aa=0
		s.fullscreen=0
	if visual:
		var b=DisplayServer.screen_get_usable_rect().size
		get_window().min_size=Vector2i(800,450).min(b)
		if not s.fullscreen and (get_window().size.x>b.x or get_window().size.y>b.y):
			get_window().size=Vector2i(1280,720).min(b)
			get_window().move_to_center()
		get_window().title="Qosqo  ·  Path of the Puma" if not s.language else "Qosqo  ·  El camino del puma"
	apply_window(true)
	get_viewport().disable_3d=true
	for n in [land,sun,crowd,player,camera,fx,traces,sound]:add_child(n)
	input.setup(file)
	Input.joy_connection_changed.connect(joy_changed)
	book.open()
	if book.error=="":nav.setup(book,file)
	var layer=CanvasLayer.new()
	layer.layer=9
	add_child(layer)
	layer.add_child(screen)
	screen.setup(self)
	if book.error!="":
		switch("error")
		return
	sound.setup(book.sounds,player,crowd,fx,traces,sun)
	apply_audio()
	sound.start_menu()
	player.call_sound.connect(crowd.call_puma)
	player.bounds_changed.connect(edge_reached)
	player.rescue.connect(stabilized)
	nav.found.connect(discovery)
	nav.changed.connect(dirty)
	nav.trail.changed.connect(dirty)
	nav.trail.arrived.connect(completed_trail)
	nav.arrived.connect(found_target)
	switch("title")
	print("Qosqo ",ProjectSettings.get_setting("application/config/version")," | ",DisplayServer.get_name()," | profile ",DEVICES[s.quality+1]," | ",OS.get_user_data_dir())
	book.begin()
	if "--enter" in args:travel(-1)
	elif "--plaza" in args:travel(0)
	if not file.allowed:
		print("Progress saving off | ",file.read_only)
		if file.read_only=="busy":notice("Another window is saving. Progress in this window is temporary.","Otra ventana guarda la partida. Aquí el progreso es temporal.",7.)
	elif file.recovered:notice("A backup was opened. Check your last position.","Se abrió una copia de seguridad. Revisa tu última posición.",5.)
	elif file.damaged:notice("Could not read progress. Your old file will be kept.","No se pudo leer la partida. Se conservará el archivo anterior.",7.)

func assemble():
	var c=book.cat
	land.set_detail(s.quality)
	land.setup(c,true)
	player.setup(c,book.skin_for(s.quality))
	var origin=book.notes[0].pos
	player.home=Vector3(origin[0],c.height(origin[0],origin[1]),origin[1])
	camera.setup(player,c)
	crowd.setup(book.residents,c)
	player.crowd=crowd
	crowd.puma=player
	sun.selected_day=s.date
	sun.season=s.season
	sun.hours=file.hours
	sun.setup(c)
	crowd.watch(camera,sun.sun)
	fx.prepare(player,c)
	traces.prepare(player,c)
	fx.runoff=traces.runoff
	crowd.footstep.connect(traces.crossing)
	frames.bind(camera,player.motion,traces)
	integrated=true
	apply_world(true)
	initiated=true

func apply_audio():
	if sound.primed:sound.levels(s.master*.01,s.effects*.01,s.score*.01,s.ambience*.01)

func apply_window(force=false):
	if visual:
		if force or (get_window().mode in [Window.MODE_FULLSCREEN,Window.MODE_EXCLUSIVE_FULLSCREEN])!=bool(s.fullscreen):
			if s.fullscreen:get_window().mode=Window.MODE_FULLSCREEN
			elif get_window().mode in [Window.MODE_FULLSCREEN,Window.MODE_EXCLUSIVE_FULLSCREEN]:get_window().mode=Window.MODE_WINDOWED
		var wanted=DisplayServer.VSYNC_ENABLED if s.vsync else DisplayServer.VSYNC_DISABLED
		if DisplayServer.window_get_vsync_mode()!=wanted:DisplayServer.window_set_vsync_mode(wanted)
	frames.configure(integrated and mode=="play" and s.fps>=2)
	Engine.max_fps=LIMITS[s.fps]
	if mode not in ["play","photo"]:Engine.max_fps=mini(60,LIMITS[s.fps] if s.fps!=4 else 60)
func apply_world(force=false):
	if not integrated:return
	if force or quality!=s.quality:
		if optics.present:optics.retract(land,sun,crowd,camera)
		quality=s.quality
		land.set_detail(quality)
		sun.set_quality(quality)
		crowd.set_quality(quality)
		fx.set_quality(maxi(quality,0))
		traces.quality=quality
		player.quality=1
		var outline=book.skin_for(0 if quality>0 else -1).mesh
		book.skin_for(quality).fit(player.coat.get_node("Joints"),outline)
		if main_started:land.prioritize(player.position,true)
	get_viewport().scaling_3d_scale=.01*s.scale
	get_viewport().msaa_3d=[Viewport.MSAA_DISABLED,Viewport.MSAA_2X,Viewport.MSAA_4X][s.aa]
	camera.automatic=bool(s.auto)
	camera.sensitivity=.01*s.speed
	camera.invert=bool(s.invert)
	camera.reduced=bool(s.reduce)
	camera.normal_fov=float(s.camera)
	if not camera.photo:camera.desired_distance=s.distance*.1
	fx.reduced=bool(s.reduce)
	traces.reduced=bool(s.reduce)
	if s.brightness!=100:
		sun.env.adjustment_enabled=true
		sun.env.adjustment_brightness=s.brightness*.01
	else:sun.env.adjustment_enabled=false
	light_check=.0

func change(key):
	if key in ["master","ambience","score","effects"]:apply_audio()
	elif key in ["vsync","fps","fullscreen"]:apply_window()
	elif key=="language":
		screen.remains=.0
		get_window().title="Qosqo  ·  Path of the Puma" if not s.language else "Qosqo  ·  El camino del puma"
	elif key=="quality" and integrated:apply_soon=.32
	elif integrated and apply_soon<=.0:apply_world()
	dirty()
	screen.queue_redraw()

func dirty():
	save_soon=.47

func snapshot():
	if not main_started:return
	file.hours=fposmod(sun.hours,24.)
	file.update_location(player,camera)
func save():
	if quitting or mode=="error":return
	if mode in ["play","pause"] and main_started:snapshot()
	save_wait=25.
	save_soon=.0
	if not file.commit():
		if file.read_only=="changed":notice("Another copy changed your save. Reopen Qosqo to save again.","Otra copia modificó la partida. Vuelve a abrir Qosqo para guardar.",7.)
		else:notice("Progress could not be saved. Check free space.","No se pudo guardar la partida. Comprueba el espacio libre.",6.)

# Dates chosen from the calendar advance at local midnight. Presets
# retain a repeating night and day, useful for revisiting the same light.
func choose_date(d:int,hour:=-1.,clear:=false):
	if d<0 or d>=Journey.Almanac.DAYS:return
	s.date=d
	s.season=Journey.Almanac.season(d)
	if hour>=.0:
		file.hours=fposmod(hour,24.)
		if integrated:sun.hours=file.hours
	if clear:s.weather=1
	if integrated:sky_update()
	dirty()
	screen.queue_redraw()

func turn_clock(dt:float):
	var period=DAY_SECONDS[s.cycle]
	if period<=.0:return
	var clock=sun.hours+dt*24./period
	# wrapf considers the last fraction of a second equal to midnight.
	# Roll the time and date together. Allow just 36 microseconds for
	# floating-point accumulation over a full real-time day.
	if clock>=24.-1.0e-8:
		var days=floori((clock+1.0e-8)/24.)
		clock=maxf(.0,clock-days*24.)
		if s.date>=0:
			s.date=posmod(s.date+days,Journey.Almanac.DAYS)
			s.season=Journey.Almanac.season(s.date)
			light_check=.0
			dirty()
	sun.hours=clock

func sky_update():
	var rain=0.
	var coverage=.04
	var weather=photo_weather if mode=="photo" else s.weather
	sun.selected_day=photo_date if mode=="photo" else s.date
	sun.season=photo_season if mode=="photo" else s.season
	match weather:
		0:
			var phase=fposmod(file.weather_clock+40.,1470.)
			var bank=smoothstep(300.,428.,phase)*smoothstep(739.,657.,phase)
			rain=.686*smoothstep(435.,518.,phase)*smoothstep(638.,578.,phase)
			rain*=[.933,.433,1.096,1.329][sun.season]
			coverage=clampf([.123,.042,.171,.277][sun.season]+.084*sin(phase*.014)+bank*.39-rain*.25,.0,.84)
		1:coverage=.0
		2:coverage=.634
		3:
			rain=.402
			coverage=.392
		4:
			rain=.925
			coverage=.24
	sun.rain=rain
	sun.cloudiness=coverage
	sun.refresh()
	if mode=="photo":
		traces.match_pose(sun)
		crowd.cached_fov=.0
		if moon_lock:
			if sun.moon_direction.y<=.0:
				unlock_moon()
				moon_below()
			else:frame_moon()

func travel(index:int):
	if quitting or travelling or book.error!="":return
	if index>=book.notes.size():index=0
	if index<0 and file.next_at.is_empty():index=0
	if mode=="photo":leave_photo()
	if mode=="play" or mode=="pause":save()
	fresh_start=file.next_at.is_empty()
	demand=index
	arrival=file.next_at.duplicate() if demand<0 else []
	if demand>=0:
		var d=book.notes[demand]
		arrival=[d.pos[0],INF,d.pos[1],d.yaw,d.yaw,d.pitch]
	nav.reset()
	travel_clock=.0
	progress=.0
	travelling=true
	warmup=-2
	draws_ready=0
	history.clear()
	main_started=false
	freeze_image=false
	sound.cue("travel")
	switch("loading")

func confirm_render():
	if mode=="loading" and not quitting:draws_ready+=1

func load_tick(dt):
	travel_clock+=dt
	if not book.finished():
		progress=maxf(progress,.0066*book.progress())
		return
	if book.error!="":switch("error");travelling=false;return
	if warmup==-2:
		if not integrated:assemble()
		else:apply_world()
		sun.hours=file.hours
		sun.sync_weather(file.weather_clock)
		sky_update()
		traces.reset()
		fx.reset()
		sound.settle()
		last_load_pos=Vector3(arrival[0],book.cat.height(arrival[0],arrival[2]),arrival[2])
		land.prioritize(last_load_pos,true)
		queue_total=land.pending.size()
		warmup=-1
		progress=maxf(progress,.67)
		return
	if warmup==-1:
		land.pump(11600)
		progress=maxf(progress,.925-.255*land.pending.size()/maxi(queue_total,1))
		if land.pending.is_empty():warmup=0
	elif warmup>=6:
		# Submit the actual view under an opaque loading plate. A cold graphics
		# driver may compile the materials for several seconds here. Do not
		# advance the puma or dispatch input until the result has been drawn.
		if visual and draws_ready<2:
			get_viewport().disable_3d=false
			if not RenderingServer.frame_post_draw.is_connected(confirm_render):
				RenderingServer.frame_post_draw.connect(confirm_render,CONNECT_ONE_SHOT)
			progress=.988+draws_ready*.007
			return
		if travel_clock<(.17 if s.reduce else .51):return
		main_started=true
		travelling=false
		warmup=-1
		paused_image=null
		sound.explore()
		switch("play")
		transition=FADE_IN if not s.reduce else .097
		nav.update(player.position,camera.yaw,true)
		file.update_location(player,camera,true)
		snapshot()
		save()
		sound.cue("arrive")
		var label0=book.notes[demand].id if demand>=0 else "resume"
		print("Arrival ",label0," | ",player.position," | ",land.active_count," cells | ",Time.get_ticks_msec()-boot_time," ms")
		started.emit()
		if not using_focus and visual:pause_game()
	elif warmup>=0:progress=.925+warmup*.010

func settle_world(dt):
	if warmup<0 or warmup>=6:return
	warmup+=1
	if warmup==3:
		var h=arrival[1]
		if is_finite(h) and (h<last_load_pos.y-1. or h>last_load_pos.y+53.):h=INF
		player.drop(arrival[0],arrival[2],arrival[3],h,land)
		camera.snap(arrival[4],arrival[5])
		crowd.arrive(file.time+86.3,player.global_position)
		for j in 5:crowd.advance(.037,camera.global_position,player.global_position,sun.hours,sun.rain)
	if warmup>=3:
		player.step(dt,Vector3.ZERO,false,false,false,camera.search())
		camera.advance(dt)
		sun.run(.0)
		book.cat.visitor_position(player.position)
		fx.advance(dt,camera.global_position,sun)
		traces.advance(dt,sun)

func screenshot_texture():
	if headless or not main_started:return null
	var im=get_viewport().get_texture().get_image()
	if im and not im.is_empty():
		im.generate_mipmaps()
		return ImageTexture.create_from_image(im)
	return null

func frame_for_menu():
	# Render one clean frame with the play HUD removed. Capture only after the
	# previous draw has completed, then stop submitting the 3D scene.
	if headless or not main_started or freeze_image:return
	freeze_image=true
	screen.visible=false
	RenderingServer.frame_post_draw.connect(accept_frame,CONNECT_ONE_SHOT)
func accept_frame():
	freeze_image=false
	if not mode in ["play","photo","loading","exit","title"] and main_started:
		paused_image=screenshot_texture()
	get_viewport().disable_3d=not mode in ["play","photo"]
	screen.visible=true
	screen.queue_redraw()

func switch(to:String):
	frames.clear()
	var was=mode
	if was=="photo" and to!="photo":optics.retract(land,sun,crowd,camera)
	if was in ["play","photo"] and to not in ["play","photo","exit","loading"] and not paused_image:
		frame_for_menu()
	if to=="play":
		history.clear()
		paused_image=null
		if integrated:
			apply_soon=.0
			apply_world()
			if land.changing or (land.pending.size()>16 and quality>=0):
				land.changing=false
				land.pump(52000)
				if land.read_failed:
					map_failure()
					return
		input.flush()
	if to=="title":
		history.clear()
		paused_image=null
		main_started=false
		sound.start_menu()
	last_screen=was
	mode=to
	var captured=mode in ["play","photo"]
	get_viewport().disable_3d=not captured and not freeze_image
	if visual:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if captured and not no_capture else Input.MOUSE_MODE_VISIBLE
	if sound.primed:sound.set_paused(mode not in ["title","play"] and main_started)
	apply_window()
	screen.entered(mode,was)
	mode_changed.emit(mode)
func open(to:String,replace=false):
	if quitting or travelling:return
	if to==mode:return
	if mode=="play":save()
	if not replace:history.append(mode)
	switch(to)
func back():
	if quitting or travelling:return
	if mode=="map" and screen.itinerary.opened:
		sound.cue("back")
		screen.itinerary.close(screen)
		return
	if mode=="map" and screen.ruler.active:
		sound.cue("back")
		screen.ruler.stop(screen)
		return
	if mode=="gallery" and screen.gallery_back():return
	if mode=="guide" and screen.full_plate:
		sound.cue("back")
		screen.frame_plate(false)
		return
	sound.cue("back")
	if mode=="play":pause_game()
	elif mode=="photo":leave_photo()
	elif mode=="title":open("quit")
	elif mode=="error":close_game(1)
	elif not history.is_empty():switch(history.pop_back())
	elif main_started:switch("play")
	else:switch("title")
func pause_game():
	if mode=="photo":leave_photo()
	if mode!="play":return
	input.latch=false
	open("pause")
func notice(en:String,es:String,duration=3.2):
	if screen.is_inside_tree():screen.toast(en if not s.language else es,duration)
func discovery(idx,fresh):
	screen.place(idx,fresh)
	if fresh:
		dirty()
		if not travelling and sound.primed:sound.cue("record")
func completed_trail():
	notice("Circuit complete. All 104 stops reached.","Circuito completo. Llegaste a las 104 paradas.",6.)
	if sound.primed:sound.cue("arrive")
func found_target():
	notice("You reached your pin.","Llegaste a tu marca.")
func edge_reached(touched):
	if touched:notice("Edge of the reconstruction","Límite de la reconstrucción")
func stabilized():
	notice("Returned to solid ground.","De vuelta en tierra firme.")
func joy_changed(_device,on):
	input.refresh()
	if not on and input.controller<0 and mode in ["play","photo"]:pause_game()
	screen.queue_redraw()

func enter_photo():
	if not integrated or mode not in ["play","pause"]:return
	frames.clear()
	snapshot()
	photo_prefs={"time":sun.hours,"visible":player.visible}
	photo_hud=true
	photo_pose=0
	player.motion.remember_pose()
	player.sense_space(true)
	pose_available=player.rest_space and player.is_on_floor() and player.air<.1
	photo_grid=0
	photo_roll=.0
	photo_weather=s.weather
	photo_season=s.season
	photo_date=s.date
	moon_lock=false
	camera.set_photo(true)
	book.cat.visitor_visible(false)
	camera.fov=camera.normal_fov
	history.clear()
	paused_image=null
	switch("photo")
	camera.advance(.0,true)
func leave_photo():
	if mode!="photo":return
	moon_lock=false
	optics.retract(land,sun,crowd,camera)
	camera.set_photo(false)
	book.cat.visitor_visible(true)
	player.motion.pose_for_photo(0)
	player.motion.freeze_pose.clear()
	photo_pose=0
	player.visible=photo_prefs.visible
	traces.visible=player.visible
	traces.runoff.show_pose(player,false)
	crowd.visible=true
	sun.hours=photo_prefs.time
	switch("play")
	sky_update()
	crowd.reframe()
# A long lens points along the actual topocentric ray. Buildings,
# hills and weather stay between the camera and whatever it sees.
func moon_below():
	var day=photo_date if photo_date>=0 else Journey.Almanac.PRESETS[photo_season]
	for i in 72:
		var hr=fposmod(sun.hours+(i+1)/3.,24.)
		if book.cat.year.point(day,hr,1).y>.344:
			var stamp=nav.clock(hr)
			notice("Moon below the horizon. Try "+stamp+".","La Luna está bajo el horizonte. Prueba a las "+stamp+".",2.8)
			return
	notice("Moon below the horizon","La Luna está bajo el horizonte",2.8)

func frame_moon():
	var aim=sun.moon_direction
	var up=Vector3.UP if absf(aim.y)<.999999 else Vector3.FORWARD
	camera.basis=Basis.looking_at(aim,up)
	camera.rotate_object_local(Vector3.BACK,deg_to_rad(photo_roll))

func unlock_moon():
	moon_lock=false
	camera.fov=prior_fov
	camera.basis=prior_frame
	test_horizon=false

func watch_moon():
	if mode!="photo":return
	if moon_lock:
		unlock_moon()
		return
	if sun.moon_direction.y<=.0:
		moon_below()
		return
	prior_frame=camera.basis
	prior_fov=camera.fov
	moon_lock=true
	camera.fov=2.
	test_horizon=true
	frame_moon()
	crowd.cached_fov=.0

func check_view():
	test_horizon=false
	var a=camera.global_position
	var query=PhysicsRayQueryParameters3D.create(a,a+sun.moon_direction*2300.,1)
	var state=camera.get_world_3d().direct_space_state
	if not state.intersect_ray(query).is_empty():
		notice("View blocked. Try open ground.","Vista obstruida. Prueba en un espacio abierto.",3.)
	elif sun.rain>.3 or sun.cloudiness>.44:
		notice("Clouds may hide the Moon. Try a clear sky.","Las nubes pueden ocultar la Luna. Prueba con cielo despejado.",3.)
	elif sun.moon_phase<.015:
		notice("Near new moon","Cerca de la luna nueva",2.8)

const LONG_LENS=[1.,1.25,1.5,2.,2.5,3.,4.,5.,6.,8.,10.,12.,14.,16.,18.,20.,22.]
func change_lens(step:int):
	var here=camera.fov
	if here<22. or here==22. and step<0:
		var i=LONG_LENS.bsearch(here)
		camera.fov=LONG_LENS[clampi(i+step,0,LONG_LENS.size()-1)]
	else:camera.fov=clampf(here+step*2.,22.,89.)

func photo_change(item,sign0):
	if mode!="photo":return
	if item==8:
		if photo_date>=0:
			photo_date=posmod(photo_date+sign0,Journey.Almanac.DAYS)
			photo_season=Journey.Almanac.season(photo_date)
		else:photo_season=posmod(photo_season+sign0,4)
		sky_update()
		return
	match item:
		0:change_lens(sign0)
		1:
			sun.hours=fposmod(sun.hours+sign0/6.,24.)
			if sun.hours>=24.-1.e-10:sun.hours=.0
			sky_update()
		2:
			photo_weather=posmod(photo_weather+sign0,5)
			sky_update()
		3:photo_roll=clampf(photo_roll+sign0,-25.,25.)
		4:photo_grid=posmod(photo_grid+sign0,3)
		5:
			player.visible=not player.visible
			traces.visible=player.visible
		6:crowd.visible=not crowd.visible
		7:
			if not pose_available:return
			photo_pose=posmod(photo_pose+sign0,6)
			player.visible=true
			traces.visible=true
			player.motion.pose_for_photo(photo_pose)
	if item in [5,7]:
		traces.runoff.show_pose(player,photo_pose!=0)
		traces.match_pose(sun)

func reset_photo():
	moon_lock=false
	player.motion.pose_for_photo(0)
	photo_pose=0
	camera.snap(camera.prior.yaw,camera.prior.elevation)
	camera.desired_distance=camera.prior.distance
	camera.distance=camera.desired_distance
	camera.advance(0.,true)
	sun.hours=photo_prefs.time
	player.visible=true
	traces.visible=true
	traces.runoff.show_pose(player,false)
	crowd.visible=true
	photo_weather=s.weather
	photo_season=s.season
	photo_date=s.date
	photo_grid=0
	photo_roll=0.
	sky_update()

func photograph():
	if headless or shutter or mode not in ["play","photo"]:return
	if mode=="photo":
		optics.update(land,sun,crowd,camera,player.position,.0,true)
		if land.read_failed:
			map_failure()
			return
		crowd.reframe()
	shutter=true
	screen.visible=false
	await RenderingServer.frame_post_draw
	if quitting:return
	var img=get_viewport().get_texture().get_image()
	screen.visible=true
	shutter=false
	if not img or img.is_empty() or DirAccess.make_dir_recursive_absolute("user://photos")!=OK:
		notice("The photo could not be saved.","No se pudo guardar la foto.")
		return
	var stem="Qosqo-"+Time.get_datetime_string_from_system().replace(":","-")
	var name0=stem+".png"
	var i=2
	while FileAccess.file_exists("user://photos/"+name0):
		name0=stem+"-"+str(i)+".png"
		i+=1
	img.convert(Image.FORMAT_RGB8)
	var path="user://photos/"+name0
	var err=img.save_png(path+".part")
	if err==OK:err=DirAccess.rename_absolute(path+".part",path)
	if err!=OK:
		notice("The photo could not be saved. Check free space.","No se pudo guardar la foto. Revisa el espacio libre.")
		return
	screen.photo_added(name0,img)
	photograph_name=name0
	captures+=1
	screen.flash=.12 if not s.reduce else .0
	sound.cue("snap")
	notice("Saved in Photographs","Guardada en Fotografías",2.5)

# An I/O error after launch must not replace a valid save with a
# position in a partially loaded collision world.
func map_failure():
	main_started=false
	travelling=false
	save_soon=.0
	apply_soon=.0
	book.error=book.cat.districts.FAILURE
	switch("error")

func _process(dt):
	if quitting:
		# The audio thread releases the last Ogg buffers asynchronously.
		# Use wall time so a long loading frame cannot expire this wait.
		drained_frames+=1
		if (book.finished() or not book.started) and drained_frames>=4 and Time.get_ticks_msec()>=exit_after:
			stopped.emit()
			get_tree().quit(quit_error)
		return
	if book.started and not book.complete:
		book.check()
		if book.complete:
			if book.error!="":
				travelling=false
				switch("error")
			else:
				print("Valley prepared in %.2f s.  "%book.clock,book.notes.size()," places.")
				screen.queue_redraw()
	if mode=="loading":load_tick(dt)
	elif integrated and not land.pending.is_empty():
		land.pump(3200 if mode in ["play","photo"] else 9000)
	if mode=="photo" and not shutter and not land.read_failed:
		optics.update(land,sun,crowd,camera,player.position,dt,false)
		crowd.reframe()
	if land.read_failed and mode!="error":map_failure()
	if apply_soon>.0:
		apply_soon-=dt
		if apply_soon<=.0:apply_world()
	if save_soon>.0 and not travelling:
		save_soon-=dt
		if save_soon<=.0:save()
	transition=maxf(.0,transition-dt)
	if mode=="play":
		save_wait-=dt
		if save_wait<=.0:save()
	if sound.primed:sound.advance(dt,.367 if travelling else 1.)
	if mode=="play" and not shutter and frames.active:
		frames.draw(Engine.get_physics_interpolation_fraction())
	screen.advance(minf(dt,.123))
func _physics_process(dt):
	if quitting:return
	if mode=="loading":
		settle_world(dt)
		return
	if not integrated or not mode in ["play","photo"]:return
	if shutter:return
	frames.restore()
	if not moon_lock:camera.rotate_view(input.look(dt))
	if mode=="photo":
		var move0=input.pan()
		var up=int(Input.is_physical_key_pressed(KEY_E) or input.button(JOY_BUTTON_RIGHT_SHOULDER))
		var down=int(Input.is_physical_key_pressed(KEY_Q) or input.button(JOY_BUTTON_LEFT_SHOULDER))
		var fast=Input.is_physical_key_pressed(KEY_SHIFT) or input.button(JOY_BUTTON_LEFT_STICK)
		camera.fly(dt,Vector3(move0.x,up-down,move0.y),fast)
		if input.trigger(false):camera.wheel(-dt*3.)
		if input.trigger(true):camera.wheel(dt*3.)
		camera.advance(dt)
		if moon_lock:
			frame_moon()
			if test_horizon:check_view()
		else:camera.rotate_object_local(Vector3.BACK,deg_to_rad(photo_roll))
		fx.advance(.0,camera.position,sun)
		return
	file.time+=dt
	file.weather_clock+=dt
	turn_clock(dt)
	var prior=player.walked
	var movement=input.movement()
	if not controls_enabled:movement=Vector2.ZERO
	var desired=camera.direction(movement)
	player.step(dt,desired,input.sprint(),input.held("prowl") or input.trigger(false),input.held("walk"),camera.search())
	camera.advance(dt)
	file.walk+=maxf(0.,player.walked-prior)
	land.prioritize(player.position)
	nav.update(player.position,camera.yaw)
	book.cat.visitor_position(player.position)
	light_check-=dt
	if light_check<=0.:
		sky_update()
		light_check=.109
	sun.run(dt)
	crowd_check+=dt
	if quality>0 or crowd_check>.032 or crowd.frame_stale():
		crowd.advance(crowd_check,camera.position,player.position,sun.hours,sun.rain)
		crowd_check=.0
	fx.advance(dt,camera.position,sun)
	traces.advance(dt,sun)
	frames.sample()

func _input(e):
	if quitting or not is_node_ready():return
	if input.activity(e):screen.queue_redraw()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_F11 and not screen.binding:
		s.fullscreen=1-s.fullscreen
		change("fullscreen")
		return
	if mode=="loading":return
	if mode not in ["play","photo"]:
		screen.event(e)
		return
	if shutter:return
	if e is InputEventMouseMotion:
		if not moon_lock and (not no_capture or e.button_mask!=0):
			camera.drag(e.screen_relative)
		return
	if e is InputEventMouseButton and e.pressed:
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			camera.wheel((1. if e.button_index==MOUSE_BUTTON_WHEEL_UP else -1.)*maxf(.1,e.factor))
			if mode=="play":s.distance=roundi(camera.desired_distance*10.)
		elif mode=="photo" and e.button_index==MOUSE_BUTTON_LEFT:photograph()
		elif e.button_index==MOUSE_BUTTON_MIDDLE:camera.recenter()
		return
	if not (e is InputEventJoypadButton or e is InputEventKey) or not e.pressed:return
	var key=e.keycode if e is InputEventKey else 0
	var btn=e.button_index if e is InputEventJoypadButton else -1
	if key==KEY_ESCAPE or btn==JOY_BUTTON_START:
		if e is InputEventKey and e.echo:return
		back()
		return
	var used=input.used(e)
	if mode=="photo":
		if e is InputEventKey and e.echo and key not in [KEY_UP,KEY_DOWN,KEY_LEFT,KEY_RIGHT,KEY_BRACKETLEFT,KEY_BRACKETRIGHT]:return
		if key in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE,KEY_F12] or btn==JOY_BUTTON_A:photograph()
		elif key==KEY_P or btn in [JOY_BUTTON_B,JOY_BUTTON_BACK]:leave_photo()
		elif key==KEY_H or btn==JOY_BUTTON_Y:photo_hud=not photo_hud
		elif key==KEY_R or btn==JOY_BUTTON_X:reset_photo()
		elif key==KEY_L or btn==JOY_BUTTON_RIGHT_STICK:watch_moon()
		else:screen.photo_key(key,btn)
		return
	if used==null:return
	match used:
		"jump":player.jump()
		"call":player.gesture()
		"run":
			if s.run_latch:input.latch=not input.latch
		"center":camera.recenter()
		"map":open("map")
		"guide":open("guide")
		"photo":enter_photo()
		"help":open("controls")
		"hide":show_hud=not show_hud
		"shot":photograph()

func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST:
		if is_node_ready():close_game()
	elif what==NOTIFICATION_APPLICATION_FOCUS_OUT:
		using_focus=false
		if is_node_ready() and mode in ["play","photo"]:pause_game()
	elif what==NOTIFICATION_APPLICATION_FOCUS_IN:using_focus=true
func _exit_tree():
	if book.started and not book.complete:book.shutdown()

func close_game(code:=0):
	if quitting:return
	quit_error=code
	if mode=="photo":leave_photo()
	if mode!="error" and file.allowed:save()
	book.cancel()
	quitting=true
	mode="exit"
	get_viewport().disable_3d=true
	screen.queue_redraw()
	if visual:Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	sound.end()
	exit_after=Time.get_ticks_msec()+189
