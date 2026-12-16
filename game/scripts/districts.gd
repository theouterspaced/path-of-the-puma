extends RefCounted
## Check the world archives while the renderer prepares its materials.
## The verified handles are kept open. Opening the scene and travelling
## between streets take no time to re-hash the terrain or building data.
const ARCHIVES=["city","gardens","nature","streets"]
const FAILURE="The city map is missing or damaged."
var locations:Dictionary={}
var sources:Array[FileAccess]=[]

static func rows(data,size:int)->bool:
	if not data is Array or data.size()<1 or data.size()>4096:return false
	if size<12 or size>536870912:return false
	var offset:=0
	var seen:={}
	for item in data:
		if not item is Array or item.size()!=6:return false
		for value in item:
			if not (value is float or value is int) or not is_finite(value):return false
			if value< -16 or value>536870912 or value!=int(value):return false
		var key:=Vector3i(int(item[0]),int(item[1]),int(item[2]))
		# Fifteen 96 m sectors per half-axis. Boundary plants
		# can extend into the one adjacent cell on either side.
		if key.x< -16 or key.x>15 or key.y< -16 or key.y>15 or key.z<0 or key.z>3 or seen.has(key):return false
		seen[key]=true
		if offset!=item[3] or item[4]<8 or item[4]>33554432 or item[5]<12 or item[5]>67108864:return false
		offset+=int(item[4])
		if offset>size:return false
	return offset==size

static func read_index(path:String,id:int,f:FileAccess)->Array:
	var record:=FileAccess.open(path+"-index.dat",FileAccess.READ)
	if not f or not record or record.get_length()!=80:return []
	if record.get_buffer(4).get_string_from_ascii()!="QDZ1" or record.get_32()!=id:return []
	var size:=f.get_length()
	if size!=record.get_32() or size<12 or size>536870912:return []
	var index:=FileAccess.open(path+".json",FileAccess.READ)
	if not index or index.get_length()!=record.get_32() or index.get_length()>1048576:return []
	var digest:=HashingContext.new()
	var raw:=index.get_buffer(index.get_length())
	digest.start(HashingContext.HASH_SHA256)
	digest.update(raw)
	if digest.finish()!=record.get_buffer(32):return []
	var parser:=JSON.new()
	if parser.parse(raw.get_string_from_utf8())!=OK or not rows(parser.data,size):return []
	f.seek(0)
	digest.start(HashingContext.HASH_SHA256)
	while f.get_position()<size:
		var length:=mini(1048576,size-f.get_position())
		var bytes:=f.get_buffer(length)
		if bytes.size()!=length:return []
		digest.update(bytes)
	if digest.finish()!=record.get_buffer(32):return []
	f.seek(0)
	return parser.data

func open_all(root:="res://data/")->bool:
	var maps:={}
	var handles:Array[FileAccess]=[]
	for i in ARCHIVES.size():
		var path:String=root+ARCHIVES[i]
		var f:=FileAccess.open(path+".zone",FileAccess.READ)
		if not f:return false
		var data:=read_index(path,i,f)
		if data.is_empty():return false
		for item in data:
			var k:=Vector2i(int(item[0]),int(item[1]))
			if not maps.has(k):maps[k]=[[],[],[],[]]
			maps[k][int(item[2])].append([i,int(item[3]),int(item[4]),int(item[5])])
		handles.append(f)
	sources=handles
	locations=maps
	return true
