extends RefCounted
## Sample the water skin seen in current.gdshaderinc. Displacement is
## applied to vertices before interpolation. Evaluating the sine at the
## point of contact instead can move a tongue by two centimetres.
const Digest=preload("res://scripts/gutters.gd")
var points:=PackedVector3Array()
var division:=0
var buckets:Dictionary={}
var seconds:=.0

func load_surface()->bool:
	var seals:=PackedByteArray()
	for kind in ["streets","city","gardens","nature"]:
		var seal=FileAccess.get_file_as_bytes("res://data/"+kind+"-index.dat")
		if seal.size()!=80:return false
		seals.append_array(seal)
	return read(FileAccess.get_file_as_bytes("res://data/shallows.dat"),seals)

func read(buf:PackedByteArray,seals:PackedByteArray)->bool:
	if buf.size()<81 or buf.size()>1048576 or seals.size()!=320:return false
	if buf.slice(32,36).get_string_from_ascii()!="QWS2" or buf.decode_u32(76)!=0xfd2fb528:return false
	if Digest.digest(buf.slice(32))!=buf.slice(0,32) or Digest.digest(seals)!=buf.slice(44,76):return false
	var n=buf.decode_u32(36)
	if n<1 or n>32000:return false
	var first=buf.decode_u32(40)
	if first==0 or first>n:return false
	var raw=buf.slice(76).decompress(n*36,FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=n*36:return false
	var p=raw.to_vector3_array()
	var cells={}
	for i in range(0,n*3,3):
		var a=p[i]
		var b=p[i+1]
		var c=p[i+2]
		if not a.is_finite() or not b.is_finite() or not c.is_finite():return false
		if maxf(a.length_squared(),maxf(b.length_squared(),c.length_squared()))>5000000.:return false
		var low=a.min(b).min(c)
		var high=a.max(b).max(c)
		if (high-low).length_squared()>4096.:return false
		for z in range(floori(low.z*.125),floori(high.z*.125)+1):
			for x in range(floori(low.x*.125),floori(high.x*.125)+1):
				var cell=Vector2i(x,z)
				if not cells.has(cell):cells[cell]=[]
				cells[cell].append(i)
	division=3*first
	points=p
	buckets=cells
	return true

func vertex(p:Vector3,t:float,scale:=.012)->float:
	return p.y+scale*sin(p.x*3.96+p.z*3.-t*4.)

func sample(q:Vector3,t:float,heave:=true)->float:
	var group=buckets.get(Vector2i(floori(q.x*.125),floori(q.z*.125)))
	if group==null:return -INF
	var closest=-INF
	for i:int in group:
		var a=points[i]
		var b=points[i+1]
		var c=points[i+2]
		var u=Vector2(b.x-a.x,b.z-a.z)
		var v=Vector2(c.x-a.x,c.z-a.z)
		var area=u.cross(v)
		if absf(area)<.000001:continue
		var s=Vector2(q.x-a.x,q.z-a.z)
		var x=s.cross(v)/area
		var y=u.cross(s)/area
		if minf(x,y)<-.00001 or x+y>1.00001:continue
		var level=a.y+(b.y-a.y)*x+(c.y-a.y)*y
		if heave:
			var size=.012 if i<division else .002
			level=vertex(a,t,size)*(1.-x-y)+vertex(b,t,size)*x+vertex(c,t,size)*y
		# At the confluence take the exposed face of the two streams.
		if absf(level-q.y)<.56:closest=maxf(closest,level)
	return closest
