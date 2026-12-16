extends RefCounted
## Map planner and a small, optional direction card during the walk.
## A preview never touches the live walk until the player chooses a start.
var opened=false
var before={}
var which=0
var leg=0
var track
var fit_pending=false
var selected_route=-1
var selected_leg=-1
var route_frame=Rect2()
var chart_ink=[]
var chart_arrows=[]
var highlight=[]
var last_detail=false
const SEA_FOAM=Color("7af4ee")
const PATH=Color("ffdf8c")
const PATH_EDGE=Color("552f1f")
const WALK=Color("bc3e24")


func shortcut(u):
	var taken=[u.ruler.shortcut(u),u.comparison.shortcut(u),u.file.keys.get("map"),u.file.keys.get("guide"),u.file.keys.get("help")]
	for key in [KEY_L,KEY_N,KEY_K,KEY_G,KEY_Z,KEY_Y,KEY_B]:
		if key not in taken:return key
	return KEY_L

func button(u):
	for code in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER,JOY_BUTTON_RIGHT_STICK,JOY_BUTTON_Y]:
		if code not in [u.file.pads.get("map"),u.file.pads.get("guide"),u.file.pads.get("help")]:return code
	return JOY_BUTTON_LEFT_SHOULDER

func flip_key(u):
	var taken=[shortcut(u),u.ruler.shortcut(u),u.comparison.shortcut(u),u.file.keys.get("map"),u.file.keys.get("guide"),u.file.keys.get("help")]
	for code in [KEY_X,KEY_Z,KEY_B,KEY_G,KEY_N,KEY_K,KEY_Y]:
		if code not in taken:return code
	return KEY_X

func hint(u):
	return u.input.pad_name(button(u)) if u.input.pad else OS.get_keycode_string(shortcut(u))

func reset_pointer(u):
	u.map_drag=false
	u.map_held=false
	u.map_pan=false
	u.map_choice=false
	u.hover=""
	u.pointer_active=false
	u.comparison.swipe=false
	u.selection="trail_start" if opened else "travel"
	u.queue_redraw()

func aligned(u):
	return u.nav.trail.active and which==u.nav.trail.direction and leg==u.nav.trail.section

func open(u):
	var walk=u.nav.trail
	if not walk.load_routes(u.book.positions):
		u.host.notice("The trail could not be read. You can still explore freely.","No se pudo leer la ruta. Aún puedes explorar libremente.")
		return
	if u.ruler.active:u.ruler.stop(u)
	before={"scale":u.scale_map,"centre":u.centre,"note":u.location,"source":u.show_evidence,
		"choice":u.map_choice,"point":u.map_mouse,"pan":u.map_pan,"select":u.selection}
	opened=true
	if walk.active:
		which=walk.direction
		track=walk.record
		choose(u,walk.section)
	else:
		which=0
		track=walk.records[which]
		var place=u.location if u.location>=0 else u.nav.nearest(u.map_mouse if u.map_choice else u.centre)
		choose(u,track.index[place])

func close(u):
	if not opened:return
	opened=false
	track=null
	fit_pending=false
	reset_pointer(u)
	u.scale_map=before.scale
	u.centre=before.centre
	u.location=before.note
	u.show_evidence=before.source
	u.map_choice=before.choice
	u.map_mouse=before.point
	u.map_pan=before.pan
	u.selection=before.select
	before={}

func fit(u):
	if u.paper.size.x<100.:
		fit_pending=true
		return
	fit_pending=false
	var bounds=track.spans[leg]
	var room=(u.paper.size-Vector2(224.,177.)).max(Vector2.ONE*90.)
	var area=bounds.size.max(Vector2.ONE)
	var scale0=clampf(minf(room.x/area.x,room.y/area.y),.20,5.24)
	u.centre=bounds.get_center()
	u.scale_map=scale0
	u.limit_paper()

func choose(u,value:int):
	leg=posmod(value,track.stops.size()-1)
	u.location=track.stops[leg]
	u.show_evidence=false
	fit(u)
	reset_pointer(u)

func turn(u):
	var origin=track.stops[leg]
	which=1-which
	track=u.nav.trail.records[which]
	choose(u,track.index[origin])

func near(u):
	return u.host.main_started and u.book.positions[track.stops[leg]].distance_to(u.nav.scene)<3.2

func begin(u):
	var w=u.nav.trail
	var origin=track.stops[leg]
	var resume=aligned(u)
	if u.message in ["Trail guidance off.","Guía de ruta desactivada."]:
		u.message=""
		u.remains=.0
	var in_place=near(u)
	if not resume:w.start(which,leg)
	close(u)
	if resume:
		if u.host.main_started:u.host.switch("play")
		else:u.host.travel(-1)
	elif in_place:
		w.advance(u.host.player.position,u.nav.seen(w.target()))
		u.host.switch("play")
	else:u.host.travel(origin)

func act(u,id):
	if id=="trail":
		if opened:close(u)
		else:open(u)
		return true
	if not opened:return false
	match id:
		"trail_exit","to_map":close(u)
		"trail_start":begin(u)
		"trail_turn":turn(u)
		"trail_focus":fit(u)
		"trail_stop":
			if u.nav.trail.active:
				u.nav.trail.leave()
				close(u)
				u.host.notice("Trail guidance off.","Guía de ruta desactivada.",2.)
		"trail_prev":choose(u,leg-1)
		"trail_next":choose(u,leg+1)
		"locate":
			choose(u,track.index[u.nav.closest])
		"whole","magnify","reduce","to_guide":return false
		"ruler":
			close(u)
			return false
		_:
			if id.begins_with("mark"):choose(u,track.index[int(id.trim_prefix("mark"))])
	return true

func key(u,code,btn,echo):
	if code==shortcut(u) or btn==button(u):
		if not echo:
			u.host.sound.cue("accept")
			act(u,"trail")
		return true
	if not opened:return false
	if code==flip_key(u) or btn==JOY_BUTTON_X:
		if not echo:
			u.host.sound.cue("wood")
			turn(u)
		return true
	if code==KEY_DELETE or btn==JOY_BUTTON_START:
		if not echo and u.nav.trail.active:
			u.host.sound.cue("back")
			act(u,"trail_stop")
		return true
	if code==KEY_HOME or code==KEY_C or btn==JOY_BUTTON_LEFT_STICK:
		if not echo:act(u,"locate")
		return true
	if code in [KEY_T,KEY_U,KEY_I] or btn==JOY_BUTTON_RIGHT_STICK:return true
	return false

func footer(u,x,y):
	x+=u.clue("D-pad" if u.input.pad else "←  →",u.tr2("Start","Salida"),x,y)
	x+=u.clue("X" if u.input.pad else OS.get_keycode_string(flip_key(u)),u.tr2("Reverse","Invertir"),x,y)
	x+=u.clue("A" if u.input.pad else "Enter",u.tr2("Select","Elegir"),x,y)
	if u.nav.trail.active:x+=u.clue("Start" if u.input.pad else "Del",u.tr2("Stop","Salir"),x,y)
	return x

func draw_panel(u,x,edge,top,base):
	var walk=u.nav.trail
	var origin=track.stops[leg]
	var next=track.stops[leg+1]
	var selected=aligned(u)
	var midpoint=(x+edge)*.5
	var wide=edge-x
	var fixed_top=top+109.
	var fixed_end=base-130.
	var card_h=clampf((fixed_end-fixed_top)-146.,132.,247.)
	u.icon("flag",x+12.,top+20.,26.,u.GOLD)
	u.caps(u.tr2("Puma’s trail","Ruta del puma"),x+37.,top+20.,15,u.GOLD,u.LEFT,wide-196.)
	var step="%d / %d"%[leg+1,track.stops.size()-1]
	var count=("%s  "%u.tr2("Reverse","Inversa") if which else "")+step
	u.label(count,edge,top+20.,16,u.LIGHT,u.medium,u.RIGHT,166.)
	u.tool("trail_prev","prev",x+21.,top+72.)
	u.tool("trail_next","next",edge-21.,top+72.)
	u.label(u.tr2("From ","Desde ")+u.nav.title(origin,u.lang),midpoint,top+72.,22 if not u.large else 24,SEA_FOAM,u.bold,u.CENTER,wide-102.)
	var r=Rect2(x,fixed_top,wide,card_h)
	u.cover(u.book.plate(next),r,Vector2(.5,u.FRAME_Y.get(u.book.notes[next].id,.476)))
	u.shade_plate(r,minf(card_h,128.),wide)
	u.outline(r,u.alpha(u.GOLD,.54))
	u.border(r,u.GOLD,14.)
	var tag=u.tr2("Next stop","Siguiente parada")
	var tw=u.width(tag,16,u.bold)+32.
	u.bevel(Rect2(x+13.,fixed_top+13.,tw,33.),u.alpha(u.BLACK,.86))
	u.label(tag,x+29.,fixed_top+29.,16,PATH,u.bold)
	u.heading(u.nav.title(next,u.lang),x+22.,r.end.y-34.,32,u.PAPER,u.LEFT,wide-44.)
	var y=r.end.y+28.
	var delta=track.height[track.gates[leg+1]]-track.height[track.gates[leg]]
	u.icon("ruler",x+11.,y,21.,u.GOLD)
	u.label(u.nav.measure(track.length_of(leg),u.lang==1),x+32.,y,20,u.PAPER,u.bold,u.LEFT,104.)
	u.label(u.tr2("Height change","Desnivel"),edge-118.,y,17,u.LIGHT,u.medium,u.RIGHT,155.)
	u.label(u.ruler.num(delta,u.lang==1,true),edge,y,19,u.SEA,u.bold,u.RIGHT,106.)
	var text0=u.tr2("Follow the line on the small map. You can leave the %s loop at any time.","Sigue la línea del mapa pequeño. Puedes dejar el circuito de %s cuando quieras.")%u.nav.measure(track.total,u.lang==1)
	if selected:
		text0=u.tr2("%d of 104 sections complete. Resume the circuit where you left off.","%d de 104 tramos completos. Continúa desde donde te quedaste.")%walk.completed
	if track.jump_section==leg:
		text0=u.tr2("Sprint and jump at the diamond to cross the stream. Approach it in a straight line.","Corre y salta en el rombo para cruzar el arroyo. Toma impulso en línea recta.")
	elif mini(origin,next)==24 and maxi(origin,next)==92:
		text0=u.tr2("Take the stone stairs between the terraces and the bridge over the Tullumayu.","Usa las gradas de piedra entre los andenes y el puente sobre el Tullumayu.")
	elif walk.active and not selected:
		text0=u.tr2("Restarting changes the trail’s starting point. Your visits and pins stay saved.","Al reiniciar cambias la salida de la ruta. Se conservan las visitas y las marcas.")
	var sz=19 if u.large else 18
	u.paragraph(text0,x+1.,y+44.,wide-5.,sz,u.LIGHT,25.,3)
	var actions=base-113.
	u.bar("trail_turn",u.tr2("Reverse","Invertir"),Rect2(x,actions,wide*.5-5.,47.),"back")
	if walk.active:
		u.bar("trail_stop",u.tr2("End trail","Dejar la ruta"),Rect2(midpoint+5.,actions,wide*.5-5.,47.),"close")
	else:u.bar("trail_exit",u.tr2("Map","Mapa"),Rect2(midpoint+5.,actions,wide*.5-5.,47.),"map")
	var action=u.tr2("Travel and start","Viajar e iniciar")
	if near(u):action=u.tr2("Start here","Empezar aquí")
	if walk.active:
		if selected:action=u.tr2("Resume trail","Seguir la ruta")
		elif near(u):action=u.tr2("Restart here","Reiniciar aquí")
		else:action=u.tr2("Travel and restart","Viajar y reiniciar")
	u.bar("trail_start",action,Rect2(x,base-55.,wide,55.),"paw",true)

func draw_paths(u,pieces,color0,width0):
	for stroke in pieces:
		if stroke.size()>1:u.draw_polyline(stroke,color0,width0,true)

func crop(u,points:PackedVector2Array,bounds:Rect2,minimum:=.14):
	var runs=[]
	var line=PackedVector2Array()
	for i in range(1,points.size()):
		var p=points[i-1]
		var q=points[i]
		if not bounds.has_point(p) or not bounds.has_point(q):
			var clipped=u.ruler.segment(p,q,bounds)
			if clipped.is_empty():continue
			p=clipped[0]
			q=clipped[1]
		if line.is_empty() or line[-1].distance_squared_to(p)>.6:
			if line.size()>1:runs.append(line)
			line=PackedVector2Array([p])
		if line[-1].distance_squared_to(q)>minimum*minimum:line.append(q)
	if line.size()>1:runs.append(line)
	return runs

func arrow(u,pos:Vector2,tangent:Vector2,d:float,edge:Color,ink:Color):
	var normal=tangent.orthogonal()
	var a=pos-tangent*d*.54
	var delta=normal*d*.8
	var points=PackedVector2Array([a+delta,pos+tangent*d*.37,a-delta])
	u.draw_polyline(points,edge,d*.75,true)
	u.draw_polyline(points,ink,d*.417,true)

func chart(u,clip:Rect2):
	if u.ruler.active:return
	var enabled=u.nav.trail.active
	if not opened and not enabled:return
	var route=track if opened else u.nav.trail.record
	var k=leg if opened else u.nav.trail.section
	var i=which if opened else u.nav.trail.direction
	var bounds=clip.grow(-5.)
	if not bounds.has_area():return
	var key=Rect2(u.point_on_page(Vector2.ZERO),Vector2.ONE*u.scale_map)
	if selected_route!=i or selected_leg!=k or route_frame!=key or last_detail!=opened or chart_size!=bounds:
		selected_route=i
		selected_leg=k
		route_frame=key
		chart_size=bounds
		last_detail=opened
		chart_ink.clear()
		highlight.clear()
		chart_arrows.clear()
		var region=Rect2(u.on_land(bounds.position),bounds.size/u.scale_map)
		for j in route.spans.size():
			if j!=k and not opened:continue
			if not region.intersects(route.spans[j].grow(1.)):continue
			var path0=route.at.slice(route.gates[j],route.gates[j+1]+1)
			var matrix=Transform2D(0.,Vector2.ONE*u.scale_map,.0,key.position)
			var screen=matrix*path0
			if j!=k:
				chart_ink.append_array(crop(u,screen,bounds,.71))
				continue
			highlight=crop(u,screen,bounds)
			var start=route.distance[route.gates[k]]
			var length0=route.length_of(k)
			var spacing=clampf(85./u.scale_map,4.,999.)
			var d=minf(spacing*.65,length0*.5)
			while d<length0:
				var point=route.sample(k,start+d)
				var at=u.point_on_page(point)
				var tangent=route.sample(k,start+d+1.)-route.sample(k,start+d-1.)
				if tangent.length_squared()>.001 and bounds.grow(-16.).has_point(at):
					chart_arrows.append([at,tangent.normalized()])
				d+=spacing
	if opened:
		draw_paths(u,chart_ink,u.alpha(u.BLACK,.70),3.9)
		draw_paths(u,chart_ink,u.alpha(u.SEA,.94),1.84)
	draw_paths(u,highlight,u.alpha(u.INK,.9),8.2)
	draw_paths(u,highlight,PATH,5.65)
	draw_paths(u,highlight,WALK,3.4)
	for row in chart_arrows:arrow(u,row[0],row[1],7.3,PATH_EDGE,u.WHITE)
	if k==route.jump_section:
		var takeoff=u.point_on_page(route.at[route.jump])
		if bounds.grow(-12.).has_point(takeoff):diamond(u,takeoff,10.)
	if opened:
		var destination=u.point_on_page(u.book.positions[route.stops[k+1]])
		if bounds.grow(-19.).has_point(destination):
			u.circle(destination.x,destination.y,21.,u.INK)
			u.circle(destination.x,destination.y,19.,PATH)
			u.circle(destination.x,destination.y,16.6,WALK)

var chart_size=Rect2()
func diamond(u,at,size):
	u.lozenge(at.x,at.y,size,u.BLACK)
	u.lozenge(at.x,at.y,size*.77,PATH)
	u.lozenge(at.x,at.y,size*.33,WALK)

func nearby_trace(t,a,b,origin,centre,magnify,yaw,leg0):
	# Cumulative distances allow a bounded window even on long ridges.
	var start=t.gates[leg0]
	var end=t.gates[leg0+1]
	var low=clampf(a,t.distance[start],t.distance[end])
	var high=clampf(b,t.distance[start],t.distance[end])
	var points=PackedVector2Array()
	if high-low<.1:return points
	points.append(centre+(t.sample(leg0,low)-origin).rotated(yaw)*magnify)
	var ix=clampi(t.distance.bsearch(low,false),start,end)
	while ix<end and t.distance[ix]<high:
		points.append(centre+(t.at[ix]-origin).rotated(yaw)*magnify)
		ix+=1
	points.append(centre+(t.sample(leg0,high)-origin).rotated(yaw)*magnify)
	return points

func compass_tip(u,at:Vector2,angle:float,s:float,col):
	var forward=Vector2.UP.rotated(angle)
	var right=Vector2.RIGHT.rotated(angle)
	for f in [1.26,.94]:
		var h=forward*s*f
		var k=right*(s*f*.63)
		u.draw_colored_polygon(PackedVector2Array([at+h,at-h*.68+k,at-h*.31,at-h*.68-k]),u.BLACK if f>1. else col)

func in_stream(walk,runner):
	var dt=walk.jump_gap()
	if absf(dt)>=12.:return false
	# A narrow shelf on the upstream side is above the waterline but
	# below the bank. Keep the help visible while the puma stands there.
	if runner.in_water:return true
	return dt< -3.25 and dt> -8. and runner.is_on_floor() and runner.position.y<walk.record.height[walk.record.jump]-.68

func miniature(u):
	var walk=u.nav.trail
	if not walk.active or not u.book.atlas:return
	var t=walk.record
	var k=walk.section
	var yaw=u.host.camera.yaw if not u.s.reduce else .0
	var box_w=256. if not u.large else 283.
	var box_h=234. if not u.large else 257.
	var frame=Rect2(33.,u.h-box_h-33.,box_w,box_h)
	var face=Rect2(frame.position+Vector2(6.,6.),Vector2(box_w-12.,box_h-(82. if not u.large else 90.)))
	var inset=face.grow(-5.)
	var centre=face.get_center()
	var magnify=face.size.y/(45. if u.s.reduce else lerpf(42.,59.,smoothstep(22.,56.,walk.gap)))
	var scene=u.nav.scene
	# Texture UVs are taken from the same reconstruction as the large
	# map. With reduced motion the map stays north up as the cat turns.
	var quad=PackedVector2Array([face.position,Vector2(face.end.x,face.position.y),face.end,Vector2(face.position.x,face.end.y)])
	var uv=PackedVector2Array()
	for p in quad:uv.append((scene+(p-centre).rotated(-yaw)/magnify)/2880.+Vector2(.5,.5))
	u.bevel(frame,u.alpha(u.BLACK,.962 if u.dark else .872),6.)
	u.draw_colored_polygon(quad,Color("c2c2b0"),uv,u.book.atlas)
	u.rectangle(face,Color("06202725"))
	var current=walk.along()
	var before0=crop(u,nearby_trace(t,current-58.,current,scene,centre,magnify,yaw,k),inset)
	var next0=crop(u,nearby_trace(t,current,current+79.,scene,centre,magnify,yaw,k),inset)
	draw_paths(u,before0,u.alpha(u.BLACK,.77),4.)
	draw_paths(u,before0,u.SEA,2.)
	draw_paths(u,next0,u.INK,7.35)
	draw_paths(u,next0,PATH,4.5)
	var back=walk.offset>8.
	var focus=centre+(walk.closest-scene).rotated(yaw)*magnify
	var towards=focus-centre
	if walk.offset>1.6:
		var a=u.ruler.segment(centre,focus,inset.grow(-6.))
		if a.size()==2:
			u.draw_dashed_line(centre,a[1],u.BLACK,4.3,6.)
			u.draw_dashed_line(centre,a[1],SEA_FOAM,2.,6.)
			if back:arrow(u,a[1],towards.normalized(),8.,u.BLACK,u.WHITE)
	if not back:
		var ahead=minf(8.,walk.gap)
		while ahead<=minf(walk.gap-3.,48.):
			var p=t.sample(k,current+ahead)
			var dir=t.sample(k,current+ahead+1.5)-t.sample(k,current+ahead-1.5)
			var at=centre+(p-scene).rotated(yaw)*magnify
			if dir.length_squared()>.0001 and inset.grow(-6.).has_point(at) and at.distance_to(centre)>15.:
				arrow(u,at,dir.normalized().rotated(yaw),6.7,u.INK,u.WHITE)
			ahead+=11.5
	var target=t.at[t.gates[k+1]]
	var endpoint=centre+(target-scene).rotated(yaw)*magnify
	if inset.grow(-8.).has_point(endpoint) and walk.gap<90.:
		u.circle(endpoint.x,endpoint.y,9.5,u.INK)
		u.circle(endpoint.x,endpoint.y,7.4,PATH)
		u.circle(endpoint.x,endpoint.y,4.,WALK)
	var dt=walk.jump_gap()
	if absf(dt)<75.:
		var takeoff=centre+(t.at[t.jump]-scene).rotated(yaw)*magnify
		if inset.grow(-9.).has_point(takeoff):diamond(u,takeoff,9.)
	compass_tip(u,centre,yaw-u.host.camera.yaw,10.75,SEA_FOAM)
	u.outline(face,u.alpha(u.GOLD,.63))
	u.border(face,u.GOLD,9.)
	var north=face.position+Vector2(20.,20.)
	u.circle(north.x,north.y,14.,u.alpha(u.BLACK,.87))
	u.label("N",north.x,north.y,12,u.PAPER,u.bold,u.CENTER)
	var tick=Vector2.UP.rotated(yaw)
	u.draw_colored_polygon(PackedVector2Array([north+tick*15.,north+tick*8.+tick.orthogonal()*3.5,north+tick*8.-tick.orthogonal()*3.5]),u.BRIGHT)
	var y=face.end.y+(22. if not u.large else 25.)
	var x=frame.position.x+17.
	var edge=frame.end.x-17.
	var note=u.tr2("Trail","Ruta")+"   "+str(walk.completed+1)+" / 104"
	var gap=u.nav.measure(walk.gap,u.lang==1)
	var title=u.nav.title(walk.target(),u.lang)
	if back:
		note=u.tr2("Off trail","Fuera de ruta")
		gap=u.nav.measure(walk.offset,u.lang==1)
		title=u.tr2("Return to the line","Vuelve a la línea")
	elif in_stream(walk,u.host.player):
		note=u.tr2("Stream","Arroyo")
		gap=""
		title=u.input.label("jump")+"   "+u.tr2("Jump out","Sal del agua")
	elif dt>=-3.2 and dt<38. and u.host.player.jumped<=.0 and u.host.player.air<.36:
		var ready=dt<=3.8
		note=u.tr2("Stream","Arroyo")
		gap=u.nav.measure(maxf(.0,dt),u.lang==1)
		if ready:
			title=u.input.label("jump")+"   "+u.tr2("Jump","Saltar")
		else:title=u.tr2("Sprint to diamond","Corre al rombo")
		# Give the runner advance notice of the bank. The line fills at
		# the diamond. The key appears slightly earlier at sprint speed.
		var strip=face.end.y+5.
		var span=face.size.x-6.
		var lo=face.position.x+3.
		u.line(lo,strip,lo+span,strip,u.alpha(u.WHITE,.27),3.)
		u.line(lo,strip,lo+span*clampf(1.-dt/38.,.0,1.),strip,SEA_FOAM if ready else PATH,3.)
	u.label(note,x,y,17 if u.large else 15,u.GOLD,u.bold,u.LEFT,edge-x-75.)
	u.label(gap,edge,y,17 if u.large else 15,u.PAPER,u.bold,u.RIGHT,76.)
	u.label(title,x,y+(29. if u.large else 27.),23 if u.large else 21,u.WHITE,u.bold,u.LEFT,edge-x)
