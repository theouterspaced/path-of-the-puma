extends RefCounted
## Falling water at the modelled fountains, spills and irrigation works.
## Each column has 11 lengths and nine vertices around its circumference.
const Digest=preload("res://scripts/gutters.gd")
const AXES=9
const WIDTH=108
const Y=Vector3.UP
class Stream:
	var arc:PackedVector3Array
	var bounds:AABB
	var frame:Transform3D
	var bottom:Vector3
	var source:Vector3
	var chute:Vector3
	var radius:float
	var middle:PackedVector3Array
	var motion:PackedVector3Array

	func init(points:PackedVector3Array)->bool:
		arc=points
		bounds=AABB(arc[0],Vector3.ZERO)
		for k in 12:
			var p=Vector3.ZERO
			for j in 9:
				var v=arc[9*k+j]
				if not v.is_finite() or v.length_squared()>5300000.:return false
				p+=v
				bounds=bounds.expand(v)
			middle.push_back(p/9.)
		source=middle[0]
		bottom=middle[11]
		var across=(arc[0]-source).slide(Y)
		radius=across.length()
		if radius<.019 or radius>.205:return false
		across=across.normalized()
		var direction=(bottom-source).slide(Y).normalized()
		if direction.length_squared()<.999 or absf(direction.dot(across))>.005:return false
		frame=Transform3D(Basis(across,Y,direction),source).affine_inverse()
		chute=frame*bottom
		if chute.z<.1 or chute.z>2.37 or chute.y>-.103 or chute.y< -4.:return false
		for i in 12:
			var t=float(i)/11.
			if (frame*middle[i]).distance_to(Vector3(.0,chute.y*t*t,chute.z*t))>.004:return false
			for k in 9:
				var dist=middle[i].distance_to(arc[9*i+k])
				if dist>radius+.0015 or dist<.006:return false
			var velocity=Vector3(.0,2.*t*chute.y,chute.z)
			motion.push_back(frame.basis.transposed()*velocity*sqrt(-4.905/chute.y))
		return true

var streams:Array[Stream]=[]
var points:PackedVector3Array
var joints:PackedInt32Array
var weights:PackedFloat32Array
var index:PackedInt32Array

func load_all()->bool:
	var seal=FileAccess.get_file_as_bytes("res://data/shallows.dat").slice(0,32)
	var player=FileAccess.get_file_as_bytes("res://data/puma.json")
	if seal.size()!=32 or player.size()<64 or player.size()>32768:return false
	seal.append_array(player)
	return read(FileAccess.get_file_as_bytes("res://data/outflow.dat"),Digest.digest(seal))

func read(buf:PackedByteArray,seal:PackedByteArray)->bool:
	if buf.size()<80 or buf.size()>1048576 or seal.size()!=32:return false
	if buf.slice(32,36).get_string_from_ascii()!="QJF1" or buf.slice(48,80)!=seal:return false
	if Digest.digest(buf.slice(32))!=buf.slice(0,32):return false
	var m=buf.decode_u32(36)
	var n=buf.decode_u32(40)
	var count=buf.decode_u32(44)
	if m<1 or m>256 or n<100 or n>8192 or count<384 or count>49152 or count%3:return false
	if buf.size()!=80+m*WIDTH*12+n*44+4*count:return false
	var at=80
	var fresh:Array[Stream]=[]
	for i in m:
		var s=Stream.new()
		if not s.init(buf.slice(at,at+WIDTH*12).to_vector3_array()):return false
		at+=WIDTH*12
		fresh.append(s)
	var v=buf.slice(at,at+n*12).to_vector3_array()
	at+=n*12
	var j=buf.slice(at,at+n*16).to_int32_array()
	at+=n*16
	var w=buf.slice(at,at+n*16).to_float32_array()
	var idx=buf.slice(at+n*16).to_int32_array()
	for i in n:
		if not v[i].is_finite() or v[i].length_squared()>3.:return false
		var sum=.0
		for k in range(i*4,i*4+4):
			if j[k]<0 or j[k]>=37 or not is_finite(w[k]) or w[k]<.0 or w[k]>1.0001:return false
			sum+=w[k]
		if absf(sum-1.)>.0001:return false
	for i in idx:
		if i<0 or i>=n:return false
	streams=fresh
	points=v
	joints=j
	weights=w
	index=idx
	return true
