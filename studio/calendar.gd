extends SceneTree
var cat=preload("res://scripts/catalog.gd").new()
var land=preload("res://scripts/landscape.gd").new()
var sun=preload("res://scripts/skies.gd").new()
var camera=Camera3D.new()
var folder=OS.get_environment("PLATES")+"/"
var points=[
	[-40,-275,6.,-2.965,.048,21.4],
	[14,-387,5.,-3.1,.117,19.4],
	[-270,-114,16.,-2.,.112,20.1],
	[-315,54,17.,-1.62,.079,21.],
	[355,78,17.,1.608,.089,20.],
	[59,399,12.,.167,.04,20.],
	[-74,207,14.,-.007,-.006,19.5]]
var test=OS.has_environment("VIEWS")
var cycles=[]
func _init():call_deferred("go")
func go():
	RenderingServer.render_loop_enabled=false
	root.msaa_3d=Viewport.MSAA_DISABLED
	seed(7632)
	cat.build()
	if not cat.valid:
		push_error(cat.failure)
		quit(1)
		return
	for node in [land,sun,camera]:root.add_child(node)
	sun.setup(cat)
	sun.set_quality(1 if test else 2)
	land.set_detail(1)
	land.setup(cat,true)
	sun.progress=12.9
	sun.run(.0)
	camera.near=.37
	camera.far=32200.
	camera.make_current()
	if test:
		for j in points.size():
			set_point(points[j])
			await physics_frame
			await physics_frame
			for units in [39,94]:
				await shoot(j,units,0,"%d-%03d.png"%[j,units])
	else:
		var n=OS.get_cmdline_user_args()[0].to_int()
		set_point(points[n])
		await physics_frame
		await physics_frame
		for stage in 4:
			if OS.has_environment("STAGE") and OS.get_environment("STAGE").to_int()!=stage:continue
			sun.season=stage
			for mode in 5:
				for units in 144:
					if units%3!=0 and (units<27 or units>47 and units<99 or units>117):continue
					if units%6!=0 and (units<27 or units>117):continue
					var stem="%02d-%03d.webp"%[mode+stage*5,units]
					if FileAccess.file_exists(folder+stem):continue
					await shoot(n,units,mode,stem)
	quit()
func set_point(p):
	var ground=cat.height(p[0],p[1])
	camera.position=Vector3(p[0],ground+p[2],p[1])
	camera.fov=p[5]
	camera.rotation=Vector3(-p[4],p[3],0.)
	land.place(camera.position)
func shoot(idx,units,m,name0):
	sun.hours=units/6.
	sun.rain=[.0,.0,.0,.402,.925][m]
	sun.cloudiness=[[.168,.087,.216,.322][sun.season],.0,.634,.392,.24][m]
	sun.refresh()
	RenderingServer.render_loop_enabled=true
	await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	RenderingServer.render_loop_enabled=false
	if test:img.save_png(folder+name0)
	else:
		img.convert(Image.FORMAT_RGB8)
		if img.save_webp(folder+name0,true,.80)!=OK:
			quit(2)
			return
	print(name0," ",camera.position," ",Time.get_ticks_msec())
