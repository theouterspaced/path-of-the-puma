extends SceneTree
const PumaMotion=preload("res://scripts/puma.gd")
var shape
var raw=PackedFloat32Array()
var head=Node3D.new()
var rig
var m
var chosen=[]
func _init():call_deferred("go")
func go():
	root.add_child(head)
	var args=OS.get_cmdline_user_args()
	shape=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	rig=Skeleton3D.new()
	head.add_child(rig)
	for i in int(shape.count):rig.add_bone("body_"+str(i))
	var coat=MeshInstance3D.new()
	coat.name="Coat"
	coat.mesh=BoxMesh.new()
	rig.add_child(coat)
	for i in [1.3,2.41,4.47,6.2,9.65,11.65]:
		standing(i,0.)
	standing(1.27,1.)
	for j in 5:
		solver()
		for i in 9:
			var progress=i/8.
			m.rest=progress if j==0 else .0
			m.reach_out=progress if j==1 else .0
			m.wading=progress if j==2 else .0
			var air=sin(progress*PI) if j>=3 else .0
			m.frame(progress,.0 if j<2 else 1.4 if j==2 else 1.3 if j==3 else 10.,.055,air,(.5-progress)*12.,.0)
			record(["sit","stretch","water","hop","jump"][j],progress)
		m.free()
	var path=args[1]
	var p=FileAccess.open(path,FileAccess.WRITE)
	p.store_line(JSON.stringify([rig.get_bone_count(),chosen]))
	p.store_buffer(raw.to_byte_array())
	p.close()
	print("Tracked ",chosen.size()," poses ",raw.size()," numbers")
	quit()
func solver():
	m=PumaMotion.new()
	head.add_child(m)
	m.bind(rig,shape)
func standing(speed:float,bend:float):
	solver()
	var stride=m.length_at(speed)
	var n=stride*60./speed
	var start=ceili(n*3.)
	var steps=start+roundi(n)
	var step=roundi(maxf(1.,n/18.))
	var v=Vector3.FORWARD*speed/60.
	for i in steps:
		m.tick(1./60.,speed,0.,0.,bend,Transform3D(Basis.IDENTITY,v*(i+1)))
		if i>=start and (i-start)%step==0:
			record("prowl" if bend>0. else str(speed),m.clock)
	m.free()
func record(kind,u):
	chosen.append([kind,u])
	for i in rig.get_bone_count():
		var f:Transform3D=rig.get_bone_pose(i)
		var b=f.basis
		for v in [b.x,b.y,b.z,f.origin]:
			raw.append(v.x)
			raw.append(v.y)
			raw.append(v.z)
