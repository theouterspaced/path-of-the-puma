extends RefCounted
## An optional second print. All geometry below is in the same local
## coordinates as the historical map. No modern data enters the simulation.
const CODES=["historic","compare","today"]
const MAP_FILE="res://data/today.art"
const NAMES_FILE="res://data/today.json"
var state=0
var fraction=.5
var visible=Rect2()
var button=Vector2.ZERO
var texture:Texture2D
var captions=[]
var blocks:Array[Rect2]=[]
var labels:Array[Rect2]=[]
var stamp=0
var swipe=false
var held=false
var ready=false
var loading=false
var disabled=false
var worker=Thread.new()
var start_x=.0
var start_f=.0
var shade=Color("06181cef")
var last_clip=Rect2()
var tooltip=Rect2()
var guide_dots=[]
var line_points=PackedVector2Array()
var dates_x=.0

static func legend(path:String):
	var out=[]
	var file=FileAccess.open(path,FileAccess.READ)
	if file==null or file.get_length()>180000:return out
	var parser=JSON.new()
	if parser.parse(file.get_as_text())!=OK:return out
	var db=parser.data
	if not db is Dictionary or not db.get("labels") is Array or db.labels.size()>1800:return out
	for e in db.labels:
		if not e is Array or e.size()!=6 or not e[0] is String or e[0].is_empty() or e[0].length()>64:continue
		var ok=true
		for j in range(1,6):
			if not (e[j] is float or e[j] is int) or not is_finite(e[j]):ok=false
		if not ok or absf(e[1])>1480. or absf(e[2])>1480. or absf(e[3])>1.571 or e[4]<0. or e[4]>5.24 or e[5] not in [-1.,.0,1.,2.]:continue
		out.append([e[0],Vector2(e[1],e[2]),float(e[3]),float(e[4]),int(e[5])])
	return out

static func decode(path:String,names:String):
	var f=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<32 or f.get_length()>12582912:return []
	var b=f.get_buffer(f.get_length())
	# The supplied sheet is a lossy 4096 x 4096 VP8 image.
	if b.size()<32 or b.decode_u32(4)+8!=b.size() or b.slice(8,16).get_string_from_ascii()!="WEBPVP8 ":return []
	if b.decode_u16(26)!=4096 or b.decode_u16(28)!=4096:return []
	var pic=Image.new()
	if pic.load_webp_from_buffer(b)!=OK or pic.generate_mipmaps()!=OK:return []
	return [pic,legend(names)]

func close():
	if worker.is_started():worker.wait_to_finish()
	loading=false
	texture=null
	captions.clear()

func leave():
	state=0
	fraction=.5
	visible=Rect2()
	swipe=false
	held=false
	ready=false
	tooltip=Rect2()
	blocks.clear()
	labels.clear()
	# Release GPU memory on return to play. A pending decoder may finish
	# in the background. It is polled on every screen and joined at exit.
	texture=null
	captions.clear()

func unavailable(u):
	state=0
	disabled=true
	u.host.notice("The comparison map is unavailable.","El mapa comparativo no está disponible.",2.6)

func switch(u,kind:int):
	u.map_drag=false
	u.map_moved=false
	swipe=false
	if kind and disabled:
		unavailable(u)
		return
	state=kind
	if kind and not texture and not loading:
		stamp=Time.get_ticks_msec()
		loading=worker.start(decode.bind(MAP_FILE,NAMES_FILE),Thread.PRIORITY_LOW)==OK
		if not loading:unavailable(u)
	u.queue_redraw()

func shortcut(u):
	for code in [KEY_V,KEY_L,KEY_N,KEY_K,KEY_G,KEY_Z]:
		if code not in [u.ruler.shortcut(u),u.file.keys.get("map"),u.file.keys.get("guide"),u.file.keys.get("help")]:return code
	return KEY_V

func poll(u):
	if loading and not worker.is_alive():
		var result=worker.wait_to_finish()
		loading=false
		if not result is Array or result.size()!=2:
			if state:unavailable(u)
			else:disabled=true
		elif state:
			texture=ImageTexture.create_from_image(result[0])
			captions=result[1]
			if not texture:unavailable(u)

func update(u,dt):
	var stick=u.input.stick(false)
	if absf(stick.y)<.25:
		ready=true
		held=false
	if absf(stick.y)>.72 and absf(stick.x)<.42 and not held and ready and not swipe:
		held=true
		u.host.sound.cue("accept")
		switch(u,posmod(state+(1 if stick.y<0. else -1),3))
	if state!=1 or swipe or u.ruler.active and u.ruler.fixed.size()==2:return
	var axis=stick.x if absf(stick.x)>absf(stick.y) else .0
	axis+=int(Input.is_physical_key_pressed(KEY_E))-int(Input.is_physical_key_pressed(KEY_Q))
	if absf(axis)>.006:
		fraction=clampf(fraction+axis*dt*.473,.15,.85)
		u.pointer_active=false
		u.hover=""

func tabs(u):
	var end=u.right_margin()-572.
	var top=u.top_margin()+61.
	var hint="RS ↑" if u.input.pad else OS.get_keycode_string(shortcut(u))
	var start=end-255.
	var input_w=maxf(27.,u.width(hint,15,u.bold)+16.)
	u.keytag(hint,start-input_w-12.,top,15,u.LIGHT)
	var words=["1450",u.tr2("Compare","Comparar"),"2026"]
	for k in 3:
		var wide=66. if k!=1 else 123.
		var rect=Rect2(start,top-21.,wide,42.)
		var on=u.hot(CODES[k],rect,false)
		var bg=u.GREEN if state==k else u.alpha(u.BLACK,.43)
		if on:bg=u.alpha(u.PAPER,.16)
		var c=u.SEA if k==2 else u.GOLD
		u.rectangle(rect,bg)
		if k:u.line(start,top-12.,start,top+12.,u.RULE)
		if state==k:u.outline(rect.grow(-.72),u.alpha(c,.67),1.25)
		var tint=u.WHITE if on else (c if state==k else u.LIGHT)
		u.label(words[k],start+.5*wide,top-.5,18 if u.large else 17,tint,u.bold if state==k else u.medium,u.CENTER,wide-13.)
		start+=wide

func dragging_over(id):
	return id in ["divide","grip","drag_dates"]

func in_modern(pos:Vector2)->bool:
	return state>0 and visible.has_point(pos)

func busy(r:Rect2):
	for a in blocks:
		if a.intersects(r):return true
	return false

func occupied(pos:Vector2):
	for r in labels:
		if r.has_point(pos):return true
	return false

# Keep the comparison handle at one height throughout a drag. Reserve
# complete horizontal bands for the endpoints and the stream crossing
# so the handle never jumps under a finger as the two sheets slide.
static func priority(points:PackedVector2Array,clip:Rect2,preferred:float)->float:
	var lo=ceilf(clip.position.y+88.)
	var hi=floorf(clip.end.y-93.)
	if hi<lo:return preferred
	var choices=PackedFloat32Array([clampf(preferred,lo,hi),lo,hi])
	for point in points:
		choices.append(clampf(ceilf(point.y+50.),lo,hi))
		choices.append(clampf(floorf(point.y-50.),lo,hi))
	var result=preferred
	var cost=INF
	for p in choices:
		var score=absf(preferred-p)
		for point in points:
			var approach=absf(p-point.y)
			if approach<49.:score+=1000.+(49.-approach)*10.
		if score<cost:result=p;cost=score
	return result

func trail_points(u,clip:Rect2):
	var points=PackedVector2Array()
	if u.ruler.active or (not u.itinerary.opened and not u.nav.trail.active):return points
	var track=u.itinerary.track if u.itinerary.opened else u.nav.trail.record
	var section=u.itinerary.leg if u.itinerary.opened else u.nav.trail.section
	for k in [track.stops[section],track.stops[section+1]]:
		points.append(u.point_on_page(u.book.positions[k]))
	if section==track.jump_section:points.append(u.point_on_page(track.at[track.jump]))
	var player=u.point_on_page(u.nav.scene)
	if clip.has_point(player):points.append(player)
	return points

func paint(u,clip:Rect2,origin:Vector2,side:float):
	visible=Rect2()
	labels.clear()
	blocks.clear()
	last_clip=clip
	tooltip=Rect2()
	guide_dots.clear()
	line_points.clear()
	if not state or not texture:return
	if u.ruler.active:u.ruler.sample(u)
	var seam=clip.position.x if state==2 else roundf(clip.position.x+clip.size.x*fraction)
	visible=Rect2(seam,clip.position.y,clip.end.x-seam,clip.size.y)
	var src=Rect2((visible.position-origin)*(4096./side),visible.size*(4096./side))
	u.draw_texture_rect_region(texture,visible,src)
	var p=u.paper
	var center=p.get_center()
	blocks.append(Rect2(p.position,Vector2(67.,266. if u.ruler.active else 304.)))
	blocks.append(Rect2(p.end.x-83.,p.position.y,83.,88.))
	blocks.append(Rect2(p.position.x,p.end.y-62.,241.,62.))
	blocks.append(Rect2(p.end.x-341.,p.end.y-62.,341.,62.))
	if u.map_pan:blocks.append(Rect2(center-Vector2(23.,23.),Vector2(46.,46.)))
	var protected_points=trail_points(u,clip)
	for pt in protected_points:blocks.append(Rect2(pt-Vector2(25.,25.),Vector2(50.,50.)))
	if state==1:
		var pick=roundf(clip.position.y+clip.size.y*.276)
		if not protected_points.is_empty():pick=priority(protected_points,clip,pick)
		button=Vector2(seam,pick)
		dates_x=clampf(seam,p.position.x+157.,p.end.x-166.)
		blocks.append(Rect2(button-Vector2(30.,30.),Vector2(60.,60.)))
		blocks.append(Rect2(dates_x-95.,clip.position.y+7.,190.,47.))
		u.hot("divide",Rect2(seam-7.,p.position.y,14.,p.size.y),false)
		u.line(seam,p.position.y,seam,p.end.y,u.alpha(u.BLACK,.8),4.)
		u.line(seam,p.position.y,seam,p.end.y,u.PAPER,2.)
	var focus0=u.location
	if u.pointer_active and u.hover.begins_with("mark"):focus0=int(u.hover.trim_prefix("mark"))
	for pt in [u.nav.scene,u.nav.objective if u.nav.present else u.nav.scene]:
		var at=u.point_on_page(pt)
		blocks.append(Rect2(at-Vector2(23.,23.),Vector2(46.,46.)))
	if not u.ruler.active:
		for v in [u.location,focus0,u.nav.tracked]:
			if v<0:continue
			var at=u.point_on_page(u.book.positions[v])
			blocks.append(Rect2(at-Vector2(22.,22.),Vector2(44.,44.)))
			if v==focus0 and clip.grow(-18.).has_point(at) and (not u.itinerary.opened or u.hover.begins_with("mark")):
				var wide=u.width(place(u,v,at),17,u.bold)+27.
				var x=clampf(at.x,clip.position.x+wide*.5+7.,clip.end.x-wide*.5-7.)
				var y=tag_y(at,clip)
				tooltip=Rect2(x-wide*.5-5.,y-22.,wide+10.,44.)
				blocks.append(tooltip)
	else:
		for pt in u.book.positions:
			var d=u.point_on_page(pt)
			if visible.has_point(d):guide_dots.append(d)
		if u.ruler.fixed.size()>0:
			line_points=u.ruler.segment(u.point_on_page(u.ruler.a),u.point_on_page(u.ruler.b),visible)
		for pt in [u.ruler.a,u.ruler.b,u.ruler.cursor]:
			var at=u.point_on_page(pt)
			blocks.append(Rect2(at-Vector2(24.,24.),Vector2(48.,48.)))
	draw_labels(u)

func tag_y(at:Vector2,clip:Rect2):
	if in_modern(at) and at.y+71.<clip.end.y:return at.y+45.
	return at.y-45. if at.y-71.>clip.position.y else at.y+45.

func location(pos:Vector2,es:bool):
	var lat=13.51631+pos.y/110637.
	var lon=71.97878-pos.x/108251.
	var value="%.5f° S    %.5f° "%[lat,lon]
	return value.replace(".",",")+"O" if es else value+"W"

func place(u,index,at):
	return ("1450  ·  " if in_modern(at) else "")+u.nav.title(index,u.lang)

func fits(u,r:Rect2,bounds:Rect2):
	if not bounds.encloses(r) or busy(r):return false
	if u.ruler.active:
		if line_points.size()==2 and u.ruler.segment(line_points[0],line_points[1],r.grow(6.)).size():return false
		for d in guide_dots:
			if r.grow(5.).has_point(d):return false
	return true

func draw_labels(u):
	var bounds=visible.grow(-6.)
	var already={}
	for c in captions:
		if c[3]>u.scale_map:continue
		var at=u.point_on_page(c[1])
		if not bounds.has_point(at):continue
		var word=c[0]
		if already.has(word) and at.distance_squared_to(already[word])<158400.:continue
		var k=c[4]
		var pt=19 if k==2 else (17 if k==1 else (17 if k<0 else 16))
		if u.large:pt+=1
		var font=u.bold if k!=0 else u.medium
		var wide=u.width(word,pt,font)+12.
		var h0=pt+9.
		var t=c[2]
		var a=absf(cos(t))
		var b=absf(sin(t))
		var size=Vector2(a*wide+b*h0,b*wide+a*h0)
		var rect=Rect2(at-size*.5,size)
		if not fits(u,rect,bounds):
			if k<=0:continue
			var moved=false
			var space=minf(58.,23.*u.scale_map)
			for offset in [Vector2.UP*space*.57,Vector2.DOWN*space*.57,Vector2.UP*space,Vector2.DOWN*space]:
				var next=Rect2(rect.position+offset,rect.size)
				if fits(u,next,bounds):
					at+=offset
					rect=next
					moved=true
					break
			if not moved:continue
		blocks.append(rect.grow(5.))
		labels.append(rect)
		already[word]=at
		var tint=u.BRIGHT if k>0 else (u.WHITE if k<0 else Color("e1f6ef"))
		var textpos=Vector2(roundf(6.-wide*.5),roundf((font.get_ascent(pt)-font.get_descent(pt))*.5))
		u.draw_set_transform(at,t)
		u.draw_string_outline(font,textpos,word,u.LEFT,-1.,pt,6 if k>0 else 5,Color("071921"))
		u.draw_string(font,textpos,word,u.LEFT,-1.,pt,tint)
		u.draw_set_transform(Vector2.ZERO,.0)
		if labels.size()>65:return

func controls(u):
	if not state:return
	var p=u.paper
	var x=p.end.x-14.
	var y=p.end.y-33.
	if not texture:
		if Time.get_ticks_msec()-stamp>155:
			u.bevel(Rect2(x-238.,y-20.,238.,40.),shade,4.)
			u.label(u.tr2("Preparing 2026…","Preparando 2026…"),x-119.,y,16,u.PAPER,u.medium,u.CENTER)
		return
	var modern=u.tr2("Dec 2026   ·   Partial coverage","Dic 2026   ·   Cobertura parcial")
	if u.ruler.active:modern=u.tr2("2026   ·   Profile of 1450","2026   ·   Perfil de 1450")
	elif u.itinerary.opened or u.nav.trail.active:modern=u.tr2("2026   ·   In-game trail only","2026   ·   Ruta solo para el juego")
	var m=u.width(modern,16,u.medium)+31.
	u.bevel(Rect2(x-m,y-20.,m,40.),shade,4.)
	u.label(modern,x-m*.5,y-.3,16,u.LIGHT,u.medium,u.CENTER)
	if state==1:
		var t=dates_x
		var z=p.position.y+37.
		var hint="RS" if u.input.pad else "Q   E"
		var mode=u.ruler.active and u.ruler.fixed.size()==2
		if mode:hint=""
		u.bevel(Rect2(t-86.,z-19.,172.,38.),shade,4.)
		u.label("1450",t-53.,z-.5,17,u.BRIGHT,u.bold,u.CENTER)
		u.label("2026",t+53.,z-.5,17,u.SEA,u.bold,u.CENTER)
		u.label(hint,t,z-.5,14,u.LIGHT,u.medium,u.CENTER,48.)
		if mode or u.input.pad:
			for sign0 in [-1.,1.]:
				u.line(t+sign0*19.,z-4.,t+sign0*23.,z,u.LIGHT,1.66)
				u.line(t+sign0*19.,z+4.,t+sign0*23.,z,u.LIGHT,1.66)
		u.hot("drag_dates",Rect2(t-86.,z-19.,172.,38.),false)
		draw_grip(u)

func draw_grip(u):
	var t=button.x
	var z=button.y
	var active=u.hot("grip",Rect2(t-23.,z-23.,46.,46.),false)
	var lit=active or swipe or u.hover=="divide"
	var bg=u.GOLD if lit else u.INK
	var fg=u.INK if lit else u.PAPER
	u.circle(t,z,22.,shade)
	u.circle(t,z,19.,bg)
	u.ring(t,z,19.,u.PAPER,1.6)
	for k in [-1.,1.]:
		u.line(t+k*6.,z-5.,t+k*11.,z,fg,2.)
		u.line(t+k*6.,z+5.,t+k*11.,z,fg,2.)
	u.line(t,z-8.,t,z+8.,fg,1.6)

func mouse(u,e):
	if e.button_index!=MOUSE_BUTTON_LEFT:
		return e.pressed and e.button_index==MOUSE_BUTTON_RIGHT and dragging_over(u.hover)
	if swipe and not e.pressed:
		swipe=false
		return true
	if e.pressed and state==1 and texture and dragging_over(u.hover):
		swipe=true
		u.map_drag=false
		start_x=u.pointer.x
		start_f=fraction
		return true
	return false

func move_grip(pos):
	if not swipe:return false
	fraction=clampf(start_f+(pos.x-start_x)/maxf(last_clip.size.x,1.),.15,.85)
	return true
