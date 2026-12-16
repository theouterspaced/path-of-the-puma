extends "res://ui/calendar.gd"
## Moving one step or dragging a slider goes through the same validated path.
## The right side switches to a single-column description on taller windows.
const TABS=[
	["screen","Display","Pantalla",["quality","scale","aa","brightness","fullscreen","vsync","fps"]],
	["eye","Camera","Cámara",["camera","distance","speed","gamepad","dead","auto","invert"]],
	["sun","Sky & time","Cielo y hora",["hour","cycle","weather","season"]],
	["sound","Audio","Sonido",["master","score","ambience","effects"]],
	["globe","Interface & play","Interfaz y juego",["language","compass","prompts","large","contrast","reduce","run_latch"]]]
const FIELDS={
	"quality":["Graphics preset","Calidad gráfica","Adjusts shadows, draw distance, model detail and the number of visible people. Choose Compact for a very slow system.","Ajusta sombras, distancia de dibujo, detalle y número de personas visibles. Elige Compacta en un equipo muy lento."],
	"scale":["3D resolution","Resolución 3D","Reduces the number of pixels drawn in the world. Menus, text and the map stay sharp.","Reduce los píxeles dibujados en el entorno. Los menús, textos y el mapa conservan su nitidez."],
	"aa":["Edge smoothing","Suavizado de bordes","Multisample anti-aliasing softens jagged edges. Lower it first if the game slows down.","El muestreo múltiple suaviza los contornos dentados. Reduce este valor si el juego va lento."],
	"brightness":["World brightness","Brillo del entorno","Lighten dark rooms or reduce the glare in open spaces. The menus keep their normal brightness.","Aclara los interiores oscuros o reduce el brillo de los espacios abiertos. Los menús conservan su brillo."],
	"fullscreen":["Full screen","Pantalla completa","Press F11 to switch between a resizable window and full screen at any time.","Pulsa F11 en cualquier momento para alternar entre ventana ajustable y pantalla completa."],
	"vsync":["Vertical sync","Sincronización vertical","Sync the image with the display refresh rate to prevent tearing.","Sincroniza la imagen con el monitor para que los fotogramas se vean completos."],
	"fps":["Frame rate limit","Límite de cuadros","A lower frame rate can reduce power use. Menus have a separate limit of 60 frames per second.","Un valor bajo puede ahorrar energía. Los menús tienen un límite adicional de 60 cuadros por segundo."],
	"camera":["Field of view","Campo de visión","A wide angle shows more of the street. A narrow angle puts distant buildings closer.","Un ángulo amplio muestra más de la calle. Un ángulo estrecho acerca los edificios del fondo."],
	"distance":["Following distance","Distancia de la cámara","Set how far the camera rests behind the puma. You can also use the wheel while walking.","Controla la distancia entre la cámara y el puma. También puedes usar la rueda del ratón al caminar."],
	"speed":["Mouse sensitivity","Sensibilidad del ratón","Set how fast the camera turns when you move the mouse.","Ajusta la velocidad de giro de la cámara al mover el ratón."],
	"gamepad":["Stick sensitivity","Sensibilidad de la palanca","Set the turning speed of the right stick.","Ajusta la velocidad de giro de la palanca derecha."],
	"dead":["Stick dead zone","Zona muerta de las palancas","Ignore small movements at the centre of both sticks. Increase this if the puma or camera drifts.","Ignora los movimientos pequeños de ambas palancas. Aumenta este valor si el puma o la cámara se desplazan solos."],
	"auto":["Automatic follow","Seguimiento automático","Gently turn with the puma after a pause in camera input. Reduced motion also turns this off.","La cámara gira levemente con el puma tras un tiempo de inactividad. Se desactiva al reducir el movimiento."],
	"invert":["Invert vertical look","Invertir vista vertical","Reverse the vertical camera direction on both mouse and controller.","Invierte el sentido vertical de la cámara al usar el ratón o el mando."],
	"hour":["Time of day","Hora del día","Move the sun in ten-minute steps. Photo mode lets you try different light without changing the hour of your walk.","Mueve el sol en pasos de diez minutos. En el modo foto puedes probar distintas luces sin cambiar la hora del paseo."],
	"cycle":["Day length","Duración del día","Set the time it takes for a full day and night to pass while exploring. Freeze the sun to keep your chosen light.","Ajusta la duración de un día y una noche durante el paseo. Detén el sol para mantener la luz elegida."],
	"season":["Time of year","Época del año","Change the season to repeat one day and night. Choose a date on the calendar to let the days advance.","Cambia de estación para repetir el día y la noche. Elige una fecha en el calendario para que avancen los días."],
	"weather":["Weather","Clima","Passing clouds brings changing light and brief showers. Choose a fixed sky to hold conditions steady.","Nubes y claros combina variaciones de luz y breves chubascos. Elige otro cielo para mantener el clima estable."],
	"master":["Master volume","Volumen general","Adjust all sound, including music and menu cues.","Ajusta todo el sonido, incluida la música y los sonidos del menú."],
	"score":["Music","Música","An original instrumental score plays at intervals as you explore.","Una banda sonora instrumental original te acompaña a intervalos durante el paseo."],
	"ambience":["Ambience","Ambiente","Water, birds, weather and the distant sounds of the city.","Agua, aves, clima y los sonidos lejanos de la ciudad."],
	"effects":["Sound effects","Efectos de sonido","Pawsteps, calls and menu sounds.","Pisadas, llamadas y sonidos de los menús."],
	"language":["Language","Idioma","Change menus and the entire field guide. Quechua place names remain in both editions.","Cambia los menús y toda la guía de campo. Los nombres quechuas se mantienen en ambas ediciones."],
	"compass":["Compass","Brújula","In Automatic, the compass fades when you stop. Choose Always to show a clock as well. A pin stays visible until you arrive.","En modo automático, la brújula se oculta al parar. Elige Siempre para ver también la hora. La marca se mantiene hasta que llegues."],
	"prompts":["Control hints","Ayudas de control","Show shortcuts when you arrive and as you make your first steps in the city.","Muestra los atajos al llegar y durante los primeros pasos por la ciudad."],
	"large":["Larger text","Texto grande","Increase the size of instructions, labels and field notes where space allows.","Aumenta el tamaño de las instrucciones, etiquetas y notas cuando hay espacio."],
	"contrast":["High contrast","Alto contraste","Darken the background of panels and strengthen selected items.","Oscurece los fondos de los paneles y resalta la selección."],
	"reduce":["Reduced motion","Reducir movimiento","Stop automatic turns, sprint zoom, menu particles and the camera flash. Shorten fades.","Desactiva los giros automáticos, el zoom al correr, las partículas del menú y el destello de la cámara. Acorta las transiciones."],
	"run_latch":["Sprint input","Modo de carrera","Toggle keeps the puma ready to run after one press. The right trigger always works while held.","Alternar mantiene la carrera tras una pulsación. El gatillo derecho siempre funciona al mantenerlo pulsado."]}
const SLIDER={"brightness":5,"scale":5,"camera":1,"distance":1,"speed":5,"gamepad":5,"dead":1,"master":2,"effects":2,"score":2,"ambience":2,"hour":1}
const PAD_LOCK=["axes","look","triggers","pause"]
var opt_tab=0
var pad_edit=false
var binding=""
var resetting=false
var bind_warning=""
var sliders={}
var adjust_wait=.0
var held_side=0
var explain_opt=""

func setting_range(k):
	return [0,143] if k=="hour" else file.RANGES[k]

func setting_value(k):
	return posmod(roundi(file.hours*6.),144) if k=="hour" else s[k]

func setting_text(k):
	var n=setting_value(k)
	var off=tr2("Off","No")
	match k:
		"hour":return nav.clock(file.hours)
		"cycle":return [tr2("Frozen","En pausa"),"30 min","1 h","2 h",tr2("Real time","Tiempo real")][n]
		"weather":return WINDS[n][lang]
		"season":return (short_date(s.date) if s.date>=0 else SEASONS[n][lang])+"  ·  "+STAGES[n][lang]
		"quality":return [[ "Compact","Low","Balanced","High"],["Compacta","Baja","Equilibrada","Alta"]][lang][n+1]
		"aa":return [off,"MSAA 2×","MSAA 4×"][n]
		"fps":return str(host.LIMITS[n])+" FPS" if n!=4 else tr2("Unlimited","Sin límite")
		"distance":
			var str0="%.1f m"%(n*.1)
			return str0.replace(".",",") if lang else str0
		"camera":return str(n)+"°"
		"language":return ["English","Español"][n]
		"compass":return [off,tr2("Automatic","Automática"),tr2("Always + clock","Siempre + reloj")][n]
		"run_latch":return [tr2("Hold","Mantener"),tr2("Toggle","Alternar")][n]
	if k in SLIDER:return str(n)+"%"
	return tr2("On","Sí") if n else off

func begin_options(view,prior):
	binding=""
	bind_warning=""
	resetting=false
	sliders.clear()
	if view=="controls":
		pad_edit=input.pad
		selection="bind_"+binding_ids()[0]
	else:
		if prior not in ["controls","calendar"]:opt_tab=0
		selection="opt_"+TABS[opt_tab][3][0]
		explain_opt=TABS[opt_tab][3][0]
		if prior=="calendar":
			opt_tab=2
			selection="calendar"
			explain_opt="season"

func setting_assign(k,n):
	var low_high=setting_range(k)
	n=clampi(n,low_high[0],low_high[1])
	if k=="hour":
		file.hours=float(n)/6.
		if host.integrated:host.sun.hours=file.hours
	elif k=="season" and s.date>=0:
		s.date=-1
		s.season=n
	elif s[k]!=n:s[k]=n
	else:return
	host.change(k)
	if host.integrated and k in ["hour","weather","season"]:host.sky_update()

func adjust(k,d):
	var amount=setting_value(k)+SLIDER.get(k,1)*d
	var limits=setting_range(k)
	if k not in SLIDER or k=="hour":amount=wrapi(amount,limits[0],limits[1]+1)
	if amount!=setting_value(k):host.sound.cue("wood")
	setting_assign(k,amount)
	resetting=false

func slider_move(x):
	if grip=="" or not sliders.has(grip):return
	var endpoints=sliders[grip]
	var bounds=setting_range(grip)
	var unit=clampf(inverse_lerp(endpoints.x,endpoints.y,x),.0,1.)
	var value=roundi(lerpf(bounds[0],bounds[1],unit))
	setting_assign(grip,value)

func respond_option(id):
	var t=id.trim_prefix("opt_")
	if id=="piece":
		selection="piece"
		play_sample()
	elif id in ["track_prev","track_next"]:
		song=posmod(song+(1 if id=="track_next" else -1),5)
		selection="piece"
	elif id=="sky_preview":
		seek_time=true
		seek_sky(pointer.x)
	elif id.begins_with("cat_"):
		option_tab(id.trim_prefix("cat_").to_int())
	elif id=="reset":ask_defaults()
	elif id=="cancel_defaults":
		resetting=false
		selection="reset"
	elif id=="restore_defaults":apply_defaults()
	elif id.begins_with("opt_") and FIELDS.has(t):
		selection=id
		explain_opt=t
		var p=hotspots.get(id,Rect2())
		if pointer_active and sliders.has(t) and pointer.x>sliders[t].x-12. and pointer.x<sliders[t].y+12.:
			grip=t
			slider_move(pointer.x)
		elif pointer_active and pointer.x>=p.end.x-394. and pointer.x<p.end.x-197.:adjust(t,-1)
		else:adjust(t,1)
	elif id=="tab_pad" or id=="tab_keyboard":
		pad_edit=id=="tab_pad"
		resetting=false
		selection="bind_"+binding_ids()[0]
	elif id.begins_with("bind_"):
		bind_warning=""
		binding=id.trim_prefix("bind_")
		selection=id
		pointer_active=false
	queue_redraw()

func option_tab(i):
	held_side=0
	grip=""
	resetting=false
	opt_tab=posmod(i,TABS.size())
	if opt_tab==3 and host.sound.primed:song=maxi(0,host.sound.bank.PIECES.find(host.sound.playing))
	if opt_tab!=3:settings_exit()
	var k=TABS[opt_tab][3][0]
	explain_opt=k
	choose("opt_"+k)
	queue_redraw()

func apply_defaults():
	var base=host.Journey.new()
	base.integrated=file.integrated
	base.software=file.software
	base.screen=file.screen
	base.defaults()
	var part=tr2("Settings restored","Ajustes restablecidos")
	if host.mode=="controls":
		if pad_edit:file.pads=base.pads
		else:file.keys=base.keys
		input.flush()
		host.dirty()
		selection="bind_"+binding_ids()[0]
		part=tr2("Controls restored","Controles restablecidos")
	else:
		for k in TABS[opt_tab][3]:
			if k=="hour":
				file.hours=base.hours
				if host.integrated:host.sun.hours=file.hours
				host.dirty()
			else:setting_assign(k,base.settings[k])
		option_tab(opt_tab)
		if host.integrated:host.sky_update()
	resetting=false
	host.screen.toast(part,2.1)

func ask_defaults():
	resetting=true
	grip=""
	choose("cancel_defaults",false)
	queue_redraw()

func reset_panel():
	box(0.,0.,w,h,alpha(BLACK,.84))
	hotspots.clear()
	order.clear()
	var x=w*.5
	var y=h*.5
	var r=Rect2(x-361.,y-157.,722.,314.)
	rectangle(r,INK)
	outline(r,alpha(GOLD,.68))
	border(r,GOLD,18.)
	icon("restore",x,y-110.,35.,GOLD)
	heading(tr2("Restore defaults?","¿Restablecer ajustes?"),x,y-49.,34,PAPER,CENTER,630.)
	var detail=tr2("This resets just the current page.","Solo se restablecerá esta página.")
	if host.mode=="controls":
		detail=tr2("This replaces every assignment on this device.","Se reemplazarán todas las asignaciones de este dispositivo.")
	label(detail,x,y+4.,20,LIGHT,regular,CENTER,640.)
	bar("cancel_defaults",tr2("Cancel","Cancelar"),Rect2(x-288.,y+61.,269.,56.))
	bar("restore_defaults",tr2("Restore","Restablecer"),Rect2(x+19.,y+61.,269.,56.),"restore",true)

func options_page():
	background()
	page_title(tr2("Settings","Ajustes"),"gear")
	var x=left_margin()
	var y=top_margin()+141.
	var edge=right_margin()
	var base=base_margin()-25.
	var left=x+369.
	var wide=edge-left
	var gutter=left-37.
	line(gutter,y,gutter,base,RULE)
	var tabh=clampf((base-y-146.)/6.,66.,88.)
	for i in TABS.size():
		var ct=TABS[i]
		var r=Rect2(x,y+i*tabh,300.,tabh-7.)
		var a=hot("cat_"+str(i),r,false)
		var on=opt_tab==i
		var c=INK if on else (BRIGHT if a else LIGHT)
		if a or on:bevel(r,(BRIGHT if a else GOLD) if on else GREEN,5.)
		if on:icon("next",r.end.x-23.,r.get_center().y,22.,c,1.8)
		icon(ct[0],x+30.,r.get_center().y,26.,c if on else GOLD)
		label(ct[lang+1],x+60.,r.get_center().y-.5,21 if large else 20,c,bold if on else medium,LEFT,198.)
	line(x,y+tabh*5.+18.,x+300.,y+tabh*5.+18.,RULE)
	bar("controls",tr2("Controls","Controles"),Rect2(x,y+tabh*5.+42.,300.,56.),"controls")
	var options=TABS[opt_tab][3]
	var row=clampf((base-y-108.)/7.,62.,87.)
	if opt_tab==2:row=clampf((base-y-121.)/7.62,56.,78.)
	sliders.clear()
	var focused0=hover if pointer_active and hover else selection
	if focused0.begins_with("opt_"):explain_opt=focused0.trim_prefix("opt_")
	for i in options.size():
		var k=options[i]
		var field=FIELDS[k]
		var r=Rect2(left,y+row*i,wide,row-4.)
		var cy=r.get_center().y
		var on=hot("opt_"+k,r)
		var c=BRIGHT if on else PAPER
		var cp=BRIGHT if on else GOLD
		if on:
			bevel(r,alpha(GOLD,.235 if dark else .137))
			line(left+3.,cy-16.,left+3.,cy+16.,GOLD,2.6)
		elif i%2==0:bevel(r,alpha(GREEN,.292))
		label(field[lang],left+23.,cy-.85,23 if large else 20,c,bold if on else medium,LEFT,wide-435.)
		var a=edge-371.
		var b=edge-26.
		var minmax=setting_range(k)
		var n=setting_value(k)
		var slide=SLIDER.has(k)
		var slider_bound=slide and k!="hour"
		icon("prev",a,cy,20.,GREY if slider_bound and n<=minmax[0] else cp)
		icon("next",b,cy,20.,GREY if slider_bound and n>=minmax[1] else cp)
		var tx=(a+b)*.5
		if slide:
			var first=a+39.
			var last=b-132.
			var stop=lerpf(first,last,inverse_lerp(minmax[0],minmax[1],clampf(n,minmax[0],minmax[1])))
			sliders[k]=Vector2(first,last)
			line(first,cy,last,cy,GREY,3.)
			line(first,cy,stop,cy,cp,3.)
			lozenge(stop,cy,8.,cp)
			if on:lozenge(stop,cy,3.,INK)
			tx=b-66.
		label(setting_text(k),tx,cy-.85,22 if large else 20,cp,bold if on else medium,CENTER,95. if slide else 260.)
	if opt_tab==2:
		var name0=tr2("Calendar","Calendario")+"  ·  1450"
		bar("calendar",name0,Rect2(edge-452.,top_margin()+35.,265.,52.),"calendar",true)
	var tip=base-89.
	var start=y+row*options.size()+21.
	if opt_tab==2:preview_sky(Rect2(left,start,wide,minf(288.,tip-start-22.)))
	elif opt_tab==3:preview_music(Rect2(left,start,wide,minf(219.,tip-start-22.)))
	line(left,tip,edge,tip,RULE)
	icon("info",left+19.,tip+42.,23.,SEA)
	var desc=FIELDS.get(explain_opt,FIELDS[options[0]])[lang+2]
	if focused0 in ["piece","track_prev","track_next"]:desc=tr2("Use left and right to choose a track. Press to play or pause. Playback continues when you leave settings.","Usa izquierda y derecha para elegir una pista. Pulsa para reproducir o pausar. La música sigue al salir de ajustes.")
	elif focused0=="calendar":desc=tr2("Choose any day in 1450. Compare the solstices or watch a total lunar eclipse over the valley.","Elige cualquier día de 1450. Compara los solsticios u observa un eclipse total de Luna sobre el valle.")
	elif focused0=="sky_preview" and s.date>=0:desc=tr2("Drag to set the solar hour. This seasonal view gives an idea of the light. The calendar shows the exact day.","Arrastra para fijar la hora solar. La vista indica la luz aproximada de la estación. El calendario muestra el día exacto.")
	elif focused0=="sky_preview":desc=tr2("Drag across this view from Pumakurku to set the hour. This is a preview of local solar time.","Arrastra sobre esta vista desde Pumakurku para elegir la hora. Es una vista previa de la hora solar local.")
	elif focused0=="controls":desc=tr2("View all controls and change the keys or buttons you use while exploring.","Consulta los controles y cambia las teclas o los botones para el paseo.")
	elif focused0=="reset":desc=tr2("Restore the default settings on this page.","Recupera los ajustes iniciales de esta página.")
	paragraph(desc,left+49.,tip+29.,wide-73.,20 if large else 18,PAPER if dark else LIGHT,27.,3)
	var f=footer()
	f.x+=clue("LB  RB" if input.pad else "Q  E",tr2("Page","Página"),f.x,f.y)
	f.x+=clue("↑  ↓",tr2("Select","Elegir"),f.x,f.y)
	f.x+=clue("←  →",tr2("Adjust","Ajustar"),f.x,f.y)
	if opt_tab==2:f.x+=clue("Y" if input.pad else "C",tr2("Calendar","Calendario"),f.x,f.y)
	else:f.x+=clue(input.label("help"),tr2("Controls","Controles"),f.x,f.y)
	bar("reset",tr2("Restore defaults","Restablecer ajustes"),Rect2(edge-257.,f.y-22.,257.,44.),"restore")
	if resetting:reset_panel()

func binding_ids():
	if pad_edit:return file.pads.keys()
	return file.keys.keys()
func bind_event(e):
	var code=-1
	var cancel=false
	if e is InputEventKey and e.pressed and not e.echo:
		cancel=e.keycode==KEY_ESCAPE
		if not pad_edit:code=e.physical_keycode if e.physical_keycode else e.keycode
	elif e is InputEventMouseButton and e.pressed:
		cancel=e.button_index==MOUSE_BUTTON_RIGHT or e.button_index==MOUSE_BUTTON_LEFT and locate(e.position)=="cancel_bind"
	elif e is InputEventJoypadButton and e.pressed:
		cancel=e.button_index==JOY_BUTTON_START
		if pad_edit:code=e.button_index
	if cancel:
		selection="bind_"+binding
		binding=""
		host.sound.cue("back")
		queue_redraw()
	elif code>=0:
		var old=(file.pads if pad_edit else file.keys).find_key(code)
		if input.reassign(binding,code,pad_edit):
			host.dirty()
			if old!=null and old!=binding:
				host.screen.toast(tr2("Swapped with ","Se intercambió con ")+input.NAMES[old][lang],2.25)
			host.sound.cue("accept")
			selection="bind_"+binding
			binding=""
			hover=""
			pointer_active=false
		else:
			bind_warning=tr2("Reserved. Choose another input.","Reservado. Prueba otro control.")
			host.sound.cue("back")
		queue_redraw()
func bind_panel():
	box(.0,.0,w,h,alpha(BLACK,.887))
	hotspots.clear()
	order.clear()
	var x=w*.5
	var y=h*.5
	var r=Rect2(x-379.,y-197.,758.,394.)
	rectangle(r,INK)
	outline(r,alpha(GOLD,.67))
	border(r,GOLD,18.)
	icon("controls" if pad_edit else "keyboard",x,y-148.,47.,GOLD)
	heading(input.NAMES[binding][lang],x,y-84.,42,PAPER,CENTER,680.)
	var tip=tr2("Press a new button","Pulsa un botón nuevo") if pad_edit else tr2("Press a new key","Pulsa una tecla nueva")
	label(tip,x,y-24.,23,PAPER,medium,CENTER)
	var msg=tr2("Using an assigned input swaps the two actions.","Usar un control asignado intercambia las dos acciones.")
	label(bind_warning if bind_warning else msg,x,y+27.,20,BRIGHT if bind_warning else LIGHT,regular,CENTER,674.)
	var esc="Start" if pad_edit else "Esc"
	bar("cancel_bind",tr2("Cancel","Cancelar")+"   ·   "+esc,Rect2(x-131.,y+96.,262.,56.),"back")
func controls_page():
	background()
	page_title(tr2("Controls","Controles"),"controls")
	var edge=right_margin()
	var x=left_margin()
	var z=top_margin()+61.
	tabbutton("tab_keyboard",tr2("Keyboard","Teclado"),"keyboard",edge-639.,z,210.,not pad_edit)
	tabbutton("tab_pad",tr2("Controller","Mando"),"controls",edge-406.,z,210.,pad_edit)
	var y=z+80.
	var base=base_margin()-22.
	var lock=[
		[tr2("Move","Mover"),"LS"],[tr2("Look","Mirar"),"RS"],[tr2("Prowl / sprint","Acechar / correr"),"LT  /  RT"],[tr2("Pause","Pausa"),"Start"]]
	var ids=binding_ids()
	if pad_edit:ids=PAD_LOCK+ids
	var size0=(edge-x-66.)*.5
	var gap=clampf((base-y-85.)/8.,50.,78.)
	for i in 16:
		var x1=x+(size0+66.)*floori(i/8.)
		var y1=y+gap*(i%8)
		var rect=Rect2(x1,y1,size0,gap-4.)
		var mid=rect.get_center().y
		var id=ids[i]
		var fixed=id in PAD_LOCK
		var title0=lock[i][0] if fixed else input.NAMES[id][lang]
		var key=lock[i][1] if fixed else (input.pad_name(file.pads[id]) if pad_edit else input.key_name(file.keys[id]))
		var active=hot("bind_"+id,rect) if not fixed else false
		var c=BRIGHT if active else (MUTED if fixed else PAPER)
		if active:
			bevel(rect,alpha(GOLD,.241 if dark else .142))
			line(x1+3.,mid-16.,x1+3.,mid+16.,GOLD,2.6)
		elif i%2==0:bevel(rect,alpha(GREEN,.34))
		label(title0,x1+26.,mid-.66,23 if large else 20,c,bold if active else medium,LEFT,size0-222.)
		var sz=clampf(width(key,18,bold)+23.,79.,173.)
		var box0=Rect2(rect.end.x-sz-21.,mid-16.5,sz,33.)
		if active:bevel(box0,BRIGHT,4.)
		elif not fixed:
			bevel(box0,alpha(BLACK,.63),4.)
			outline(box0,alpha(GOLD,.45))
		label(key,box0.get_center().x,mid-.75,18,INK if active else (MUTED if fixed else GOLD),bold,CENTER,sz-13.)
	var tip=base-52.
	icon("info",x+18.,tip+9.,23.,SEA)
	var txt=tr2("Move with the arrow keys too. Look with the mouse, zoom with the wheel, pause with Esc. F11 changes screen mode.","También puedes moverte con las flechas. Mira con el ratón, acerca con la rueda y pausa con Esc. F11 cambia el modo de pantalla.")
	if pad_edit:txt=tr2("LS and RS mean left and right stick. Press a stick down for its button. Menus always use A to confirm and B to go back.","LS y RS son las palancas izquierda y derecha. Presiona cada una para usar su botón. En los menús, A confirma y B vuelve.")
	paragraph(txt,x+50.,tip,edge-x-57.,20 if large else 18,LIGHT,26.,2)
	var f=footer()
	f.x+=clue("LB  RB" if input.pad else "Q  E",tr2("Device","Dispositivo"),f.x,f.y)
	f.x+=clue("↑  ↓  ←  →",tr2("Select","Elegir"),f.x,f.y)
	f.x+=clue("A" if input.pad else tr2("Enter","Intro"),tr2("Reassign","Reasignar"),f.x,f.y)
	bar("reset",tr2("Restore defaults","Restablecer ajustes"),Rect2(edge-257.,f.y-22.,257.,44.),"restore")
	if resetting:reset_panel()
	elif binding:bind_panel()

func options_direction(dx,dy):
	if binding:return
	if resetting:
		choose("restore_defaults" if selection=="cancel_defaults" else "cancel_defaults")
		return
	if host.mode=="settings":
		if dx!=0:
			if selection=="piece":
				song=posmod(song+dx,5)
				host.sound.cue("wood")
				queue_redraw()
			elif selection.begins_with("opt_"):adjust(selection.trim_prefix("opt_"),dx)
			else:option_tab(opt_tab+dx)
		elif dy!=0:move_selection(dy)
	else:
		var list=binding_ids()
		var i=list.find(selection.trim_prefix("bind_"))
		var aoff=4 if pad_edit else 0
		var first=8-aoff
		if i==-1:
			var idx=0 if dx<0 else (first if dy>=0 else list.size()-1)
			choose("bind_"+list[idx])
		elif dx!=0:
			if i<first:choose("bind_"+list[i+8])
			else:choose("bind_"+list[maxi(0,i-8)])
		elif dy!=0:
			if i in [first-1,list.size()-1] and dy>0 or i in [0,first] and dy<0:choose("reset")
			else:choose("bind_"+list[i+dy])

func options_key(key,btn,echo):
	if resetting:
		if key in [KEY_ESCAPE,KEY_BACKSPACE] or btn==JOY_BUTTON_B:
			resetting=false
			choose("reset")
			queue_redraw()
		elif key in [KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN,KEY_TAB] or btn in [JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_RIGHT,JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN]:options_direction(1,0)
		elif not echo and (key in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE] or btn==JOY_BUTTON_A):
			respond_option(selection if selection=="restore_defaults" else "cancel_defaults")
		return true
	var d=0
	if key in [KEY_PAGEUP,KEY_Q] or btn==JOY_BUTTON_LEFT_SHOULDER:d=-1
	elif key in [KEY_PAGEDOWN,KEY_E] or btn==JOY_BUTTON_RIGHT_SHOULDER:d=1
	if d!=0:
		if echo:return true
		if host.mode=="controls":
			respond_option("tab_keyboard" if pad_edit else "tab_pad")
			host.sound.cue("wood")
		else:option_tab(opt_tab+d)
		return true
	if host.mode=="settings" and (key==KEY_C or btn==JOY_BUTTON_Y):
		if not echo:host.open("calendar")
		return true
	if key==KEY_HOME and not echo:
		ask_defaults()
		return true
	return false

func options_mouse(e):
	if resetting and e.pressed and e.button_index==MOUSE_BUTTON_RIGHT:
		resetting=false
		choose("reset")
		return true
	if not e.pressed or e.button_index not in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN] or resetting:return false
	var n=1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else -1
	if host.mode=="controls":
		options_direction(0,-n)
	elif hover.begins_with("opt_"):
		selection=hover
		adjust(hover.trim_prefix("opt_"),n)
	else:option_tab(opt_tab-n)
	return true

# Panoramas made in the game, sampled more frequently around sunrise and dusk.
# Only two small pictures need to be decoded to preview any time.
const SKY_STRIP="res://data/daystrip.dat"
const SONGS=[["Air over stone","Aire sobre piedra"],["Four roads","Cuatro caminos"],["Stone and sky","Piedra y cielo"],["River stones","Piedras del río"],["Dark river","Río oscuro"]]
var panorama={}
var panorama_index=-1
var song=0
var seek_time=false

func sky_plate(n):
	var variant=s.weather+5*s.season
	var key=variant*144+posmod(n,144)
	if panorama.has(key):return panorama[key]
	if not FileAccess.file_exists(SKY_STRIP):return null
	var archive=FileAccess.open(SKY_STRIP,FileAccess.READ)
	if archive==null:return null
	# The first offset also identifies the number of panoramas.
	# Older packages carried just the five weather conditions.
	var limit=archive.get_32()
	if key*8>=limit:key=key%(5*144)
	if key*8>=limit:return null
	archive.seek(key*8)
	var location0=archive.get_32()
	var length=archive.get_32()
	if not length or length>1500000 or location0+length>archive.get_length():return null
	archive.seek(location0)
	var im=Image.new()
	if im.load_webp_from_buffer(archive.get_buffer(length))!=OK:return null
	var tex=ImageTexture.create_from_image(im)
	if panorama.size()>=8:panorama.erase(panorama.keys()[0])
	panorama[key]=tex
	return tex

func seek_sky(pos):
	var b=hotspots.get("sky_preview")
	if b==null:return
	var f=clampf((pos-b.position.x-21.)/(b.size.x-42.),.0,1.)
	setting_assign("hour",roundi(144.*f))
	selection="opt_hour"

func preview_sky(r):
	var n=file.hours*6.
	var i=floori(n)
	var step=1 if i>=27 and i<47 or i>=99 and i<117 else (6 if i<24 or i>=120 else 3)
	var first=i-i%step
	var next=first+step
	if first==24:next=27
	if first==45 and step==3:first=47
	var a=sky_plate(first)
	var b=sky_plate(next)
	if a!=null:cover(a,r,Vector2(.5,.477))
	else:rectangle(r,BLACK)
	if b!=null:cover(b,r,Vector2(.5,.477),alpha(Color.WHITE,inverse_lerp(first,next,n)))
	var active=hot("sky_preview",r,false)
	fade_v("sun_path",r.position.x,r.end.y-84.,r.size.x,84.,Color("06101200"),Color("010809ef"))
	outline(r,alpha(GOLD,.52))
	border(r,BRIGHT if active else GOLD)
	var x=r.position.x+21.
	var last=r.end.x-21.
	var y=r.end.y-42.
	var sel=lerpf(x,last,n/144.)
	line(x,y,last,y,alpha(PAPER,.64),1.29)
	line(x,y,sel,y,GOLD,1.78)
	for j in 25:
		var cx=lerpf(x,last,float(j)/24.)
		line(cx,y,cx,y+(8. if j%6==0 else 4.),PAPER,1.3)
		if j%6==0:label("%02d h"%j,cx,y+22.,15,PAPER,bold,CENTER,-1,.86)
	lozenge(sel,y,7.3,BLACK)
	lozenge(sel,y,6.4,BRIGHT)
	lozenge(sel,y,2.6,INK)
	var tag=Rect2(r.position.x+14.,r.position.y+13.,112.,36.)
	bevel(tag,alpha(BLACK,.74))
	icon("clock",tag.position.x+20.,tag.get_center().y,19.,GOLD)
	label(nav.clock(file.hours),tag.end.x-40.,tag.get_center().y-.5,18,WHITE,bold,CENTER)
	if s.date>=0:
		var note=tr2("Seasonal preview","Vista de la estación")
		var plate0=Rect2(r.end.x-241.,r.position.y+13.,227.,36.)
		bevel(plate0,alpha(BLACK,.76))
		label(note,plate0.get_center().x,plate0.get_center().y-.5,17,PAPER,medium,CENTER,210.)

func preview_music(r):
	var sd=host.sound
	var tunes=sd.bank.PIECES if sd.primed else []
	if tunes.is_empty():return
	var at=tunes.find(sd.playing)
	var on=song==at and sd.theme.playing
	var btn=hot("piece",r)
	var c=BRIGHT if btn else GOLD
	cover(book.plate([0,11,24,5,37][song]),r)
	fade_h("piece_veil",r.position.x,r.position.y,r.size.x,r.size.y,Color("08161af9"),Color("0a111866"))
	fade_v("track_cover",r.position.x,r.position.y,r.size.x,r.size.y,Color("04111b00"),Color("071318b3"))
	outline(r,alpha(GOLD,.73 if btn else .42))
	if btn:border(r)
	var mid=r.get_center()
	var left=r.position.x
	var right=r.end.x
	var cx=left+85.
	ring(cx,mid.y,29.,c,1.5)
	icon("pause" if on and not sd.theme.stream_paused else "play",cx,mid.y,24.,c)
	caps(tr2("Original music","Música original")+"    ·    %02d / 05"%(song+1),left+149.,mid.y-26.,14,c,LEFT,r.size.x-322.)
	heading(SONGS[song][lang],left+149.,mid.y+9.,32,PAPER,LEFT,r.size.x-381.)
	var clock0=sd.theme.get_playback_position() if at==song else 0.
	var length0=sd.bank.files[tunes[song]].get_length()
	var label0="%d:%02d   /   %d:%02d"%[int(clock0/60.),int(clock0)%60,int(length0/60.),int(length0)%60]
	label(label0,right-78.,mid.y+9.,18,PAPER,bold,RIGHT,-1,.7)
	var py=mid.y+41.
	var px=left+149.
	var end=right-78.
	var stop=lerpf(px,end,clampf(clock0/maxf(.001,length0),.0,1.))
	line(px,py,end,py,alpha(LIGHT,.519),1.42)
	line(px,py,stop,py,c,2.4)
	lozenge(stop,py,4.9,c)
	tool("track_prev","prev",left+24.,mid.y,c,false,36.)
	tool("track_next","next",right-24.,mid.y,c,false,36.)

func play_sample():
	var sd=host.sound
	if not sd.primed:return
	var id=sd.bank.PIECES[song]
	if id==sd.playing:sd.theme.stream_paused=not sd.theme.stream_paused
	else:
		sd.theme.stream_paused=false
		sd.start_piece(id)
func settings_exit():
	seek_time=false
	if host.sound.primed and host.sound.theme.stream_paused:
		host.sound.theme.stream_paused=false
