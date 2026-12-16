extends RefCounted
## The paw and tail probes use the upper faces of real street stones.
## A narrow stream can be wet at the toes and dry under the heel.
const EMPTY:float=-100000.
# At the furthest streets, rounding a point halfway along a joint can
# move it about 61 micrometres in x or z. Use a fixed horizontal margin.
const EPS:=.000067
var vertices:=PackedVector3Array()
var water_end:int
var starts:=PackedInt32Array()
var faces:=PackedInt32Array()
var pages:Dictionary[Vector2i,int]={}
var nearby:Dictionary[Vector2i,bool]={}

static func digest(buf:PackedByteArray)->PackedByteArray:
	var sha:=HashingContext.new()
	sha.start(HashingContext.HASH_SHA256)
	sha.update(buf)
	return sha.finish()

func read(packet:PackedByteArray,seal:PackedByteArray)->bool:
	if packet.size()<=100 or packet.size()>16777216 or seal.size()!=80:return false
	if packet.slice(32,36).get_string_from_ascii()!="QGT1":return false
	if digest(seal)!=packet.slice(64,96) or digest(packet.slice(32))!=packet.slice(0,32):return false
	var n=packet.decode_u32(36)
	var films=packet.decode_u32(40)
	var count=packet.decode_u32(44)
	var indices=packet.decode_u32(48)
	var raw=packet.decode_u32(52)
	if n==0 or n>290000 or films==0 or films>=n or count==0 or count>16384:return false
	if indices<n or indices>2516582 or raw!=n*36+count*8+(count*64+1+indices)*4:return false
	if packet.decode_u32(56)+96!=packet.size() or packet.decode_u32(60)!=64 or packet.decode_u32(96)!=0xfd2fb528:return false
	var data:=packet.slice(96).decompress(raw,FileAccess.COMPRESSION_ZSTD)
	if data.size()!=raw:return false
	var p=n*36
	var vtx:=data.slice(0,p).to_vector3_array()
	var cells:=data.slice(p,p+count*8).to_int32_array()
	p+=count*8
	var offsets:=data.slice(p,p+4*(count*64+1)).to_int32_array()
	p+=4*(count*64+1)
	var ids:=data.slice(p).to_int32_array()
	if offsets[0]!=0 or offsets[-1]!=indices:return false
	var previous=0
	for j:int in offsets:
		if j<previous or j>indices:return false
		previous=j
	for id:int in ids:
		if id<0 or id>=n:return false
	for pos:Vector3 in vtx:
		if not pos.is_finite() or pos.length_squared()>5000000.:return false
	var rows:Dictionary[Vector2i,int]={}
	var extent:Dictionary[Vector2i,bool]={}
	for i in count:
		var key:=Vector2i(cells[2*i],cells[2*i+1])
		if rows.has(key) or absi(key.x)>742 or absi(key.y)>742:return false
		rows[key]=64*i
		for dz in range(-1,2):
			for dx in range(-1,2):
				extent[key+Vector2i(dx,dz)]=true
	vertices=vtx
	pages=rows
	nearby=extent
	water_end=films*3
	starts=offsets
	faces=ids
	return true

func near(p:Vector3)->bool:
	return nearby.has(Vector2i(floori(p.x*.5),floori(p.z*.5)))

# A procession can pass on either side of the drain. Reject a whole
# foot before sampling individual parts of the sole where the map is empty.
func beneath(p:Vector3,extent:float)->bool:
	var x1:=floori((p.x+extent)*4.)
	var z1:=floori((p.z+extent)*4.)
	for z in range(floori((p.z-extent)*4.),z1+1):
		for x in range(floori((p.x-extent)*4.),x1+1):
			var block:int=pages.get(Vector2i(x>>3,z>>3),-1)
			if block<0:continue
			var index:=block+(x&7)+8*(z&7)
			if starts[index+1]>starts[index]:return true
	return false

func find(p:Vector3,film:bool=false)->int:
	var x:=floori(p.x*4.)
	var z:=floori(p.z*4.)
	var page:int=pages.get(Vector2i(x>>3,z>>3),-1)
	if page<0:return -1
	var cell:=page+(x&7)+8*(z&7)
	var best:=-1
	var high:=EMPTY
	for k in range(starts[cell],starts[cell+1]):
		var i:=3*faces[k]
		if not film and i<water_end:continue
		var a:=vertices[i]
		var b:=vertices[i+1]-a
		var c:=vertices[i+2]-a
		var x0:=p.x-a.x
		var z0:=p.z-a.z
		var d:=b.x*c.z-b.z*c.x
		# The determinants are proportional to distance times edge
		# length. Very thin faces need the same margin as long ones.
		var u:=x0*c.z-z0*c.x
		if u<.0 and u< -EPS*(absf(c.x)+absf(c.z)):continue
		var v:=z0*b.x-x0*b.z
		if v<.0 and v< -EPS*(absf(b.x)+absf(b.z)):continue
		if u+v>d and u+v>d+EPS*(absf(b.x-c.x)+absf(b.z-c.z)):continue
		if d<=1.e-12:continue
		var y:=a.y+(u*b.y+v*c.y)/d
		if y>high:
			high=y
			best=i
	return best

func normal(i:int)->Vector3:
	var a:=vertices[i]
	return (vertices[i+2]-a).cross(vertices[i+1]-a).normalized()

func level(i:int,p:Vector3)->float:
	var a:=vertices[i]
	var n:=(vertices[i+2]-a).cross(vertices[i+1]-a)
	if n.y<=1.e-12:return EMPTY
	return a.y-((p.x-a.x)*n.x+(p.z-a.z)*n.z)/n.y

func stone(p:Vector3)->float:
	var i:=find(p)
	return level(i,p) if i>=0 else EMPTY

func resolve(hit:Dictionary,film:bool=false):
	if not hit or hit.normal.y<.562:return
	var p:Vector3=hit.position
	var i:=find(p,film)
	if i<0:return
	var top:=level(i,p)
	if top<p.y+.002 or top>p.y+.128:return
	var up:=normal(i)
	# Very thin triangles at a metre-grid cut can be too steep for
	# a pad to follow. Keep the original ground normal in that case.
	if up.y>.798:hit.normal=up
	hit.position.y=top
	hit["channel"]=i<water_end
