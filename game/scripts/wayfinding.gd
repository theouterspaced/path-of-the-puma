extends RefCounted
## No locks or prerequisites. A landmark is marked as seen when approached.
## A map pin may mark a site or a point chosen by the player.
const CHAPTERS=[
	["The great square","La gran plaza"],
	["Streets and courts","Calles y patios"],
	["The solar precinct","El recinto solar"],
	["The northern ridge","La loma norte"],
	["Eastern outcrops","Rocas del este"],
	["Fields and roads","Campos y caminos"],
	["Water and stone","Agua y piedra"],
	["Outer districts","Barrios del contorno"],
	["People at work","Gente trabajando"],
	["Under the eaves","Bajo el alero"],
	["The ceques","Los ceques"],
	["Gifts and memory","Ofrendas y memoria"],
	["Above Sapantiana","Sobre Sapantiana"]]
static func place_count()->int:
	return 8*CHAPTERS.size()

const EVIDENCE=[["Surviving traces","Vestigios"],["Written accounts","Relatos escritos"],["Interpretation","Interpretación"],["Landscape","Paisaje"]]
const DESCRIPTIONS=[
	["Archaeological or architectural remains help place or shape this feature. Lost portions have been proposed.","Hay restos arqueológicos o arquitectónicos que orientan su ubicación o forma. Se han propuesto las partes perdidas."],
	["Later accounts describe this feature or its associations. They can disagree about location and date.","Los relatos posteriores hablan del lugar o sus vínculos. Pueden discrepar en fechas y ubicación."],
	["This scene illustrates a possible arrangement based on wider evidence. Its exact layout is unknown.","La escena propone una distribución posible a partir de datos más generales. La disposición exacta se desconoce."],
	["This view follows the terrain or a historical route. Watercourses, slopes and paths have changed.","La vista sigue el terreno o una ruta histórica. Los cauces, las laderas y los caminos han cambiado."]]
var trail=preload("res://scripts/walk.gd").new()
var file
var book
var nearby=-1
var closest=0
var delay=.0
var tracked=-1
var objective=Vector2.ZERO
var present=false
var gap=INF
var last_pos=Vector2.INF
var last_height=INF
var travelled=.0
var scene:Vector2
var facing=.0
var nearest_name=""
var total=0
var pages=[]
signal found(index,fresh)
signal arrived
signal changed
func setup(a,diary):
	file=diary
	book=a
	pages=book.notes
	trail.setup(file,book.positions)
	for key in file.visits.keys():
		if not book.lookup.has(key):file.visits.erase(key)
	total=file.visits.size()
	if file.next_at.size()==6:
		scene=Vector2(file.next_at[0],file.next_at[2])
		facing=file.next_at[4]
	else:
		scene=book.positions[0]
		facing=pages[0].yaw
	reset()
func seen(i:int):
	return i>=0 and i<pages.size() and file.visits.has(pages[i].id)
func in_chapter(k:int):
	var n=0
	for i in range(k*8,(k+1)*8):
		if seen(i):n+=1
	return n
func title(i:int,lang):
	return pages[i].names[lang]
func nearest(pt:Vector2):
	var dd=INF
	var pick=0
	for i in pages.size():
		var d=pt.distance_squared_to(book.positions[i])
		if d<dd:dd=d;pick=i
	return pick
func reset():
	nearby=-1
	last_pos=Vector2.INF
	last_height=INF
	trail.previous=Vector2.INF
	target()
	closest=nearest(scene)
func target():
	tracked=file.track
	if tracked>=book.notes.size():tracked=-1
	present=tracked>=0 or file.target.size()==2
	if present:
		objective=book.positions[tracked] if tracked>=0 else Vector2(file.target[0],file.target[1])
	gap=scene.distance_to(objective) if present else INF
func mark(i:int):
	file.track=i if i!=tracked else -1
	file.target=[]
	target()
	changed.emit()
func point(pt:Vector2):
	file.track=-1
	file.target=[clampf(pt.x,-1365.,1365.),clampf(pt.y,-1365.,1365.)]
	target()
	changed.emit()
func erase():
	file.track=-1
	file.target=[]
	target()
	changed.emit()
func update(pos:Vector3,yaw:float,force=false):
	scene=Vector2(pos.x,pos.z)
	facing=yaw
	if present:gap=scene.distance_to(objective)
	if not force and last_pos.distance_squared_to(scene)<.42 and absf(pos.y-last_height)<.20:
		if trail.active:trail.advance(pos,seen(trail.target()))
		return
	last_pos=scene
	last_height=pos.y
	var best=INF
	var which=-1
	var dist_min=INF
	for i in pages.size():
		var center:Vector2=book.positions[i]
		var d=scene.distance_to(center)
		if d<dist_min:
			dist_min=d
			closest=i
		var r=pages[i].radius
		if nearby==i:r+=2.8
		if d>r:continue
		if absf(book.cat.height(center.x,center.y)-pos.y)>maxf(7.5,r*.64):continue
		var merit=d/maxf(9.,r)+d*.015
		if i==nearby:merit-=.08
		if merit<best:
			which=i
			best=merit
	if which!=nearby:
		nearby=which
		if nearby>=0:
			var fresh=not seen(nearby)
			if fresh:
				file.visits[pages[nearby].id]=true
				total+=1
			found.emit(nearby,fresh)
	if present and (tracked>=0 and tracked==nearby or gap<4.0):
		erase()
		arrived.emit()
	# Discovery is authoritative. A player passing beside a room must
	# reach its entry before the walk can move on to the next stop.
	if trail.active:trail.advance(pos,seen(trail.target()))
func description(lang):
	if tracked>=0:return title(tracked,lang)
	return "My pin" if lang==0 else "Mi marca"
static func measure(m:float,es=false):
	if m>=1000.:
		var s="%.2f km"%(m*.001)
		return s.replace(".",",") if es else s
	return "%d m"%roundi(m)
static func clock(hour):
	# Keep the last minute of a day with its own calendar date.
	var t=mini(1439,roundi(fposmod(hour,24.)*60.))
	return "%02d:%02d"%[t/60,t%60]
