extends RefCounted
## Optional circuits recorded from real player movement. A trace provides
## directions only. It never drives the puma, marks a place or moves a pin.
const RESOURCE="res://data/trail.json"
const CHECK="2af6d3451f5a24c7039628b5c86955b93dac1aab0e38a8c534618895d0e1d5c9"
const COUNT=104
const SIZE_LIMIT=750000

class Track:
	var stops=PackedInt32Array()    # Section → place in the guide.
	var index=PackedInt32Array()    # Place → section in this direction.
	var gates=PackedInt32Array()    # Vertex at each scheduled visit.
	var at=PackedVector2Array()
	var height=PackedFloat32Array()
	var distance=PackedFloat32Array()
	var jump=-1
	var jump_section=-1
	var spans:Array[Rect2]=[]
	var total=.0

	func build(data,locations:PackedVector2Array)->bool:
		# Files have already passed a whole-file hash. Recheck against the
		# loaded guide so an edited city cannot silently shift every pin.
		if data.test or data.jumps.size()!=1 or locations.size()!=COUNT:return false
		stops=PackedInt32Array(data.order)
		gates=PackedInt32Array(data.stage)
		if stops.size()!=COUNT+1 or gates.size()!=COUNT+1:return false
		if stops[0]!=0 or stops[COUNT]!=0 or gates[0]!=0:return false
		var n=data.path.size()/4
		if gates[COUNT]!=n-1 or n<COUNT*2 or n>18500:return false
		at.resize(n)
		height.resize(n)
		distance.resize(n)
		for j in n:
			var i=j*4
			at[j]=Vector2(data.path[i],data.path[i+1])*.01
			height[j]=float(data.path[i+2])*.01
			distance[j]=float(data.path[i+3])*.01
			if j>0 and (distance[j]<distance[j-1] or at[j].distance_squared_to(at[j-1])>42.):return false
		if distance[0]!=.0 or at[0].distance_to(at[n-1])>2.:return false
		jump=int(data.jumps[0])
		total=distance[n-1]
		index.resize(COUNT)
		index.fill(-1)
		for leg in COUNT:
			var note=stops[leg]
			if note<0 or note>=COUNT or index[note]!=-1:return false
			index[note]=leg
			var start=gates[leg]
			var end=gates[leg+1]
			if end<=start or end>=n:return false
			if at[start].distance_to(locations[note])>2.1:return false
			if end-start<1 or distance[end]-distance[start]<2.:return false
			var rect=Rect2(at[start],Vector2.ZERO)
			for j in range(start+1,end+1):rect=rect.expand(at[j])
			spans.append(rect)
			if jump>=start and jump<end:jump_section=leg
		return jump_section>=0 and total>20000. and total<25000.

	func length_of(leg:int)->float:
		return distance[gates[leg+1]]-distance[gates[leg]]

	func sample(leg:int,d:float)->Vector2:
		var a=gates[leg]
		var b=gates[leg+1]
		if d<=distance[a]:return at[a]
		if d>=distance[b]:return at[b]
		var j=clampi(distance.bsearch(d),a+1,b)
		var f=(d-distance[j-1])/maxf(.0001,distance[j]-distance[j-1])
		return at[j-1].lerp(at[j],clampf(f,0.,1.))

var records:Array[Track]=[]
var record:Track
var direction=0
var section=0
var completed=0
var active=false
var unavailable=false
var progress=.0
var gap=.0
var offset=.0
var closest=Vector2.ZERO
var segment=-1
var previous=Vector2.INF
var radius_squared=.0
var file
signal changed
signal arrived

func load_routes(locations:PackedVector2Array)->bool:
	if not records.is_empty():return true
	if unavailable:return false
	unavailable=true
	var fp=FileAccess.open(RESOURCE,FileAccess.READ)
	if not fp or fp.get_length()>SIZE_LIMIT:return false
	var data=fp.get_as_text()
	if data.sha256_text()!=CHECK:return false
	var archive=JSON.parse_string(data)
	if not archive is Array or archive.size()!=2:return false
	var a=Track.new()
	var b=Track.new()
	if not a.build(archive[0],locations) or not b.build(archive[1],locations):return false
	for i in COUNT:
		if a.stops[i]!=b.stops[COUNT-i]:return false
	records.assign([a,b])
	unavailable=false
	return true

func setup(diary,locations:PackedVector2Array):
	file=diary
	# Cold starts stay independent of route data until the player asks.
	var memory=file.circuit
	if memory.size()!=4:return
	if not load_routes(locations):
		file.circuit=[]
		return
	direction=int(memory[0])
	section=int(memory[1])
	completed=int(memory[2])
	active=true
	prepare()
	progress=clampf(memory[3],.0,record.length_of(section))
	gap=record.length_of(section)-progress
	sync()

func prepare():
	record=records[direction]
	progress=.0
	offset=.0
	gap=record.length_of(section)
	segment=record.gates[section]
	closest=record.at[segment]
	previous=Vector2.INF
	var end=record.gates[section+1]
	# Small courtyards have consecutive stops only a few metres apart.
	# Keep capture discs separate even when large guide radii overlap.
	var spacing=record.at[end].distance_to(record.at[record.gates[section]])
	var radius=clampf(.16*spacing,2.28,3.25)
	radius_squared=radius*radius

func start(which:int,leg:int):
	if records.size()!=2 or which<0 or which>1 or leg<0 or leg>=COUNT:return
	direction=which
	section=leg
	completed=0
	active=true
	prepare()
	sync()
	changed.emit()

func leave():
	active=false
	record=null
	file.circuit=[]
	changed.emit()

func sync():
	file.circuit=[direction,section,completed,progress] if active else []

func advance(pos:Vector3,allowed:=true):
	if not active:return
	var xz=Vector2(pos.x,pos.z)
	# Arrival is a three-dimensional test on every tick, even on a
	# vertical landing. Only the polyline search is rate limited.
	var end=record.gates[section+1]
	if allowed and xz.distance_squared_to(record.at[end])<=radius_squared and absf(pos.y-record.height[end])<4.:
		completed+=1
		if completed>=COUNT:
			leave()
			arrived.emit()
			return
		section=(section+1)%COUNT
		prepare()
		locate(xz,pos.y)
		sync()
		changed.emit()
	elif previous.distance_squared_to(xz)>=.0144:
		locate(xz,pos.y)
		file.circuit[3]=progress

func locate(pos:Vector2,altitude:float):
	# Match only the current section. At a fork or an alley doubled back
	# on itself, favour continuity without preventing a detour or shortcut.
	var begin=record.gates[section]
	var end=record.gates[section+1]
	var last=record.distance[begin]+progress
	var continuity=previous!=Vector2.INF and previous.distance_squared_to(pos)<16. and offset<7.
	var best=INF
	var found=last
	for i in range(begin,end):
		var a=record.at[i]
		var diff=record.at[i+1]-a
		var f=clampf((pos-a).dot(diff)/maxf(.00001,diff.length_squared()),.0,1.)
		var q=a+diff*f
		var error0=q.distance_squared_to(pos)
		if error0>best:continue
		var rise=absf(lerpf(record.height[i],record.height[i+1],f)-altitude)
		var d=lerpf(record.distance[i],record.distance[i+1],f)
		error0+=minf(9.,maxf(.0,rise-1.)*.82)
		if continuity:error0+=minf(5.2,maxf(.0,absf(d-last)-1.7)*.48)
		if error0<best:
			best=error0
			segment=i
			closest=q
			found=d
	previous=pos
	offset=pos.distance_to(closest)
	progress=maxf(.0,found-record.distance[begin])
	gap=maxf(.0,record.distance[end]-found)

func along()->float:
	return record.distance[record.gates[section]]+progress
func jump_gap()->float:
	if record.jump_section!=section:return INF
	return record.distance[record.jump]-along()
func target()->int:
	return record.stops[section+1]
