extends RefCounted
## Precomputed triangulation of the same height field used for movement.
## Keep the metre mesh near the cat. Decode the intermediate tiles on
## demand and let go of the old ones as the view moves across the valley.
const WIDTH=96
const SIDE=30
const GRADES=4
const BROAD=SIDE*SIDE*GRADES
const LOCAL=4*SIDE
const COUNT=BROAD+LOCAL*LOCAL
const TABLE=12*COUNT
var records:=PackedByteArray()
var offsets:=PackedInt32Array()
var meshes:Dictionary[int,Mesh]={}
var touched:Dictionary[int,int]={}
var epoch:=0
var next_tiles:Array[int]=[]

func load_data(stamp:PackedByteArray,path:="res://data/contours.dat")->bool:
	records.clear()
	offsets.clear()
	next_tiles.clear()
	meshes.clear()
	touched.clear()
	epoch=0
	if stamp.size()!=32 or not FileAccess.file_exists(path):return false
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<76+TABLE or f.get_length()>67108864:return false
	if f.get_buffer(4).get_string_from_ascii()!="QCT2" or f.get_32()!=WIDTH or f.get_32()!=COUNT:return false
	if f.get_buffer(32)!=stamp:return false
	var check:=f.get_buffer(32)
	var data:=f.get_buffer(f.get_length()-76)
	if data.size()!=f.get_length()-76:return false
	var digest:=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(data)
	if check!=digest.finish():return false
	var starts:=PackedInt32Array()
	var cursor:int=TABLE
	for id in COUNT:
		var n:=data.decode_u32(12*id)
		var t:=data.decode_u32(12*id+4)
		var length:=data.decode_u32(12*id+8)
		if n<4 or n>10000 or t<2 or t>20000:return false
		if id>=BROAD and (n>725 or t>1400):return false
		if length<8 or length>370000 or length>data.size()-cursor:return false
		if data.decode_u32(cursor)!=0xfd2fb528:return false
		starts.append(cursor)
		cursor+=length
	if cursor!=data.size():return false
	starts.append(cursor)
	offsets=starts
	records=data
	return true

func advance():
	next_tiles.clear()
	epoch+=1
	if meshes.size()<=294:return
	# Retire a few old tiles at a time on a normal crossing of the
	# valley. A jump to a distant site releases larger batches.
	var limit:=maxi(19,meshes.size()-400)
	for id:int in touched.keys():
		if touched[id]<epoch-1:
			touched.erase(id)
			meshes.erase(id)
			limit-=1
			if limit<=0:break

func resolve(k:Vector2i,level:int,base:Mesh,material:Material)->Mesh:
	var x:=k.x+SIDE/2
	var z:=k.y+SIDE/2
	if x<0 or z<0 or x>=SIDE or z>=SIDE or level<0 or level>=GRADES or records.is_empty():return base
	return lookup((z*SIDE+x)*GRADES+level,base,material)

func small_id(k:Vector2i,i:int)->int:
	var x:=(k.x+SIDE/2)*4+i%4
	var z:=(k.y+SIDE/2)*4+i/4
	if x<0 or z<0 or x>=LOCAL or z>=LOCAL or i<0 or i>=16:return -1
	return BROAD+z*LOCAL+x

func quadrant(k:Vector2i,i:int,base:Mesh,material:Material)->Mesh:
	var id:=small_id(k,i)
	if id<0 or records.is_empty():return base
	return lookup(id,base,material)

func lookup(id:int,base:Mesh,material:Material)->Mesh:
	touched[id]=epoch
	if meshes.has(id):return meshes[id] if meshes[id] else base
	var value:=decode(id,material)
	meshes[id]=value
	return value if value else base

func decode(id:int,material:Material)->Mesh:
	var n:=records.decode_u32(id*12)
	var t:=records.decode_u32(id*12+4)
	var length:=12*(n+t)
	var part:=records.slice(offsets[id],offsets[id+1])
	var bytes:=part.decompress(length,FileAccess.COMPRESSION_ZSTD)
	if bytes.size()!=length:return null
	var vertices:=bytes.slice(0,n*12).to_vector3_array()
	var order:=bytes.slice(n*12).to_int32_array()
	var limit:=WIDTH if id<BROAD else WIDTH/4
	for p:Vector3 in vertices:
		if not p.is_finite() or p.x<0. or p.x>limit or p.z<0. or p.z>limit or (p.y!=.0 and p.y!=-10.75):return null
	for ix:int in order:
		if ix<0 or ix>=n:return null
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_INDEX]=order
	var surface:=ArrayMesh.new()
	surface.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	surface.surface_set_material(0,material)
	return surface


# The player can move nine metres before the next priority update.
# Prepare a narrow band on both sides of each level change while moving.
func anticipate(k:Vector2i,level:int):
	var id:=((k.y+SIDE/2)*SIDE+k.x+SIDE/2)*GRADES+level
	if meshes.has(id):touched[id]=epoch
	else:next_tiles.append(id)

func warm(material:Material):
	if next_tiles.is_empty():return
	var start:=Time.get_ticks_usec()
	while not next_tiles.is_empty():
		var id:int=next_tiles.pop_back()
		if id>=0 and id<COUNT and not meshes.has(id):lookup(id,null,material)
		if Time.get_ticks_usec()-start>485:return

func profile(distance:float,quality:int,near:float,high:float,mid:float,limit:float,cliff:float)->int:
	if distance<near:return -1
	if distance<cliff:return 1 if quality==0 else 0
	if distance>=limit:return -1
	if quality==2 or distance<high:return 0
	if quality==0 or distance<mid:return 1
	return 2

func band(k:Vector2i,distance:float,quality:int,near:float,high:float,mid:float,limit:float,cliff:float)->int:
	var tier=profile(distance,quality,near,high,mid,limit,cliff)
	var approaching=profile(distance-11.5,quality,near,high,mid,limit,cliff)
	var leaving=profile(distance+11.5,quality,near,high,mid,limit,cliff)
	if approaching>=0 and approaching!=tier:anticipate(k,approaching)
	if leaving>=0 and leaving!=tier:anticipate(k,leaving)
	return tier

func approach(k:Vector2i,distance:float,nearest:float,cliff:float):
	if absf(distance-cliff)<11.5 and cliff>0.:anticipate(k,1)
	if distance>=cliff:
		if absf(nearest-211.)<11.5:anticipate(k,3)
		if absf(nearest-83.)<11.5:
			anticipate(k,3)
			anticipate(k,1)
	if absf(nearest-21.)<11.5:
		if nearest<21.:anticipate(k,1)
		else:
			for i in 16:next_quadrant(k,i)

func next_quadrant(k:Vector2i,i:int):
	var id:=small_id(k,i)
	if meshes.has(id):touched[id]=epoch
	else:next_tiles.append(id)
