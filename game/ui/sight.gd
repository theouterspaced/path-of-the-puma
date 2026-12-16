extends "res://ui/folio.gd"
## Quiet navigation during a walk, plus a viewfinder for photographs.
const WINDS=[["Passing clouds","Nubes y claros"],["Clear","Despejado"],["Cloudy","Nublado"],["Shower","Chubasco"],["Rain","Lluvia"]]
const SEASONS=[["April","Abril"],["July","Julio"],["October","Octubre"],["January","Enero"]]
const STAGES=[["Ripening","Maduración"],["Dry season","Estiaje"],["New growth","Brotes"],["Rains","Lluvias"]]
const BEARINGS=[["N","NE","E","SE","S","SW","W","NW"],["N","NE","E","SE","S","SO","O","NO"]]
const Almanac=preload("res://scripts/almanac.gd")
const MONTHS=[["January","Enero"],["February","Febrero"],["March","Marzo"],["April","Abril"],
	["May","Mayo"],["June","Junio"],["July","Julio"],["August","Agosto"],["September","Septiembre"],
	["October","Octubre"],["November","Noviembre"],["December","Diciembre"]]

func short_date(day:int,full:=false)->String:
	var m=Almanac.month(day)
	var text0=MONTHS[m][lang]
	if not full:text0=text0.left(3)
	var number0=str(day-Almanac.BEGIN[m]+1)
	if lang:return number0+(" de " if full else " ")+text0.to_lower()
	return number0+" "+text0

var photo_row=0
var game_time=.0
var hint_time=.0
var place_time=.0
var place_index=-1
var newly_found=false
var recent_move=4.
func compass():
	var cx=w*.5
	var y=65.
	var span=211. if not large else 235.
	var head=wrapf(-host.camera.yaw,-PI,PI)
	var angle=span/1.38
	var ground=alpha(BLACK,.718 if not dark else .975)
	if s.compass>0:
		# The notch is forward, north points towards the crest.
		bevel(Rect2(cx-span-18.,y-36.,span*2.+36.,44.),ground,5.)
		for i in 24:
			var step=wrapf((i*TAU/24.)-head,-PI,PI)*angle
			if absf(step)>span:continue
			var x=cx+step
			var c=BRIGHT if i==0 else PAPER
			if i%3==0:
				var bearing=BEARINGS[lang][i/3]
				label(bearing,x,y-20.,17 if not large else 19,c,bold,CENTER)
			else:line(x,y-9.,x,y-4.,alpha(PAPER,.81))
		line(cx-span-6.,y-3.,cx+span+6.,y-3.,alpha(LIGHT,.43))
		polygon([cx-5.,y+.0,cx,y-7.,cx+5.,y+.0],BRIGHT)
	if nav.present:
		var delta=nav.objective-nav.scene
		var az=angle_difference(head,atan2(delta.x,-delta.y))
		var pos=clampf(az*angle,-span,span)
		var x=cx+pos
		var behind=absf(az)>1.38
		var at=y+12. if s.compass>0 else y-23.
		lozenge(x,at,11.,BLACK)
		if behind:icon("next" if az>0. else "prev",x,at,15.,GOLD,3.2)
		else:
			lozenge(x,at,7.4,GOLD)
			lozenge(x,at,2.7,INK)
		var dist=nav.measure(nav.gap,lang==1)
		var text0=nav.description(lang)+"   ·   "+dist
		var wide=width(text0,17,bold)+48.
		var mid=cx+pos*.417
		bevel(Rect2(mid-wide*.5,at+16.,wide,36.),ground)
		label(text0,mid,at+32.,17,BRIGHT,bold,CENTER,wide-19.,.41)
func announcement():
	var row=book.notes[place_index]
	var t=(6.1 if newly_found else 3.6)-place_time
	var amount=minf(smoothstep(.0,.4,t),clampf(place_time*2.,.0,1.))
	if s.reduce:amount=1.
	var x=48.-(1.-amount)*16.
	var y=49.
	var last=tr2("Field guide","Guía de campo")
	var tint=alpha(BLACK,amount*(.77 if not dark else 1.))
	var point=28 if not large else 32
	var wide=clampf(maxf(width(row.names[lang],point,serif)+65.,width(row.caption[lang],17,medium)+83.),322.,441.)
	var r=Rect2(x-15.,y-21.,wide,137.)
	bevel(r,tint,6.)
	line(x-13.,y-15.,x-13.,y+109.,alpha(GOLD,amount),1.4)
	lozenge(x-13.,y+6.,4.,alpha(GOLD,amount))
	var tx=x+10.
	icon(row.kind,tx+11.,y+7.,23.,alpha(GOLD,amount))
	var cap=tr2("Place visited","Lugar visitado") if newly_found else nav.CHAPTERS[int(row.group)][lang]
	caps(cap,tx+36.,y+7.,13,alpha(GOLD,amount),LEFT,wide-85.)
	heading(row.names[lang],tx,y+43.,point,alpha(PAPER,amount),LEFT,wide-45.)
	label(row.caption[lang],tx,y+79.,18 if large else 17,alpha(WHITE,amount),medium,LEFT,wide-45.)
	if s.prompts:
		var b=input.label("guide")
		var length0=width(last,16,bold)+width(b,15,bold)+62.
		bevel(Rect2(x-15.,y+122.,length0,36.),tint,4.)
		label(b,tx-3.,y+139.,15,alpha(BRIGHT,amount),bold)
		label(last,tx+width(b,15,bold)+13.,y+139.,16,alpha(PAPER,amount),bold)
func tutorial():
	var phase=clampi(floori((29.-hint_time)/9.67),0,2)
	var list=[
		[[input.movement_name(),tr2("Move","Mover")],["RS" if input.pad else tr2("Mouse","Ratón"),tr2("Look","Mirar")],[input.label("run"),tr2("Sprint","Correr")],[input.label("jump"),tr2("Jump","Saltar")]],
		[[input.label("prowl"),tr2("Prowl","Acechar")],[input.label("walk"),tr2("Walk","Caminar")],[input.label("call"),tr2("Call","Llamar")],[input.label("center"),tr2("Centre camera","Centrar cámara")]],
		[[input.label("map"),tr2("Map","Mapa")],[input.label("guide"),tr2("Field guide","Guía")],[input.label("photo"),tr2("Photo mode","Modo foto")],["Start" if input.pad else "Esc",tr2("Pause","Pausa")]]
	][phase]
	var wide=23.
	for a in list:wide+=maxf(27.,width(a[0],15,bold)+16.)+32.+width(a[1],18 if large else 16)
	var base=h-53.
	var x=(w-wide)*.5
	bevel(Rect2(x,base-26.,wide,52.),alpha(BLACK,.83 if not dark else .994),5.)
	x+=21.
	for a in list:x+=clue(a[0],a[1],x,base)
func hud():
	if not host.show_hud:return
	if nav.trail.active:itinerary.miniature(self)
	var dynamic=game_time<9. or recent_move>.0
	if nav.present or s.compass==2 or s.compass==1 and dynamic:compass()
	if place_time>.0 and place_index>=0:announcement()
	if hint_time>.0 and s.prompts:tutorial()
	if s.compass==2:
		var clock=nav.clock(host.sun.hours)
		bevel(Rect2(w-188.,30.,146.,42.),alpha(BLACK,.78))
		icon("clock",w-159.,51.,21.,GOLD)
		label(clock,w-98.,50.,20,PAPER,bold,CENTER)
		if s.date>=0:
			bevel(Rect2(w-188.,76.,146.,35.),alpha(BLACK,.78))
			label(short_date(s.date)+" 1450",w-115.,92.,17,BRIGHT,bold,CENTER,135.)
	if host.player.edge and remains<=.0:
		var text0=tr2("Edge of the reconstruction","Límite de la reconstrucción")
		label(text0,w*.5,h-139.,20,PAPER,medium,CENTER,-1,.96)
	if input.latch:
		var x=w-52.
		label(tr2("Sprint","Carrera"),x,h-49.,18,BRIGHT,bold,RIGHT,-1,.92)

# Time of day, sky and month sit together while Pose remains the last
# control on stable ground. The control identifiers do not depend on layout.
const PHOTO_CONTROLS=[0,1,2,8,3,4,5,6,7]
func photo_key(key,btn):
	if key==KEY_UP or btn==JOY_BUTTON_DPAD_UP:photo_row=posmod(photo_row-1,9 if host.pose_available else 8)
	elif key==KEY_DOWN or btn==JOY_BUTTON_DPAD_DOWN:photo_row=posmod(photo_row+1,9 if host.pose_available else 8)
	elif key==KEY_LEFT or btn==JOY_BUTTON_DPAD_LEFT:host.photo_change(PHOTO_CONTROLS[photo_row],-1)
	elif key==KEY_RIGHT or btn==JOY_BUTTON_DPAD_RIGHT:host.photo_change(PHOTO_CONTROLS[photo_row],1)
	elif key==KEY_G:host.photo_change(4,1)
	elif key==KEY_BRACKETLEFT:host.photo_change(1,-1)
	elif key==KEY_BRACKETRIGHT:host.photo_change(1,1)
	elif key==KEY_T:host.photo_change(2,1)
	queue_redraw()
const WINDS_16=["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"]
func compass_point(index:int)->String:
	var point=WINDS_16[posmod(index,16)]
	return point.replace("W","O") if lang else point
func tenth(value:int,sign_prefix:bool)->String:
	var number="%.1f°"%(value*.1)
	if sign_prefix and value>0:number="+"+number
	return number.replace(".",",") if lang else number
# Measure the optical axis after orbit, tilt and any roll. The bearing
# is clockwise from north and the tilt is relative to a level camera.
func view_angle(direction:Vector3)->Array:
	var angle=atan2(direction.x,-direction.z)
	var heading0=posmod(roundi(rad_to_deg(angle)*10.),3600)
	var tilt=roundi(rad_to_deg(asin(clampf(direction.y,-1.,1.)))*10.)
	if direction.x*direction.x+direction.z*direction.z<.00000001:
		return [.0,"","–",tenth(tilt,true)]
	return [angle,compass_point(roundi(angle*8./PI)),tenth(heading0,false),tenth(tilt,true)]

func camera_scale():
	var data=view_angle(-host.camera.global_basis.z)
	var cx=74.
	var cy=72.
	var span=456.
	bevel(Rect2(38.,38.,span,68.),alpha(BLACK,.975 if dark else .81),5.)
	ring(cx,cy,20.,alpha(GOLD,.7),1.5)
	for i in 8:
		var axis=Vector2.UP.rotated(i*PI/4.)
		var end=Vector2(cx,cy)+axis*20.
		var start=end-(5. if i%2==0 else 2.5)*axis
		line(start.x,start.y,end.x,end.y,alpha(GOLD,.89),1.4)
	if data[1]!="":
		var north=Vector2.UP.rotated(data[0])
		var stem=Vector2(cx,cy)
		var left=stem+north.orthogonal()*4.4
		var right=2.*stem-left
		var tip=stem+north*15.7
		var heel=stem-north*13.6
		polygon([left.x,left.y,right.x,right.y,tip.x,tip.y],GOLD)
		polygon([left.x,left.y,right.x,right.y,heel.x,heel.y],PAPER)
	var x=110.
	label(tr2("Bearing","Rumbo"),x,cy-13.,16,GOLD,medium)
	label(data[1]+"  "+data[2] if data[1]!="" else data[2],x,cy+11.,20,PAPER,bold,LEFT,140.)
	line(x+147.,cy-18.,x+147.,cy+18.,alpha(GOLD,.36),1.)
	label(tr2("Tilt","Inclinación"),x+166.,cy-13.,16,GOLD,medium)
	label(data[3],x+166.,cy+11.,20,PAPER,bold,LEFT,90.)
	var eye0=host.camera.global_position
	var metres=maxf(.0,eye0.y-host.book.cat.height(eye0.x,eye0.z))
	var distance0="%.1f m"%metres
	if lang:distance0=distance0.replace(".",",")
	line(x+256.,cy-18.,x+256.,cy+18.,alpha(GOLD,.36),1.)
	label(tr2("Height","Altura"),x+276.,cy-13.,16,GOLD,medium)
	label(distance0,x+276.,cy+11.,20,PAPER,bold,LEFT,94.)

func moon_control(x,y,wide):
	var live=host.moon_lock
	var moon0=host.sun.moon_direction
	var altitude=rad_to_deg(asin(clampf(moon0.y,-1.,1.)))
	var angle=compass_point(roundi(atan2(moon0.x,-moon0.z)*8./PI))
	var degree=str(roundi(altitude))+"°"
	var text0=tr2("Frame Moon","Enfocar Luna") if not live else tr2("Free camera","Soltar cámara")
	var r=Rect2(x,y,wide,56.)
	bevel(r,alpha(BLACK,.98 if dark else .819))
	if live:border(r,SEA,10.)
	var tint=SEA if live else GOLD
	var key="RS" if input.pad else "L"
	var at=y+28.
	keytag(key,x+23.,at,16,PAPER)
	label(text0,x+74.,at-.65,19,PAPER,bold,LEFT,159.)
	label(angle+"   "+degree,x+wide-26.,at-.5,18,tint,bold,RIGHT,127.)

func lens_name():
	var txt=str(host.camera.fov)
	if lang:txt=txt.replace(".",",")
	return txt+"°"

func photo():
	if not host.photo_hud:return
	var line_color=Color(1.,1.,.89,.4)
	if host.photo_grid==1:
		for i in [1,2]:
			line(w*i/3.,0.,w*i/3.,h,line_color,1.14)
			line(.0,h*i/3.,w,h*i/3.,line_color,1.14)
	elif host.photo_grid==2:
		line(w*.5-22.,h*.5,w*.5+22.,h*.5,line_color)
		line(w*.5,h*.5-22.,w*.5,h*.5+22.,line_color)
		ring(w*.5,h*.5,65.,line_color)
		var letter=h*.5-w/4.78
		if letter>0.:
			box(.0,.0,w,letter,alpha(BLACK,.663))
			box(.0,h-letter,w,letter,alpha(BLACK,.663))
			line(0.,letter,w,letter,line_color)
			line(0.,h-letter,w,h-letter,line_color)
	var room=390.
	var x=w-room-38.
	var y=38.
	var a=.974 if dark else .814
	var label0=tr2("Photo mode","Modo foto")
	var extra=92. if host.pose_available else 46.
	bevel(Rect2(x,y,room,458.+extra),alpha(BLACK,a),6.)
	var side=x+room
	icon("photo",x+39.,y+40.,28.,GOLD)
	heading(label0,x+69.,y+41.,27.,PAPER)
	var mask=tr2("Visible","Visible")
	var missing=tr2("Hidden","Oculto")
	var grid=[tr2("Off","No"),tr2("Thirds","Tercios"),tr2("Cinema","Cine")][host.photo_grid]
	var rows=[
		[tr2("Field of view","Ángulo"),lens_name()],
		[tr2("Time of day","Hora"),nav.clock(host.sun.hours)],
		[tr2("Sky","Cielo"),WINDS[host.photo_weather][lang]],
		[tr2("Roll","Giro"),str(roundi(host.photo_roll))+"°"],
		[tr2("Grid","Cuadrícula"),grid],
		["Puma",mask if host.player.visible else missing],
		[tr2("Crowd","Gente"),mask if host.crowd.visible else tr2("Hidden","Oculta")]]
	if host.pose_available:
		var poses=[tr2("As seen","Actual"),tr2("Standing","De pie"),tr2("Sitting","Sentado"),tr2("Stretching","Estirado"),tr2("Prowling","Al acecho"),tr2("Calling","Llamando")]
		rows.append([tr2("Pose","Postura"),poses[host.photo_pose]])
	if host.photo_date>=0:rows.insert(3,[tr2("Date in 1450","Fecha de 1450"),short_date(host.photo_date)])
	else:rows.insert(3,[tr2("Month","Mes"),SEASONS[host.photo_season][lang]])
	for i in rows.size():
		var hi=photo_row==i
		var cy=y+105.+i*46.
		if hi:
			bevel(Rect2(x+14.,cy-21.,room-28.,42.),GOLD,3.)
			icon("prev",side-199.,cy,16.,INK,2.45)
			icon("next",side-29.,cy,16.,INK,2.45)
		label(rows[i][0],x+28.,cy,19,INK if hi else PAPER,bold if hi else medium,LEFT,144.)
		label(rows[i][1],side-114.,cy,18,INK if hi else GOLD,bold,CENTER,140.)
	var ix=x+24.
	var cy=y+426.+extra
	ix+=clue("D-pad" if input.pad else "↑ ↓ ← →",tr2("Adjust","Ajustar"),ix,cy)
	clue("X" if input.pad else "R",tr2("Reset","Restablecer"),ix,cy)
	camera_scale()
	moon_control(x,y+470.+extra,room)
	fade_v("finder",.0,h-173.,w,173.,Color("09131700"),Color("091317ec"))
	var text0=tr2("Take photo","Tomar foto")
	var at=h-64.
	var r=Rect2(w-305.,at-27.,263.,54.)
	bevel(r,GOLD)
	icon("photo",r.position.x+29.,at,24.,INK)
	label("A" if input.pad else tr2("Space","Espacio"),r.position.x+80.,at-.6,16,INK,bold,CENTER,72.)
	label(text0,r.end.x-21.,at-.65,19,INK,bold,RIGHT,116.)
	var x1=42.
	var actions=[[input.movement_name(true),tr2("Move","Mover")],["LB  RB" if input.pad else (input.key_name(KEY_Q)+"  "+input.key_name(KEY_E)),tr2("Height","Altura")],
		["LT  RT" if input.pad else tr2("Wheel","Rueda"),tr2("Zoom","Zoom")],["Y" if input.pad else "H",tr2("Hide","Ocultar")],
		["B" if input.pad else "Esc",tr2("Return","Volver")]]
	for a0 in actions:x1+=clue(a0[0],a0[1],x1,at,true)
