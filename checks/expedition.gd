extends SceneTree
var g
var checks=0
var failures=0
var shots=0
var rescues=0
var frames=0
var curr=-1
var watch=true
var start=0
var v=false
var path=""
func _init():call_deferred("go")
func _process(_dt):
	if not g or not watch:return false
	if g.mode=="error":print("ERROR STREAM ",curr," ",g.book.error);quit(2)
	if v and g.mode=="loading":
		RenderingServer.render_loop_enabled=g.warmup>=6 and g.draws_ready<2
	return false
func check(status,label0):
	checks+=1
	if not status:
		failures+=1
		print("FAIL ",curr," ",label0)
func key(k):
	var e=InputEventKey.new()
	e.keycode=k
	e.physical_keycode=k
	e.pressed=true
	g._input(e)
func save_view(n):
	if not v:return
	RenderingServer.render_loop_enabled=true
	await RenderingServer.frame_post_draw
	var im=root.get_texture().get_image()
	RenderingServer.render_loop_enabled=false
	var err=im.save_jpg(path+"/%03d.jpg"%n,.946)
	check(err==OK,"image saved")
	shots+=1
func rescued():rescues+=1;print("RESPAWN ",curr)
func rss():
	var f=FileAccess.open("/proc/self/status",FileAccess.READ)
	if not f:return 0
	for j in 100:
		var line=f.get_line()
		if line.begins_with("VmRSS:"):return line.split(":")[1].strip_edges().split(" ")[0].to_int()
	return 0
func go():
	if "--guest" not in OS.get_cmdline_user_args():
		printerr("This run needs -- --guest --free-mouse after the script name.")
		quit(2)
		return
	start=Time.get_ticks_msec()
	path=OS.get_environment("PLATES")
	v=DisplayServer.get_name()!="headless"
	if v and (not path.is_absolute_path() or not DirAccess.dir_exists_absolute(path)):
		printerr("Set PLATES to an empty absolute directory or pass --headless.")
		quit(2)
		return
	RenderingServer.render_loop_enabled=false
	g=load("res://scenes/Valley.tscn").instantiate()
	root.add_child(g)
	g.player.rescue.connect(rescued)
	g.s.aa=0
	g.s.vsync=0
	g.s.fps=2
	g.s.run_latch=1
	g.s.scale=100
	g.input.automove=true
	await process_frame
	while not g.book.complete:await process_frame
	var cam=g.camera
	var p=g.player
	var count=g.book.notes.size()
	var first=OS.get_environment("FIRST").to_int()
	var sites=OS.get_environment("SITES").to_int()
	var length=OS.get_environment("LENGTH").to_int()
	if not sites:sites=count
	if not length:length=360
	print("EXPEDITION ",sites," sites ",v," visual ",length," step")
	for j in range(first,first+sites):
		var i=posmod(41*j,count)
		curr=i
		var d=g.book.notes[i]
		var day=posmod(j*23+166,365)
		var hour=[8.46,10.1,7.12,13.71,16.52,17.71,14.23,11.1,5.93,19.12,8.86,17.18,23.998][(j/4+j)%13]
		if OS.has_environment("DRY"):hour=9.2
		g.s.quality=posmod(j,4)-1
		g.s.weather=0 if OS.has_environment("DRY") else posmod(j*3+j/5,5)
		g.s.language=posmod(j,2)
		g.s.large=posmod(j/2,2)
		g.s.reduce=posmod(j/8,2)
		g.s.cycle=1
		g.show_hud=j%13==4
		g.s.auto=posmod(j/3,2)
		g.input.test_move=Vector2.ZERO
		if j%6==3:g.nav.mark(i)
		if g.mode=="play":g.pause_game()
		g.choose_date(day,hour)
		var t=Time.get_ticks_msec()
		g.travel(i)
		await g.started
		var ms=Time.get_ticks_msec()-t
		check(g.mode=="play","mode")
		check(g.nav.seen(i) and g.nav.nearby==i and g.nav.closest==i,"discovery %s %s"%[g.nav.nearby,g.nav.closest])
		check(g.nav.tracked==-1,"auto unpin")
		check(g.quality==g.s.quality and g.sun.season==g.s.season,"detail and season")
		var error=Vector2(p.position.x,p.position.z).distance_to(g.book.positions[i])
		check(error<.94,"drop offset %.2f"%error)
		check(g.land.pending.is_empty(),"unfinished load")
		var pos=p.position
		for k in 35:await physics_frame
		check(p.is_on_floor() and not p.in_water,"floor or water")
		check(p.position.distance_to(pos)<.55,"drift")
		check(g.transition==0.,"fade")
		check(cam.position.is_finite() and cam.global_transform.basis.is_finite() and cam.boom>.11,"camera boom")
		check(g.sun.rain==.925 or g.s.weather!=4,"storm")
		await save_view(i+count*(j/count))
		if j%3==0:
			key(KEY_P)
			check(g.mode=="photo","photo mode")
			for k in 8:g.photo_change(k,1)
			for k in 7:await physics_frame
			key(KEY_ESCAPE)
			check(g.mode=="play" and not cam.photo and p.visible and g.crowd.visible,"exit photo")
		var walk=g.file.walk
		for k in length:
			if k==2:key(KEY_F)
			if k==37 and j%2==1:key(KEY_SHIFT)
			if k==95 or k==286:key(KEY_SPACE)
			if k==210:key(KEY_R)
			if k==254:key(KEY_SHIFT)
			if k==length-40 and g.input.latch:key(KEY_SHIFT)
			var a=.61*sin((k+j*8)*.0231)
			if k>length/2:a=1.37*sin((k+43*j)*.016)
			g.input.test_move=Vector2(sin(a),-cos(a)) if k<length-27 else Vector2.ZERO
			if k%11==7:cam.rotate_view(Vector2(.188*cos(k*.011),.041*sin(k*.035)))
			await physics_frame
			frames+=1
			check(g.mode=="play" and not g.land.read_failed,"still running")
			check(p.position.is_finite() and p.velocity.is_finite() and cam.position.is_finite() and cam.global_transform.basis.is_finite(),"coordinates")
			check(absf(p.position.y-g.book.cat.height(p.position.x,p.position.z))<57. and p.position.length()<2230.,"ground")
			check(g.sun.hours>=0. and g.sun.hours<24. and g.sun.rain>=0. and g.sun.rain<=1.,"rain and sky")
		if hour>23.995 and length>=200:check(g.s.date==posmod(day+1,365),"date advances")
		g.input.test_move=Vector2.ZERO
		print("CENSUS ",JSON.stringify([j,i,d.id,ms,g.s.quality,g.s.weather,day,hour,snappedf(error,.001),snappedf(g.file.walk-walk,.01),g.nav.total,g.land.active_count,Performance.get_monitor(Performance.OBJECT_COUNT),Performance.get_monitor(Performance.OBJECT_NODE_COUNT),OS.get_static_memory_usage(),rss(),Time.get_ticks_msec()-start]))
	if sites>=count:check(g.nav.total==count,"all discoveries")
	check(rescues==0,"rescues")
	watch=false
	print("CIRCUIT ",checks," checks ",failures," failures, frames ",frames,", distance ",g.file.walk,"m, ",g.nav.total," visits, ",shots," shots, ",rescues," recoveries, ",Time.get_ticks_msec()-start,"ms")
	g.close_game(0 if not failures else 1)
