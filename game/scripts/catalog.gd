extends RefCounted
## Shared, read-only library. Built once on a worker. No scene tree access here.
const OPAQUE=1
const DETAIL=2
const FAR=3
const GROUND=4
# Deepest difference along the common edges of the regular grids
# is 4.94 m. Seal the shorter skirts when loading the ground library.
const LAND_BORDER=5.5
const LAND=5
const HORIZON=6
const SIERRA=21
const WATER=7
const FLOWER=8
const FAUNA=9
const TRIANGLES=10
const HEIGHT=11
const INSTANCES=12
const CONTACT=13
const MEADOW=14
const GROVE=15
const OUTPOST=16
const ICHU=17
const BRANCH=18
const GOODS=19
const SPROUT=20
var contours=preload("res://scripts/contours.gd").new()
var roofs=preload("res://scripts/ichu.gd").new()
const SIMPLE=100
var horizons:Texture2DArray
var grit: ImageTexture
var fleece: ImageTexture
var tableware: ImageTexture
var panels: Texture2DArray
var portals: ImageTexture
var umbra: ImageTexture
var hearths=preload("res://scripts/hearths.gd").new()
var bundles=preload("res://scripts/bundles.gd").new()
var jars=preload("res://scripts/jars.gd").new()
var pottery=preload("res://scripts/pottery.gd").new()
var bedding=preload("res://scripts/bedding.gd").new()
var halls=preload("res://scripts/room_light.gd").new()
var highlands: ImageTexture
var cropland: ImageTexture
var rootshade: ImageTexture
var sward:ImageTexture
var strawbed:Texture2DArray
var grass_step:int
var grass_side:int
var grass_limits:PackedVector3Array
var surfaces: Texture2DArray
var relief: Texture2DArray
var vapour: ImageTexture3D
var cloud: Texture2D
var firmament:Texture2D
var lunar_albedo:Texture2D
var ephemeris:Dictionary
var year=preload("res://scripts/almanac.gd").new()
var falls=preload("res://scripts/outflow.gd").new()
var water_skin=preload("res://scripts/shallows.gd").new()
var waterways:Array[Channel]=[]
var pools:Array[Vector4]=[]
var tanks:Array[Tank]=[]
var records:Dictionary
var season:=0
var furrows:ImageTexture
var petals: Texture2DArray
var dem: Image
var height_tex: ImageTexture
var masks: ImageTexture
var biome: ImageTexture
var mask_cpu: Image
var bio_cpu: Image
var tile_size := 96
var boundary := 1368
var treads=preload("res://scripts/treads.gd").new()
var gutters=preload("res://scripts/gutters.gd").new()
var half := 1440
var steps: Array[ArrayMesh]=[]
var plains: Array[ArrayMesh]=[]
var hills:Array=[]
var sierra:Array=[]
var quadrants:Array=[]
var materials := {}
var foliage := {}
var vegetation := {}
var canopy:ImageTexture
var roofline:=PackedByteArray()
var sprouts := {}
var stats := {}
var city_vertices:=PackedVector3Array()
var city_indices:=PackedInt32Array()
var long_view:Dictionary={}
var overview_step:=4
var near_cells:ImageTexture
var loaded_mask:Image
var screen_vertices:=PackedVector3Array()
var screen_indices:=PackedInt32Array()
var valid := false
var phase := 0
var failure := ""
var load_time := 0

# The map, terrain masks and all three contact grids are one asset.
# Validate the complete file before allowing the atlas to use any
# coordinates. In particular, a missing grid may not become an empty mesh.
const TERRAIN_SIZE=2881
const CELL_SIZE=96
const PLAY_LIMIT=1368
const Elevation=preload("res://scripts/elevation.gd")

static func read_canopy(stamp:PackedByteArray,path:="res://data/slant.dat")->ImageTexture:
	const TOTAL=TERRAIN_SIZE*TERRAIN_SIZE*2
	var raw=Elevation.layer(stamp,path,"QSL1",TERRAIN_SIZE,TOTAL,TOTAL)
	if raw.is_empty():return null
	var img=Image.create_from_data(TERRAIN_SIZE,TERRAIN_SIZE,false,Image.FORMAT_RH,raw)
	return ImageTexture.create_from_image(img) if img else null

static func unpack(f: FileAccess, expected:=-1) -> PackedByteArray:
	if not f or f.get_length()-f.get_position()<8:return PackedByteArray()
	var size:=f.get_32()
	var clen:=f.get_32()
	if expected>=0 and size!=expected:return PackedByteArray()
	if size<1 or size>67108864 or clen<8 or clen>67108864:return PackedByteArray()
	if f.get_length()-f.get_position()<clen:return PackedByteArray()
	var compressed:=f.get_buffer(clen)
	if compressed.size()!=clen or compressed.decode_u32(0)!=0xfd2fb528:return PackedByteArray()
	var raw:=compressed.decompress(size,FileAccess.COMPRESSION_ZSTD)
	return raw if raw.size()==size else PackedByteArray()

static func grid_bytes(side:int)->int:
	return 12+56*(side+1)*(side+5)+4*(side*side*6+side*24)

static func valid_shape(b:PackedByteArray,layer:int)->bool:
	if b.size()<12 or b.decode_u32(0)!=layer:return false
	var n=b.decode_u32(4)
	var idx=b.decode_u32(8)
	if n<3 or idx<3 or idx%3!=0 or b.size()!=12+n*56+idx*4:return false
	for t in b.slice(12+n*56).to_int32_array():
		if t<0 or t>=n:return false
	return true

static func proper_grid(b:PackedByteArray,side:int)->bool:
	return b.size()==grid_bytes(side) and b.decode_u32(4)==(side+1)*(side+5) and valid_shape(b,GROUND)

static func read_relief(path:="res://data/relief.dat")->Array:
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<144 or f.get_length()>134217728:return []
	if f.get_32()!=TERRAIN_SIZE or f.get_32()!=CELL_SIZE or f.get_32()!=PLAY_LIMIT:return []
	var tail:=f.get_length()-36
	var hash0:=HashingContext.new()
	hash0.start(HashingContext.HASH_SHA256)
	f.seek(0)
	while f.get_position()<tail:
		var size:=mini(tail-f.get_position(),1048576)
		var chunk:=f.get_buffer(size)
		if chunk.size()!=size:return []
		hash0.update(chunk)
	if f.get_buffer(4).get_string_from_ascii()!="QRL1" or hash0.finish()!=f.get_buffer(32):return []
	f.seek(12)
	var result:=[]
	for i in 6:
		var side:int=[0,0,0,96,32,16][i]
		var expected:=4*TERRAIN_SIZE*TERRAIN_SIZE if i<3 else grid_bytes(side)
		var raw:=unpack(f,expected)
		if raw.is_empty() or (i>=3 and not proper_grid(raw,side)):return []
		result.append(raw)
	if f.get_position()!=tail:return []
	return result

static func read_plane(f:FileAccess,side:int,fmt:Image.Format,mips:=false)->Image:
	if side<1 or side>4096:return null
	var channels:=4 if fmt==Image.FORMAT_RGBA8 else (3 if fmt==Image.FORMAT_RGB8 else 1)
	var payload:=unpack(f,side*side*channels)
	if payload.is_empty():return null
	return pic(payload,side,fmt,mips)

static func read_layers(f:FileAccess,side:int,count:int,mips:=false)->Array[Image]:
	var layers:Array[Image]=[]
	if not f or f.get_length()<8 or f.get_32()!=side or f.get_32()!=count:return []
	for j in count:
		var image=read_plane(f,side,Image.FORMAT_RGBA8,mips)
		if not image:return []
		layers.append(image)
	if f.get_position()!=f.get_length():return []
	return layers

static func pic(b: PackedByteArray, dim: int, fmt: Image.Format, mipmaps: bool) -> Image:
	var im := Image.create_from_data(dim,dim,false,fmt,b)
	if mipmaps:
		im.generate_mipmaps()
	return im

func height(x: float, z: float) -> float:
	if dem == null: return 0.0
	x=clampf(x+half,0,half*2-1.001)
	z=clampf(z+half,0,half*2-1.001)
	var px:=int(x)
	var pz:=int(z)
	return lerpf(lerpf(dem.get_pixel(px,pz).r,dem.get_pixel(px+1,pz).r,x-px),
		lerpf(dem.get_pixel(px,pz+1).r,dem.get_pixel(px+1,pz+1).r,x-px),z-pz)

class Channel:
	var a:Vector2
	var b:Vector2
	var unit:Vector2
	var step:Vector2
	var from:float
	var rise:float
	var width:float
	var change:float
	func _init(v,w):
		a=Vector2(v[0],v[1])
		b=Vector2(w[0],w[1])
		step=b-a
		unit=step/step.length_squared()
		from=v[2]-1.244
		rise=w[2]-v[2]
		width=v[3]*.5
		change=w[3]*.5-width

class Tank:
	var origin:Vector2
	var surface:float
	var extent:Vector2
	var axis:Vector2
	func _init(data):
		origin=Vector2(data[1],data[3])
		surface=data[2]
		extent=Vector2(data[4],data[5])
		axis=Vector2(data[6],data[7]).normalized()
	func margin(here:Vector2)->float:
		var pos=here-origin
		var offset=Vector2(pos.dot(axis),axis.cross(pos)).abs()-extent
		return maxf(offset.x,offset.y) if offset.x<=0 and offset.y<=0 else offset.max(Vector2.ZERO).length()

# The beam height is also used to follow the runner under bridges.
# Index at load time. Only the few crossings near the camera matter.
var spans:Dictionary={}
class Span:
	var p:Vector3
	var axis:Vector2
	var ext:Vector2
	var timber:bool
	func _init(v):
		p=Vector3(v[1],v[2],v[3])
		axis=Vector2(v[4],v[5])
		ext=Vector2(v[6],v[7])
		timber=bool(v[8])
	func edge(q:Vector3)->float:
		var d=Vector2(q.x-p.x,q.z-p.z)
		return maxf(absf(d.dot(axis))-ext.x,absf(d.cross(axis))-ext.y)
func add_span(v):
	var item=Span.new(v)
	var r:float=item.ext.length()+6.
	var p=item.p
	for x in range(floori((p.x-r)/20.),floori((p.x+r)/20.)+1):
		for z in range(floori((p.z-r)/20.),floori((p.z+r)/20.)+1):
			var key=Vector2i(x,z)
			if not spans.has(key):spans[key]=[]
			spans[key].append(item)
func deck_height(q:Vector3)->float:
	var cell=spans.get(Vector2i(floori(q.x/20.),floori(q.z/20.)))
	if cell:
		for item in cell:
			if item.edge(q)<.0:return item.p.y
	return -INF
func timber_at(q:Vector3)->bool:
	var cell=spans.get(Vector2i(floori(q.x/20.),floori(q.z/20.)))
	if cell:
		for item in cell:
			if item.timber and absf(item.p.y-q.y)<.067 and item.edge(q)<.006:return true
	return false
func below_span(q:Vector3,puma:Vector3,rear:Vector3)->Vector2:
	var cell=spans.get(Vector2i(floori(q.x/20.),floori(q.z/20.)))
	if not cell:return Vector2(q.y,0.)
	var y=q.y
	var blend=.0
	for item in cell:
		var drop:float=item.p.y-puma.y
		if drop<.388 or drop>4.14:continue
		# A road climbing the ramp can be far below the top of
		# the deck as well. Only lower a pivot over the watercourse.
		var offset=Vector2(puma.x-item.p.x,puma.z-item.p.z)
		var bank:float=absf(offset.dot(item.axis))-item.ext.x
		if bank>1.12:continue
		var channel=1.-smoothstep(-.48,1.12,bank)
		var gap:float=item.edge(q)
		var reach:float=minf(gap,minf(item.edge(q+.51*rear),item.edge(q+rear)))
		if reach>4.79:continue
		var nearby=(1.-smoothstep(.84,4.79,reach))*smoothstep(.388,1.093,drop)
		var cut=1.-smoothstep(1.78,3.728,drop)
		blend=maxf(blend,nearby*cut*channel)
		if gap<4.45:
			var ceiling=smoothstep(.388,.943,drop)*(1.-smoothstep(.824,4.45,gap))
			y=lerpf(y,minf(y,item.p.y-.787),ceiling*channel)
	return Vector2(y,blend)

func river(pos:Vector3)->Vector4:
	# Nearest point on the water surface, and distance to the nearer bank.
	var here=Vector2(pos.x,pos.z)
	var nearest=INF
	var nearest_point=Vector4(0.,-1000.,0.,INF)
	for lane in waterways:
		var t=clampf((here-lane.a).dot(lane.unit),0.,1.)
		var point=lane.a+t*lane.step
		var dist=here.distance_squared_to(point)
		if dist<nearest:
			nearest=dist
			nearest_point=Vector4(point.x,lane.from+t*lane.rise,point.y,sqrt(dist)-lane.width-t*lane.change)
	for basin in pools:
		var dist=here.distance_to(Vector2(basin.x,basin.z))-basin.w
		if dist<nearest_point.w:
			nearest_point=Vector4(basin.x,basin.y,basin.z,dist)
	# The end of an irrigation trough can hang directly over a lower
	# pool. All the modelled stone basins are shallower than the body.
	# Disregard the raised flow for a paw or camera below its bed.
	for tank in tanks:
		if tank.surface>pos.y+.735:continue
		var dist=tank.margin(here)
		if dist<nearest_point.w:
			nearest_point=Vector4(tank.origin.x,tank.surface,tank.origin.y,dist)
	return nearest_point

# Read a bounded, single-channel table. Its digest incorporates
# the installed garden index, which also binds the texture coordinates
# and the transforms to the models actually drawn in each room.
static func read_umbra(blob:PackedByteArray,gardens:PackedByteArray)->Image:
	if gardens.size()!=80 or blob.size()<56 or blob.size()>2097152:return null
	if blob.slice(0,4).get_string_from_ascii()!="QFA1":return null
	var body:=blob.slice(36)
	var check:=HashingContext.new()
	check.start(HashingContext.HASH_SHA256)
	check.update(gardens)
	check.update(body)
	if check.finish()!=blob.slice(4,36):return null
	var raw:=body.decompress(1536*960,FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=1536*960:return null
	var im:=Image.create_from_data(1536,960,false,Image.FORMAT_R8,raw)
	im.generate_mipmaps()
	return im

static func read_panels(blob:PackedByteArray)->Texture2DArray:
	if blob.size()<44 or blob.size()>10485760:return null
	if blob.slice(0,4).get_string_from_ascii()!="QCL1" or blob.decode_u32(4)!=blob.size()-40:return null
	var compressed=blob.slice(40)
	var digest=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(compressed)
	if digest.finish()!=blob.slice(8,40):return null
	var page=640*352*3
	var raw=compressed.decompress(page*12,FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=page*12:return null
	var pieces:Array[Image]=[]
	for i in 12:
		var cloth=Image.create_from_data(640,352,false,Image.FORMAT_RGB8,raw.slice(i*page,(i+1)*page))
		if not cloth or cloth.is_empty() or cloth.generate_mipmaps()!=OK:return null
		pieces.append(cloth)
	var stack=Texture2DArray.new()
	if stack.create_from_images(pieces)!=OK:return null
	return stack

static func read_cups(blob:PackedByteArray)->Image:
	if blob.size()<44 or blob.size()>8388608:return null
	if blob.slice(0,4).get_string_from_ascii()!="QBE2" or blob.decode_u32(4)!=blob.size()-40:return null
	var compressed=blob.slice(40)
	var digest=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(compressed)
	if digest.finish()!=blob.slice(8,40):return null
	var raw=compressed.decompress(2048*2048*3,FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=2048*2048*3:return null
	var im=Image.create_from_data(2048,2048,false,Image.FORMAT_RGB8,raw)
	if not im or im.is_empty() or im.generate_mipmaps()!=OK:return null
	return im

var districts=preload("res://scripts/districts.gd").new()
# Publish progress and check for cancellation between costly decodes.
# Only publish through the receiver. The title does not need to read
# partially populated resources.
func step(value:int,report:Callable)->bool:
	phase=value
	return report.is_valid() and report.call(value)

# Keep the checksums on the file worker while textures load. Both checks
# finish before their results can be used by the rest of the archive.
func scan_districts(additional:Callable)->bool:
	if not districts.open_all():return false
	if not gutters.read(FileAccess.get_file_as_bytes("res://data/gutters.dat"),FileAccess.get_file_as_bytes("res://data/streets-index.dat")):return false
	if not jars.read(FileAccess.get_file_as_bytes("res://data/jars.dat"),FileAccess.get_file_as_bytes("res://data/gardens-index.dat")):return false
	if additional.is_valid():additional.call()
	return true

func build(report:Callable=Callable(),additional:Callable=Callable()) -> void:
	var t:=Time.get_ticks_msec()
	var indexer:=Thread.new()
	var parallel:=indexer.start(scan_districts.bind(additional))==OK
	var ready:bool=false
	if not parallel:ready=scan_districts(additional)
	prepare_resources(report)
	if parallel:ready=indexer.wait_to_finish()==true
	if not ready and failure.is_empty():failure=districts.FAILURE
	if not failure.is_empty() or not assets_complete:return
	load_time=Time.get_ticks_msec()-t
	valid=true
	phase=68

var assets_complete:=false
func prepare_resources(report:Callable=Callable()) -> void:
	var photos := FileAccess.open("res://data/surfaces.dat", FileAccess.READ)
	if photos==null:
		failure="Missing surface library"
		return
	var count:=photos.get_32()
	var size:=photos.get_32()
	if count!=29 or size!=1024:
		failure="Unrecognised surface library"
		return
	var albedos: Array[Image]=[]
	var normals: Array[Image]=[]
	for i in count:
		for j in 2:
			var im:=Image.new()
			var length=photos.get_32()
			if length<16 or length>8388608 or length>photos.get_length()-photos.get_position():
				failure="Damaged surface library"
				return
			var err:=im.load_jpg_from_buffer(photos.get_buffer(length))
			if err != OK or im.get_width()!=size or im.get_height()!=size:
				failure="Damaged surface library"
				return
			im.convert(Image.FORMAT_RGB8)
			im.generate_mipmaps()
			if j==0: albedos.push_back(im)
			else: normals.push_back(im)
		if step(5+int(42.0*(i+1)/count),report):return
	# Layer 29 stores the long-term wear of loose ground and a separate,
	# repeating map of shallow, weathered impressions at walking scale.
	var pressed=FileAccess.open("res://data/traffic.dat",FileAccess.READ)
	if not pressed:
		failure="Missing plaza surface data"
		return
	var worn=unpack(pressed,6*size*size)
	var split=3*size*size
	if worn.size()!=2*split:
		failure="Damaged plaza surface data"
		return
	albedos.append(pic(worn.slice(0,split),size,Image.FORMAT_RGB8,true))
	normals.append(pic(worn.slice(split),size,Image.FORMAT_RGB8,true))
	worn.clear()
	# Layer 30 is registered in metres on all three projections.
	var rockfile=FileAccess.open("res://data/strata.dat",FileAccess.READ)
	if not rockfile or rockfile.get_length()>16777216:
		failure="Missing bedrock surfaces"
		return
	for j in 2:
		var img=Image.new()
		if rockfile.get_position()+4>rockfile.get_length():
			failure="Damaged bedrock surfaces"
			return
		var length=rockfile.get_32()
		if length<16 or length>rockfile.get_length()-rockfile.get_position():
			failure="Damaged bedrock surfaces"
			return
		if img.load_jpg_from_buffer(rockfile.get_buffer(length))!=OK or img.get_width()!=size or img.get_height()!=size:
			failure="Damaged bedrock surfaces"
			return
		img.convert(Image.FORMAT_RGB8)
		img.generate_mipmaps()
		if j==0:albedos.append(img)
		else:normals.append(img)
	surfaces=Texture2DArray.new()
	relief=Texture2DArray.new()
	if surfaces.create_from_images(albedos)!=OK or relief.create_from_images(normals)!=OK:
		failure="Texture arrays unavailable. OpenGL 3.3 is required."
		return
	albedos.clear()
	normals.clear()
	if step(48,report):return
	var cloud_data=FileAccess.get_file_as_bytes("res://data/noise.dat")
	if cloud_data.size()!=4194304:
		failure="Damaged sky texture"
		return
	cloud=ImageTexture.create_from_image(pic(cloud_data,1024,Image.FORMAT_RGBA8,true))
	cloud_data.clear()
	var bank=FileAccess.open("res://data/cumulus.dat",FileAccess.READ)
	if not bank or bank.get_32()!=128:
		failure="Missing cloud volume"
		return
	var voxels=unpack(bank,128*128*128)
	if voxels.size()!=128*128*128:
		failure="Damaged cloud volume"
		return
	var planes:Array[Image]=[]
	for level in 128:
		planes.push_back(pic(voxels.slice(level*16384,(level+1)*16384),128,Image.FORMAT_R8,false))
	vapour=ImageTexture3D.new()
	if vapour.create(Image.FORMAT_R8,128,128,128,false,planes)!=OK:
		vapour=null
	if step(49,report):return
	var skyfile=FileAccess.open("res://data/firmament.dat",FileAccess.READ)
	if not skyfile:
		failure="Missing celestial sphere"
		return
	var sky_data=unpack(skyfile,4096*2048*3)
	if sky_data.is_empty():
		failure="Damaged celestial sphere"
		return
	var stars=Image.create_from_data(4096,2048,false,Image.FORMAT_RGB8,sky_data)
	sky_data.clear()
	stars.generate_mipmaps()
	firmament=ImageTexture.create_from_image(stars)
	var moonfile=FileAccess.open("res://data/moon.dat",FileAccess.READ)
	if not moonfile:
		failure="Missing lunar surface"
		return
	var data=unpack(moonfile,2048*1024*3)
	if data.size()!=2048*1024*3:
		failure="Damaged lunar surface"
		return
	var moon=Image.create_from_data(2048,1024,false,Image.FORMAT_RGB8,data)
	moon.generate_mipmaps()
	lunar_albedo=ImageTexture.create_from_image(moon)
	if year.readings.is_empty() and not year.open():
		failure="Damaged sky coordinates"
		return
	var paths=JSON.parse_string(FileAccess.get_file_as_string("res://data/sunpath.json"))
	if not (paths is Dictionary and paths.get("sites") is Array and paths.sites.size()==4):
		failure="Missing sky coordinates"
		return
	ephemeris=paths
	for day in paths.sites:
		if not (day is Dictionary and day.get("frames") is Array and day.frames.size()==97):
			failure="Damaged sky coordinates"
			return
		for p in day.frames:
			if not p is Array or p.size()!=36:
				failure="Damaged sky sample"
				return
			for scalar in p:
				if not (scalar is float or scalar is int) or not is_finite(scalar):
					failure="Invalid ephemeris"
					return
	if step(50,report):return
	var terrain=read_relief()
	if terrain.is_empty():
		failure="The terrain data are missing or damaged."
		return
	tile_size=CELL_SIZE
	boundary=PLAY_LIMIT
	half=(TERRAIN_SIZE-1)>>1
	dem=pic(terrain[0],TERRAIN_SIZE,Image.FORMAT_RF,false)
	terrain[0]=null
	height_tex=ImageTexture.create_from_image(dem)
	mask_cpu=pic(terrain[1],TERRAIN_SIZE,Image.FORMAT_RGBA8,true)
	terrain[1]=null
	masks=ImageTexture.create_from_image(mask_cpu)
	mask_cpu.clear_mipmaps()
	bio_cpu=pic(terrain[2],TERRAIN_SIZE,Image.FORMAT_RGBA8,true)
	terrain[2]=null
	biome=ImageTexture.create_from_image(bio_cpu)
	bio_cpu.clear_mipmaps()
	var plots=FileAccess.open("res://data/furrows.dat",FileAccess.READ)
	var field_image=read_plane(plots,TERRAIN_SIZE,Image.FORMAT_RGB8)
	if not field_image:
		failure="Missing field library"
		return
	furrows=ImageTexture.create_from_image(field_image)
	field_image=null
	if step(51,report):return
	var pasture=FileAccess.open("res://data/pasture.dat",FileAccess.READ)
	if not pasture or pasture.get_length()<8:
		failure="Missing ground cover"
		return
	grass_step=pasture.get_32()
	grass_side=pasture.get_32()
	if grass_step!=8 or grass_side!=360:
		failure="Damaged valley grid"
		return
	var density=read_plane(pasture,TERRAIN_SIZE,Image.FORMAT_R8)
	grass_limits=unpack(pasture,12*grass_side*grass_side).to_vector3_array()
	if not density or grass_limits.size()!=grass_side*grass_side:
		failure="Damaged valley grid"
		return
	sward=ImageTexture.create_from_image(density)
	density=null
	if step(52,report):return
	var bed=FileAccess.open("res://data/strawbed.dat",FileAccess.READ)
	var pages=read_layers(bed,512,4,true)
	strawbed=Texture2DArray.new()
	if pages.is_empty() or strawbed.create_from_images(pages)!=OK:
		failure="Could not prepare ground shadows"
		return
	pages.clear()
	var relief_light=FileAccess.open("res://data/horizons.dat",FileAccess.READ)
	var fields=read_layers(relief_light,361,141)
	horizons=Texture2DArray.new()
	if fields.is_empty() or horizons.create_from_images(fields)!=OK:
		failure="Could not prepare mountain shadows"
		return
	fields.clear()
	var grit_data=FileAccess.get_file_as_bytes("res://data/scree.dat")
	if grit_data.size()!=4194304:
		failure="Damaged hillside texture"
		return
	grit=ImageTexture.create_from_image(pic(grit_data,1024,Image.FORMAT_RGBA8,true))
	grit_data.clear()
	if step(53,report):return
	var upland=FileAccess.open("res://data/highlands.dat",FileAccess.READ)
	if not upland or upland.get_length()<24 or upland.get_32()!=2304:
		failure="Missing highland relief"
		return
	var heights=read_plane(upland,2304,Image.FORMAT_RGBA8,true)
	if not heights or upland.get_position()+4>upland.get_length() or upland.get_32()!=2560:
		failure="Damaged highland relief"
		return
	highlands=ImageTexture.create_from_image(heights)
	heights=null
	if step(54,report):return
	var plots0=read_plane(upland,2560,Image.FORMAT_RGBA8,true)
	if not plots0:
		failure="Damaged highland fields"
		return
	cropland=ImageTexture.create_from_image(plots0)
	plots0=null
	if not read_rootshade():
		failure="The highland shade data is missing or damaged."
		return
	if step(55,report):return
	if not read_foliage():
		failure="The foliage atlas is missing or incomplete."
		return
	loaded_mask=Image.create(32,32,false,Image.FORMAT_R8)
	loaded_mask.fill(Color.BLACK)
	near_cells=ImageTexture.create_from_image(loaded_mask)
	if not hearths.read(FileAccess.get_file_as_bytes("res://data/hearths.dat")):
		failure="Missing stove positions"
		return
	if not bundles.read(FileAccess.get_file_as_bytes("res://data/bundles.dat")):
		failure="Missing parcel positions"
		return
	if not pottery.read(FileAccess.get_file_as_bytes("res://data/service.dat")):
		failure="Missing vessel positions"
		return
	if not bedding.read(FileAccess.get_file_as_bytes("res://data/bedding.dat")):
		failure="Missing woven surface profiles"
		return
	if step(56,report):return
	var openings=FileAccess.get_file_as_bytes("res://data/daylight.dat")
	if not halls.read(openings):
		failure="Missing room profiles"
		return
	portals=ImageTexture.create_from_image(pic(openings,128,Image.FORMAT_RGBAF,false))
	if step(57,report):return
	materials[OPAQUE]=material("masonry",["surfaces","relief","cloud","height_tex","grit","portals"])
	materials[DETAIL]=materials[OPAQUE]
	var curls=FileAccess.get_file_as_bytes("res://data/locks.dat")
	if curls.size()!=512*512*3:
		failure="Damaged fibre surface"
		return
	fleece=ImageTexture.create_from_image(pic(curls,512,Image.FORMAT_RGB8,true))
	var slip=read_cups(FileAccess.get_file_as_bytes("res://data/beakers.dat"))
	if not slip:
		failure="Damaged tableware surface"
		return
	tableware=ImageTexture.create_from_image(slip)
	panels=read_panels(FileAccess.get_file_as_bytes("res://data/panels.dat"))
	if not panels:
		failure="Damaged woven panels"
		return
	materials[GOODS]=material("wares",["surfaces","relief","cloud","grit","portals","fleece","tableware","panels"])
	materials[FAR]=material("far",["surfaces","cloud","near_cells"])
	materials[GROUND]=material("ground",["surfaces","relief","height_tex","biome","masks","cloud","grit","furrows","sward","strawbed"])
	materials[SIMPLE]=material("foothill",["surfaces","height_tex","biome","masks","cloud","grit","furrows"])
	materials[SIERRA]=material("sierra",["cloud"])
	materials[SIERRA].render_priority=-120
	materials[HORIZON]=material("horizon",["cloud","grit","highlands","cropland","biome","masks","rootshade"])
	materials[WATER]=material("water",["cloud"])
	materials[MEADOW]=material("pasture",["cloud","sward","biome","height_tex","petals"])
	materials[GROVE]=material("grove",["cloud","petals","near_cells"])
	materials[OUTPOST]=material("outlying",["cloud","surfaces"])
	materials[FLOWER]=material("leaves",["cloud","petals"])
	materials[SPROUT]=material("sprig",["cloud","petals"])
	var floor_shadow=read_umbra(FileAccess.get_file_as_bytes("res://data/umbra.dat"),FileAccess.get_file_as_bytes("res://data/gardens-index.dat"))
	if not floor_shadow:
		failure="Damaged floor shadow atlas"
		return
	umbra=ImageTexture.create_from_image(floor_shadow)
	materials[CONTACT]=material("softground",["umbra"])
	materials[BRANCH]=material("branch",["surfaces","relief","cloud"])
	materials[ICHU]=material("ichu",["surfaces","cloud"])
	if not roofs.prepare(self):
		failure="Damaged roof library"
		return
	materials[FAUNA]=material("fauna",["cloud","surfaces","portals"])
	if step(58,report):return
	for i in 3:read_grid(terrain[i+3])
	terrain.clear()
	var skyline=FileAccess.open("res://data/skyline.dat",FileAccess.READ)
	if not skyline:
		failure="Missing skyline"
		return
	for width in [48,24,12,8,6]:
		var grid=unpack(skyline,grid_bytes(width))
		if not proper_grid(grid,width):
			failure="Invalid terrain grid"
			return
		read_grid(grid)
	for level in 3:
		if step(59+level,report):return
		var banks=[]
		var num=skyline.get_32()
		if num!=56:
			failure="Invalid mountain mesh library"
			return
		for section in num:
			var surface=unpack(skyline)
			# Each side has 12 terrain sectors, a grove and distant dwellings.
			var layer:int=HORIZON if section%14<12 else (GROVE if section%14==12 else OUTPOST)
			if not valid_shape(surface,layer):
				failure="Damaged mountain sector"
				return
			banks.append(read_single_mesh(surface))
		hills.append(banks)
	for width in [24,12,6]:
		var grid=unpack(skyline,grid_bytes(width))
		if not proper_grid(grid,width):
			failure="Damaged quadrant"
			return
		quadrants.append(read_single_mesh(grid,true))
	if skyline.get_position()!=skyline.get_length():
		failure="Damaged mountain mesh library"
		return
	if not read_sierra():
		failure="Damaged high mountain mesh"
		return
	if step(63,report):return
	if not read_models():
		failure="The plant and object library is missing or incomplete."
		return
	var stamp=Elevation.signature()
	contours.load_data(stamp)
	roofline=preload("res://scripts/telephoto.gd").heights("res://data/roofline.dat",stamp)
	canopy=read_canopy(stamp)
	if canopy:
		for key in [GROUND,SIMPLE,OPAQUE,FAR]:materials[key].set_shader_parameter(&"cover_heights",canopy)
	if step(65,report):return
	stats["surface_count"]=count
	var streams=JSON.parse_string(FileAccess.get_file_as_string("res://data/streams.json"))
	if not streams is Array or streams.is_empty():
		failure="Missing streams"
		return
	for path in streams:
		if not path is Array or path.size()<2:
			failure="Damaged waterway"
			return
		for q in path:
			if not q is Array or q.size()!=4:
				failure="Invalid river point"
				return
			for scalar in q:
				if not (scalar is float or scalar is int) or not is_finite(scalar):
					failure="Invalid river coordinates"
					return
		for k in range(1,path.size()):
			if path[k-1][0]==path[k][0] and path[k-1][1]==path[k][1]:
				failure="Invalid river segment"
				return
			waterways.append(Channel.new(path[k-1],path[k]))
	if step(66,report):return
	var features=JSON.parse_string(FileAccess.get_file_as_string("res://data/places.json"))
	if not features is Dictionary or not features.get("totals") is Dictionary or not features.get("effects") is Array or not features.get("landmarks") is Array:
		failure="Damaged place index"
		return
	if not valid_terraces(features):
		failure="Damaged terrace index"
		return
	if not valid_volumes(features):
		failure="Damaged outcrop index"
		return
	records=features
	if not treads.read() or treads.count!=int(records.totals.get("stairs",0)):
		failure="Missing tread geometry"
		return
	for feature in records.effects:
		if feature[0]=="span":add_span(feature)
		if feature[0]=="cistern":
			tanks.append(Tank.new(feature))
		if feature[0]=="pool":
			pools.append(Vector4(feature[1],feature[2],feature[3],feature[4]))
	if not water_skin.load_surface():
		failure="Damaged river height table"
		return
	if not falls.load_all():
		failure="Damaged water column table"
		return
	if step(67,report):return
	if DisplayServer.get_name()!="headless":
		read_underlay()
		if read_distance():
			read_visibility()
		else:
			push_warning("Long-distance building silhouettes are unavailable.")
	assets_complete=true

# Optional occlusion data. Missing or corrupt accelerators must not hide
# any part of the world. Load complete tables before enabling culling.
# Each start addresses four consecutive triangles in one city cell.
static func valid_terraces(features:Dictionary)->bool:
	var groups=features.get("terraces")
	if not groups is Array or groups.is_empty() or groups.size()>1024:return false
	var seen:={}
	var total:=0
	for group in groups:
		if not group is Array or group.size()!=3:return false
		for i in 2:
			if not group[i] is float or not is_finite(group[i]) or group[i]!=floorf(group[i]) or absf(group[i])>16.:return false
		var key=Vector2i(int(group[0]),int(group[1]))
		if seen.has(key) or not group[2] is Array or group[2].is_empty() or group[2].size()>2048:return false
		seen[key]=true
		var end:=0
		for start in group[2]:
			if not start is float or not is_finite(start) or start<end or start>5592393.:return false
			if start!=floorf(start) or int(start)%3!=0:return false
			end=int(start)+12
			total+=1
	return total>0 and total<=131072

static func valid_volumes(features:Dictionary)->bool:
	var entries=features.get("volumes")
	if not entries is Array or entries.size()>256 or entries.size()!=features.totals.get("carved_outcrops",-1):return false
	for row in entries:
		if not row is Array or row.size()!=11:return false
		for i in 10:
			if not row[i] is float or not is_finite(row[i]):return false
			if i<4 and (absf(row[i])>4194304. or row[i]!=floorf(row[i])):return false
		if absf(row[0])>15. or absf(row[1])>15.:return false
		if row[2]<.0 or row[3]<12. or row[3]>393216.:return false
		if int(row[2])%3 or int(row[3])%3:return false
		if not row[10] is Array or row[10].size()%3 or row[10].size()>1536:return false
		for p in row[10]:
			if not p is float or not is_finite(p) or p<.0 or p>=row[3] or p!=floorf(p):return false
		for i in [4,5,6]:
			if row[i]<-1648. or row[i+3]>1648. or row[i]>=row[i+3]:return false
	return true

# The first 800 x 800 words index a variable length list of nearby
# occluders. Check offsets before publishing the table to the material.
func read_rootshade(path:="res://data/rootshade.dat")->bool:
	var f=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<52 or f.get_length()>4198400:return false
	var end:int=f.get_length()-32
	var check=HashingContext.new()
	check.start(HashingContext.HASH_SHA256)
	check.update(f.get_buffer(end))
	if check.finish()!=f.get_buffer(32):return false
	f.seek(0)
	if f.get_buffer(4).get_string_from_ascii()!="QRT1":return false
	var b=unpack(f,4194304)
	if b.is_empty() or f.get_position()!=end:return false
	var last:=640000
	for cell in b.slice(0,2560000).to_int32_array():
		if cell==0:continue
		var n:int=cell>>24
		if n<=0 or n>16 or (cell&0xffffff)!=last:return false
		last+=2*n
	if last==640000 or last>1048576:return false
	rootshade=ImageTexture.create_from_image(pic(b,1024,Image.FORMAT_RGBA8,false))
	return rootshade!=null

# The first two meshes give the eastern and western views in the long lens.
# The second pair uses the same bearings with less detail on broad slopes.
func read_sierra(path:="res://data/cordillera.dat")->bool:
	var f=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<100 or f.get_length()>8388608:return false
	var count:int=f.get_length()-32
	var check=HashingContext.new()
	check.start(HashingContext.HASH_SHA256)
	check.update(f.get_buffer(count))
	if check.finish()!=f.get_buffer(32):return false
	f.seek(0)
	if f.get_buffer(4).get_string_from_ascii()!="QAN2":return false
	var strips:=[]
	var sizes:=[]
	for side in 4:
		var block=unpack(f)
		if not valid_shape(block,SIERRA):return false
		var size=block.decode_u32(4)
		if side>=2 and size>=sizes[side-2]:return false
		sizes.append(size)
		var axis=1. if side%2==0 else -1.
		var points=block.slice(12,12+size*12).to_vector3_array()
		var normals=block.slice(12+size*12,12+size*24).to_vector3_array()
		for i in size:
			var p:Vector3=points[i]
			var n:Vector3=normals[i]
			if not p.is_finite() or p.x*axis<24000. or p.x*axis>102000. or absf(p.y)>4000. or absf(p.z)>55000.:return false
			if not n.is_finite() or n.y<=.0 or absf(n.length_squared()-1.)>.001:return false
		var mesh=read_single_mesh(block)
		# The material projects each surface to the outer end of the
		# camera frustum. Its unprojected vertices can lie 100 km away.
		mesh.custom_aabb=AABB(Vector3(12490.,-1960.,-2650.),Vector3(20.,4180.,24400.)) if side%2==0 else AABB(Vector3(-12510.,-1960.,-9900.),Vector3(20.,4180.,12550.))
		strips.append(mesh)
	if f.get_position()!=count:return false
	sierra=strips
	return true

# This accelerator is optional. One stationary mesh follows the complete
# city, including the distant skyline. Check the two archive signatures
# before using it. On failure draw everything in the view as usual.
func read_visibility(path:="res://data/opaque.dat")->bool:
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<52 or f.get_length()>16777216:return false
	var header:=f.get_buffer(8)
	if header.slice(0,4).get_string_from_ascii()!="QOV2":return false
	var total:=header.decode_u32(4)
	if total<52 or total>9600004 or (total-4)%12!=0:return false
	var digest:=f.get_buffer(32)
	var payload:=f.get_buffer(f.get_length()-40)
	var check:=HashingContext.new()
	check.start(HashingContext.HASH_SHA256)
	for file in ["res://data/city-index.dat","res://data/streets-index.dat"]:
		var index:=FileAccess.get_file_as_bytes(file)
		if index.size()!=80:return false
		check.update(index)
	check.update(header)
	check.update(payload)
	if check.finish()!=digest:return false
	var data:=payload.decompress(total,FileAccess.COMPRESSION_ZSTD)
	if data.size()!=total:return false
	var n:=data.decode_u32(0)
	if n<3 or n>400000 or 4+n*12>total-12:return false
	var vertices:=data.slice(4,4+n*12).to_vector3_array()
	var indices:=data.slice(4+n*12).to_int32_array()
	if indices.size()>1200000:return false
	for p:Vector3 in vertices:
		if not p.is_finite():return false
		if absf(p.x)>1900. or absf(p.z)>1900. or absf(p.y)>1900.:return false
	for i:int in indices:
		if i<0 or i>=n:return false
	city_vertices=vertices
	city_indices=indices
	return true

func read_underlay(path:="res://data/underlay.dat")->bool:
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<48 or f.get_length()>2097152:return false
	if f.get_buffer(4).get_string_from_ascii()!="QSV1":return false
	var n:=121*121
	var total:=4+n*12+120*120*24
	if f.get_32()!=total:return false
	var digest:=f.get_buffer(32)
	var payload:=f.get_buffer(f.get_length()-40)
	var check:=HashingContext.new()
	check.start(HashingContext.HASH_SHA256)
	check.update(payload)
	if check.finish()!=digest:return false
	var plain:=payload.decompress(total,FileAccess.COMPRESSION_ZSTD)
	if plain.size()!=total or plain.decode_u32(0)!=n:return false
	screen_vertices=plain.slice(4,4+n*12).to_vector3_array()
	screen_indices=plain.slice(4+n*12).to_int32_array()
	return true

# Beyond the regular stream radius a light set of roof and wall faces
# remains available immediately. It follows the same cell ownership rules.
func read_distance(path:="res://data/longview.dat")->bool:
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<52 or f.get_length()>33554432:return false
	if f.get_buffer(4).get_string_from_ascii()!="QSL2":return false
	var cells:=f.get_32()
	var total:=f.get_32()
	var step:=f.get_32()
	if step<1 or step>4:return false
	if cells<1 or cells>1024 or total<64 or total>67108864:return false
	var digest:=f.get_buffer(32)
	var payload:=f.get_buffer(f.get_length()-48)
	var check:=HashingContext.new()
	check.start(HashingContext.HASH_SHA256)
	check.update(payload)
	if check.finish()!=digest:return false
	var data:=payload.decompress(total,FileAccess.COMPRESSION_ZSTD)
	if data.size()!=total:return false
	var found:={}
	var at:=0
	for j in cells:
		if at+16>total:return false
		var key:=Vector2i(data.decode_s32(at),data.decode_s32(at+4))
		if found.has(key) or maxi(absi(key.x),absi(key.y))>16:return false
		var mask:=data.decode_u32(at+8)
		var pieces:=data.decode_u32(at+12)
		if mask<1 or mask>=(1<<(step*step)) or pieces==0 or pieces>2:return false
		found[key]=[mask,[]]
		at+=16
		for i in pieces:
			if at+12>total:return false
			var kind:=data.decode_u32(at)
			var n:=data.decode_u32(at+4)
			var count:=data.decode_u32(at+8)
			if not kind in [GROVE,FAR] or n<3 or count<3 or count%3!=0:return false
			var end:=at+12+56*n+4*count
			if end>total:return false
			found[key][1].append(read_single_mesh(data.slice(at,end)))
			at=end
	if at!=total:return false
	long_view=found
	overview_step=step
	return true

func visitor_position(player:Vector3):
	for code in [FLOWER,MEADOW,BRANCH,FAUNA,SPROUT]:
		materials[code].set_shader_parameter("player_center",player)

func visitor_visible(show:bool):
	materials[FAUNA].set_shader_parameter("show_runner",show)
	materials[BRANCH].set_shader_parameter("show_runner",show)
	materials[FLOWER].set_shader_parameter("show_runner",show)
	materials[SPROUT].set_shader_parameter("show_runner",show)

# Resolve includes on the main thread when the catalog script is opened.
# Dynamic shader imports on a loader thread can require an active scene
# tree, which is no longer available during an engine-initiated exit.
const SURFACE_PROGRAMS={
	"branch":preload("res://materials/branch.gdshader"),
	"dog":preload("res://materials/dog.gdshader"),
	"cavy":preload("res://materials/cavy.gdshader"),
	"colibri":preload("res://materials/colibri.gdshader"),
	"far":preload("res://materials/far.gdshader"),
	"fauna":preload("res://materials/fauna.gdshader"),
	"foothill":preload("res://materials/foothill.gdshader"),
	"ground":preload("res://materials/ground.gdshader"),
	"grove":preload("res://materials/grove.gdshader"),
	"sierra":preload("res://materials/sierra.gdshader"),
	"horizon":preload("res://materials/horizon.gdshader"),
	"ichu":preload("res://materials/ichu.gdshader"),
	"leaves":preload("res://materials/leaves.gdshader"),
	"sprig":preload("res://materials/sprig.gdshader"),
	"masonry":preload("res://materials/masonry.gdshader"),
	"outlying":preload("res://materials/outlying.gdshader"),
	"pasture":preload("res://materials/pasture.gdshader"),
	"softground":preload("res://materials/softground.gdshader"),
	"wares":preload("res://materials/wares.gdshader"),
	"water":preload("res://materials/water.gdshader")}
func material(shader_name: String, uniforms: Array) -> ShaderMaterial:
	var m:=ShaderMaterial.new()
	m.shader=SURFACE_PROGRAMS[shader_name]
	for param in uniforms:
		m.set_shader_parameter(param,get(param))
	return m

static func read_arrays(b: PackedByteArray, at: int, n: int, index_count: int) -> Array:
	var values := []
	values.resize(Mesh.ARRAY_MAX)
	values[Mesh.ARRAY_VERTEX]=b.slice(at,at+12*n).to_vector3_array()
	at+=12*n
	values[Mesh.ARRAY_NORMAL]=b.slice(at,at+12*n).to_vector3_array()
	at+=12*n
	values[Mesh.ARRAY_TEX_UV]=b.slice(at,at+8*n).to_vector2_array()
	at+=8*n
	values[Mesh.ARRAY_TEX_UV2]=b.slice(at,at+8*n).to_vector2_array()
	at+=8*n
	values[Mesh.ARRAY_COLOR]=b.slice(at,at+16*n).to_color_array()
	at+=16*n
	values[Mesh.ARRAY_INDEX]=b.slice(at,at+4*index_count).to_int32_array()
	return values

# In a continuous run of equal-resolution tiles the edge vertices
# match exactly. Drop the vertical strips there to avoid depth contests.
func read_grid(b:PackedByteArray):
	var step:int=[1,3,6,2,4,8,12,16][steps.size()]
	var side:int=tile_size/step
	var width:=side+1
	var cap:=width*width
	var index_count:=side*side*6
	steps.append(read_single_mesh(b,true))
	if step<6 or b.size()<12 or b.decode_u32(4)!=cap+width*4 or b.decode_u32(8)!=index_count+side*24:
		plains.append(steps[-1])
		return
	var values=read_arrays(b,12,cap+width*4,index_count)
	for i in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_COLOR]:
		values[i]=values[i].slice(0,cap)
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,values)
	m.surface_set_material(0,materials[GROUND])
	plains.append(m)

func read_single_mesh(b: PackedByteArray,ground_grid:=false) -> ArrayMesh:
	var m:=ArrayMesh.new()
	if b.size()<12:return m
	var kind:=b.decode_u32(0)
	var count:=b.decode_u32(4)
	var idx:=b.decode_u32(8)
	var arrays=read_arrays(b,12,count,idx)
	if ground_grid:
		# All horizontal samples have zero local elevation. Only the
		# vertical faces joining tiles have negative vertex offsets.
		var pos:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for j in pos.size():
			if pos[j].y<0. and pos[j].y>-LAND_BORDER:pos[j].y=-LAND_BORDER
		arrays[Mesh.ARRAY_VERTEX]=pos
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	m.surface_set_material(0,materials[kind])
	return m

func read_foliage(path:="res://data/petals.dat")->bool:
	var f=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<8 or f.get_length()>134217728:return false
	var n=f.get_32()
	var dim=f.get_32()
	if n!=61 or dim!=512:return false
	var layers:Array[Image]=[]
	for i in n:
		if f.get_position()+4>f.get_length():return false
		var length=f.get_32()
		if length<48 or length>2097152 or length>f.get_length()-f.get_position():return false
		var body=f.get_buffer(length)
		# Read dimensions from the big-endian PNG header before decoding.
		if body.decode_u32(0)!=0x474e5089 or body.decode_u32(4)!=0x0a1a0a0d:return false
		if body.decode_u32(16)!=0x20000 or body.decode_u32(20)!=0x20000:return false
		var tex=Image.new()
		if tex.load_png_from_buffer(body)!=OK or tex.get_width()!=dim or tex.get_height()!=dim:
			return false
		tex.convert(Image.FORMAT_RGBA8)
		tex.generate_mipmaps()
		layers.append(tex)
	if f.get_position()!=f.get_length():return false
	var assembled=Texture2DArray.new()
	if assembled.create_from_images(layers)!=OK:return false
	petals=assembled
	return true

# Optional index lists are verified separately from the full meshes.
# An absent, stale or damaged sidecar leaves full-detail models available.
func read_levels(source:String,path:="res://data/levels.dat")->Dictionary:
	if not FileAccess.file_exists(path):return {}
	var f=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<88 or f.get_length()>16777216:return {}
	if f.get_buffer(4).get_string_from_ascii()!="QLD1":return {}
	if f.get_buffer(32).hex_encode()!=FileAccess.get_sha256(source):return {}
	var rows=f.get_32()
	var raw=f.get_32()
	if rows<1 or rows>8192 or raw<36 or raw>33554432:return {}
	var checksum=f.get_buffer(32)
	var body=f.get_buffer(f.get_length()-76)
	var digest=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(body)
	if digest.finish()!=checksum:return {}
	var b=body.decompress(raw,FileAccess.COMPRESSION_ZSTD)
	if b.size()!=raw:return {}
	var at=0
	var objects={}
	for i in rows:
		if at+16>raw:return {}
		var key=b.decode_u32(at)
		var n=b.decode_u32(at+4)
		var orig=b.decode_u32(at+8)
		var amount=b.decode_u32(at+12)
		at+=16
		if objects.has(key) or key>131071 or n<3 or n>4194304 or amount<1 or amount>32:return {}
		var levels={}
		var prev=orig
		var low=.0
		for j in amount:
			if at+8>raw:return {}
			var span=b.decode_float(at)
			var count=b.decode_u32(at+4)
			at+=8
			if not is_finite(span) or span<=low or count<3 or count%3!=0 or count>=prev or at+4*count>raw:return {}
			var indices=b.slice(at,at+4*count).to_int32_array()
			for index in indices:
				if index<0 or index>=n:return {}
			levels[span]=indices
			prev=count
			low=span
			at+=4*count
		objects[key]=[n,orig,levels]
	return objects if at==raw else {}

func read_models(path:="res://data/models.dat",use_levels:=true)->bool:
	# Prepare a private copy. A truncated archive must never leave the
	# renderer with a partially populated table or a zero-sized surface.
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<4:return false
	var total:=f.get_32()
	if total<123 or total>4096:return false
	var decoded:={}
	var compact_rows:={}
	var levels=read_levels(path) if use_levels else {}
	for i in total:
		if f.get_position()+8>f.get_length():return false
		var id:=f.get_32()
		var n:=f.get_32()
		if n<1 or n>32 or decoded.has(id):return false
		var model:=ArrayMesh.new()
		for j in n:
			if f.get_position()+8>f.get_length():return false
			var size:=f.get_32()
			var stored:=f.get_32()
			if size<192 or size>67108864 or stored<1 or stored+f.get_position()>f.get_length():return false
			var b:=f.get_buffer(stored).decompress(size,FileAccess.COMPRESSION_ZSTD)
			if b.size()!=size:return false
			var kind:=b.decode_u32(0)
			var points:=b.decode_u32(4)
			var indices:=b.decode_u32(8)
			if not materials.has(kind) or points<3 or indices<3 or indices%3!=0:return false
			if 12+points*56+indices*4!=size:return false
			var reduced=levels.get(id*32+j)
			var lods={}
			if reduced and reduced[0]==points and reduced[1]==indices:lods=reduced[2]
			var vertices:=read_arrays(b,12,points,indices)
			model.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,vertices,[],lods)
			if model.get_surface_count()!=j+1:return false
			var trunk=kind==OPAQUE and ((id>=1 and id<=19) or (id>=40 and id<=42) or (id>=195 and id<=197))
			var surface=BRANCH if trunk else kind
			if ((id>=128 and id<=160) or (id>=220 and id<=224)) and kind==OPAQUE and materials.has(GOODS):surface=GOODS
			model.surface_set_material(j,materials[surface])
			if j==0 and id>=50 and id<=52 and materials.has(SPROUT):
				# Build all three lightweight meshes from the original arrays here.
				# Do not read back a mesh from the renderer during the first run.
				var quad=preload("res://scripts/fields.gd").single(vertices,model.get_aabb(),materials[SPROUT])
				if not quad:return false
				compact_rows[id]=quad
		decoded[id]=model
	if f.get_position()!=f.get_length():return false
	if not decoded.has(190) or not decoded.has(194):return false
	if materials.has(SPROUT) and compact_rows.size()!=3:return false
	vegetation=decoded
	sprouts=compact_rows
	return true

func streams(b: PackedByteArray) -> Array:
	var results:=[]
	var at:=0
	while at+12<=b.size():
		var kind:=b.decode_u32(at)
		var n:=b.decode_u32(at+4)
		var ix:=b.decode_u32(at+8)
		at+=12
		match kind:
			TRIANGLES:
				results.append([kind,b.slice(at,at+12*n).to_vector3_array()])
				at+=12*n
			HEIGHT:
				results.append([kind,n,ix,b.slice(at,at+n*ix*4).to_float32_array()])
				at+=4*n*ix
			INSTANCES:
				results.append([kind,ix,n,b.slice(at,at+64*n).to_float32_array()])
				at+=64*n
			_:
				var m:=ArrayMesh.new()
				m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,read_arrays(b,at,n,ix))
				m.surface_set_material(0,materials[kind])
				results.append([kind,m])
				at+=56*n+4*ix
	return results
