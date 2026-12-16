extends RefCounted
## Clearance along paths and around workplaces. Most cells are empty.
## Keep the distance lookup independent of the visual streaming radius.
var index:=PackedInt32Array()
var pixels:=PackedByteArray()
var count:=0

func prepare():
	var f=FileAccess.open("res://data/clearance.dat",FileAccess.READ)
	if not f:return false
	var decoded=preload("res://scripts/catalog.gd").unpack(f)
	if decoded.size()<4:return false
	count=decoded.decode_u32(0)
	if decoded.size()!=4+293*count:return false
	index.resize(720*720)
	index.fill(-1)
	for j in count:
		var key=decoded.decode_u32(4+j*4)
		if key>=index.size():return false
		index[key]=j*289
	pixels=decoded.slice(4+4*count)
	return true

func free_at(p:Vector3) -> float:
	var x=p.x*4.+5760.
	var z=p.z*4.+5760.
	var col=int(x)
	var row=int(z)
	if col<0 or row<0 or col>=11520 or row>=11520 or pixels.is_empty():return 1.02
	var offset=index[(row>>4)*720+(col>>4)]
	if offset<0:return 1.02
	var i=offset+(row&15)*17+(col&15)
	x-=col
	return .01*lerpf(lerpf(pixels[i],pixels[i+1],x),lerpf(pixels[i+17],pixels[i+18],x),z-row)

func within(anchor:Vector3,p:Vector3,space:float) -> Vector3:
	var far=anchor.distance_squared_to(p)
	if far<.000009:return p
	# A long step away from the centreline may cross a narrow barrier.
	if far>.931 and free_at(anchor.lerp(p,.5))<space:
		p=anchor.lerp(p,.5)
	var room=free_at(p)
	if room>=space:return p
	# Retain as much motion along the obstacle as possible.
	var normal=Vector3(free_at(p+Vector3.RIGHT*.164)-free_at(p-Vector3.RIGHT*.164),
			.0,free_at(p+Vector3.BACK*.164)-free_at(p-Vector3.BACK*.164))
	if normal.length_squared()>.0021:
		var candidate=p+normal.normalized()*(space-room+.027)
		if free_at(candidate)>=space-.025:return candidate
	var low=anchor
	for j in 5:
		var mid=low.lerp(p,.5)
		if free_at(mid)>=space:low=mid
		else:p=mid
	return low

func paths_from(point:Vector3,margin:float) -> PackedVector3Array:
	# Test the whole stride, including low obstacles such as baskets.
	# The small fan is cached on the first encounter at each workplace.
	var paths:=PackedVector3Array()
	for j in 36:
		var a=j*(TAU/36.)
		var dir=Vector3(sin(a),.0,cos(a))
		var reach=.0
		for k in range(1,9):
			if free_at(point+dir*(k*.131))<margin+.001:break
			reach=k*.131
		if reach>.38:paths.append(dir*reach)
	return paths
