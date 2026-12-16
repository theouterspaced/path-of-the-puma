extends RefCounted
## The title and journal remain responsive during resource preparation.
## No worker touches a live node. Mesh instances are added on the main thread.
const SkinFile=preload("res://scripts/skin.gd")
const Fur=preload("res://materials/fur.gdshader")
const PELTS=["light","swift","puma"]
var cat=preload("res://scripts/catalog.gd").new()
var residents=preload("res://scripts/residents.gd").new()
var sounds=preload("res://scripts/soundbank.gd").new()
var pelts=[]
var notes=[]
var positions:PackedVector2Array
var lookup={}
var clock=0.
var error=""
var worker=Thread.new()
var atlas:Texture2D
var atlas_ready=false
var cover:Texture2D
var smalls={}
var recent=[]
var started=false
var complete=false
var stage=0
var meters=Vector2.ZERO
var stage_mutex=Mutex.new()
var interrupted=false

static func illustration(path,levels=true):
	var file="res://data/"+path+".art"
	if not FileAccess.file_exists(file):return null
	var img=Image.new()
	var bytes=FileAccess.get_file_as_bytes(file)
	if bytes.is_empty() or img.load_webp_from_buffer(bytes)!=OK:return null
	if levels:img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

const Guide=preload("res://scripts/wayfinding.gd")
static func scalar(value)->bool:
	return (value is float or value is int) and is_finite(value)

static func valid_note(row,i:int)->bool:
	if not row is Dictionary:return false
	for key in ["id","refs","kind"]:
		if not row.get(key) is String or row[key].is_empty():return false
	if not row.id.is_valid_identifier():return false
	for key in ["pos","body","caption","names"]:
		if not row.get(key) is Array or row[key].size()!=2:return false
		if key=="pos":
			if not scalar(row.pos[0]) or not scalar(row.pos[1]):return false
			if absf(row.pos[0])>=1368. or absf(row.pos[1])>=1368.:return false
		else:
			for phrase in row[key]:
				if not phrase is String or phrase.is_empty():return false
	for key in ["group","yaw","pitch","evidence","radius"]:
		if not scalar(row.get(key)):return false
	if row.group!=floori(i/8.) or row.radius<=0. or row.radius>150.:return false
	if row.evidence<0. or row.evidence>=Guide.EVIDENCE.size() or int(row.evidence)!=row.evidence:return false
	return absf(row.yaw)<=PI+.001 and absf(row.pitch)<PI*.5

func load_guide(data)->bool:
	if not data is Array or data.size()!=Guide.place_count():return false
	var spots=PackedVector2Array()
	var ids={}
	for i in data.size():
		var row=data[i]
		if not valid_note(row,i) or ids.has(row.id):return false
		ids[row.id]=i
		spots.append(Vector2(row.pos[0],row.pos[1]))
	notes=data
	lookup=ids
	positions=spots
	return true

func open():
	cover=illustration("cover")
	# The calendar is available in Settings as soon as the title opens.
	if not cat.year.open():
		error="Damaged sky coordinates"
		return
	var guide=FileAccess.open("res://data/guide.json",FileAccess.READ)
	var reader=JSON.new()
	if guide==null or guide.get_length()>1048576 or reader.parse(guide.get_as_text())!=OK or not load_guide(reader.data):
		error="The place index is incomplete."
		return
	if not sounds.prepare():push_warning("Audio files missing "+str(sounds.missing))

func plate(id:int):
	if id<0 or id>=notes.size():return null
	if smalls.has(id):
		recent.erase(id)
		recent.append(id)
		return smalls[id]
	var pic=illustration("plates/"+notes[id].id)
	if pic==null:return null
	if recent.size()>=6:smalls.erase(recent.pop_front())
	smalls[id]=pic
	recent.append(id)
	return pic

func has_map():
	stage_mutex.lock()
	var ready=atlas_ready
	stage_mutex.unlock()
	return ready

func begin():
	if started or error!="":return
	started=true
	# The dummy rendering backend must not build textures from two
	# threads at once. The desktop build still prepares them off-thread.
	if DisplayServer.get_name()=="headless" or worker.start(prepare)!=OK:
		prepare()

func finished():
	if not complete:check()
	return complete

func update(v):
	stage_mutex.lock()
	stage=v
	var stop=interrupted
	stage_mutex.unlock()
	return stop

func progress():
	stage_mutex.lock()
	var f=stage
	stage_mutex.unlock()
	return f

func cancel():
	stage_mutex.lock()
	interrupted=true
	stage_mutex.unlock()

func shutdown():
	# Normal exits are drained by Valley. A scene removed by its parent
	# can instead reach this point while the world is still loading.
	cancel()
	if worker.is_started():
		# Texture and shader commands can be waiting on the graphics
		# thread. Keep servicing them even if drawing has already stopped.
		while worker.is_alive():
			RenderingServer.force_sync()
			OS.delay_usec(750)
		worker.wait_to_finish()
	complete=true

func check():
	if not started or complete:return
	if worker.is_started():
		if worker.is_alive():return
		worker.wait_to_finish()
	if stage!=100 and error=="" and not interrupted:error="A resource could not be prepared."
	complete=true

func prepare():
	var t=Time.get_ticks_msec()
	if update(1):return
	atlas=illustration("atlas")
	if atlas==null:
		error="The map could not be decoded."
		return
	stage_mutex.lock()
	atlas_ready=true
	stage_mutex.unlock()
	if update(5):return
	cat.build(update,residents.scan_cast)
	if not cat.valid:
		error=cat.failure
		return
	if update(68):return
	var skin0
	for k in PELTS:
		if update(68+pelts.size()*3):return
		var model=SkinFile.new()
		if not model.load_data(k,Fur,cat.cloud) or (skin0 and skin0.rig!=model.rig):
			error="The puma model is incomplete."
			return
		if not skin0:
			skin0=model
			cat.materials[101]=skin0.material
		else:
			model.material=skin0.material
			model.mesh.surface_set_material(0,skin0.material)
		pelts.append(model)
	if update(78):return
	if not residents.prepare(cat):
		error="The animation and movement data are incomplete."
		return
	if update(90):return
	clock=(Time.get_ticks_msec()-t)*.001
	update(100)

func skin_for(q:int):
	return pelts[clampi(q+1,0,2)]
