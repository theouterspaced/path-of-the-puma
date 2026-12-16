extends RefCounted
## Physical keyboard bindings keep WASD-shaped clusters on other layouts.
## The last active controller supplies both sticks. Menus also accept the D-pad.
const NAMES={
	"forward":["Forward","Avanzar"],"backward":["Backward","Retroceder"],
	"left":["Move left","Izquierda"],"right":["Move right","Derecha"],
	"jump":["Jump","Saltar"],"run":["Sprint","Correr"],"prowl":["Prowl","Acechar"],
	"walk":["Walk","Caminar"],"call":["Call","Llamar"],"center":["Centre camera","Centrar cámara"],
	"map":["Map","Mapa"],"guide":["Field guide","Guía de campo"],"photo":["Photo mode","Modo foto"],
	"hide":["Hide interface","Ocultar interfaz"],"help":["Controls","Controles"],
	"shot":["Take a photo","Tomar una foto"]}
const BUTTONS=["A","B","X","Y","View","Guide","Start","LS","RS","LB","RB","D↑","D↓","D←","D→","Extra","P1","P2","P3","P4","Touch"]
const RESERVED=[KEY_ESCAPE,KEY_F11,KEY_PRINT,KEY_TAB,KEY_ENTER,KEY_KP_ENTER,KEY_BACKSPACE,KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN,KEY_META]
var file
var controller=-1
var pad=false
var latch=false
var blocked={}
var last_pointer=Vector2.INF
var test_move=Vector2.ZERO
var automove=false
var pulse=false
func setup(f):
	file=f
	refresh()
func refresh():
	var devices=Input.get_connected_joypads()
	if not devices.has(controller):
		controller=devices[0] if devices else -1
		if controller<0:pad=false
func flush():
	latch=false
	blocked.clear()
	for action in file.keys:
		if raw(action):blocked[action]=true
func activity(e):
	var prior=pad
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value)>.44):
		pad=true
		controller=e.device
	elif e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length_squared()>3.0):
		pad=false
	return pad!=prior
func stick(left:bool):
	if controller<0:return Vector2.ZERO
	var x=JOY_AXIS_LEFT_X if left else JOY_AXIS_RIGHT_X
	var p=Vector2(Input.get_joy_axis(controller,x),Input.get_joy_axis(controller,x+1))
	var d=p.length()
	var dead=file.settings.dead*.01
	if d<dead:return Vector2.ZERO
	var amount=clampf((d-dead)/(1.-dead),0.,1.)
	if not left:amount=pow(amount,1.46)
	return p.normalized()*amount
func button(id):
	return controller>=0 and Input.is_joy_button_pressed(controller,id)
func trigger(right:bool):
	return controller>=0 and Input.get_joy_axis(controller,JOY_AXIS_TRIGGER_RIGHT if right else JOY_AXIS_TRIGGER_LEFT)>.416
func raw(action:String):
	var id=file.keys.get(action)
	if id!=null and Input.is_physical_key_pressed(id):return true
	if controller>=0 and file.pads.has(action) and button(file.pads[action]):return true
	return false
func held(action:String):
	var high=raw(action)
	if blocked.has(action):
		if not high:blocked.erase(action)
		return false
	return high
# Map navigation and photo framing use their own fixed, physical toolkit.
# In a photo the D-pad and arrows must never also pan the camera.
func pan()->Vector2:
	var v=stick(true)
	v.x+=int(Input.is_physical_key_pressed(KEY_D))-int(Input.is_physical_key_pressed(KEY_A))
	v.y+=int(Input.is_physical_key_pressed(KEY_S))-int(Input.is_physical_key_pressed(KEY_W))
	return v.limit_length(1.)

func movement_name(fixed=false):
	if pad:return "LS"
	var names=[]
	for id in ["forward","left","backward","right"]:
		var k=file.KEYS[id] if fixed else file.keys[id]
		names.append(key_name(k))
	return ("" if names.all(func(x):return x.length()==1) else " ").join(names)

func movement():
	if automove:return test_move
	var m=stick(true)
	var west=held("left") or Input.is_physical_key_pressed(KEY_LEFT)
	var east=held("right") or Input.is_physical_key_pressed(KEY_RIGHT)
	var south=held("backward") or Input.is_physical_key_pressed(KEY_DOWN)
	var north=held("forward") or Input.is_physical_key_pressed(KEY_UP)
	m+=Vector2(int(east)-int(west),int(south)-int(north))
	return m.limit_length(1.)
func sprint():
	return trigger(true) or (latch if file.settings.run_latch else held("run"))
func used(e):
	if e is InputEventJoypadButton and e.pressed:return file.pads.find_key(e.button_index)
	if e is InputEventKey and e.pressed and not e.echo:
		return file.keys.find_key(e.physical_keycode if e.physical_keycode else e.keycode)
	return null
func look(dt):
	var v=stick(false)
	return v*Vector2(2.786,1.963)*(dt*file.settings.gamepad*.01)
func pad_name(code:int):
	return BUTTONS[code] if code>=0 and code<BUTTONS.size() else "B"+str(code)
func key_name(code:int):
	match code:
		KEY_SPACE:return "Space" if file.settings.language==0 else "Espacio"
		KEY_SHIFT:return "Shift"
		KEY_CTRL:return "Ctrl"
		KEY_ALT:return "Alt"
		KEY_CAPSLOCK:return "Caps"
		KEY_PAGEUP:return "PgUp"
		KEY_PAGEDOWN:return "PgDn"
	var realcode=code if DisplayServer.get_name()=="headless" else DisplayServer.keyboard_get_keycode_from_physical(code)
	return OS.get_keycode_string(realcode if realcode else code)
func label(id:String):
	if pad and file.pads.has(id):return pad_name(file.pads[id])
	return key_name(file.keys[id]) if file.keys.has(id) else id
func reassign(id:String,code:int,gamepad:bool):
	if gamepad:
		if code in [JOY_BUTTON_GUIDE,JOY_BUTTON_START] or code<0 or code>=128:return false
	elif code<=0 or code in RESERVED or code>=0x02000000:return false
	var table=file.pads if gamepad else file.keys
	if not table.has(id):return false
	var conflict=table.find_key(code)
	if conflict!=null:table[conflict]=table[id]
	table[id]=code
	flush()
	return true
