extends RefCounted
## Small things close to the floor. The puma can stride right over them.
## The bounds use the final position of each cup, dish and sculpted lug.
const STRIDE=6
const CELL=4.
var data:=PackedFloat32Array()
var cells:Dictionary[Vector2i,Array]={}
static func cell(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func read(packet:PackedByteArray)->bool:
	if packet.size()<40 or packet.slice(0,4).get_string_from_ascii()!="QPW2":return false
	var count=packet.decode_u32(4)
	if count<1 or count>16384 or packet.size()!=40+count*STRIDE*4:return false
	var entries=packet.slice(40)
	var digest=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(entries)
	if digest.finish()!=packet.slice(8,40):return false
	var table=entries.to_float32_array()
	var index:Dictionary[Vector2i,Array]={}
	for i in range(0,table.size(),STRIDE):
		for j in STRIDE:
			if not is_finite(table[i+j]):return false
		var p=Vector3(table[i+1],table[i+3],table[i+2])
		if absf(p.x)>1446. or absf(p.z)>1446. or absf(p.y)>700.:return false
		if table[i]<.0 or table[i]>3. or table[i]!=floorf(table[i]):return false
		var h=table[i+4]-p.y
		if table[i+5]<.008 or table[i+5]>.137 or h<.018 or h>.249:return false
		var lo=cell(p-Vector3.ONE*2.26)
		var hi=cell(p+Vector3.ONE*2.26)
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				var k=Vector2i(x,z)
				if not index.has(k):index[k]=[]
				index[k].append(i)
	data=table
	cells=index
	return true

func nearby(location:Vector3,active:Array):
	active.clear()
	var k=cell(location)
	if not cells.has(k):return
	for i:int in cells[k]:
		if absf(data[i+3]-location.y)>.832:continue
		var x=location.x-data[i+1]
		var z=location.z-data[i+2]
		if x*x+z*z<5.1076:active.append(i)

func rise(active:Array,point:Vector3,margin:float,fade:float,top:float)->float:
	var need=.0
	for i:int in active:
		var h=data[i+4]+top-point.y
		if h<=need or point.y-data[i+3]<-.158:continue
		var x=point.x-data[i+1]
		var z=point.z-data[i+2]
		var gap=sqrt(x*x+z*z)-data[i+5]-margin
		if gap<fade:
			need=maxf(need,h*(1.-smoothstep(.0,fade,gap)))
	return need

# Find the closest reachable point outside the cluster of pots in
# a single step. Prefer to open the stance instead of crossing paws.
func foothold(active:Array,p:Vector3,side:Vector3,prior:Vector2,jars,vessels:Array)->Vector2:
	var n=Vector2(side.x,side.z).normalized()
	var target=Vector2(p.x,p.z)
	var hit=false
	var keep=prior.length_squared()>.00001
	for i:int in active:
		if absf(p.y-data[i+3])>.273:continue
		var x=p.x-data[i+1]
		var z=p.z-data[i+2]
		var radius=data[i+5]+.126
		if x*x+z*z<radius*radius:hit=true
		if keep and Vector2(x+prior.x,z+prior.y).length_squared()<pow(radius-.006,2.):keep=false
	# A step to the side of a cup can land against a storage jar. If
	# the jar would turn the foot back over the cup, use both outlines
	# in the same search so the full weight can come onto the pad.
	var borders:Array[Vector3]=[]
	if not vessels.is_empty():
		var site=p+Vector3(prior.x,.033,prior.y) if hit and keep else p+Vector3.UP*.033
		var push:Vector3=jars.pad_space(site,vessels)
		if (not hit or keep) and push.length_squared()>.000001:
			if rise(active,site+push-Vector3.UP*.033,.103,.007,.03)>.005:
				hit=true
				keep=false
		if hit and not keep:
			for i:int in vessels:
				var centre:Vector3=jars.base(i)
				var size:Vector2=jars.section(i)
				if p.y<centre.y-.151 or p.y>centre.y+size.y+.047:continue
				var gap=Vector2(centre.x-p.x,centre.z-p.z)
				if gap.length_squared()>(size.x+.425)*(size.x+.425):continue
				borders.append(Vector3(centre.x,centre.z,size.x+.096))
	if hit and keep:return prior
	if not hit:return Vector2.ZERO
	var best=INF
	var move=Vector2.ZERO
	for j in 24:
		var axis=n.rotated(j*PI/12.)
		var span=.0
		var next=.0
		for race in 5:
			var from=target+axis*span
			next=span
			for i:int in active:
				if absf(p.y-data[i+3])>.273:continue
				var x=from.x-data[i+1]
				var z=from.y-data[i+2]
				var radius=data[i+5]+.124
				var depth=radius*radius-x*x-z*z
				if depth<.0:continue
				var along=x*axis.x+z*axis.y
				next=maxf(next,span-along+sqrt(along*along+depth)+.004)
			for border in borders:
				var dx=from.x-border.x
				var dz=from.y-border.y
				var room=border.z*border.z-dx*dx-dz*dz
				if room<.0:continue
				var drift=dx*axis.x+dz*axis.y
				next=maxf(next,span-drift+sqrt(drift*drift+room)+.004)
			if next<=span or next>.338:break
			span=next
		var into=axis.dot(n)
		var cost=next+.658*prior.distance_to(next*axis)-.19*into*next
		cost+=4.78*maxf(.0,next-.236)+2.63*maxf(.0,-into*next-.043)+.41*maxf(.0,into*next-.147)
		if cost<best:
			best=cost
			move=axis*minf(next,.315)
	return move
