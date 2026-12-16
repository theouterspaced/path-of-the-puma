extends RefCounted
## Wrapped parcels have a rounded top, a ridge under each cord and
## a simple collision box. Fine contact follows the actual woven surface.
const CELL=4.
const COUNT=7
const WIDTH=97
const START=WIDTH*WIDTH*2
var cloth:=PackedByteArray()
var items:=PackedFloat32Array()
var area:Dictionary[Vector2i,Array]={}

static func cell(v:Vector3)->Vector2i:
	return Vector2i(floori(v.x/CELL),floori(v.z/CELL))

func read(blob:PackedByteArray)->bool:
	if blob.size()<40 or blob.slice(0,4).get_string_from_ascii()!="QWL1":return false
	var n=blob.decode_u32(4)
	if n<1 or n>=16384 or blob.size()!=(40+START+n*4*COUNT):return false
	var raw=blob.slice(40)
	var sum0=HashingContext.new()
	sum0.start(HashingContext.HASH_SHA256)
	sum0.update(raw)
	if sum0.finish()!=blob.slice(8,40):return false
	var rows=raw.slice(START).to_float32_array()
	var grid:Dictionary[Vector2i,Array]={}
	for i in range(0,rows.size(),COUNT):
		for j in COUNT:
			if not is_finite(rows[i+j]):return false
		var p=Vector3(rows[i],rows[i+2],rows[i+1])
		if absf(p.x)>1446. or absf(p.z)>1446. or absf(p.y)>700.:return false
		if absf(rows[i+3]*rows[i+3]+rows[i+4]*rows[i+4]-1.)>.001:return false
		if rows[i+5]<.69 or rows[i+5]>1.31:return false
		if absf(rows[i+6]-p.y-.489*.967*rows[i+5])>.002:return false
		var a=cell(p-Vector3.ONE*1.867)
		var b=cell(p+Vector3.ONE*1.867)
		for dx in range(a.x,b.x+1):
			for dz in range(a.y,b.y+1):
				var k=Vector2i(dx,dz)
				if not grid.has(k):grid[k]=[]
				grid[k].append(i)
	area=grid
	cloth=raw.slice(0,START)
	items=rows
	return true

func nearest(at:Vector3,active:Array):
	active.clear()
	var k=cell(at)
	if not area.has(k):return
	for i:int in area[k]:
		if absf(at.y-items[i+6])>.848:continue
		var x=at.x-items[i]
		var z=at.z-items[i+1]
		if x*x+z*z<3.485:active.append(i)

func local(i:int,p:Vector3)->Vector2:
	var u=p.x-items[i]
	var v=p.z-items[i+1]
	return Vector2(u*items[i+3]+v*items[i+4],v*items[i+3]-u*items[i+4])/items[i+5]

func find(active:Array,p:Vector3)->int:
	for i:int in active:
		if absf(p.y-items[i+6])>.026:continue
		var uv=local(i,p)
		if absf(uv.x)<.365 and absf(uv.y)<.327:return i
	return -1

func height(i:int,p:Vector3)->float:
	var uv=local(i,p)*((WIDTH-1.)/.896)+Vector2(48.,48.)
	if uv.x<.0 or uv.y<.0 or uv.x>=WIDTH-1. or uv.y>=WIDTH-1.:return items[i+2]
	var x=floori(uv.x)
	var z=floori(uv.y)
	var offset=(x+z*WIDTH)*2
	var h=lerpf(cloth.decode_u16(offset),cloth.decode_u16(offset+2),uv.x-x)
	offset+=WIDTH*2
	var k=lerpf(cloth.decode_u16(offset),cloth.decode_u16(offset+2),uv.x-x)
	return items[i+2]+items[i+5]*lerpf(h,k,uv.y-z)*.0002
