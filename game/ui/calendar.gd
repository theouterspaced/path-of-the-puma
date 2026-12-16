extends "res://ui/sight.gd"
## A Julian reference for the game clock. This is a modern tool for
## exploring the sky, not a model of the Inka calendar or ritual year.
const MOMENTS=[
	[26,19.+40./60.,"Lunar eclipse","Eclipse lunar"],
	[162,12.,"June solstice","Solsticio de junio"],
	[292,12.,"Sun overhead","Sol cenital"],
	[345,12.,"December solstice","Solsticio de diciembre"]]
const ECLIPSE=Color("ee8d69")
var chosen_day:=0
var chosen_hour:=12.
var moment:=-1
var reading_chart:=false
var trigger_cooldown:=.0
var trigger_direction:=0

func begin_calendar(old):
	if old!="controls":
		chosen_day=s.date if s.date>=0 else Almanac.PRESETS[s.season]
		chosen_hour=file.hours
		moment=-1
	reading_chart=false
	trigger_cooldown=.0
	trigger_direction=0
	selection="day_"+str(chosen_day)

func calendar_select(d:int,play_sound:=true):
	chosen_day=posmod(d,Almanac.DAYS)
	moment=-1
	choose("day_"+str(chosen_day),play_sound)
	queue_redraw()

func calendar_move(inc:int):calendar_select(chosen_day+inc)

func calendar_month(inc:int):calendar_select(Almanac.advance_month(chosen_day,inc))

func set_moment(n:int):
	moment=posmod(n,MOMENTS.size())
	chosen_day=MOMENTS[moment][0]
	chosen_hour=MOMENTS[moment][1]
	choose("day_"+str(chosen_day))
	queue_redraw()

func calendar_apply():
	host.choose_date(chosen_day,chosen_hour,moment>=0)
	host.back()

func calendar_hour(step:int):
	chosen_hour=posmod(roundi(chosen_hour*6.)+step,144)/6.
	queue_redraw()

func chart_time(x):
	var r=hotspots.get("chart_time")
	if r==null:return
	chosen_hour=clampi(roundi(144.*(x-r.position.x)/r.size.x),0,143)/6.
	queue_redraw()

func calendar_drag(e):
	if not reading_chart:return false
	if e.button_mask & MOUSE_BUTTON_MASK_LEFT:chart_time(e.position.x)
	else:reading_chart=false
	return true

func calendar_mouse(e):
	if not e.pressed:
		reading_chart=false
		return false
	if e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		var step=1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1
		if hover=="chart_time":calendar_hour(-step)
		else:calendar_month(step)
		return true
	return false

func calendar_click(id):
	if id=="month_before":calendar_month(-1)
	elif id=="month_after":calendar_month(1)
	elif id.begins_with("day_"):
		calendar_select(id.trim_prefix("day_").to_int(),false)
	elif id.begins_with("moment_"):set_moment(id.trim_prefix("moment_").to_int())
	elif id=="apply_date":calendar_apply()
	elif id=="chart_time":
		reading_chart=true
		chart_time(pointer.x)

func calendar_pad(dt:float):
	var dir0=int(input.trigger(true))-int(input.trigger(false))
	if dir0!=trigger_direction:
		trigger_direction=dir0
		trigger_cooldown=.0
	if dir0:
		trigger_cooldown-=dt
		if trigger_cooldown<=.0:
			calendar_hour(dir0)
			trigger_cooldown=.104

func calendar_key(key,btn,echo):
	if key in [KEY_ESCAPE,KEY_BACKSPACE] or btn==JOY_BUTTON_B:
		if not echo:host.back()
	elif key==KEY_UP or btn==JOY_BUTTON_DPAD_UP:calendar_move(-7)
	elif key==KEY_DOWN or btn==JOY_BUTTON_DPAD_DOWN:calendar_move(7)
	elif key==KEY_LEFT or btn==JOY_BUTTON_DPAD_LEFT:calendar_move(-1)
	elif key==KEY_RIGHT or btn==JOY_BUTTON_DPAD_RIGHT:calendar_move(1)
	elif key in [KEY_PAGEUP,KEY_Q] or btn==JOY_BUTTON_LEFT_SHOULDER:calendar_month(-1)
	elif key in [KEY_PAGEDOWN,KEY_E] or btn==JOY_BUTTON_RIGHT_SHOULDER:calendar_month(1)
	elif key==KEY_BRACKETLEFT:calendar_hour(-1)
	elif key==KEY_BRACKETRIGHT:calendar_hour(1)
	elif key==KEY_HOME:calendar_select(0)
	elif key==KEY_END:calendar_select(364)
	elif not echo:
		if key in [KEY_TAB,KEY_C] or btn==JOY_BUTTON_Y:set_moment(moment+1)
		elif key in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE] or btn==JOY_BUTTON_A:calendar_apply()
	return true

func lunar_mark(x:float,y:float,r:float,day:int,c:Color):
	var ybook=book.cat.year
	var lit=ybook.fact(day,5)*.01
	var sign0=-1. if ybook.fact(day,4)<.5 else 1.
	circle(x,y,r,BLACK)
	# A noon phase guide, with a left-lit waxing crescent. The apparent
	# roll of the Moon in the actual sky changes throughout the night.
	if lit>.994:circle(x,y,r,c)
	elif lit>.006:
		var shape=PackedVector2Array()
		for i in 21:
			var a=PI*(i*.05-.5)
			shape.append(Vector2(x+r*sign0*cos(a),y+r*sin(a)))
		for i in range(19,0,-1):
			var a=PI*(i*.05-.5)
			shape.append(Vector2(x+r*sign0*(1.-2.*lit)*cos(a),y+r*sin(a)))
		draw_colored_polygon(shape,c)
	ring(x,y,r,alpha(c,.74),1.1)

func date_grid(x:float,y:float,wide:float,bottom:float):
	var m=Almanac.month(chosen_day)
	var first=Almanac.BEGIN[m]
	var stop=Almanac.BEGIN[m+1]
	var title_y=y+26.
	tool("month_before","prev",x+26.,title_y,GOLD,false,48.)
	tool("month_after","next",x+wide-26.,title_y,GOLD,false,48.)
	heading(MONTHS[m][lang],x+wide*.5,title_y,34,PAPER,CENTER,wide-150.)
	var yy=y+71.
	var cell=Vector2(wide/7.,(bottom-yy-38.)/5.)
	for i in 35:
		var d=(first+i)%365
		var spill=first+i>=stop
		var pos=Vector2(x+cell.x*(i%7),yy+cell.y*floori(i/7.))
		var r=Rect2(pos+Vector2(2.,2.),cell-Vector2(4.,4.))
		var at=r.get_center()
		var id="day_"+str(d)
		hot(id,r,false)
		var active=d==chosen_day
		var over=pointer_active and hover==id
		var c=INK if active else (BRIGHT if over else (MUTED if spill else PAPER))
		if active:
			bevel(r,BRIGHT if dark else GOLD,4.)
			border(r,WHITE,9.)
		elif over:
			bevel(r,GREEN)
			outline(r,GOLD)
		else:
			bevel(r,alpha(BLACK,.82 if dark else (.23 if spill else .57)),3.)
			if not spill:outline(r,alpha(MUTED,.35 if dark else .081))
		var shade=WHITE if active else (alpha(SEA,.44) if spill else SEA)
		lunar_mark(at.x-16.,at.y,10.4 if large else 9.6,d,shade)
		label(str(d-Almanac.BEGIN[Almanac.month(d)]+1),at.x+14.,at.y-.52,22 if large else 20,c,bold if active else medium,CENTER,32.)
		if not spill and d in [26,162,292,345]:
			lozenge(at.x,r.end.y-7.,3.1,INK if active else (ECLIPSE if d==26 else GOLD))
	var note_y=bottom-12.
	lunar_mark(x+15.,note_y,8.8,chosen_day,SEA)
	var percent=roundi(book.cat.year.fact(chosen_day,5))
	var phase0=tr2("Moon at noon","Luna al mediodía")
	label(phase0+"   ·   "+str(percent)+"%",x+35.,note_y,18 if large else 16,LIGHT,medium,LEFT,wide*.64)
	var season0=Almanac.season(chosen_day)
	label(STAGES[season0][lang],x+wide-4.,note_y,18 if large else 16,GOLD,bold,RIGHT,wide*.32)

func crossing_time(fact0:int)->String:
	var hr=book.cat.year.fact(chosen_day,fact0)
	return nav.clock(hr) if hr>=.0 else "—"

func curve_point(r:Rect2,hr:float,orb:int)->Vector2:
	var dir0=book.cat.year.point(chosen_day,hr,orb)
	var a=asin(clampf(dir0.y,-1.,1.))
	return Vector2(r.position.x+r.size.x*hr/24.,r.get_center().y-r.size.y*a/PI)

func draw_curve(r:Rect2,orb:int,c:Color):
	var path0=PackedVector2Array()
	var prev0=curve_point(r,.0,orb)
	for k in range(1,145):
		var p=curve_point(r,k/6.,orb)
		if p.y<=r.get_center().y or prev0.y<=r.get_center().y:
			if path0.is_empty():path0.append(prev0)
			path0.append(p)
		else:
			if path0.size()>1:
				draw_polyline(path0,c,2.75 if dark else 2.32,true)
				path0.clear()
			if not k%2:draw_line(prev0,p,alpha(c,.66),1.73,true)
		prev0=p
	if path0.size()>1:draw_polyline(path0,c,2.75 if dark else 2.32,true)
	var pos=curve_point(r,chosen_hour,orb)
	var eclipsed=orb==1 and chosen_day==26 and book.cat.year.shadow(chosen_day,chosen_hour).z<.1
	circle(pos.x,pos.y,7.,BLACK)
	circle(pos.x,pos.y,4.85,ECLIPSE if eclipsed else c)

func sky_chart(x:float,y:float,wide:float,bottom:float):
	var title_y=y+26.
	heading(short_date(chosen_day,true),x+3.,title_y,30,PAPER,LEFT,wide-225.)
	var face=Rect2(x+wide-148.,y+3.,148.,46.)
	bevel(face,BLACK)
	icon("clock",face.position.x+27.,title_y,24.,GOLD)
	label(nav.clock(chosen_hour),face.position.x+91.,title_y-1.,24,WHITE,bold,CENTER)
	var r=Rect2(x+51.,y+80.,wide-70.,bottom-y-228.)
	hot("chart_time",r,false)
	var mid=r.get_center().y
	rectangle(r,alpha(BLACK,.86))
	var rise=book.cat.year.fact(chosen_day,8)
	var dusk=book.cat.year.fact(chosen_day,9)
	box(r.position.x+rise*r.size.x/24.,r.position.y,(dusk-rise)*r.size.x/24.,r.size.y,alpha(GOLD,.124))
	box(r.position.x,mid,r.size.x,r.size.y*.5,alpha(BLACK,.441))
	for i in 5:
		var v=lerpf(r.position.y,r.end.y,i*.25)
		line(r.position.x,v,r.end.x,v,MUTED if i==2 else RULE,1.)
		if i%2==0:label(["90°","0°","−90°"][i/2],r.position.x-10.,v,16,MUTED,medium,RIGHT,42.)
	for i in 9:
		var a=lerpf(r.position.x,r.end.x,i*.125)
		line(a,r.position.y,a,r.end.y,RULE)
		if i%2==0:label("%02d h"%(3*i),a,r.end.y+18.,15,LIGHT,medium,CENTER)
	if chosen_day==26:
		var xx=r.position.x+r.size.x*19.0553/24.
		box(xx,r.position.y,r.size.x*1.15/24.,r.size.y,alpha(ECLIPSE,.183))
	var xx=r.position.x+r.size.x*chosen_hour/24.
	line(xx,r.position.y-3.,xx,r.end.y+3.,alpha(PAPER,.722),1.7)
	lozenge(xx,r.position.y-3.,4.,BRIGHT)
	draw_curve(r,0,GOLD)
	draw_curve(r,1,SEA)
	var v=bottom-74.
	for i in 2:
		var tint=GOLD if i==0 else SEA
		var cx=x+7.+i*wide*.505
		if i==0:icon("sun",cx+14.,v,26.,GOLD)
		else:lunar_mark(cx+14.,v,11.,chosen_day,SEA)
		label(tr2("Sun","Sol") if not i else tr2("Moon","Luna"),cx+40.,v-.74,20 if large else 18,tint,bold,LEFT,64.)
		for j in 2:
			var a=cx+118.+95.*j
			icon("up" if j==0 else "down",a,v,17.,tint,2.)
			label(crossing_time(8+i*2+j),a+16.,v-.6,19 if large else 18,PAPER,medium,LEFT,69.)
	line(x+wide*.494,v-15.,x+wide*.494,v+15.,RULE)
	var detail=tr2("Times assume a level horizon. The hills can hide either body.","Las horas suponen un horizonte plano. Los cerros pueden tapar los astros.")
	label(detail,x+wide*.5,bottom-12.,17 if large else 16,MUTED,medium,CENTER,wide-6.)

func calendar_page():
	background()
	page_title(tr2("Sky in 1450","El cielo de 1450"),"calendar")
	var x=left_margin()
	var edge=right_margin()
	var wide=edge-x
	var top=top_margin()+134.
	var base=base_margin()
	var y=top+maxf(.0,(base-top-734.)*.49)
	var bottom=minf(base-188.,y+548.)
	var title0=tr2("Julian calendar   ·   Local solar time","Calendario juliano   ·   Hora solar local")
	label(title0,edge-201.,top_margin()+61.,20 if large else 18,LIGHT,medium,RIGHT,wide-815.)
	var split=x+wide*.49
	line(split,y,split,bottom+3.,RULE)
	date_grid(x,y,split-34.-x,bottom)
	sky_chart(split+34.,y,edge-split-34.,bottom)
	var options_y=bottom+40.
	rule(x,options_y-19.,wide,alpha(GOLD,.58))
	var pitch=(wide+14.)*.25
	for i in MOMENTS.size():
		var record=MOMENTS[i]
		var r=Rect2(x+pitch*i,options_y,pitch-14.,59.)
		var p=r.get_center()
		var active=hot("moment_"+str(i),r,false) or i==moment
		var tint=ECLIPSE if i==0 else GOLD
		var c=INK if active else tint
		bevel(r,tint if active else alpha(GREEN,.52 if not dark else .88),4.)
		if not active:outline(r,alpha(tint,.45))
		label(short_date(record[0]),r.position.x+18.,p.y-.6,18 if large else 16,c,bold,LEFT,64.)
		line(r.position.x+88.,p.y-12.,r.position.x+88.,p.y+12.,alpha(c,.45))
		label(record[lang+2],r.position.x+102.,p.y-.6,20 if large else 18,INK if active else PAPER,medium,LEFT,r.size.x-113.)
	var tip=tr2("Your date advances at midnight. The year starts over after 31 December.","La fecha avanza a medianoche. El año se repite después del 31 de diciembre.")
	if chosen_day==26:
		tip=tr2("Totality lasts from about 19:03 to 20:12. Look east-northeast from open ground.","La totalidad dura de las 19:03 a las 20:12 aprox. Mira al este-noreste desde un espacio abierto.")
	elif chosen_day==204:
		tip=tr2("A second lunar eclipse takes place while the Moon is below the horizon in Cusco.","El segundo eclipse lunar ocurre con la Luna bajo el horizonte de Cusco.")
	elif chosen_day in [292,33,34]:
		tip=tr2("At noon the Sun passes almost directly overhead. Look for the shadows of upright posts.","Al mediodía, el Sol pasa casi por el cenit. Fíjate en las sombras de los postes verticales.")
	elif chosen_day in [162,345]:
		var val=book.cat.year.fact(chosen_day,6)
		tip=tr2("At noon the Sun reaches %.1f° above the horizon. Compare the other solstice."%val,("A mediodía el Sol alcanza %.1f° sobre el horizonte"%val).replace(".",",")+". Compáralo con el otro solsticio.")
	var at=options_y+103.
	icon("info",x+15.,at,23.,SEA)
	label(tip,x+41.,at-.74,19 if large else 18,LIGHT,medium,LEFT,wide-322.)
	var outcome=WINDS[1 if moment>=0 else s.weather][lang]
	icon("sun" if moment>=0 or s.weather==1 else "eye",edge-219.,at,22.,GOLD)
	label(outcome,edge-193.,at-.5,19 if large else 18,GOLD,bold,LEFT,190.)
	var f=footer()
	f.x+=clue("LB  RB" if input.pad else "Q  E",tr2("Month","Mes"),f.x,f.y)
	f.x+=clue("D-pad" if input.pad else "← ↑ ↓ →",tr2("Day","Día"),f.x,f.y)
	f.x+=clue("LT  RT" if input.pad else "[   ]",tr2("Time","Hora"),f.x,f.y)
	f.x+=clue("Y" if input.pad else "Tab",tr2("Events","Eventos"),f.x,f.y)
	var txt=tr2("Set date","Aplicar fecha")+"   ·   "+("A" if input.pad else tr2("Enter","Intro"))
	bar("apply_date",txt,Rect2(edge-292.,f.y-24.,292.,48.),"check",true)
