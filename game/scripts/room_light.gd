extends RefCounted
## A small spatial index over the same daylight records that shade
## the walls. The coat can cross a sill before the camera or tail.

const STRIDE=16
const BIN=16.
const EXTENT=2.4
var grid:Dictionary[Vector2i,Array]={}
var data:PackedFloat32Array

func read(b:PackedByteArray)->bool:
	grid.clear()
	if b.size()!=4096*STRIDE*4:return false
	data=b.to_float32_array()
	var count=0
	for i in range(0,data.size(),STRIDE):
		var w=data[i+4]*.5
		var d=data[i+5]*.5
		if w==.0 and d==.0:continue
		for j in STRIDE:
			if not is_finite(data[i+j]):return false
		var p=Vector2(data[i],data[i+1])
		var axis=Vector2(data[i+2],data[i+3]).abs()
		if p.length_squared()>5000000. or absf(axis.length_squared()-1.)>.001:return false
		if w<.8 or d<.8 or w>90. or d>60. or data[i+7]<.5:return false
		if data[i+8]<.01 or data[i+9]<1. or data[i+9]>32.:return false
		if data[i+10]<.5 or data[i+11]<.25 or data[i+12]<.5:return false
		# Buildings with little more than footings let the sky in.
		if data[i+14]<.999:continue
		var corner=axis*(w+EXTENT)+Vector2(axis.y,axis.x)*(d+EXTENT)
		var low=cell(p-corner)
		var high=cell(p+corner)
		for x in range(low.x,high.x+1):
			for z in range(low.y,high.y+1):
				var k=Vector2i(x,z)
				if not grid.has(k):grid[k]=[]
				grid[k].append(i)
		count+=1
	return count>0

static func cell(p:Vector2)->Vector2i:
	return Vector2i(floori(p.x/BIN),floori(p.y/BIN))

# The two nearest floors cover the full animal when passing between
# facing entrances. The hind paws and tail can clear the first sill
# after the head has entered the next patch of shadow.
func closest(p:Vector3)->Vector2i:
	var key=cell(Vector2(p.x,p.z))
	if not grid.has(key):return Vector2i(-1,-1)
	var best=-EXTENT
	var where=-1
	var second=-1
	var prior=-EXTENT
	for i:int in grid[key]:
		var y=p.y-data[i+6]
		# The tail can still be over a sill after a step downhill.
		# Use the actual vertex height in the shader to find the lit part.
		if y< -1.43 or y>data[i+7]+.62:continue
		var x=p.x-data[i]
		var z=p.z-data[i+1]
		var a=data[i+2]
		var b=data[i+3]
		var gap=minf(data[i+4]*.5-absf(x*a+z*b),data[i+5]*.5-absf(z*a-x*b))
		if gap>best:
			second=where
			prior=best
			best=gap
			where=i
		elif gap>prior:
			prior=gap
			second=i
	return Vector2i(where,second)

func record(i:int)->Vector4:
	return Vector4(data[i],data[i+1],data[i+2],data[i+3])

func light(mat:ShaderMaterial,where:Vector2i):
	var total=0 if where.x<0 else (1 if where.y<0 else 2)
	mat.set_shader_parameter(&"hall_count",total)
	if not total:return
	var i=where.x
	var j=maxi(0,where.y)
	mat.set_shader_parameter(&"hall_location",PackedVector4Array([record(i),record(j)]))
	mat.set_shader_parameter(&"hall_extent",PackedVector4Array([record(i+4),record(j+4)]))
	mat.set_shader_parameter(&"hall_entry",PackedVector4Array([record(i+8),record(j+8)]))
	mat.set_shader_parameter(&"hall_beam",PackedVector4Array([record(i+12),record(j+12)]))

# Cross ties run just below the roof, above the light openings.
# Keep a third-person camera beneath the wood, even when a nearby
# pot makes the camera want to climb. Allow for the lower carrying
# beam in a great hall. Ease the limit away outside the front eave.
func headroom(p:Vector3)->float:
	var key=cell(Vector2(p.x,p.z))
	var cap=INF
	if not grid.has(key):return cap
	for i:int in grid[key]:
		var level=data[i+6]
		var h=data[i+7]
		if p.y<level-1.43 or p.y>level+h+.174:continue
		var x=p.x-data[i]
		var z=p.z-data[i+1]
		var a=data[i+2]
		var b=data[i+3]
		var w=data[i+4]
		var d=data[i+5]
		var edge=maxf(absf(x*a+z*b)-w*.5,absf(z*a-x*b)-d*.5)
		if edge>1.827:continue
		var low=.542 if w>=21.3 and d>=7.63 and data[i+9]>=3. and data[i+15]==2. else .351
		cap=minf(cap,level+h-low+3.645*smoothstep(.086,1.827,edge))
	return cap

# At a corner the nearest pot can interrupt a ray to the wall.
# Use the floor plan for those faces, leaving the doorway open.
func barriers(p:Vector3,planes:Array[Plane],f:Vector3,nearby:bool):
	planes.clear()
	var key=cell(Vector2(p.x,p.z))
	if not grid.has(key):return
	for i:int in grid[key]:
		var level=data[i+6]
		var h=data[i+7]
		if p.y<level-1.02 or p.y>level+h-.193:continue
		var delta=p-Vector3(data[i],level,data[i+1])
		var across=Vector3(data[i+2],.0,data[i+3])
		var outside=across.cross(Vector3.UP)
		var a=delta.dot(across)
		var b=delta.dot(outside)
		var x=absf(a)-data[i+4]*.5
		var z=absf(b)-data[i+5]*.5
		if maxf(x,z)>1.352:continue
		var thick=data[i+8]
		var indoor=maxf(x,z)<-thick*.5
		if not nearby and not indoor:continue
		var depth=thick if indoor else maxf(.0,p.y-level+.43)*(.043 if data[i+15]>.0 else .036)
		if absf(x+depth)<1.32 and (indoor or x>z and z<.04):
			var normal=across*signf(a)*(-1. if indoor else 1.)
			var d=absf(x+depth)
			if absf(a)>.031:planes.append(Plane(normal,p-normal*d))
		if absf(z+depth)<1.32 and (indoor or z>x and x<.04):
			if b>.0 and p.y<level+data[i+12]-.42:
				var n=data[i+9]
				var pitch=data[i+10]
				var half=(n-1.)*.5
				var j=clampf(roundf(a/pitch+half),.0,n-1.)
				var from_door=a-(j-half)*pitch
				var width=data[i+11]*.436
				if absf(from_door)<width+.737:
					var along=-outside if indoor else outside
					var distance=-(z+depth) if indoor else z+depth
					for hand in [-1.,1.]:
						var space=width-from_door*hand
						if space>1.094:continue
						var toward=-hand*across
						var offset=toward*space+along*distance
						if space<.0 and distance<.0:continue
						var face=jamb(offset,f,toward,along) if distance>.0 else toward
						var gap=offset.dot(face)
						if gap>.039:planes.append(Plane(face,p-face*gap))
					continue
			var normal=outside*signf(b)*(-1. if indoor else 1.)
			var d=absf(z+depth)
			if absf(b)>.031:planes.append(Plane(normal,p-normal*d))

# In plan the shoulder and muzzle meet the corner at different angles.
# A separating line can touch one of the three rounded ends, or run
# along one of their two common tangents. Keep the greatest clearance
# within the quadrant facing the doorway, also at an oblique approach.
func jamb(offset:Vector3,f:Vector3,side:Vector3,wall:Vector3)->Vector3:
	var across=f.cross(Vector3.UP)
	var best=-INF
	var answer=wall
	for n:Vector3 in [side,wall,(offset-f*.432).normalized(),(offset+f*.355).normalized(),(offset+f*.728).normalized(),f*.01017+across*.999948,f*.01017-across*.999948,-f*.24665+across*.969105,-f*.24665-across*.969105]:
		if n.dot(side)<-.001 or n.dot(wall)<-.001 or n.length_squared()<.5:continue
		var x=-n.dot(f)
		var need=maxf(.248-.432*x,maxf(.256+.355*x,.164+.728*x))
		var room0=n.dot(offset)-need
		if room0>best:
			best=room0
			answer=n
	return answer
