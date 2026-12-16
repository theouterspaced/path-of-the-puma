extends SceneTree
## Scripted collision and camera probes. Route order determines orbit motion.
## Run the entire list for the reference result. Arguments select named cases.
var survey=preload("res://scripts/catalog.gd").new()
var land=preload("res://scripts/landscape.gd").new()
var player=preload("res://scripts/runner.gd").new()
var lens=preload("res://scripts/orbit.gd").new()
var model=preload("res://scripts/skin.gd").new()
var running:=false
var walks={}
var keys=[]
var index=-1
var travelled=0.
var paths=[]
var new_goal=0
var current=""
var distance=INF
var stuck=0.
var elapsed=0.
var legs=0
var resets=0
var attempts=0
var leapt=0
var failures=0
var cams=0.
var max_s=0.
var stats={}
var suspect=[]
var last_eye=Vector3.ZERO
var last_view=Vector3.ZERO
var last_occ=0
var test=PhysicsRayQueryParameters3D.create(Vector3.UP,Vector3.DOWN,1)
var width=PhysicsShapeQueryParameters3D.new()
var space
func hidden(spot:Vector3)->bool:
	var eye=lens.position
	var loc=lens.basis.transposed()*(spot-eye)
	var t=-tan(deg_to_rad(lens.fov*.5))*loc.z
	if absf(loc.y)>t or loc.z>-.06 or absf(loc.x)>t*1.777:return true
	test.from=eye
	test.to=spot
	return not space.intersect_ray(test).is_empty()

func study():
	var q=player.coat.global_position
	var c=q+Vector3.UP*.469
	var occluded=hidden(c)
	var all_hidden=occluded and hidden(q+player.forward()*.521+Vector3.UP*.662) and hidden(c-player.forward()*.318)
	var arc=rad_to_deg(last_view.angle_to(lens.basis.z))
	var delta=lens.position.distance_to(last_eye)
	var speed=player.real_speed
	var motion="orbit" if index%3==0 else "travel"
	if not stats.has(motion):stats[motion]=[0,0,0,0,0,0,0,.0,.0,0,0,0]
	var tally=stats[motion]
	tally[0]+=1
	if occluded:tally[1]+=1
	if all_hidden:tally[2]+=1
	if delta>.87:tally[3]+=1
	if delta>1.37:tally[4]+=1
	if arc>10.:tally[5]+=1
	if arc>16.:tally[6]+=1
	tally[7]=maxf(tally[7],delta)
	tally[8]=maxf(tally[8],arc)
	if all_hidden:last_occ+=1
	else:last_occ=0
	tally[9]=maxi(tally[9],last_occ)
	width.transform=Transform3D(Basis.IDENTITY,lens.position)
	var bad=not space.intersect_shape(width,1).is_empty()
	if bad:tally[10]+=1
	if player.air>.731:tally[11]+=1
	if bad or all_hidden or delta>1.37 or arc>16.:
		if suspect.size()<26000:suspect.append([current,tick,motion,q.x,q.y,q.z,delta,arc,speed,player.yaw,lens.yaw,lens.elevation,lens.boom,occluded,all_hidden,bad,lens.position.x,lens.position.y,lens.position.z])
		if suspect.size()<11:print("problem ",suspect[-1])
	last_eye=lens.position
	last_view=lens.basis.z

var snags=0
var tick=0
func _init():call_deferred("go")
func go():
	survey.build()
	model.load_data("puma",preload("res://materials/fur.gdshader"),survey.cloud)
	root.add_child(land)
	land.collision_test_only=true
	land.setup(survey,true)
	root.add_child(player)
	player.setup(survey,model)
	player.rescue.connect(func():resets+=1;print("RESPAWN ",current,player.position))
	root.add_child(lens)
	lens.setup(player,survey)
	space=root.get_world_3d().direct_space_state
	var eye=SphereShape3D.new()
	eye.radius=.071
	width.shape=eye
	width.collision_mask=1
	var args=OS.get_cmdline_user_args()
	var routefile=ProjectSettings.globalize_path("res://").path_join("../checks/routes.json").simplify_path()
	walks=JSON.parse_string(FileAccess.get_file_as_string(routefile))
	if not walks is Dictionary or walks.is_empty():
		push_error("Missing traversal cases")
		quit(1)
		return
	keys=walks.keys() if args.is_empty() else Array(args)
	for id in keys:
		if not walks.has(id) or walks[id].size()<2:
			push_error("Invalid route "+str(id))
			quit(1)
			return
	print("Checking ",len(keys)," walks")
	next()
func next():
	index+=1
	if index>=keys.size():
		print("REPORT ",stats)
		print("Camera alerts ",suspect.size())
		var dest=OS.get_environment("QOSQO_CHECK_OUTPUT")
		if dest.is_absolute_path():
			var log=FileAccess.open(dest.path_join("camera.json"),FileAccess.WRITE)
			if not log:
				push_error("Could not write camera report")
				quit(1)
				return
			log.store_string(JSON.stringify([stats,suspect]))
			log.close()
		print("FINISHED ",index," paths, ",legs," legs / ",int(player.walked)," m, ",snags," snags, ",failures," blocked, ",resets," recoveries, time ",Time.get_ticks_msec()," ms")
		quit(int(resets+snags+failures>0 or not suspect.is_empty()))
		return
	current=keys[index]
	paths=[]
	for pt in walks[current]:paths.append(Vector3(pt[0],0.,pt[1]))
	var p=paths[0]
	land.place(p)
	running=false
	await physics_frame
	await physics_frame
	var n=paths[1]-p
	var start=walks[current][0]
	player.drop(p.x,p.z,atan2(-n.x,-n.z),start[2] if start.size()==3 else INF,land)
	lens.snap(player.yaw)
	last_eye=lens.position
	last_view=lens.basis.z
	last_occ=0
	if index%20==0:print("progress ",index," ",stats)
	elapsed=0.
	travelled=player.walked
	new_goal=1
	distance=INF
	attempts=0
	leapt=0
	cams=3.5
	stuck=0.
	max_s=0.
	tick=0
	running=true
func _physics_process(dt):
	if not running:return false
	tick+=1
	elapsed+=dt
	var goal:Vector3=paths[new_goal]
	var d=goal-player.position
	d.y=0
	var r=d.length()
	if r<.789:
		next_leg(false)
		return false
	if r+.096<distance:
		stuck=0.
		distance=r
	else:stuck+=dt
	if stuck>.879 or elapsed>650.:
		attempts+=1
		if attempts>2 or elapsed>650.:
			print("BLOCK ",current," ",new_goal," ",player.position," aiming ",goal," dist ",r," height ",player.position.y-player.altitude)
			failures+=1
			player.position+=d.normalized()*2.48
			player.position.y=survey.height(player.position.x,player.position.z)+.13
			player.velocity=Vector3.ZERO
			attempts=0
			distance=INF
			stuck=0.
			max_s+=1.
			if max_s>7. or elapsed>650.:next_leg(true)
			return false
		if attempts==1:
			print("LEAP ",current," ",new_goal," ",player.position," goal ",goal)
			snags+=1
		player.jump()
		leapt+=1
		stuck=0.
	var dir=Vector3.ZERO if tick<10 else d.normalized()
	var sprint=r>5.7 or attempts>0
	if r<2.5 and attempts<=0:dir*=minf(1.,r*.73)
	player.step(dt,dir,sprint,false,false)
	if index%3==0:
		lens.rotate_view(Vector2(.0187*sin(tick*.0077+index),.0046*sin(tick*.0217+index)))
	lens.advance(dt)
	study()
	cams=minf(cams,lens.boom)
	land.prioritize(player.position)
	if not land.pending.is_empty():land.pump(41000)
	if not player.position.is_finite() or not lens.position.is_finite():
		print("INVALID ",current," ",player.position)
		quit(2)
	return false
func next_leg(skip):
	new_goal+=1
	attempts=0
	stuck=.0
	legs+=1
	distance=INF
	if new_goal>=paths.size() or skip:
		running=false
		print("END ",current," ",int(player.walked-travelled)," m  jumps ",leapt,"  camera ",snappedf(cams,.01)," m  ",Time.get_ticks_msec())
		next.call_deferred()
