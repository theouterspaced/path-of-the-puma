extends RefCounted
const Almanac=preload("res://scripts/almanac.gd")
const Guide=preload("res://scripts/wayfinding.gd")
## Settings and progress share a small, versioned, checksummed JSON record.
## Only finite numbers inside the intended bounds enter the simulation.
const RECORD="user://journey"
const EDITION=1
const RANGES={
	"language":[0,1],"quality":[-1,2],"scale":[40,100],"fullscreen":[0,1],
	"vsync":[0,1],"fps":[0,4],"aa":[0,2],"brightness":[75,135],
	"camera":[50,84],"distance":[18,75],"speed":[25,250],"invert":[0,1],
	"auto":[0,1],"reduce":[0,1],"master":[0,100],"effects":[0,100],
	"score":[0,100],"ambience":[0,100],"cycle":[0,4],"weather":[0,4],"season":[0,3],"date":[-1,364],
	"compass":[0,2],"prompts":[0,1],"contrast":[0,1],"run_latch":[0,1],
	"large":[0,1],"gamepad":[25,250],"dead":[10,40]
}
const STANDARD={
	"language":0,"quality":1,"scale":100,"fullscreen":0,
	"vsync":1,"fps":1,"aa":1,"brightness":100,
	"camera":62,"distance":35,"speed":100,"invert":0,
	"auto":1,"reduce":0,"master":83,"effects":84,
	"score":65,"ambience":81,"cycle":3,"weather":0,"season":0,"date":-1,
	"compass":1,"prompts":1,"contrast":0,"run_latch":0,
	"large":0,"gamepad":100,"dead":18
}
const KEYS={"forward":KEY_W,"backward":KEY_S,"left":KEY_A,"right":KEY_D,"jump":KEY_SPACE,
	"run":KEY_SHIFT,"prowl":KEY_CTRL,"walk":KEY_Q,"call":KEY_F,"center":KEY_R,"map":KEY_M,
	"guide":KEY_J,"photo":KEY_P,"hide":KEY_H,"help":KEY_F1,"shot":KEY_F12}
const PADS={"jump":JOY_BUTTON_A,"run":JOY_BUTTON_LEFT_STICK,"prowl":JOY_BUTTON_B,
	"walk":JOY_BUTTON_LEFT_SHOULDER,"call":JOY_BUTTON_X,"center":JOY_BUTTON_RIGHT_STICK,
	"map":JOY_BUTTON_BACK,"guide":JOY_BUTTON_Y,"photo":JOY_BUTTON_DPAD_UP,
	"hide":JOY_BUTTON_DPAD_DOWN,"help":JOY_BUTTON_DPAD_LEFT,"shot":JOY_BUTTON_DPAD_RIGHT}
var settings={}
var keys={}
var pads={}
var visits={}
var next_at=[]
var visited_count=0
var track=-1
var target=[]
var walk=0.
var time=0.
const FIRST_LIGHT=8.46
var hours=FIRST_LIGHT
var weather_clock=0.
var circuit=[]
var route=-1
var section=0
var hints=0
var recovered=false
var damaged=false
var read_only=""
var last_digest=""
var written=true
var first_time=true
var allowed=true
var software=false
var integrated=false
var screen=Vector2i.ZERO
var path=RECORD
var error=""
var saving=false

func defaults():
	settings=STANDARD.duplicate()
	settings.language=int(OS.get_locale_language()=="es")
	if integrated:
		settings.quality=0
		settings.scale=85
		settings.aa=0
	elif software:
		settings.quality=-1
		settings.scale=50
		settings.aa=0
		settings.fps=0
	if screen.x>2600 and not software:
		settings.scale=65
	keys=KEYS.duplicate()
	pads=PADS.duplicate()

func prepare(silent=false):
	allowed=not silent
	if DisplayServer.get_name()!="headless":
		screen=DisplayServer.screen_get_size()
		var card=RenderingServer.get_video_adapter_name().to_lower()
		software=card.contains("llvmpipe") or card.contains("softpipe") or card.contains("swrast") or card.contains("swiftshader") or card.contains("software rasterizer")
		integrated=not software and (card.contains("intel") and not card.contains("arc") or card.contains("vega") or card.contains("radeon graphics"))
	defaults()
	if not allowed:
		read_only="guest"
		return
	var reason=OS.get_environment("QOSQO_READ_ONLY")
	if reason in ["busy","storage"]:
		read_only=reason
		allowed=false
	last_digest=identity()
	for ext in [".json",".next",".bak"]:
		var s=decode(path+ext,false)
		if s.is_empty():continue
		# Never migrate or replace a record this version cannot understand.
		if s.version!=EDITION:
			read_only="version"
			allowed=false
			return
		first_time=false
		apply(s)
		recovered=ext!=".json"
		return
	damaged=FileAccess.file_exists(path+".json")

# Also notice changes made by an editor or an unpackaged copy of the game.
# The Flatpak uses a separate, process-lifetime advisory lock for its writers.
func identity():
	var name0=path+".json"
	if not FileAccess.file_exists(name0):return ""
	var f=FileAccess.open(name0,FileAccess.READ)
	if not f:return "unreadable"
	if f.get_length()>65536:return "oversize"
	f.close()
	return FileAccess.get_sha256(name0)

func decode(file,current_only=true):
	if not FileAccess.file_exists(file):return {}
	var f=FileAccess.open(file,FileAccess.READ)
	if f==null or f.get_length()>65536 or f.get_length()<68:return {}
	var hash0=f.get_line()
	var content=f.get_buffer(f.get_length()-f.get_position()).get_string_from_utf8()
	if content.sha256_text()!=hash0:return {}
	var parsed=JSON.new()
	if parsed.parse(content)!=OK:return {}
	var s=parsed.data
	if not s is Dictionary:return {}
	var version=s.get("version")
	if not (version is int or version is float):return {}
	if current_only and version!=EDITION:return {}
	return s

func number(v,low,high,backup):
	if (v is float or v is int) and is_finite(float(v)) and v>=low and v<=high:return v
	return backup

func safe_array(data,minima,maxima):
	if not data is Array or data.size()!=minima.size():return []
	var converted=[]
	for i in minima.size():
		var v=number(data[i],minima[i],maxima[i],null)
		if v==null:return []
		converted.append(float(v))
	return converted

func bind(data,origin,cap):
	if not data is Dictionary:return origin.duplicate()
	var seen=[]
	var res={}
	for k in origin:
		var id=number(data.get(k),0 if cap==128 else 1,cap,null)
		if id==null or seen.has(int(id)):return origin.duplicate()
		id=int(id)
		seen.append(id)
		res[k]=id
	return res

func apply(s):
	var options=s.get("settings")
	if options is Dictionary:
		for k in RANGES:
			settings[k]=int(number(options.get(k),RANGES[k][0],RANGES[k][1],settings[k]))
		if settings.date>=0:settings.season=Almanac.season(settings.date)
	keys=bind(s.get("keys"),KEYS,0x01ffffff)
	pads=bind(s.get("pads"),PADS,128)
	var list=s.get("visited")
	if list is Array:
		for key in list:
			if key is String and key.length()<=34 and key.is_valid_identifier():visits[key]=true
	next_at=safe_array(s.get("at"),[-1365.95,-500.,-1365.95,-6.29,-6.29,-1.3],[1365.95,640.,1365.95,6.29,6.29,1.34])
	track=int(number(s.get("track"),-1,Guide.place_count()-1,-1))
	target=safe_array(s.get("target"),[-1365.9,-1365.9],[1365.9,1365.9])
	if track>=0:target=[]
	walk=number(s.get("metres"),0.,1.0e11,.0)
	time=number(s.get("seconds"),0.,1.0e11,.0)
	hours=number(s.get("hour"),.0,24.,FIRST_LIGHT)
	weather_clock=number(s.get("weather"),.0,1.0e11,.0)
	hints=int(number(s.get("hints"),0,1000,0))
	route=int(number(s.get("route"),-1,12,-1))
	section=int(number(s.get("section"),0,99,0))
	# A missing route is normal for an earlier record. A malformed route
	# is ignored without losing the player’s visits or settings.
	circuit=safe_array(s.get("circuit"),[0,0,0,0],[1,Guide.place_count()-1,Guide.place_count()-1,2500])
	for k in mini(3,circuit.size()):
		if circuit[k]!=int(circuit[k]):
			circuit=[]
			break

func update_location(player,camera,arriving:=false):
	if not arriving and player.recently_spawned>.0 and not next_at.is_empty():return
	if not player.is_on_floor() and not next_at.is_empty():return
	var p=player.global_position
	if not p.is_finite() or p.y<player.altitude-2.:return
	var yaw=camera.prior.yaw if camera.photo else camera.yaw
	var pitch=camera.prior.elevation if camera.photo else camera.elevation
	next_at=[p.x,p.y,p.z,player.yaw,yaw,pitch]

func data():
	return {"version":EDITION,"settings":settings,"keys":keys,"pads":pads,"visited":visits.keys(),
		"at":next_at,"track":track,"target":target,"metres":walk,"seconds":time,"hour":hours,
		"weather":weather_clock,"hints":hints,"route":route,"section":section,"circuit":circuit}

func commit():
	if not allowed:return true
	if identity()!=last_digest:
		read_only="changed"
		allowed=false
		return failed("changed",ERR_ALREADY_IN_USE)
	# A power loss between the two renames can leave .next as the
	# newest valid copy. Protect it before opening a new staging file.
	if decode(path+".json").is_empty() and not decode(path+".next").is_empty():
		var move=DirAccess.rename_absolute(path+".next",path+".bak")
		if move!=OK:return failed("recovery",move)
	var content=JSON.stringify(data(),"",true,true)
	var f=FileAccess.open(path+".next",FileAccess.WRITE)
	if f==null:return failed("open",FileAccess.get_open_error())
	f.store_line(content.sha256_text())
	f.store_string(content)
	f.flush()
	var err=f.get_error()
	f.close()
	if err!=OK:return failed("write",err)
	if decode(path+".next").is_empty():return failed("verify",ERR_FILE_CORRUPT)
	if not decode(path+".json").is_empty():
		err=DirAccess.rename_absolute(path+".json",path+".bak")
		if err!=OK:return failed("backup",err)
	elif FileAccess.file_exists(path+".json"):
		# Preserve damaged records for manual recovery. Never overwrite an
		# earlier damaged file or report success if this move fails.
		var aside=path+".damaged-"+str(int(Time.get_unix_time_from_system()))
		var extra=0
		var target0=aside
		while FileAccess.file_exists(target0):
			extra+=1
			target0=aside+"-"+str(extra)
		err=DirAccess.rename_absolute(path+".json",target0)
		if err!=OK:return failed("preserve",err)
	err=DirAccess.rename_absolute(path+".next",path+".json")
	last_digest=identity()
	if err!=OK:return failed("replace",err)
	written=true
	first_time=false
	return true

func failed(where,code):
	error=where+" "+error_string(code)
	if written:push_warning("Qosqo • "+error)
	written=false
	return false
