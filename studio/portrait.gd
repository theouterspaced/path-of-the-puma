extends SceneTree
var cat=preload("res://scripts/catalog.gd").new()
var land=preload("res://scripts/landscape.gd").new()
var sun=preload("res://scripts/skies.gd").new()
var p=preload("res://scripts/runner.gd").new()
var camera=preload("res://scripts/orbit.gd").new()
var animal=preload("res://scripts/skin.gd").new()
var data=preload("res://scripts/residents.gd").new()
var crowd=preload("res://scripts/crowd.gd").new()
var fx=preload("res://scripts/atmosphere.gd").new()
var traces=preload("res://scripts/traces.gd").new()
var shots=[]
var ready=false
var count=0
var frame=0
var row
var final
func _init():call_deferred("go")
func go():
	RenderingServer.render_loop_enabled=false
	final=OS.has_environment("FINAL")
	root.msaa_3d=Viewport.MSAA_4X if final else Viewport.MSAA_DISABLED
	shots=JSON.parse_string(OS.get_cmdline_user_args()[0])
	seed(1547)
	cat.build()
	if not cat.valid:
		push_error(cat.failure)
		quit(1)
		return
	data.prepare(cat)
	for node in [land,sun,p,camera,crowd,fx,traces]:root.add_child(node)
	crowd.setup(data,cat)
	crowd.set_quality(2)
	animal.load_data("puma",preload("res://materials/fur.gdshader"),cat.cloud)
	cat.materials[101]=animal.material
	sun.setup(cat)
	sun.set_quality(2 if final else 1)
	land.set_detail(2 if final else 1)
	land.setup(cat,true)
	p.setup(cat,animal)
	camera.setup(p,cat)
	fx.prepare(p,cat)
	traces.prepare(p,cat)
	next()
func next():
	RenderingServer.render_loop_enabled=false
	if count==shots.size():quit();return
	row=shots[count]
	var at=Vector3(row[1],cat.height(row[1],row[2]),row[2])
	land.place(at)
	await physics_frame
	await physics_frame
	var level=row[13] if row.size()>13 else INF
	if level==-1000.:
		var h=p.cast(at+Vector3.UP*29.,at-Vector3.UP*3.)
		level=h.position.y if h else INF
	p.drop(row[1],row[2],row[3]+row[4],level,land)
	sun.hours=row[5];sun.rain=row[6]
	sun.run(0.)
	sun.progress=11.9
	sun.run(.01)
	sun.refresh()
	crowd.time=43.123
	for i in 16:crowd.advance(.031,p.position,p.position,sun.hours,sun.rain)
	traces.reset();fx.reset()
	camera.snap(row[3],.21)
	frame=0
	ready=true
func _physics_process(dt):
	if not ready:return false
	frame+=1
	p.step(dt,Vector3.ZERO,false,false,false,Vector2(row[11],row[12]))
	if frame>=30:
		ready=false
		var forward=Basis(Vector3.UP,row[3])*Vector3.FORWARD
		var right=forward.cross(Vector3.UP)
		camera.fov=row[7]
		var pitch=row[8]
		var d=row[9]
		var offset=right*row[10]
		var target=p.position+Vector3.UP*.47
		var dir=forward*cos(pitch)-Vector3.UP*sin(pitch)
		camera.position=target-dir*d-offset
		camera.look_at(target-offset,Vector3.UP)
		fx.advance(.05,camera.position,sun)
		traces.advance(.1,sun)
		save()
	return false
func save():
	RenderingServer.render_loop_enabled=true
	for i in (3 if final else 2):await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	print(row[0]," | ",p.position," norm ",p.up," | ",camera.position," ms ",Time.get_ticks_msec())
	if img.save_png(OS.get_environment("PLATES")+"/"+str(row[0])+".png")!=OK:
		quit(2)
		return
	count+=1
	next.call_deferred()
