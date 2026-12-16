extends RefCounted
## When padding up to the lip of a stove, slow down and keep the paws
## and whiskers away from the fuel. This only limits inward ground motion.
## Airborne, on the rim or leaving it, rely on the usual collision bodies.
const STRIDE=9
const CELL=5.
const WIDTH=[.313,.509,.649]
const DEPTH=[.303,.304,.407]
var table:=PackedFloat32Array()
var cells:Dictionary[Vector2i,Array]={}

static func cell(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func read(packet:PackedByteArray)->bool:
	if packet.size()<8 or packet.slice(0,4).get_string_from_ascii()!="QHT1":return false
	var count=packet.decode_u32(4)
	if count==0 or count>12000 or packet.size()!=8+count*STRIDE*4:return false
	var data=packet.slice(8).to_float32_array()
	var index:Dictionary[Vector2i,Array]={}
	for i in range(0,data.size(),STRIDE):
		for j in STRIDE:
			if not is_finite(data[i+j]):return false
		var p=Vector3(data[i],data[i+1],data[i+2])
		var axis=Vector2(data[i+3],data[i+4])
		var num=data[i+6]
		if p.length_squared()>5000000. or absf(axis.length_squared()-1.)>.001:return false
		if data[i+5]<.58 or data[i+5]>1.24 or num!=floorf(num) or num<1. or num>3.:return false
		for j in [7,8]:
			if data[i+j]!=.0 and data[i+j]!=1.:return false
		var lo=cell(p-Vector3.ONE*3.3)
		var hi=cell(p+Vector3.ONE*3.3)
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				var key=Vector2i(x,z)
				if not index.has(key):index[key]=[]
				index[key].append(i)
	table=data
	cells=index
	return true

func approach(p:Vector3,face:Vector3,h:Vector3,dt:float)->Vector3:
	var key=cell(p)
	if not cells.has(key):return h
	for i:int in cells[key]:
		if absf(p.y-table[i+1])>.148:continue
		var dx=p.x-table[i]
		var dz=p.z-table[i+2]
		if dx*dx+dz*dz>10.89:continue
		var a=table[i+3]
		var b=table[i+4]
		var x=dx*a+dz*b
		var z=dz*a-dx*b
		var s=table[i+5]
		var num=int(table[i+6])-1
		var w=WIDTH[num]*s-.085
		var d=DEPTH[num]*s-.085
		# Two rounded shapes keep the ends of the firewood distinct
		# from the clay, leaving room to slip past the side of the stove.
		for part in 2:
			if part==1 and z<d:continue
			var r=.085 if part==0 else .026
			var rx=x-clampf(x,-w,w) if part==0 else x-clampf(x,-.079*s,.087*s)
			var rz=z-clampf(z,-d,d) if part==0 else z-clampf(z,d,d+.085+.186*s)
			var length=sqrt(rx*rx+rz*rz)
			if length<.001:continue
			var outward=Vector3(rx*a-rz*b,.0,rx*b+rz*a)/length
			var inward=-h.dot(outward)
			if inward<=.0:continue
			var head_on=maxf(.0,-face.dot(outward))
			var reach:float=.574+.279*head_on+.042*table[i+8]-.048*part
			var gap=maxf(.0,length-r-reach)
			# Distance to stop under braking, including one discrete step.
			var accel=45.
			var margin=.5*dt*accel
			var limit=sqrt(2.*accel*gap+margin*margin)-margin
			if inward>limit:h+=outward*(inward-limit)
	return h

func light(at:Vector3,face:Vector3)->Vector3:
	# An occasional glance towards the moving light. The caller still
	# tests visibility from the animal's head through the physical room.
	var key=cell(at)
	if not cells.has(key):return Vector3.ZERO
	var nearest=8.41
	var point=Vector3.ZERO
	for i:int in cells[key]:
		if table[i+8]<.5 or absf(at.y-table[i+1])>1.08:continue
		var height=(.66 if table[i+7]>.5 else .368)*table[i+5]
		var target=Vector3(table[i],table[i+1]+height,table[i+2])
		var delta=target-at
		var length=delta.length_squared()
		if length<nearest and face.dot(delta)>.19*sqrt(length):
			nearest=length
			point=target
	return point

func nearest(p:Vector3)->int:
	var key=cell(p)
	if not cells.has(key):return -1
	var dist=5.29
	var index=-1
	for i:int in cells[key]:
		if absf(p.y-table[i+1])>.15:continue
		var dx=p.x-table[i]
		var dz=p.z-table[i+2]
		var d=dx*dx+dz*dz
		if d<dist:
			dist=d
			index=i
	return index

func clearance(i:int,point:Vector3,origin:Vector3)->Vector3:
	# A paw can reach beyond the standing footprint during an abrupt
	# pivot. Redirect the end of the stride before choosing its height.
	var a=table[i+3]
	var b=table[i+4]
	var dx=point.x-table[i]
	var dz=point.z-table[i+2]
	var x=dx*a+dz*b
	var z=dz*a-dx*b
	var s=table[i+5]
	var num=int(table[i+6])-1
	var w=WIDTH[num]*s
	var d=DEPTH[num]*s
	if absf(x)>w+.105 or z>d+.37 or z<-d-.105:return Vector3.ZERO
	var out=Vector2.ZERO
	for part in 2:
		if part==1 and z<d-.03:continue
		var left=w-.085 if part==0 else .086*s
		var low=-d+.085 if part==0 else d-.056
		var high=d-.085 if part==0 else d+.188*s
		var margin=.171 if part==0 else .105
		var rx=x-clampf(x,-left,left)
		var rz=z-clampf(z,low,high)
		var span=Vector2(rx,rz)
		var length=span.length()
		if length>=margin:continue
		if length<.014:
			var facing=Vector2(origin.x-point.x,origin.z-point.z)
			var vx=facing.x*a+facing.y*b
			var vz=facing.y*a-facing.x*b
			if absf(vx)>absf(vz):
				span=Vector2(signf(vx)*(left+margin)-x,.0)
			else:
				span=Vector2(.0,(high+margin if vz>.0 else low-margin)-z)
		else:span*=(margin-length)/length
		out+=span
		x+=span.x
		z+=span.y
	out=out.limit_length(.214)
	return Vector3(out.x*a-out.y*b,.0,out.x*b+out.y*a)
