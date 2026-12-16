extends SceneTree
## Send the same upward jump probe over open ground and under a two-sided
## lintel on the same static body. The engine must skip only the hillside.
var checks=0
var errors=0
const Runner=preload("res://scripts/runner.gd")
const Y=Vector3.UP
const SLOPES=[.0,.08,.124,.18,.27,.4,.66,.82]
const HEIGHTS=[INF,.938,1.013,1.084,1.15,1.29]

func _init():
	call_deferred("run")

func cell(grade:float,overhead:float,location:Vector3,reverse:bool):
	var tile=StaticBody3D.new()
	tile.position=location
	var land=CollisionShape3D.new()
	var ground=HeightMapShape3D.new()
	ground.map_width=7
	ground.map_depth=7
	var heights=PackedFloat32Array()
	for j in 7:
		for i in 7:heights.append((i-3)*grade)
	ground.map_data=heights
	land.shape=ground
	tile.add_child(land)
	if is_finite(overhead):
		var a=Vector3(-2.,overhead,-2.)
		var b=Vector3(2.,overhead,-2.)
		var c=Vector3(2.,overhead,2.)
		var d=Vector3(-2.,overhead,2.)
		var shell=ConcavePolygonShape3D.new()
		shell.backface_collision=true
		shell.set_faces(PackedVector3Array([a,d,b,b,d,c] if reverse else [a,b,d,d,b,c]))
		var lintel=CollisionShape3D.new()
		lintel.shape=shell
		tile.add_child(lintel)
	root.add_child(tile)

func run():
	var runner=Runner.new()
	runner.collision_layer=2
	runner.collision_mask=1
	runner.query=PhysicsRayQueryParameters3D.create(Vector3.ZERO,Y,1)
	runner.query.hit_back_faces=true
	runner.motion={"push":.0}
	root.add_child(runner)
	var trials=[]
	for surface in 2:
		for i in SLOPES.size():
			for j in HEIGHTS.size():
				var at=Vector3(8*i+12.,230.31 if surface else -12.6,8*j+68*surface)
				cell(SLOPES[i],HEIGHTS[j],at,surface==1)
				trials.append([at,SLOPES[i],HEIGHTS[j]])
	await physics_frame
	await physics_frame
	var dt=1./60.
	for row in trials:
		for angle in 16:
			runner.position=row[0]
			runner.yaw=TAU*angle/16.
			for sprint in [true,false]:
				runner.real_speed=11.6 if sprint else .0
				var impulse=8.69 if sprint else 7.97
				var cap=.969 if sprint else 1.062
				runner.velocity=Y*impulse
				var expected=clampf((row[2]-cap)/dt,.0,impulse)
				runner.bound_flight(runner.forward()*runner.real_speed,dt)
				checks+=1
				if not is_finite(runner.velocity.y) or absf(runner.velocity.y-expected)>.012:
					errors+=1
					if errors<=6:printerr("Unexpected jump ",row," bearing ",angle," sprint ",sprint," expected ",expected," got ",runner.velocity.y)
	print("Takeoff | ",checks," checks | ",errors," failures")
	quit(1 if errors else 0)
