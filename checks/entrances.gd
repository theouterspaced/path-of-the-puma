extends SceneTree
## Physical approach to every room, including the unfinished examples.
## Generate approaches from the same light volumes the runtime actually read.
const Rooms=preload("res://scripts/room_light.gd")
var survey=preload("res://scripts/catalog.gd").new()
var land=preload("res://scripts/landscape.gd").new()
var player=preload("res://scripts/runner.gd").new()
var model=preload("res://scripts/skin.gd").new()
var zones=[]
var good={}
var index:=-1
var running=false
var tries=0
var problems=0
var recovery=0
var ceilings=0
var calls=0
var floor_hit=0
var seen_portals=0
var mismatched=0
var rooms={}
var current
var origin=Vector3.ZERO
var move0=Vector3.ZERO
var step=0
var start=Vector3.ZERO
var row
var open=false
var best=.0
func _init():call_deferred("go")
func go():
	survey.build()
	model.load_data("puma",preload("res://materials/fur.gdshader"),survey.cloud)
	root.add_child(land)
	land.collision_test_only=true
	land.setup(survey,true)
	root.add_child(player)
	player.setup(survey,model)
	player.rescue.connect(func():recovery+=1;print("RESPAWN ",player.position))
	var light=Rooms.new()
	if not light.read(FileAccess.get_file_as_bytes("res://data/daylight.dat")):
		push_error("Cannot read daylight.dat")
		quit(1)
		return
	var d=light.data
	var groups={}
	for i in range(0,d.size(),light.STRIDE):
		if d[i+4]==0.:continue
		var mid=Vector2(d[i],d[i+1])
		var along=Vector2(d[i+2],d[i+3])
		var face=Vector2(-along.y,along.x)
		for j in roundi(d[i+9]):
			var centre=mid+face*d[i+5]*.5+along*d[i+10]*(j-(d[i+9]-1.)*.5)
			var grid=Vector2i((centre/36.).floor())*36+Vector2i(18,18)
			if not groups.has(grid):groups[grid]=[]
			groups[grid].append([int(i/light.STRIDE),j,centre,face,d[i+6],d[i+14]>=.999])
	var order=groups.keys()
	order.sort_custom(func(a,b):return a.y<b.y or (a.y==b.y and a.x<b.x))
	for grid in order:zones.append([grid.x,grid.y,groups[grid]])
	print("Testing ",zones.size()," clusters in 3D")
	zone()
func zone():
	index+=1
	if index>=zones.size():
		print("Complete ",tries," approaches. Blocked ",problems,". Rooms ",rooms.size()," entered ",good.size()," closed ",rooms.size()-good.size(),". Recoveries ",recovery," time ",Time.get_ticks_msec())
		for k in rooms:
			if not good.has(k):print("NO DOOR ",k," ",rooms[k])
		print("Headers ",seen_portals," finished portals. ",calls," ceiling probes ",ceilings," covered. ",floor_hit," heights skipped and ",mismatched," errors.")
		quit(int(rooms.size()!=3052 or rooms.size()!=good.size() or recovery>0 or problems or mismatched or seen_portals!=3705 or ceilings<=7409 or tries!=3724))
		return
	if index%60==0:print("Tested ",tries," blocked ",problems," rooms ",rooms.size()," time ",Time.get_ticks_msec())
	var item=zones[index]
	current=item[2]
	var p=Vector3(item[0],0.,item[1])
	p.y=survey.height(p.x,p.z)
	land.place(p)
	await physics_frame
	await physics_frame
	through()
func through():
	if not current:
		zone.call_deferred()
		return
	row=current.pop_back()
	rooms[row[0]]=row[2]
	tries+=1
	origin=Vector3(row[2].x,row[4],row[2].y)
	move0=-Vector3(row[3].x,.0,row[3].y)
	if row[5]:
		seen_portals+=1
		var side=move0.cross(Vector3.UP)
		for a in [-.27,.0,.27]:
			for t in [-.22,.0,.25]:
				var loc=origin+side*a+move0*t
				var lo=loc+Vector3.UP*.094
				var hi=loc+Vector3.UP*3.84
				var normal=player.cast(lo,hi)
				var actual=player.ceiling(lo,hi)
				calls+=1
				if actual:ceilings+=1
				if normal:
					var kind=normal.collider.shape_owner_get_owner(normal.collider.shape_find_owner(normal.shape)).shape
					if kind is HeightMapShape3D:floor_hit+=1
					elif not actual or normal.position.distance_squared_to(actual.position)>.0000001:mismatched+=1
				elif actual:mismatched+=1
	var point=origin-move0*.832
	player.drop(point.x,point.z,atan2(-move0.x,-move0.z),INF,land)
	start=player.position
	step=0
	best=-1.
	open=true
	running=true
func _physics_process(dt):
	if not running:return false
	step+=1
	player.step(dt,Vector3.ZERO if step<6 else move0,false,false,false)
	var approach=player.position-origin
	best=maxf(best,approach.dot(move0))
	if step==6:
		start=player.position
		if absf(approach.y)>1.04 or absf(approach.dot(move0))<.5:open=false
	if best>1.07 or step>65:
		var ok=best>1.07 and absf(approach.y)<.22 and open
		if ok:good[row[0]]=true
		else:
			problems+=1
			if problems<=25:print("FAIL ",row[0],".",row[1]," ",row[2]," ",start," => ",player.position," door ",origin," depth ",best)
		running=false
		through.call_deferred()
	return false
