extends RefCounted
## Project the longitudinal edges of each falling stream against a skin
## driven by the same 37 joints as the visible model. Only update in the
## immediate vicinity of a spout. Work near zero even on the high slopes.
# The small facets of a paw or ear have areas of just a few square
# millimetres. Use a local scale for the segment tests so these pass
# the engine's absolute parallelism tolerance at glancing incidence.
const UNITS=32.
const Water=preload("res://scripts/outflow.gd")
const Y=Vector3.UP
class Hit:
	var t:=2.
	var point:Vector3
	var normal:Vector3
	var rest:Vector3
	var velocity:Vector3
	var center:Vector3
	var face:int
	var blend:Vector3

class Contact:
	var stream:Water.Stream
	var hits:Array[Hit]=[]
	var amount:=.0
	var first:Hit
	var axis:Vector3
	var tip:Vector3
	var speed:float
	var center:Vector3
	var rest:Vector3
	var clear:=true
	var bound:AABB
	func prepare(w:Water.Stream):
		stream=w
		bound=w.bounds.grow(1.618)
		for j in 10:hits.append(Hit.new())
	func clear_hits():
		for h in hits:h.t=2.
		amount=.0
		clear=true
		first=null

class Patch:
	var center:Vector3
	var radius:float
	var parts:PackedInt32Array
	var anchors:PackedInt32Array
	var ranges:PackedVector2Array
	var start:int
	var end:int
	var root:int
	func bind(data:Water,block:int):
		start=3*((data.index.size()/3*block)/128)
		end=3*((data.index.size()/3*(block+1))/128)
		var used={}
		for k in range(start,end):
			used[data.index[k]]=true
		parts=PackedInt32Array(used.keys())
		var sum:=Vector3.ZERO
		var lo=PackedFloat32Array()
		var hi=PackedFloat32Array()
		lo.resize(37)
		lo.fill(1.)
		hi.resize(37)
		var included=PackedFloat32Array()
		included.resize(37)
		for i in parts:
			sum+=data.points[i]
			included.fill(.0)
			for k in range(i*4,i*4+4):
				included[data.joints[k]]+=data.weights[k]
			for j in 37:
				lo[j]=minf(lo[j],included[j])
				hi[j]=maxf(hi[j],included[j])
		center=sum/float(parts.size())
		for i in parts:radius=maxf(radius,center.distance_to(data.points[i]))
		radius+=.0025
		var importance=-1.
		for j in 37:
			if hi[j]+lo[j]>importance:
				root=j
				importance=hi[j]+lo[j]
		for j in 37:
			if j!=root and hi[j]>.0:
				anchors.push_back(j)
				ranges.push_back(Vector2(lo[j],hi[j]))

	# At the centre, each joint contributes its weighted displacement
	# from the principal joint. Enclose all allowed weights, then grow
	# by the furthest resting vertex. Joint rotations preserve distance.
	func reaches(m:Array[Transform3D],edge:float,reach:float,down:float,incl:float,margin:float)->bool:
		var origin=m[root]*center
		var lo=origin
		var hi=origin
		for i in anchors.size():
			var d=m[anchors[i]]*center-origin
			var r=ranges[i]
			var a=d*r.x
			var b=d*r.y
			lo+=a.min(b)
			hi+=a.max(b)
		var rad=radius+edge
		if lo.x>rad or hi.x< -rad or lo.y>rad or hi.y<down-rad or lo.z>reach+rad or hi.z< -rad:return false
		var add=margin*rad
		return hi.z+hi.y*incl>=-add and lo.z+lo.y*incl<=reach*.25+add

var patches:Array[Patch]=[]
var stamp:PackedInt32Array
var series=0
var pieces=0
var vertex_count=0

var contacts:Array[Contact]=[]
var raw:Water
var skin:=PackedVector3Array()
var planes:=PackedByteArray()
var points:=PackedVector3Array()
var faces:=PackedInt32Array()
var joints:Array[Transform3D]=[]
var clip:TriangleMesh
var inside:Transform3D
var outside:Transform3D
var path:PackedVector3Array
var candidates:=0
var slice:=0
var shots:=0
var tags:=0
func prepare(data:Water):
	raw=data
	skin.resize(raw.points.size())
	planes.resize(skin.size())
	stamp.resize(skin.size())
	for j in 128:
		var patch=Patch.new()
		patch.bind(raw,j)
		patches.append(patch)
	joints.resize(37)
	points.resize(raw.index.size())
	faces.resize(raw.index.size()/3)
	path.resize(108)
	for stream in data.streams:
		var ref=Contact.new()
		ref.prepare(stream)
		contacts.append(ref)

func surface(rig:Skeleton3D,stream:Water.Stream,complete:=false)->bool:
	# Opposite planes in a frame aligned with the stream, plus the
	# tangent to the middle of the arc and the chord of the whole arc.
	inside=stream.frame
	outside=inside.affine_inverse()
	var basis=inside*rig.global_transform
	for j in 37:joints[j]=basis*rig.get_bone_pose(j)
	var rest=raw.points
	var idx=raw.index
	var bone=raw.joints
	var w=raw.weights
	var low=stream.chute.y
	var span=stream.chute.z
	var inv=-span/low
	var r=stream.radius+.009
	var margin=r*sqrt(1.+inv*inv)
	var n=0
	series+=1
	for patch in patches:
		if not complete and not patch.reaches(joints,r,span,low,inv,margin/r):continue
		pieces+=1
		for i in patch.parts:
			if stamp[i]==series:continue
			stamp[i]=series
			vertex_count+=1
			var v=rest[i]
			var k=4*i
			var p:Vector3=(joints[bone[k]]*v)*w[k]
			if w[k+1]>.0:p+=(joints[bone[k+1]]*v)*w[k+1]
			if w[k+2]>.0:p+=(joints[bone[k+2]]*v)*w[k+2]
			if w[k+3]>.0:p+=(joints[bone[k+3]]*v)*w[k+3]
			skin[i]=p
			if complete:
				planes[i]=0
				continue
			var flag=1 if p.x< -r else 2 if p.x>r else 0
			if p.y<low-r:flag|=4
			elif p.y>r:flag|=8
			if p.z< -r:flag|=16
			elif p.z>span+r:flag|=32
			var d=p.z+p.y*inv
			if d< -margin:flag|=64
			elif d>span*.25+margin:flag|=128
			planes[i]=flag
		for k in range(patch.start,patch.end,3):
			var a=idx[k]
			var b=idx[k+1]
			var c=idx[k+2]
			if planes[a]&planes[b]&planes[c]:continue
			points[n]=skin[a]*UNITS
			points[n+1]=skin[b]*UNITS
			points[n+2]=skin[c]*UNITS
			faces[n/3]=k
			n+=3
	candidates+=n/3
	if n==0:return false
	clip=TriangleMesh.new()
	return clip.create_from_faces(points.slice(0,n))

func edges(w:Water.Stream,time:float):
	for i in 12:
		var v=float(i)/11.
		var angle=v*28.28-time*27.31
		var size=smoothstep(.0,.41,v)
		var lift=.0027*sin(angle)
		for j in 9:
			var k=i*9+j
			var p=w.arc[k]
			var change=lift+.0031*cos(angle*1.62+float(j)/9.*18.85)
			p+=(p-w.middle[i]).normalized()*(size*change)
			p.y+=.002*sin(p.x*3.96+p.z*3.-time*4.)
			path[k]=inside*p

func test(ref:Contact,time:float):
	var w=ref.stream
	edges(w,time)
	var n=0
	var sum=Vector3.ZERO
	var rest=Vector3.ZERO
	var force=Vector3.ZERO
	var normal=Vector3.ZERO
	var weight=.0
	for ray in 10:
		var h=ref.hits[ray]
		for step in 11:
			var k=step*9+ray
			var a=path[k] if ray<9 else inside*w.middle[step]
			var b=path[k+9] if ray<9 else inside*w.middle[step+1]
			var hit=clip.intersect_segment(a*UNITS,b*UNITS)
			shots+=1
			if not hit:continue
			var ip:Vector3=hit.position/UNITS
			var f=faces[hit.face_index]
			var i0=raw.index[f]
			var i1=raw.index[f+1]
			var i2=raw.index[f+2]
			var bary=Geometry3D.get_triangle_barycentric_coords(ip,skin[i0],skin[i1],skin[i2])
			if not bary.is_finite() or bary.length_squared()>1.02:continue
			h.face=f
			h.blend=bary
			h.rest=raw.points[i0]*bary.x+raw.points[i1]*bary.y+raw.points[i2]*bary.z
			h.normal=outside.basis*hit.normal
			var v=clampf(a.distance_to(ip)/maxf(.001,a.distance_to(b)),.0,1.)
			h.t=(float(step)+v)/11.
			h.point=outside*ip
			h.center=w.middle[step].lerp(w.middle[step+1],v)
			h.velocity=w.motion[step].lerp(w.motion[step+1],v)
			var amt=3. if ray==9 else 1.
			weight+=amt
			sum+=ip*amt
			rest+=h.rest*amt
			force+=h.velocity*amt
			normal+=h.normal*amt
			if not ref.first or h.t<ref.first.t:ref.first=h
			tags+=1
			n+=1
			break
	if n>0:
		ref.clear=false
		ref.amount=weight/12.
		ref.center=outside*(sum/weight)
		ref.rest=rest/weight
		ref.axis=force.normalized()
		ref.speed=force.length()/weight
		ref.tip=normal.normalized() if normal.length_squared()>.001 else ref.first.normal

func aim(rig:Skeleton3D,time:float,complete:=false):
	pieces=0
	vertex_count=0
	candidates=0
	slice=0
	shots=0
	tags=0
	var anchor=rig.global_position+Y*.441
	for ref in contacts:
		if not ref.clear:ref.clear_hits()
		if not ref.bound.has_point(anchor):continue
		slice+=1
		if surface(rig,ref.stream,complete):test(ref,time)
