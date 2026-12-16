extends RefCounted
## Woven mats and blankets are soft enough to step on. Keep the body
## collider on the floor below and use the woven surface for the pose.
const STRIDE=8
const CELL=4.
const SIZE=41*81
const EMPTY=-100000.
var table:=PackedFloat32Array()
var cloth:=PackedByteArray()
var cells:Dictionary[Vector2i,Array]={}

static func cell(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func read(packet:PackedByteArray)->bool:
	if packet.size()<16 or packet.slice(0,4).get_string_from_ascii()!="QRM1":return false
	var count=packet.decode_u32(4)
	if count==0 or count>12000 or packet.decode_u32(8)!=128 or packet.decode_u32(12)!=SIZE:return false
	var end=16+count*STRIDE*4
	if packet.size()!=end+SIZE*128:return false
	var data=packet.slice(16,end).to_float32_array()
	var index:Dictionary[Vector2i,Array]={}
	for i in range(0,data.size(),STRIDE):
		for j in STRIDE:
			if not is_finite(data[i+j]):return false
		var p=Vector3(data[i],data[i+1],data[i+2])
		var axis=Vector2(data[i+3],data[i+4])
		var kind=data[i+6]
		var n=data[i+7]
		if p.length_squared()>5000000. or absf(axis.length_squared()-1.)>.001:return false
		if data[i+5]<.25 or data[i+5]>1.5:return false
		if kind!=floorf(kind) or kind<0. or kind>3. or n!=floorf(n) or n<0. or n>=128.:return false
		var radius=Vector3.ONE*(2.33+data[i+5]*(1.68 if kind==3. else 1.13))
		var lo=cell(p-radius)
		var hi=cell(p+radius)
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				var key=Vector2i(x,z)
				if not index.has(key):index[key]=[]
				index[key].append(i)
	table=data
	cloth=packet.slice(end)
	cells=index
	return true

func near(p:Vector3,items:Array):
	items.clear()
	var k=cell(p)
	if not cells.has(k):return
	for i:int in cells[k]:
		if absf(p.y-table[i+1])>.61:continue
		var dx=p.x-table[i]
		var dz=p.z-table[i+2]
		var reach=2.33+table[i+5]*(1.68 if table[i+6]>2.5 else 1.13)
		if dx*dx+dz*dz<reach*reach:items.append(i)

func surface(active:Array,point:Vector3,radius:float=.0)->float:
	var high=EMPTY
	for i:int in active:
		high=maxf(high,sample_cloth(i,point,radius))
	return high

func sample_cloth(i:int,point:Vector3,radius:float)->float:
	var dx=point.x-table[i]
	var dz=point.z-table[i+2]
	var scale_m=table[i+5]
	var x=(dx*table[i+3]+dz*table[i+4])/scale_m
	var z=(dz*table[i+3]-dx*table[i+4])/scale_m
	var kind=int(table[i+6])
	var gap=maxf(absf(x)-(1.37 if kind==3 else .515),absf(z)-(.91 if kind==3 else .993))
	if gap*scale_m>radius:return EMPTY
	var rise=.06 if kind>=2 else .055
	if kind==1:
		var u=clampf(x*40.+20.,.0,39.9999)
		var v=clampf(z*40.+40.,.0,79.9999)
		var j=int(table[i+7])*SIZE+int(v)*41+int(u)
		rise=.001*lerpf(lerpf(cloth[j],cloth[j+1],u-int(u)),lerpf(cloth[j+41],cloth[j+42],u-int(u)),v-int(v))
	elif kind==2 and absf(x)<.493:
		var r=.12-.018*x
		var d=absf(z+.874)
		if d<r+.022:
			var top=.142+sqrt(maxf(.0,r*r-d*d))
			rise=lerpf(rise,top,smoothstep(r+.022,r-.006,d))
	if radius>.0 and gap>.0:
		rise*=1.-smoothstep(.0,radius,gap*scale_m)
	return table[i+1]+rise*scale_m

# Folded or rolled edges may lie under one toe or the back of a foot.
# Reject distant items once per paw. Probe the rounded sole only where
# the weave can reach it. The first few millimetres compress under load.
func under_pad(active:Array,origin:Vector3,shoe:Basis,marks:Array)->float:
	var gap=.0
	var center=origin+shoe*Vector3(.0,-.036,-.025)
	for i:int in active:
		var dx=center.x-table[i]
		var dz=center.z-table[i+2]
		var scale_m=table[i+5]
		var kind=int(table[i+6])
		var x=dx*table[i+3]+dz*table[i+4]
		var z=dz*table[i+3]-dx*table[i+4]
		var side=absf(x)-(1.37 if kind==3 else .515)*scale_m
		var end=absf(z)-(.91 if kind==3 else .993)*scale_m
		if maxf(side,end)>.107:continue
		var crest=.215 if kind==1 else .286 if kind==2 and z<-.67*scale_m else .061
		if table[i+1]+crest*scale_m+.093<center.y:continue
		if crest<.07 and maxf(side,end)<-.093 and shoe.y.y>.998:continue
		for mark:Vector3 in marks:
			var p=origin+shoe*mark
			var top=sample_cloth(i,p,.0)
			var contact=top-p.y
			if contact<.331:gap=maxf(gap,contact-.005)
	return gap
