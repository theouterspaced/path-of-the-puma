extends SceneTree
## Replay each visible route against the map and discovery code. Work with
## in-memory progress only. This test never opens a user's journey record.
const Book=preload("res://scripts/archive.gd")
const Navigation=preload("res://scripts/wayfinding.gd")
const Diary=preload("res://scripts/journey.gd")
var checks=0
var errors=0
var complete=0

func _init():
	call_deferred("run")

func require(ok:bool,detail):
	checks+=1
	if not ok:
		errors+=1
		if errors<10:printerr("FAIL ",detail)

func sample(t,i):
	return Vector3(t.at[i].x,t.height[i],t.at[i].y)

func restore(nav):
	var earlier=nav.trail
	var f=Diary.new()
	f.defaults()
	f.apply(JSON.parse_string(JSON.stringify(nav.file.data())))
	var current=Navigation.new()
	current.trail.records=earlier.records
	current.setup(nav.book,f)
	var copy=current.trail
	require(copy.active and copy.direction==earlier.direction and copy.section==earlier.section and copy.completed==earlier.completed,"Resume section")
	require(absf(copy.gap-earlier.gap)<.01 and current.total==nav.total,"Resume progress")

func closed():
	complete+=1

func circuit(book,which):
	var f=Diary.new()
	f.defaults()
	var nav=Navigation.new()
	nav.setup(book,f)
	var path=nav.trail
	require(not path.active and path.records.is_empty() and f.circuit.is_empty(),"Free exploration on a fresh profile")
	if not path.load_routes(book.positions):
		require(false,"Recordings unavailable")
		return
	var route=path.records[which]
	path.arrived.connect(closed)
	path.start(which,0)
	nav.update(sample(route,0),.0,true)
	var pin=Vector2(-1355.,1355.)
	nav.point(pin)
	var jumps=0
	var saved=0
	var count=0
	for leg in path.COUNT:
		var start=route.gates[leg]
		var end=route.gates[leg+1]
		require(path.section==leg and path.completed==leg,["Order",leg,path.section,path.completed])
		require(path.active and path.target()==route.stops[leg+1],["Destination",leg])
		if errors>7:return
		require(route.index[route.stops[leg]]==leg,["Reverse lookup",leg])
		restore(nav)
		saved+=1
		for i in range(start,end):
			var a=sample(route,i)
			var b=sample(route,i+1)
			var n=maxi(1,ceili(a.distance_to(b)/.63))
			for step in n:
				var p=a.lerp(b,(step+1.)/n)
				nav.update(p,.0)
				count+=1
				if path.active and path.section==leg:
					require(is_finite(path.gap) and path.gap>=.0 and path.offset<2.,["Matching",leg,i,path.offset])
			if i+1==route.jump:
				require(absf(path.jump_gap())<.42,"Stream takeoff")
				jumps+=1
		require(nav.seen(route.stops[leg+1]),["Visited",leg])
		require(path.completed==leg+1,["Arrival",leg,path.completed])
	require(jumps==1 and nav.total==104,"Jump and visit count")
	require(not path.active and complete==which+1 and f.circuit.is_empty(),"Closed circuit")
	require(nav.objective==pin and nav.present,"Pin survives a circuit")
	print("Direction ",which,"   changes ",path.completed,"   visits ",nav.total,"   restores ",saved,"   samples ",count)
	for i in path.COUNT:
		path.start(which,i)
		path.advance(sample(route,route.gates[i]),false)
		path.advance(Vector3(1302.,5.,-1315.),false)
		require(path.section==i and path.completed==0 and path.offset>7.,["Detour",which,i])
		path.leave()
		require(not path.active and f.circuit.is_empty(),"Leave")
	# Finishing a vertical drop or stepping just over the arrival boundary
	# should register without requiring a second horizontal movement.
	for leg in path.COUNT:
		var source=route.gates[leg]
		var target=route.gates[leg+1]
		var ground=sample(route,target)
		var note=route.stops[leg+1]
		for height in [4.25,45.]:
			if height>40.:
				if nav.file.visits.erase(nav.pages[note].id):nav.total-=1
			path.start(which,leg)
			nav.reset()
			nav.update(ground+Vector3.UP*height,.0,true)
			require(path.completed==0,["Above target",leg,height])
			nav.update(ground,.0)
			require(path.completed==1 and nav.seen(note),["Vertical arrival",leg,height])
		var r=clampf(.16*route.at[source].distance_to(route.at[target]),2.28,3.25)
		path.start(which,leg)
		path.advance(ground+Vector3.RIGHT*(r+.02))
		require(path.completed==0,["Outer edge",leg])
		path.advance(ground+Vector3.RIGHT*(r-.02))
		require(path.completed==1,["Inner edge",leg])
		path.leave()

func run():
	var book=Book.new()
	book.open()
	if book.error=="":book.begin()
	while book.error=="" and not book.finished():await process_frame
	require(book.error=="",book.error)
	if book.error=="":
		for i in 2:circuit(book,i)
		for trial in [null,"a",[1,2],[1,1,1.5,3],[0,1,0,-4],[0,-1,4,0],[0,0,0,INF],[0,0,0,NAN],[2,0,0,0],[1,1,104,1],[1,104,1,0],[0,[0],0,0]]:
			var f=Diary.new()
			f.defaults()
			f.apply({"visited":["hawkay"],"circuit":trial})
			require(f.circuit.is_empty() and f.visits.has("hawkay"),"Reject malformed route, retain visits")
	book.shutdown()
	print(checks," checks with ",errors," failures")
	quit(1 if errors else 0)
