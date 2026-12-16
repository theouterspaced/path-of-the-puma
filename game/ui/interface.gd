extends "res://ui/about.gd"
## One event path for mouse, keyboard, and controller. Every page draws its
## hit targets from the same rectangles it uses to lay out the text.
var tab=0
var intro=0.
var origin_album=false
var was_shown=false
var repeat_tick=.0
var repeat_axis=Vector2.ZERO
var uv=.0
var pulse=.0
var busy=false
var latest_gallery=[]
var test=false
func setup(main):
	setup_canvas(main)
	prepare_album()
	test="--ui-test" in OS.get_cmdline_user_args()
func entered(view,old):
	if old=="map":
		if itinerary.opened:itinerary.close(self)
		if ruler.active:ruler.stop(self)
		comparison.leave()
	if old=="settings":settings_exit()
	if old=="gallery":album.clear()
	stage=view
	binding=""
	resetting=false
	prev=old
	timer=.0
	pointer_active=false
	selection=""
	grip=""
	hover=""
	repeat_tick=.21
	focus_age=.0
	s=host.s
	measure()
	if host.visual:Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	match view:
		"about":start_about(old)
		"gallery":
			remains=.0
			start_album()
		"settings","controls":begin_options(view,old)
		"calendar":begin_calendar(old)
		"map","guide":enter_folio(view,old)
		"title":
			selection="enter"
			origin_album=false
			if prev!="title":intro=1.
		"pause":
			selection="resume"
		"quit":
			selection="no"
		"play":
			if old=="loading":
				game_time=.0
				if host.fresh_start:hint_time=29.
		"photo":photo_row=0
		"loading":
			message=""
			remains=.0
			place_time=.0
			place_index=-1
	queue_redraw()
func toast(a,b):
	message=a
	remains=b
	queue_redraw()
func place(index,fresh):
	if index==place_index and place_time>1.:return
	place_time=6.1 if fresh else 3.6
	place_index=index
	newly_found=fresh
	queue_redraw()
func advance(dt):
	if stage!=host.mode:entered(host.mode,stage)
	if comparison.loading:comparison.poll(self)
	time+=dt
	timer+=dt
	focus_age+=dt
	uv+=dt
	var active=flash>0 or remains>0 or timer<.42 or test
	flash=maxf(.0,flash-dt)
	remains=maxf(.0,remains-dt)
	match host.mode:
		"settings":active=active or opt_tab==3 and uv>.128
		"calendar":
			if input.pad:calendar_pad(dt)
		"title":
			intro=minf(1.,intro+dt*1.52)
			active=active or intro<1. or (not s.reduce and uv>.035)
		"play":
			active=true
			if host.transition<=.0:
				game_time+=dt
				if host.player.real_speed>.45:recent_move=3.3
				else:recent_move=maxf(.0,recent_move-dt)
				place_time=maxf(0.,place_time-dt)
				hint_time=maxf(0.,hint_time-dt)
		"loading","photo":active=true
		"map":
			active=true
			map_input(dt)
	if input.pad and not binding and not host.mode in ["play","photo","loading","map"]:menu_stick(dt)
	if active:
		uv=.0
		queue_redraw()
func _draw():
	if not host:return
	begin()
	match host.mode:
		"title":title()
		"pause":pause()
		"map":map_page()
		"guide":guide()
		"loading":loading()
		"quit":confirm_quit()
		"error":error_page()
		"exit":box(0.,0.,w,h,BLACK)
		"play":hud()
		"photo":photo()
		"settings":options_page()
		"calendar":calendar_page()
		"controls":controls_page()
		"gallery":gallery_page()
		"about":about_page()
	if host.transition>.0 and host.mode=="play":
		box(0,0,w,h,alpha(BLACK,clampf(host.transition/.45,.0,1.)))
	if remains>.0 and not host.mode in ["exit","loading"]:toast_view()
	if flash>.0:box(0,0,w,h,alpha(WHITE,flash*2.7))
	finish()
func save_status():
	if not file.allowed:
		match file.read_only:
			"busy":return tr2("Another window is open  ·  Saving off","Otra ventana abierta  ·  Sin guardar")
			"storage":return tr2("Storage unavailable  ·  Saving off","Sin acceso al disco  ·  Sin guardar")
			"version":return tr2("Incompatible save  ·  Saving off","Partida incompatible  ·  Sin guardar")
			"changed":return tr2("Save changed elsewhere  ·  Saving off","Partida modificada  ·  Sin guardar")
		if host.safe_mode:return tr2("Safe mode  ·  Saving off","Modo seguro  ·  Sin guardar")
		return tr2("Guest  ·  Saving off","Invitado  ·  Sin guardar")
	return tr2("Progress saved","Progreso guardado") if file.written else tr2("Save failed","Error al guardar")
func title():
	box(0,0,w,h,BLACK)
	var tall=h>w*.808
	var art_width=maxf(1440.,minf(w,h*2.126))
	var art_height=minf(h,w*.691)
	var vshift=(h-art_height)*.5
	if tall:
		art_height=minf(w*.874,h*.629)
		vshift=.0
	var dest=Rect2(w-art_width,vshift,art_width,art_height)
	cover(book.cover,dest,Vector2(.961 if not tall else .734,.492))
	if art_height<h:
		fade_v("cover_top",dest.position.x,dest.position.y,art_width,152.,BLACK,alpha(BLACK,.0))
		fade_v("cover_foot",dest.position.x,dest.end.y-185.,art_width,185.,alpha(BLACK,.0),BLACK)
	var x=roundf(110.+x0*.313)
	var xp=x+220.
	var dy=y0
	if tall:
		dy=minf(h-837.,art_height-189.+maxf(.0,h-art_height-727.)*.43)
		xp=w*.5
		x=xp-220.
	var end0=maxf(946.,w-art_width+864.)
	if not tall:band("title",Vector2.ZERO,Vector2(end0,h),true,[Color("061217fa"),Color("071719ed"),Color("09181bd6"),Color("0814179b"),Color("06131700")],PackedFloat32Array([0.,.166,.391,.583,1.]))
	fade_v("lower_menu",0.,h*.607,w,h*.393,Color("08171a00"),Color("061014cf"))
	fade_v("upper_menu",0.,0.,w,h*.211,Color("10181854"),Color("10181800"))
	if not s.reduce:
		for k in 38:
			var phase=fposmod(k*.0204+k*.4129+time*(.016+.013*fposmod(k*.615,1.)),1.)
			var px=32.+fposmod(413.6*k,874.)+13.8*sin(k*.576+time*.226)
			var py=h*(1.-phase)
			var intensity=(.164+.083*sin(k+time*.742))*sin(PI*phase)
			circle(px,py,.79+fposmod(k*.653,.86),alpha(BRIGHT,intensity*.861))
	if dark and not tall:fade_h("contrast",0.,0.,end0,h,Color("0306079a"),Color("03060700"))
	ribbon(16.,0.,h)
	if not s.reduce:dy+=6.*(1.-smoothstep(.04,.83,intro))
	sunrise(xp,dy+116.,87.,GOLD)
	line(x+60.,dy+126.,xp-62.,dy+126.,alpha(GOLD,.5))
	line(xp+62.,dy+126.,x+380.,dy+126.,alpha(GOLD,.5))
	lozenge(x+60.,dy+126.,3.,GOLD)
	lozenge(x+380.,dy+126.,3.,GOLD)
	label("QOSQO",xp,dy+214.,109,PAPER,logo,CENTER,458.)
	label(tr2("PATH OF THE PUMA","EL CAMINO DEL PUMA"),xp,dy+293.,20,GOLD,smallcaps,CENTER,421.)
	if not file.allowed:label(save_status(),xp,dy+334.,17,BRIGHT,medium,CENTER,416.)
	var start=dy+369.
	var has=not file.next_at.is_empty()
	menu_item("enter",tr2("Continue","Continuar") if has else tr2("Enter Cusco","Entrar en Cusco"),"paw",x+27.,start,386.,62.,true)
	menu_item("guide",tr2("Field guide","Guía de campo"),"guide",x+27.,start+66.,386.,53.)
	menu_item("settings",tr2("Settings","Ajustes"),"gear",x+27.,start+121.,386.,53.)
	menu_item("about",tr2("About the reconstruction","La reconstrucción"),"sun",x+27.,start+176.,386.,53.)
	menu_item("quit",tr2("Quit","Salir"),"leave",x+27.,start+231.,386.,53.)
	var lng=Rect2(w-200,39,150,44)
	var active=hot("language",lng)
	bevel(lng,GOLD if active else Color("07171cc4"),4.)
	icon("globe",w-174,61.,20.,INK if active else GOLD)
	label("EN",w-139.,60.,16,INK if active else (WHITE if not lang else MUTED),bold,CENTER)
	label("ES",w-81.,60.,16,INK if active else (WHITE if lang else MUTED),bold,CENTER)
	line(w-110.,52.,w-110.,70.,INK if active else GREY)
	var sel=w-(81. if lang else 139.)
	line(sel-9.,76.,sel+9.,76.,INK if active else GOLD,1.65)
	var below=h-52.
	if tall:x=82.
	var text0=tr2("Controls","Controles")
	var key=input.label("help")
	var lead=hot("controls",Rect2(x+22.,below-19.,168.,37.))
	var tint=GOLD if lead else LIGHT
	var used=keytag(key,x+30.,below,15,tint)
	label(text0,x+42.+used,below,17,tint,medium)
	if base_album:
		var pic=hot("gallery",Rect2(x+188.,below-20.,200.,40.))
		icon("gallery",x+208.,below,23.,GOLD if pic else LIGHT)
		label(tr2("Photographs","Fotografías"),x+231.,below,17,GOLD if pic else LIGHT,medium)
	var ww=width(tr2("CUSCO    ·    c. 1450","CUSCO    ·    ca. 1450"),17,tracked)
	var side=w-62.
	icon("view",side-ww-30.,below,36.,GOLD,1.34)
	label(tr2("CUSCO    ·    c. 1450","CUSCO    ·    ca. 1450"),side,below,17,PAPER,tracked,RIGHT,-1,.659)
	if not s.reduce and intro<1.:box(0,0,w,h,alpha(BLACK,1.-smoothstep(.0,.78,intro)))
func menu_item(id,txt,mark,x,y,wide,high,primary=false):
	var r=Rect2(x,y,wide,high)
	var on=hot(id,r)
	var c=INK if on else (GOLD if primary else PAPER)
	var central=y+high*.5
	if on:
		bevel(r,GOLD if not dark else BRIGHT,6.)
		line(x+8,y+2.,x+wide-8.,y+2.,alpha(WHITE,.51))
		line(x+8,y+high-2.,x+wide-8.,y+high-2.,alpha(BRONZE,.78))
		lozenge(x-14.,central,4.7,GOLD)
		icon("arrow",x+wide-30.,central,24.,INK,1.76)
	elif primary:
		rectangle(r,alpha(BRONZE,.114))
		border(r,alpha(GOLD,.78))
		line(x,y+high,x+wide,y+high,alpha(GOLD,.31))
	icon(mark,x+32.,central,27. if primary else 24.,c if on else GOLD)
	var pt=23 if primary else 21
	label(txt,x+66.,central-.93,pt+2*int(large),c,bold if on or primary else medium,LEFT,wide-118.)
func muted_ground():
	if host.paused_image:
		cover(host.paused_image,Rect2(0,0,w,h))
	else:cover(book.cover,Rect2(0,0,w,h))
	box(0,0,w,h,alpha(BLACK,.76 if not dark else .93))
	fade_h("muted",0,0,w*.68,h,Color("08171bee"),Color("09161900"))
	fade_v("base",0,h*.63,w,h*.37,Color("07141600"),Color("030c1087"))
func pause():
	muted_ground()
	ribbon(16.,0.,h)
	var x=x0*.25+109.
	var top=y0+99.
	caps(tr2("Path of the Puma","El camino del puma"),x,top,16)
	heading(tr2("Paused","En pausa"),x,top+57.,54)
	rule(x,top+112.,412.)
	var rows=[
		["resume",tr2("Resume","Volver"),"play"],["map",tr2("Map","Mapa"),"map"],
		["guide",tr2("Field guide","Guía de campo"),"guide"],["photo",tr2("Photo mode","Modo foto"),"photo"],
		["gallery",tr2("Photographs","Fotografías"),"gallery"],["controls",tr2("Controls","Controles"),"controls"],
		["settings",tr2("Settings","Ajustes"),"gear"],["title",tr2("Title screen","Menú principal"),"back"],
		["quit",tr2("Quit","Salir"),"leave"]]
	for i in rows.size():
		var d=rows[i]
		menu_item(d[0],d[1],d[2],x,top+146.+i*52.,410.,50.)
	var right=w-90.
	var baseline=h-81.
	caps(tr2("Near","Cerca de"),right,baseline-134.,15,GOLD,RIGHT)
	heading(nav.title(nav.closest,lang),right,baseline-91.,44,PAPER,RIGHT,630.)
	var stats=nav.measure(file.walk,lang==1)+"   ·   "+str(nav.total)+" / "+str(nav.pages.size())+" "+tr2("places visited","lugares visitados")
	label(stats,right,baseline-36,19,LIGHT,medium,RIGHT)
	label(save_status(),right,baseline+5,16,SEA if file.allowed and file.written else BRIGHT,bold,RIGHT,519.)
func loading():
	var i=host.demand if host.demand>=0 else nav.closest
	var row=book.notes[i]
	var wide=w*.645
	var height=minf(h,wide*.688)
	box(0.,0.,w,h,BLACK)
	cover(book.plate(i),Rect2(0.,0.,wide,h),Vector2(.49,.5))
	fade_h("travel",wide*.57,.0,wide*.43,h,Color("09131700"),BLACK)
	fade_v("travel_bottom",.0,h*.71,wide,h*.29,Color("09131700"),BLACK)
	var x=wide-54.
	var room=w-x-81.
	var cy=h*.5
	var title0=tr2("Returning to","De vuelta en") if host.demand<0 else tr2("Travelling to","Rumbo a")
	sunrise(x+36.,cy-204.,68.,GOLD)
	caps(title0,x,cy-137.,15)
	heading(row.names[lang],x,cy-76.,49,PAPER,LEFT,room)
	rule(x,cy-23.,room-8.)
	paragraph(row.body[lang],x,cy+24.,room,20+2*int(large),LIGHT,31.5,7)
	var base=h-58.
	if host.warmup>=6 and not host.main_started:
		label(tr2("Preparing the first view…","Preparando la primera vista…"),67.,base-49.,18,PAPER,medium,LEFT,w-186.,.87)
	var f=host.progress
	line(67.,base,w-114.,base,GREY)
	var q=lerpf(67.,w-114.,f)
	line(67.,base,q,base,GOLD,2.)
	lozenge(q,base,5.,BRIGHT)
	label(str(roundi(f*100.))+"%",w-57.,base,17,GOLD,bold,RIGHT)
func confirm_quit():
	muted_ground()
	var x=w*.5
	var y=h*.5
	var r=Rect2(x-354.,y-187.,708.,374.)
	rectangle(r,INK)
	outline(r,alpha(GOLD,.42))
	border(r,GOLD,19.)
	sunrise(x,y-122.,53.,GOLD)
	heading(tr2("Leave Cusco?","¿Salir de Cusco?"),x,y-51.,41,PAPER,CENTER,658.)
	var message0=tr2("Your position and field notes are saved automatically.","Tu posición y tus notas se guardan automáticamente.")
	if file.first_time:message0=tr2("Close the game and return to the desktop.","El juego se cerrará y volverás al escritorio.")
	if not file.written:message0=tr2("The last save failed. Recent progress may be lost.","No se pudo guardar. Podrías perder el progreso reciente.")
	if not file.allowed:message0=tr2("Progress in this window will be lost. Your photographs will stay.","Perderás el progreso de esta ventana. Se conservarán tus fotografías.")
	paragraph(message0,x,y+7.,605.,19,LIGHT,27.,2,regular,CENTER)
	bar("no",tr2("Stay","Quedarme"),Rect2(x-276.,y+84.,261.,56.))
	bar("yes",tr2("Quit game","Salir del juego"),Rect2(x+15.,y+84.,261.,56.),"leave",true)
const DATA_ERRORS={
	"The city map is missing or damaged.": "Falta el mapa de la ciudad o está dañado.",
	"Damaged celestial sphere": "Los datos de la esfera celeste están dañados.",
	"Damaged highland fields": "Los datos de los cultivos de las tierras altas están dañados.",
	"Damaged highland relief": "Los datos del relieve de las tierras altas están dañados.",
	"Damaged hillside texture": "La textura de las laderas está dañada.",
	"Damaged high mountain mesh": "La geometría de la cordillera está dañada.",
	"Damaged mountain mesh library": "La geometría de las montañas está dañada.",
	"Damaged mountain sector": "Los datos de un sector de las montañas están dañados.",
	"Damaged place index": "El índice de lugares está dañado.",
	"Damaged quadrant": "Los datos de un sector del terreno están dañados.",
	"Damaged sky texture": "La textura del cielo está dañada.",
	"Damaged waterway": "Los datos de un cauce están dañados.",
	"Invalid ephemeris": "Los datos astronómicos no son válidos.",
	"Invalid river coordinates": "Las coordenadas de un río no son válidas.",
	"Invalid river point": "Hay un punto no válido en el cauce de un río.",
	"Invalid river segment": "Los datos de un tramo del río no son válidos.",
	"Invalid terrain grid": "La malla del terreno no es válida.",
	"Missing streams": "Faltan los datos de los ríos.",
	"The terrain data are missing or damaged.": "Faltan los datos del terreno o están dañados.",
	"Could not prepare ground shadows": "No se pudieron preparar las sombras del terreno.",
	"Could not prepare mountain shadows": "No se pudieron preparar las sombras de las montañas.",
	"Damaged bedrock surfaces": "Las texturas de la roca están dañadas.",
	"Damaged cloud volume": "Los datos de las nubes están dañados.",
	"Damaged fibre surface": "La textura de las fibras está dañada.",
	"Damaged lunar surface": "La textura de la Luna está dañada.",
	"Damaged plaza surface data": "Los datos del suelo de la plaza están dañados.",
	"Damaged roof library": "Los modelos de los techos están dañados.",
	"Damaged sky coordinates": "Las coordenadas celestes están dañadas.",
	"Damaged sky sample": "Los datos del cielo están dañados.",
	"Damaged surface library": "La biblioteca de texturas está dañada.",
	"Damaged tableware surface": "La textura de la vajilla está dañada.",
	"Damaged valley grid": "La malla del valle no es válida.",
	"Invalid mountain mesh library": "La geometría de las montañas no es válida.",
	"Missing bedrock surfaces": "Faltan las texturas de la roca.",
	"Missing celestial sphere": "Falta la esfera celeste.",
	"Missing cloud volume": "Faltan los datos de las nubes.",
	"Missing field library": "Faltan los datos de los cultivos.",
	"Missing ground cover": "Faltan los datos de la vegetación baja.",
	"Missing ground shadows": "Faltan las sombras del terreno.",
	"Missing highland relief": "Falta el relieve de las tierras altas.",
	"Missing lunar surface": "Falta la textura de la Luna.",
	"Missing mountains": "Faltan los datos de las montañas.",
	"Missing parcel positions": "Faltan las posiciones de los fardos.",
	"Missing plaza surface data": "Faltan los datos del suelo de la plaza.",
	"Missing room profiles": "Faltan las dimensiones de las habitaciones.",
	"Missing sky coordinates": "Faltan las coordenadas celestes.",
	"Missing skyline": "Falta el perfil del horizonte.",
	"Missing stove positions": "Faltan las posiciones de los fogones.",
	"Missing surface library": "Falta la biblioteca de texturas.",
	"Missing tread geometry": "Falta la geometría de los peldaños.",
	"Missing valley relief": "Falta el relieve del valle.",
	"Missing vessel positions": "Faltan las posiciones de las vasijas.",
	"Missing woven surface profiles": "Faltan los perfiles de las superficies tejidas.",
	"Texture arrays unavailable. OpenGL 3.3 is required.": "No se admiten matrices de texturas. Se requiere OpenGL 3.3.",
	"The animation and movement data are incomplete.": "Los datos de animación y movimiento están incompletos.",
	"The foliage atlas is missing or incomplete.": "Faltan las texturas del follaje o están incompletas.",
	"The map could not be decoded.": "No se pudo leer el mapa.",
	"The place index is incomplete.": "El índice de lugares está incompleto.",
	"The plant and object library is missing or incomplete.": "Faltan modelos de plantas y objetos o están incompletos.",
	"The puma model is incomplete.": "El modelo del puma está incompleto.",
	"Unrecognised surface library": "No se reconoce la biblioteca de texturas.",
	"A resource could not be prepared.": "No se pudo preparar uno de los recursos del juego."
}
func error_page():
	muted_ground()
	var problem:String=book.error
	var reason=tr2(problem,DATA_ERRORS.get(problem,"No se pudieron leer los datos del juego."))
	var advice=tr2("Reinstall Qosqo and keep your saved data.","Reinstala Qosqo y conserva tus datos guardados.")
	if problem.contains("OpenGL"):
		advice=tr2("Check your graphics driver and try again.","Revisa el controlador de gráficos y vuelve a intentarlo.")
	heading(tr2("Could not open Cusco","No se pudo abrir Cusco"),w*.5,h*.5-100.,49,PAPER,CENTER)
	label(reason,w*.5,h*.5-23.,22,LIGHT,regular,CENTER,w*.77)
	label(advice,w*.5,h*.5+22.,21,LIGHT,medium,CENTER,w*.78)
	bar("yes",tr2("Quit game","Salir del juego"),Rect2(w*.5-140,h*.5+93,280,52),"leave",true)
func toast_view():
	var opacity=clampf(remains*4.,.0,1.)
	var wide=minf(w-96.,width(message,18)+88.)
	var rr=Rect2(w*.5-wide*.5,h-130.,wide,49.)
	bevel(rr,alpha(BLACK,opacity*.94))
	lozenge(rr.position.x+22.,rr.get_center().y,4.2,alpha(GOLD,opacity))
	label(message,w*.5+7.,rr.get_center().y-.5,18,alpha(PAPER,opacity),medium,CENTER,wide-55.)

func event(e):
	if not host or host.mode in ["exit","loading"]:return
	if binding:
		bind_event(e)
		return
	if e is InputEventMouseMotion:
		pointer=e.position
		if e.relative==Vector2.ZERO and not pointer_active:return
		pointer_active=true
		var id0=locate(pointer)
		if id0!=hover:
			hover=id0
			pick_time=time
			if hover!="":host.sound.cue("wood")
			if host.visual:Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if hover else Input.CURSOR_ARROW)
			queue_redraw()
		if drag_page(e):queue_redraw()
		return
	if e is InputEventMouseButton:
		pointer=e.position
		pointer_active=true
		hover=locate(pointer)
		if mouse_page(e):
			queue_redraw()
			return
		if not e.pressed:
			seek_time=false
			grip=""
			return
		if e.button_index==MOUSE_BUTTON_RIGHT:host.back()
		elif e.button_index==MOUSE_BUTTON_LEFT and hover!="":act(hover)
		return
	var key=0
	var btn=-1
	var echo=false
	if e is InputEventJoypadButton and e.pressed:btn=e.button_index
	elif e is InputEventKey and e.pressed:
		key=e.keycode
		echo=e.echo
	else:return
	pointer_active=false
	hover=""
	if host.mode=="calendar" and calendar_key(key,btn,echo):return
	if host.mode in ["settings","controls"] and options_key(key,btn,echo):return
	if key in [KEY_ESCAPE,KEY_BACKSPACE] or btn==JOY_BUTTON_B:
		if not echo:host.back()
		return
	if custom_key(e,key,btn,echo):return
	if key==KEY_UP or btn==JOY_BUTTON_DPAD_UP:navigate(0,-1)
	elif key==KEY_DOWN or btn==JOY_BUTTON_DPAD_DOWN:navigate(0,1)
	elif key==KEY_LEFT or btn==JOY_BUTTON_DPAD_LEFT:navigate(-1,0)
	elif key==KEY_RIGHT or btn==JOY_BUTTON_DPAD_RIGHT:navigate(1,0)
	elif key==KEY_TAB:move_selection(-1 if e.shift_pressed else 1)
	elif not echo:
		if key in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE] or btn==JOY_BUTTON_A:act(selection)
		elif input.used(e)=="help" and host.mode not in ["quit","error"]:
			if host.mode=="controls":host.back()
			else:host.open("controls")
		elif host.mode=="pause" and btn==JOY_BUTTON_START:host.back()
		elif host.mode in ["title","pause"] and input.used(e) in ["map","guide"]:host.open(input.used(e))
	queue_redraw()
func menu_stick(dt):
	var p=input.stick(true)
	var next=Vector2.ZERO
	if maxf(absf(p.x),absf(p.y))>.41:
		next=Vector2(signf(p.x),0.) if absf(p.x)>absf(p.y) else Vector2(0.,signf(p.y))
	if next!=repeat_axis:
		repeat_axis=next
		repeat_tick=0.
	if repeat_axis!=Vector2.ZERO:
		repeat_tick-=dt
		if repeat_tick<0.:
			navigate(int(next.x),int(next.y))
			repeat_tick=.168
func navigate(dx,dy):
	if host.mode=="calendar":
		calendar_move(dx+7*dy)
		return
	if host.mode=="about":
		about_direction(dx,dy)
		return
	if host.mode=="gallery":
		gallery_dir(dx,dy)
		return
	if host.mode in ["settings","controls"]:
		options_direction(dx,dy)
		return
	if host.mode in ["guide","map"]:
		folio_direction(dx,dy)
		return
	if dx!=0 and host.mode=="quit":move_selection(dx)
	elif dy!=0:move_selection(dy)
	elif host.mode=="title":
		if dx>0:choose("language")
		else:choose("enter")
	elif dx!=0:move_selection(dx)
func act(id):
	if not id:return
	if id!="no":host.sound.cue("accept")
	match id:
		"enter":host.travel(-1)
		"resume":host.switch("play")
		"title":host.switch("title")
		"no","back":host.back()
		"yes":host.close_game(1 if host.mode=="error" else 0)
		"language":
			s.language=1-s.language
			host.change("language")
		"photo":host.enter_photo()
		"map","guide","gallery","settings","calendar","controls","about","quit":host.open(id)
		_:page_action(id)
	queue_redraw()
func custom_key(event0,key,btn,echo):
	if host.mode=="about":return about_key(key,btn,echo)
	if host.mode=="gallery":return gallery_key(key,btn,echo)
	if host.mode in ["guide","map"]:return folio_key(event0,key,btn,echo)
	return false
func drag_page(e):
	if host.mode=="calendar":return calendar_drag(e)
	if host.mode=="settings" and seek_time:
		if e.button_mask & MOUSE_BUTTON_MASK_LEFT:seek_sky(e.position.x)
		else:seek_time=false
		return true
	if host.mode=="settings" and grip!="":
		if e.button_mask & MOUSE_BUTTON_MASK_LEFT:slider_move(e.position.x)
		else:grip=""
		return true
	return folio_drag(e)
func mouse_page(e):
	if host.mode=="calendar":return calendar_mouse(e)
	if host.mode=="about" and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		about_direction(0,1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1)
		return true
	if host.mode=="gallery":return gallery_mouse(e)
	if host.mode in ["settings","controls"]:return options_mouse(e)
	return folio_mouse(e)
func page_action(id):
	if host.mode=="calendar":calendar_click(id)
	if host.mode=="about":about_act(id)
	if host.mode=="gallery":gallery_act(id)
	if host.mode in ["settings","controls"]:respond_option(id)
	if host.mode in ["guide","map"]:folio_act(id)


func _exit_tree():
	comparison.close()
func _notification(what):
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and stage=="map":
		comparison.swipe=false
		map_drag=false
