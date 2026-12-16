extends RefCounted
## Ruler in simulation metres. No operation changes a saved location, a pin or
## a discovery. The cross section is the bare ground height field used in play.
const BOUNDS=Vector2(1368.,1368.)
var active=false
var original={}
var fixed=PackedVector2Array()
var cursor=Vector2.ZERO
var aim=Vector2.ZERO
var inspection=-1.
var a=Vector2.ZERO
var b=Vector2.ZERO
var dist=.0
var heading=0
var delta=.0
var floor_height=.0
var ceil_height=.0
var profile=PackedFloat32Array()
var ready=false
var tracking=-1

func shortcut(u):
	for code in [KEY_R,KEY_V,KEY_L,KEY_N]:
		if code not in [u.file.keys.get("guide"),u.file.keys.get("map"),u.file.keys.get("help")]:return code
	return KEY_R

func chart_box(x,area,top,base):
	return Rect2(x+82.,top+313.,area-105.,base-top-512.)

func survey(u,dt):
	if fixed.size()!=2 or profile.is_empty():
		inspection=-1.
		return
	var axis=u.input.stick(false).x
	axis+=int(Input.is_physical_key_pressed(KEY_E))-int(Input.is_physical_key_pressed(KEY_Q))
	if absf(axis)>.006:
		if inspection<.0:inspection=0. if axis>0. else 1.
		inspection=clampf(inspection+axis*dt*.352,.0,1.)
		u.pointer_active=false
		u.hover=""
		return
	if u.pointer_active:
		var graph=chart_box(u.right_margin()-427.,427.,u.top_margin()+134.,u.base_margin()-22.)
		if graph.grow(5.).has_point(u.pointer):
			inspection=clampf((u.pointer.x-graph.position.x)/graph.size.x,.0,1.)
		else:inspection=-1.
		return



func start(u):
	active=true
	original={"centre":u.centre,"zoom":u.scale_map,"pan":u.map_pan,"choice":u.map_choice,"selection":u.selection}
	fixed.clear()
	tracking=-1
	cursor=u.centre
	if u.location>=0 and u.paper.has_point(u.point_on_page(u.book.positions[u.location])):
		cursor=u.book.positions[u.location]
	elif u.map_choice and u.paper.has_point(u.point_on_page(u.map_mouse)):
		cursor=u.map_mouse
	inspection=-1.
	aim=cursor
	u.map_pan=false
	u.selection="place"
	reset_input(u)
	sample(u)

func stop(u):
	if not active:return
	active=false
	u.centre=original.centre
	u.scale_map=original.zoom
	u.map_pan=original.pan
	u.map_choice=original.choice
	u.selection=original.selection
	if u.selection not in ["pin","travel"]:u.selection="travel"
	reset_input(u)
	fixed.clear()
	ready=false
	profile.clear()
	original.clear()

func reset_input(u):
	u.map_drag=false
	u.hover=""
	u.pointer_active=false
	if u.host.visual:Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	u.queue_redraw()

func inside(q:Vector2):
	return absf(q.x)<=BOUNDS.x and absf(q.y)<=BOUNDS.y

func align_to(u,p:Vector2,magnet=true):
	cursor=p.clamp(-BOUNDS,BOUNDS)
	inspection=-1.
	tracking=-1
	aim=cursor
	if magnet:
		var id=u.nav.nearest(cursor)
		var mark:Vector2=u.book.positions[id]
		# The small permanent dots show where the magnet takes effect.
		var reach=minf(14.,9.5/u.scale_map)
		if mark.distance_squared_to(cursor)<=reach*reach:aim=mark

func by_mouse(u,p):
	if not u.paper.has_point(p) or u.hover!="":return false
	var land=u.on_land(p)
	if not inside(land):return false
	align_to(u,land,not Input.is_key_pressed(KEY_SHIFT))
	return true

func step(u,d:int):
	var id=tracking if tracking>=0 else u.nav.nearest(aim)
	id=posmod(id+d,u.book.positions.size())
	if fixed.size()==2:fixed.resize(1)
	align_to(u,u.book.positions[id],false)
	tracking=id
	if not u.paper.grow(-70.).has_point(u.point_on_page(aim)):
		u.centre=aim
		u.limit_paper()
	reset_input(u)
	u.selection="place"
	u.host.sound.cue("wood")

func focus(u,point):
	align_to(u,point,false)
	u.centre=cursor
	u.limit_paper()
	u.selection="place"
	reset_input(u)

func move(u,step_px:Vector2):
	if fixed.size()==2:
		u.centre+=step_px/u.scale_map
		u.limit_paper()
	else:
		align_to(u,cursor+step_px/u.scale_map)
		var pos=u.point_on_page(cursor)
		var rect:Rect2=u.paper.grow(-91.)
		u.centre+=(pos-pos.clamp(rect.position,rect.end))/u.scale_map
		u.limit_paper()
	u.selection="place"
	reset_input(u)

func undo(u):
	if fixed.size()>0:
		var next=fixed[fixed.size()-1]
		fixed.resize(fixed.size()-1)
		if not u.paper.grow(-32.).has_point(u.point_on_page(next)):focus(u,next)
		else:align_to(u,next,false)
	sample(u)
	u.selection="place"
	reset_input(u)

func set_point(u,clicked=false):
	if fixed.size()==2:
		inspection=-1.
		fixed.clear()
		if not clicked:
			if not u.paper.grow(-32.).has_point(u.point_on_page(aim)):align_to(u,u.centre,false)
			u.selection="place"
			sample(u)
			reset_input(u)
			return
	if fixed.is_empty() or fixed[0].distance_squared_to(aim)>.0025:
		fixed.append(aim)
	sample(u)
	u.selection="place"
	u.queue_redraw()

func sample(u):
	var left:Vector2=fixed[0] if fixed.size()>0 else aim
	var right:Vector2=fixed[1] if fixed.size()>1 else aim
	var loaded:bool=u.book.complete and u.book.error=="" and u.book.cat.dem!=null
	if left==a and right==b and loaded==ready:return
	a=left
	b=right
	ready=loaded
	dist=a.distance_to(b)
	heading=posmod(roundi(rad_to_deg(atan2(b.x-a.x,a.y-b.y))),360)
	delta=.0
	profile.clear()
	if not ready or dist<.05:return
	# Sampling at sub-metre intervals for short sections and up to two
	# samples per graph column for long ones. Preserve both exact endpoints.
	var n=clampi(ceili(dist*2.),32,800)
	var z0=u.book.cat.height(a.x,a.y)
	var low=.0
	var high=.0
	profile.resize(n+1)
	for k in n+1:
		var pos=a.lerp(b,float(k)/n) if k<n else b
		var y=u.book.cat.height(pos.x,pos.y)-z0
		profile[k]=y
		low=minf(low,y)
		high=maxf(high,y)
	delta=profile[n]
	var step0=1.
	for v in [1.,2.,5.,10.,20.,25.,50.,100.,200.]:
		step0=v
		if high-low<=v*6.:break
	floor_height=floorf(low/step0)*step0
	ceil_height=ceilf(high/step0)*step0
	while ceil_height-floor_height<4.:
		if ceil_height-high<low-floor_height:ceil_height+=1.
		else:floor_height-=1.

# The endpoints may both lie outside the page after zooming. Clip the line
# analytically, so a crossing remains visible without overdrawing the margins.
static func segment(x:Vector2,y:Vector2,rect:Rect2):
	var start=.0
	var finish=1.
	var d=y-x
	for axis in 2:
		if absf(d[axis])<.00001:
			if x[axis]<rect.position[axis] or x[axis]>rect.end[axis]:return PackedVector2Array()
		else:
			var s=(rect.position[axis]-x[axis])/d[axis]
			var e=(rect.end[axis]-x[axis])/d[axis]
			start=maxf(start,minf(s,e))
			finish=minf(finish,maxf(s,e))
			if finish<start:return PackedVector2Array()
	return PackedVector2Array([x.lerp(y,start),x.lerp(y,finish)])

func num(v:float,es,sign0=false,whole=false):
	if absf(v)<.05:v=.0
	var text0=("%d"%roundi(absf(v)) if whole else "%.1f"%absf(v))
	if es:text0=text0.replace(".",",")
	return ("−" if v<0 else ("+" if sign0 and v>0 else ""))+text0+" m"

func name_at(u,pt:Vector2):
	if pt.is_equal_approx(u.nav.scene) and (u.host.main_started or not u.file.next_at.is_empty()):
		return "Puma"
	var id=u.nav.nearest(pt)
	var gap=pt.distance_to(u.book.positions[id])
	if gap>.02:
		if gap>180.:return u.tr2("Map point","Punto del mapa")
		return u.tr2("Near ","Cerca de ")+u.nav.title(id,u.lang)
	return u.nav.title(id,u.lang)

func draw_linework(u,clip:Rect2):
	sample(u)
	var dots=clip.grow(-6.)
	for pt in u.book.positions:
		var at=u.point_on_page(pt)
		if dots.has_point(at):
			u.circle(at.x,at.y,4.6,u.alpha(u.BLACK,.81))
			u.circle(at.x,at.y,2.3,u.PAPER)
	var home=u.point_on_page(u.nav.scene)
	if (u.host.main_started or not u.file.next_at.is_empty()) and clip.grow(-11.).has_point(home):
		u.lozenge(home.x,home.y,10.,u.INK)
		u.lozenge(home.x,home.y,6.,u.SEA)
	var x=u.point_on_page(a)
	var y=u.point_on_page(b)
	var drawn=dist>.049 and fixed.size()>0
	if drawn:
		var span=segment(x,y,clip.grow(-3.5))
		if span.size()==2 and span[0].distance_squared_to(span[1])>.01:
			u.draw_line(span[0],span[1],u.BLACK,5.,true)
			u.draw_line(span[0],span[1],u.BRIGHT,2.2,true)
			var tangent=x.direction_to(y)
			var across=tangent.orthogonal()
			var interval=10.
			for v in [5.,10.,20.,25.,50.,100.,200.,250.,500.]:
				interval=v*u.scale_map
				if interval>=47.:break
			for i in range(1,ceili(x.distance_to(y)/interval)):
				var tick=x+tangent*interval*i
				if clip.grow(-8.).has_point(tick) and tick.distance_to(y)>18.:
					u.draw_line(tick-across*5.,tick+across*5.,u.BLACK,4.,true)
					u.draw_line(tick-across*4.,tick+across*4.,u.BRIGHT,1.35,true)
	if not fixed.is_empty() and clip.grow(-9.).has_point(x):
		u.circle(x.x,x.y,8.,u.BLACK)
		u.circle(x.x,x.y,4.5,u.GOLD)
	if drawn and clip.grow(-9.).has_point(y):
		u.circle(y.x,y.y,8.,u.BLACK)
		u.circle(y.x,y.y,4.5,u.SEA)
	if fixed.size()<2 and clip.grow(-2.).has_point(y):
		for axis in [Vector2.LEFT,Vector2.RIGHT,Vector2.UP,Vector2.DOWN]:
			var v=y+axis*11.
			var z=y+axis*23.
			if not clip.grow(-3.).has_point(z):continue
			u.draw_line(v,z,u.BLACK,5.,true)
			u.draw_line(v,z,u.WHITE,2.,true)
		if clip.grow(-12.).has_point(y):
			u.ring(y.x,y.y,10.5,u.BLACK,3.4)
			u.ring(y.x,y.y,10.5,u.WHITE,1.36)
	if inspection>=.0 and fixed.size()==2:
		var at=x.lerp(y,inspection)
		if clip.grow(-8.).has_point(at):
			u.circle(at.x,at.y,7.,u.INK)
			u.lozenge(at.x,at.y,5.,u.WHITE)
	if not fixed.is_empty():badge(u,x,y,clip,false)
	if drawn:badge(u,y,x,clip,true)

func badge(u,pos:Vector2,other:Vector2,clip:Rect2,end:bool):
	if not clip.grow(-3.).has_point(pos):return
	var direction=pos-other
	if direction.length()<.01:direction=Vector2.UP
	direction=direction.normalized()
	var rect=clip.grow(-18.)
	var p=(pos+direction*36.).clamp(rect.position,rect.end)
	if p.distance_to(pos)<22.:
		var step0=-1. if end else 1.
		for d in [Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT]:
			var q=pos+d*step0*37.
			if rect.has_point(q) and q.distance_to(other)>25.:
				p=q
				break
	if p.distance_to(pos)<20.:return
	var col=u.SEA if end else u.GOLD
	u.draw_line(pos+pos.direction_to(p)*8.,p,u.INK,2.,true)
	u.circle(p.x,p.y,15.,u.BLACK)
	u.circle(p.x,p.y,12.8,col)
	u.label("B" if end else "A",p.x,p.y-.5,17,u.INK,u.bold,u.CENTER)

func plot(u,rect:Rect2):
	var top=rect.position.y
	var bottom=rect.end.y
	var x=rect.position.x
	var edge=rect.end.x
	var width0=rect.size.x
	var height0=rect.size.y
	var factor=height0/(ceil_height-floor_height)
	var level=top+ceil_height*factor
	for k in 5:
		var tx=lerpf(x,edge,k*.25)
		u.line(tx,top,tx,bottom,u.RULE)
	for k in 3:
		var ty=lerpf(top,bottom,k*.5)
		u.line(x,ty,edge,ty,u.RULE)
	var points=PackedVector2Array()
	var n=profile.size()-1
	var line0=u.SEA
	for i in n+1:points.append(Vector2(x+width0*i/n,level-profile[i]*factor))
	var area=points.duplicate()
	area.append(Vector2(edge,bottom+2.))
	area.append(Vector2(x,bottom+2.))
	u.draw_colored_polygon(area,u.alpha(line0,.125))
	u.line(x,level,edge,level,u.alpha(u.GOLD,.6),1.2)
	u.draw_polyline(points,line0,2.1,true)
	for i in [0,n]:
		var pos=points[i]
		u.circle(pos.x,pos.y,7.,u.BLACK)
		u.circle(pos.x,pos.y,4.6,u.SEA if i else u.GOLD)
	u.label(num(ceil_height,u.lang,true,true),x-14.,top,15,u.LIGHT,u.medium,u.RIGHT,68.)
	u.label(num(floor_height,u.lang,true,true),x-14.,bottom,15,u.LIGHT,u.medium,u.RIGHT,68.)
	if top+18.<level and level<bottom-18.:
		u.label("0 m",x-14.,level,15,u.GOLD,u.medium,u.RIGHT)
	u.label("A",x,bottom+24.,16,u.GOLD,u.bold,u.CENTER)
	u.label("B",edge,bottom+24.,16,u.SEA,u.bold,u.CENTER)
	var text0=u.tr2("Ground relative to A","Terreno con respecto a A")
	if fixed.size()==2 and inspection>=.0:
		var k=mini(n-1,floori(n*inspection))
		var value=lerpf(profile[k],profile[k+1],n*inspection-k)
		var pos=Vector2(x+width0*inspection,level-value*factor)
		u.line(pos.x,top,pos.x,bottom,u.alpha(u.PAPER,.8),1.3)
		u.circle(pos.x,pos.y,6.,u.INK)
		u.lozenge(pos.x,pos.y,4.4,u.WHITE)
		text0=num(dist*inspection,u.lang)+"  ·  "+num(value,u.lang,true)
	u.label(text0,(edge+x)*.5,bottom+24.,16,u.LIGHT,u.medium,u.CENTER,width0-33.)

func draw_panel(u,x,edge,top,base):
	var area=edge-x
	var half=x+area*.53
	var placed=fixed.size()
	var have=placed>0 and dist>=.05
	var file_ready=not profile.is_empty()
	var pt=19 if u.large else 17
	var gold=u.GOLD
	var white=u.PAPER
	var muted=u.LIGHT if u.dark else u.MUTED
	u.icon("ruler",x+17.,top+24.,32.,gold,2.)
	u.heading(u.tr2("Measure","Medir"),x+48.,top+23.,35,white,u.LEFT,area-164.)
	if have:
		var center=Vector2(edge-80.,top+23.)
		u.ring(center.x,center.y,13.,u.alpha(gold,.78),1.4)
		u.lozenge(center.x,center.y-13.,2.5,gold)
		var needle=Vector2.UP.rotated(deg_to_rad(heading))
		var side=needle.orthogonal()*5.3
		u.draw_colored_polygon(PackedVector2Array([center+needle*10.,center-needle*6.+side,center-needle*3.,center-needle*6.-side]),gold)
		u.label("%03d°"%heading,edge,top+22.,21,gold,u.bold,u.RIGHT,64.)
	u.line(x,top+62.,edge,top+62.,u.RULE)
	for i in 2:
		var y=top+97.+44.*i
		var show=placed>=i
		var col=gold if not i else u.SEA
		var dot=x+17.
		if placed>i:u.circle(dot,y,14.,col)
		else:u.ring(dot,y,13.5,col if show else u.GREY,1.6)
		u.label("B" if i else "A",dot,y-.7,17,u.INK if placed>i else (col if show else muted),u.bold,u.CENTER)
		var value=name_at(u,a if not i else b) if show else u.tr2("End point","Punto final")
		u.label(value,x+48.,y-.5,pt+1,white if placed>i else (col if show else muted),u.bold if placed>i else u.medium,u.LEFT,area-53.)
	u.line(x,top+176.,edge,top+176.,u.RULE)
	for i in 2:
		var tx=half if i else x
		var wide=(edge if i else half-18.)-tx
		var name=u.tr2("Height change","Desnivel") if i else u.tr2("Map distance","Distancia en planta")
		var value="—"
		if i and file_ready:value=num(delta,u.lang,true)
		if not i and have:value=num(dist,u.lang)
		u.label(name,tx,top+208.,pt,muted,u.medium,u.LEFT,wide)
		u.label(value,tx,top+250.,35 if u.large else 33,u.SEA if i else gold,u.bold,u.LEFT,wide)
	var chart=Rect2(x,top+292.,area,base-top-447.)
	if file_ready:
		u.bevel(chart,u.alpha(u.BLACK,.44))
		plot(u,chart_box(x,area,top,base))
	else:
		var p=chart.get_center()
		u.bevel(chart,u.alpha(u.GREEN,.45))
		u.border(chart,u.alpha(gold,.7),13.)
		var txt=u.tr2("Choose A on the map. The white dots mark places in the field guide.","Elige A en el mapa. Los puntos blancos señalan lugares de la guía.")
		if placed==1:txt=u.tr2("Move to B to see the ground profile along the line.","Mueve el cursor hasta B para ver el perfil del terreno.")
		if have and not ready:txt=u.tr2("Preparing the terrain…","Preparando el terreno…")
		if u.input.pad:
			if not placed:txt=u.tr2("Move with the left stick. Press A to set the start.","Usa la palanca izquierda. Pulsa A para fijar el inicio.")
			elif not have:txt=u.tr2("Move the left stick to see the ground profile. Press A to set the end.","Mueve la palanca para ver el perfil. Pulsa A para fijar el final.")
		var lineheight=27.
		var count=u.lines(txt,area-55.,pt,u.regular).size()
		u.paragraph(txt,p.x,p.y-.5*lineheight*(count-1),area-55.,pt,u.LIGHT,lineheight,4,u.regular,u.CENTER)
	u.paragraph(u.tr2("Values describe the model. The profile follows the ground under buildings and bridges.","Las medidas son del modelo. El perfil sigue el terreno bajo edificios y puentes."),x,base-124.,area,17 if u.large else 16,muted,24.,3,u.regular)
	var set_text=[u.tr2("Set A","Fijar A"),u.tr2("Set B","Fijar B"),u.tr2("New line","Nueva línea")][placed]
	u.bar("ruler_back",u.tr2("Map","Mapa"),Rect2(x,base-57.,area*.394,55.),"back")
	u.bar("place",set_text,Rect2(x+area*.423,base-57.,area*.577,55.),"restore" if placed==2 else "ruler",true)
