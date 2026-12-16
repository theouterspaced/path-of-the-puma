extends "res://ui/ink.gd"
## The atlas and guide share a location. Coordinates on the paper are measured
## in simulation metres, with zero at the map datum and north at the top.
var itinerary=preload("res://ui/itinerary.gd").new()
var ruler=preload("res://ui/ruler.gd").new()
var comparison=preload("res://ui/compare.gd").new()
var location=0
var section=0
var scale_map=.711
var centre=Vector2.ZERO
var paper=Rect2()
var map_mouse=Vector2.ZERO
var map_last=Vector2.ZERO
var map_drag=false
var map_moved=false
var map_held=false
var map_pan=false
var map_auto=false
var map_lookup=[]
var show_evidence=false
var full_plate=false
var map_choice=false
var pan_delay=.0
var map_autopause=false

func background():
	box(0,0,w,h,BLACK)
	fade_v("skyEdge",0.,0.,w,h,Color("182e31"),Color("09171b"))
	band("folio_left",Vector2.ZERO,Vector2(w*.57,h),true,[Color("15272958"),Color("0714163b"),Color("08151900")],PackedFloat32Array([0.,.5,1.]))
	ribbon(0.,0.,h)
func left_margin():return maxf(68.,x0+63.)
func right_margin():return w-left_margin()+13.
func top_margin():return minf(83.,y0*.61)
func base_margin():return maxf(h-71.-top_margin(),h*.5+323.)
func tabbutton(id,txt,which,x,y,wide,on=false,navtab=false):
	var r=Rect2(x,y-27.,wide,54.)
	var over=hot(id,r,navtab)
	var tint=BRIGHT if over else (GOLD if on else LIGHT)
	if on or over:
		box(x,y-27.,wide,54.,alpha(GOLD,.136 if over else .079))
		line(x,y+27.,x+wide,y+27.,tint,2.)
	if which:icon(which,x+25.,y,22.,tint)
	var mid=x+wide*.5+(13. if which else 0.)
	label(txt,mid,y-.45,19 if not large else 21,tint,bold if on else medium,CENTER,wide-(52. if which else 25.))
func page_title(title0,mark,kind=0):
	var x=left_margin()
	var y=top_margin()+61.
	var edge=right_margin()
	lozenge(x+24.,y,26.,alpha(GOLD,.76),false,1.44)
	icon(mark,x+24.,y,26.,GOLD)
	heading(title0,x+80.,y-1.,42.,PAPER,LEFT,331. if kind==1 and host.mode=="map" else 604.)
	if kind==1:
		tabbutton("to_map",tr2("Map","Mapa"),"map",edge-556.,y,146.,host.mode=="map")
		tabbutton("to_guide",tr2("Field guide","Guía de campo"),"guide",edge-390.,y,215.,host.mode=="guide")
	var label0=tr2("Back","Volver")
	var active=hot("back",Rect2(edge-139.,y-26.,139.,52.),false)
	var col=GOLD if active else LIGHT
	var a=keytag("B" if input.pad else "Esc",edge-128.,y,15,col)
	label(label0,edge-116.+a,y-.7,18 if not large else 20,col,medium)
	line(x,y+49.,edge,y+49.,alpha(GOLD,.34))
	lozenge(x,y+49.,2.8,GOLD)
func footer():
	var x=left_margin()
	var y=base_margin()
	line(x,y,right_margin(),y,RULE)
	return Vector2(x,y+36.)
func enter_folio(view,previous):
	if itinerary.opened:itinerary.close(self)
	if ruler.active:ruler.stop(self)
	full_plate=false
	map_drag=false
	show_evidence=false
	if previous not in ["guide","map","about"]:
		if nav.nearby>=0:location=nav.nearby
		elif nav.tracked>=0:location=nav.tracked
		else:location=nav.closest
	if view=="guide":
		if location<0:location=nav.nearest(centre)
		section=location/8
		selection="site"+str(location)
	else:
		selection="travel"
		centre=book.positions[location] if previous=="guide" else nav.scene
		scale_map=1.49 if previous=="guide" else .836
		map_pan=false
		map_held=false
		map_choice=false

func change_place(index:int,keyboard=true):
	location=posmod(index,book.notes.size())
	section=location/8
	show_evidence=false
	if keyboard and host.mode=="guide":choose("close_plate" if full_plate else "site"+str(location),false)
	if host.mode=="map":
		centre=book.positions[location]
		map_pan=false
		selection="travel"
		map_choice=false
	host.sound.cue("wood")
	queue_redraw()
func change_chapter(d):
	change_place(posmod(section+d,nav.CHAPTERS.size())*8)
func folio_act(id):
	if host.mode=="map" and id in comparison.CODES:
		comparison.switch(self,comparison.CODES.find(id))
		return
	if host.mode=="map" and itinerary.act(self,id):return
	if ruler.active and id not in ["to_map","to_guide","magnify","reduce","locate","whole","place","ruler","ruler_back"]:return
	match id:
		"ruler","ruler_back":
			if ruler.active:ruler.stop(self)
			else:ruler.start(self)
		"place":
			if ruler.active:ruler.set_point(self)
		"to_map":
			if ruler.active:ruler.stop(self)
			elif host.mode!="map":host.open("map",true)
		"to_guide":
			if host.mode!="guide":host.open("guide",true)
		"open_plate":frame_plate(true)
		"image_area","close_plate":host.back()
		"prior_plate":change_place(location-1)
		"next_plate":change_place(location+1)
		"chapter-":change_chapter(-1)
		"chapter+":change_chapter(1)
		"source":show_evidence=not show_evidence
		"refs":host.open("about")
		"travel":
			if location>=0:host.travel(location)
			else:custom_pin()
		"pin":toggle_pin()
		"map_icon":host.open("map",true)
		"magnify":zoom_map(1.4,paper.get_center())
		"reduce":zoom_map(1./1.4,paper.get_center())
		"locate":centre_on_puma()
		"whole":
			scale_map=minf(paper.size.x,paper.size.y)/2880.
			centre=Vector2.ZERO
			map_pan=false
			queue_redraw()
		"unpin":nav.erase()
		_:
			if id.begins_with("site"):change_place(int(id.trim_prefix("site")))
			elif id.begins_with("mark"):
				location=int(id.trim_prefix("mark"))
				map_pan=false
				show_evidence=false
				selection="travel"
				if scale_map<.668:zoom_map(1.92,point_on_page(book.positions[location]))
				elif scale_map<1.24:zoom_map(1.19,point_on_page(book.positions[location]))
func toggle_pin():
	if location>=0:
		if nav.nearby==location and host.main_started:
			host.notice("You are here.","Ya estás aquí.",1.95)
			return
		nav.mark(location)
		if nav.present:
			host.notice("Tracking "+nav.title(location,0),"Siguiendo "+nav.title(location,1),1.76)
		else:host.notice("Pin removed","Marca eliminada",1.56)
	else:custom_pin()
func centre_on_puma():
	if ruler.active:
		scale_map=maxf(1.46,scale_map)
		ruler.focus(self,nav.scene)
		return
	map_pan=false
	map_choice=false
	centre=nav.scene
	location=nav.closest
	selection="travel"
	scale_map=maxf(1.46,scale_map)
func instrument(row,x,y,room):
	var k=int(row.evidence)
	var c=[SEA,GOLD,Color("ecad95"),Color("a7c8e8")][k]
	var wording=nav.EVIDENCE[k][lang]
	var wide=width(wording,16,bold)+58.
	var active=hot("source",Rect2(x-5.,y-16.,wide,32.),false)
	if active or show_evidence:
		bevel(Rect2(x-7.,y-16.,wide,32.),alpha(c,.115),3.)
	lozenge(x+4.,y,4.15,c)
	label(wording,x+20.,y,16,c,bold,LEFT,room-63.)
	icon("info",x+wide-22.,y,18.,c)
# The guide is wider than the original frame. Keep each subject
# (e.g. the basin of a fountain or the base of a stair) in view.
const FRAME_Y={
	"hawkay":.613,"kusi":.654,"kiswar":.671,"suntur":.542,
	"hatun":.749,"aqlla":.591,"qolqa":.642,"sapantiana":.491,
	"toqokachi":.642,"intiway":.624,"intipampa":.62,"drum":.378,
	"court":.687,"garden":.571,"pukamuqu":.573,"saqsay":.754,
	"chuki":.772,"qocha":.596,"silla":.554,"pata":.627,"ledges":.391,
	"qarmenqa":.671,"kunti":.628,"anti":.596,"qolla":.641,"tail":.898,
	"teqsi":.729,"mutu":.623,"reservoir":.68,"cascade":.743,
	"headwater":.612,"michosamaro":.605,"qoripata":.629,
	"cayao":.707,"tincalla":.527,"chaquillchaca":.735,"huacapuncu":.717,
	"yachay":.067,"frame":.203,"herd":.437,"spindle":.036,"loom":.271,
	"batan":.535,"stove":.556,"urpu":.457,
	"threshold":.439,"thatch":.44,"door":.528,"chusi":.512,
	"cuy":.532,"kero":.555,"dish":.564,"pirua":.472
}
func shade_plate(r:Rect2,ht:float,extent:float):
	var start=r.end.y-ht
	var end=r.position.x+minf(r.size.x,extent)
	var bright=Color("04131500")
	var deep=Color("041114f6")
	fade_v("caption_ground",r.position.x,start,end-r.position.x,ht,bright,deep)
	var cutoff=minf(r.end.x,end+maxf(139.,r.size.x*.268))
	if cutoff>end+.01:
		var positions=PackedVector2Array([Vector2(end,start),Vector2(cutoff,start),Vector2(cutoff,r.end.y),Vector2(end,r.end.y)])
		var fade=PackedColorArray([WHITE,Color("ffffff12"),Color("ffffff12"),WHITE])
		var coords=PackedVector2Array([Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.DOWN])
		draw_polygon(positions,fade,coords,gradients.caption_ground)
	if r.end.x>cutoff:
		fade_v("caption_finish",cutoff,start,r.end.x-cutoff,ht,bright,Color("04111411"))
func photo_plate(r,idx,small=false):
	var row=book.notes[idx]
	cover(book.plate(idx),r,Vector2(.5,FRAME_Y.get(row.id,.476)))
	var left=r.position.x
	var right=r.end.x
	var top=r.position.y
	var bottom=r.end.y
	var a=33. if small else 42.
	var offset=22. if small else 31.
	var ht=133. if small else 176.
	var under=width(row.names[lang],a,serif)
	if not small:under=maxf(under,width(row.caption[lang],20,medium))
	shade_plate(r,ht,under+offset+17.)
	outline(r,alpha(GOLD,.506))
	border(r,GOLD,14.)
	if small:
		heading(row.names[lang],left+offset,bottom-35.,a,PAPER,LEFT,r.size.x-offset*2.)
	else:
		heading(row.names[lang],left+offset,bottom-76.,a,PAPER,LEFT,r.size.x-offset*2.)
		label(row.caption[lang],left+offset+2.,bottom-31.,20,WHITE,medium,LEFT,r.size.x-offset*2.,.47)
	var dist0=nav.measure(nav.scene.distance_to(book.positions[idx]),lang==1)
	var at=nav.nearby==idx and host.main_started
	var txt=tr2("Here","Aquí") if at else dist0
	var wide=width(txt,16,bold)+53.
	var tag=Rect2(right-wide-13.,top+13.,wide,34.)
	bevel(tag,alpha(BLACK,.862))
	icon("pin",tag.position.x+19.,top+30.,19.,GOLD)
	label(txt,right-wide+20.,top+29.,16,PAPER,bold)
	if not small:
		var highlight=hot("open_plate",r)
		var expand=Rect2(left+13.,top+13.,94.,38.)
		bevel(expand,alpha(BLACK,.93 if highlight else .787))
		var col=BRIGHT if highlight else PAPER
		keytag("LS" if input.pad else "V",left+19.,top+32.,14,col)
		icon("full",left+84.,top+32.,22.,col,2.)
		if highlight:outline(r,BRIGHT)
func frame_plate(opened:bool):
	full_plate=opened
	choose("close_plate" if opened else "site"+str(location),false)
	queue_redraw()
func plate_view():
	# These are renders of the reconstruction, never historical images.
	# Fit all four sides so details at either edge remain visible.
	background()
	var base=h-112.
	var side=minf((base-20.)*16./9.,w-182.)
	var sz=Vector2(side,side*9./16.)
	var bounds=Rect2(Vector2(w*.5,(base+20.)*.5)-sz*.5,sz)
	var mid=bounds.get_center()
	var row=book.notes[location]
	var pic=book.plate(location)
	if pic:draw_texture_rect(pic,bounds,false)
	outline(bounds,alpha(GOLD,.535))
	border(bounds,GOLD,17.)
	hot("image_area",bounds,false)
	tool("prior_plate","prev",bounds.position.x-46.,mid.y,GOLD,true,52.)
	tool("next_plate","next",bounds.end.x+46.,mid.y,GOLD,true,52.)
	var a=maxf(44.,bounds.position.x-41.)
	var z=w-a
	var line_y=base+14.
	var y=base+61.
	line(a,line_y,z,line_y,RULE)
	var num="%02d  /  %02d"%[location+1,book.notes.size()]
	lozenge(a+9.,y-15.,4.,GOLD)
	caps(num,a+26.,y-15.,16,GOLD)
	clue("D-pad" if input.pad else "←  →",tr2("Place","Lugar"),a,y+17.)
	var width0=z-a-540.
	var left=a+189.
	heading(row.names[lang],left,y-18.,33.,PAPER,LEFT,width0)
	label(row.caption[lang],left+1.,y+20.,19 if not large else 22,LIGHT,medium,LEFT,width0)
	var pinned=nav.tracked==location
	var tag=tr2("Unpin","Quitar") if pinned else tr2("Pin","Marcar")
	bar("pin",tag,Rect2(z-322.,y-25.,148.,50.),"pin",pinned)
	var closebox=Rect2(z-154.,y-25.,154.,50.)
	var focus_close=hot("close_plate",closebox)
	var col=BRIGHT if focus_close else PAPER
	if focus_close:bevel(closebox,alpha(GOLD,.114))
	var d=keytag("B" if input.pad else "Esc",z-140.,y,16,col)
	label(tr2("Back","Volver"),z-126.+d,y,19,col,medium,LEFT,119.-d)
func folio_buttons(x,y,wide):
	var marked=nav.tracked==location and nav.tracked>=0
	var follow=tr2("Unpin","Quitar") if marked else tr2("Pin","Marcar")
	var pinwidth=minf(194.,wide*.396)
	bar("pin",follow,Rect2(x,y,pinwidth,55.),"pin")
	bar("travel",tr2("Travel here","Viajar aquí"),Rect2(x+pinwidth+13.,y,wide-pinwidth-13.,55.),"paw",true)
func evidence(row,x,y,maxw):
	var idx=int(row.evidence)
	var texto=nav.DESCRIPTIONS[idx][lang] if show_evidence else row.body[lang]
	return paragraph(texto,x,y,maxw,22 if large else 20,PAPER if dark else LIGHT,31. if large else 29.,5,regular)
func guide():
	if full_plate:
		plate_view()
		return
	background()
	page_title(tr2("Field guide","Guía de campo"),"guide",1)
	var x=left_margin()
	var edge=right_margin()
	var half=top_margin()
	var base=base_margin()-27.
	var top=half+139.
	var wide=408.
	var split=x+wide+45.
	var area=edge-split
	var mid=x+wide*.5
	var ht=base-top
	tool("chapter-","prev",x+21.,top+34.,GOLD,false)
	tool("chapter+","next",x+wide-21.,top+34.,GOLD,false)
	caps(tr2("Chapter ","Capítulo ")+"%02d  /  %02d"%[section+1,nav.CHAPTERS.size()],mid,top+9.,13,GOLD,CENTER,wide-107.)
	label(nav.CHAPTERS[section][lang],mid,top+46.,24,PAPER,bold,CENTER,wide-108.)
	var start=top+87.
	var rowh=(base-start)/8.
	for j in 8:
		var idx=section*8+j
		var row=book.notes[idx]
		var cy=start+rowh*(j+.5)
		var r=Rect2(x,cy-rowh*.5+2.,wide,rowh-4.)
		var on=hot("site"+str(idx),r)
		var reading=idx==location
		var c=INK if reading else (GOLD if on else PAPER)
		if reading:
			bevel(r,GOLD,4.)
			if on:
				lozenge(x-10.,cy,3.9,BRIGHT)
				line(x+5.,r.position.y+2.,r.end.x-5.,r.position.y+2.,alpha(PAPER,.56))
		elif on:bevel(r,GREEN,4.)
		else:line(x+4.,cy+rowh*.5,x+wide-4.,cy+rowh*.5,alpha(GREY,.38))
		icon(row.kind,x+28.,cy,25.,INK if reading else GOLD)
		label(row.names[lang],x+57.,cy-.63,21 if not large else 23,c,bold if reading else medium,LEFT,wide-116.)
		if nav.tracked==idx:icon("pin",x+wide-26.,cy,22.,INK if reading else BRIGHT)
		elif nav.seen(idx):icon("check",x+wide-26.,cy,20.,INK if reading else SEA,2.3)
		else:lozenge(x+wide-25.,cy,3.8,alpha(INK,.67) if reading else GREY,false)
	var row=book.notes[location]
	var ph=ht-262. if not large else ht-275.
	photo_plate(Rect2(split,top,area,ph),location)
	instrument(row,split+4.,top+ph+33.,area)
	var ref=(("Start   " if input.pad else "U   ") if show_evidence else "")+tr2("Sources   ","Fuentes   ")+row.refs
	var active=hot("refs",Rect2(edge-363.,top+ph+14.,363.,38.),false)
	label(ref,edge,top+ph+33.,16,GOLD if active else MUTED,medium,RIGHT,area*.58)
	evidence(row,split+2.,top+ph+76.,area-12.)
	folio_buttons(split+area*.355,base-57.,area*.645)
	var got=nav.total
	label(tr2("%d of %d places visited","%d de %d lugares visitados")%[got,book.notes.size()],split+1.,base-42.,17,LIGHT,medium,LEFT,area*.341)
	line(split+2.,base-17.,split+area*.296,base-17.,GREY,2.)
	if got:line(split+2.,base-17.,lerpf(split+2.,split+area*.296,float(got)/book.notes.size()),base-17.,GOLD,2.)
	var f=footer()
	var a=f.x
	a+=clue("LB  RB" if input.pad else "Q  E",tr2("Chapter","Capítulo"),a,f.y)
	a+=clue("D-pad" if input.pad else "↑  ↓",tr2("Place","Lugar"),a,f.y)
	a+=clue("X" if input.pad else "T",tr2("Pin","Marcar"),a,f.y)
	a+=clue("RS" if input.pad else "I",tr2("Evidence","Evidencia"),a,f.y)
	a+=clue(input.label("map"),tr2("Map","Mapa"),a,f.y)
	var num="%02d  /  %02d"%[location+1,book.notes.size()]
	caps(num,edge,f.y,16,GOLD,RIGHT)

func point_on_page(world:Vector2):
	return paper.get_center()+(world-centre)*scale_map
func on_land(at:Vector2):
	return centre+(at-paper.get_center())/scale_map
func limit_paper():
	var least=minf(paper.size.x,paper.size.y)/2880.
	scale_map=clampf(scale_map,least,5.24)
	var edges=Vector2.ONE*1440.-paper.size/(2.*scale_map)
	edges=edges.max(Vector2.ZERO)
	centre=centre.clamp(-edges,edges)
func zoom_map(factor,at):
	if ruler.active and ruler.fixed.size()<2 and at==paper.get_center() and paper.has_point(point_on_page(ruler.cursor)):
		at=point_on_page(ruler.cursor)
	var world=on_land(at)
	var value=scale_map*factor
	scale_map=value
	limit_paper()
	centre+=world-on_land(at)
	limit_paper()
	queue_redraw()
func nearest_on_paper(at):
	var found=-1
	var dist0=31.
	for i in book.positions.size():
		var d=point_on_page(book.positions[i]).distance_to(at)
		if d<dist0:
			found=i
			dist0=d
	return found
func custom_pin():
	var value=centre if not map_choice else map_mouse
	if nav.present and nav.tracked<0 and value.distance_to(nav.objective)<12.:
		nav.erase()
	else:
		nav.point(value)
		host.notice("Pin set. Follow the gold mark.","Marca colocada. Sigue el indicador dorado.",1.87)
func map_input(dt):
	if paper.size.x<1.:return
	comparison.update(self,dt)
	if comparison.swipe:return
	if ruler.active:ruler.survey(self,dt)
	var motion=input.pan()
	if input.trigger(false):zoom_map(exp(-dt*1.41),paper.get_center())
	if input.trigger(true):zoom_map(exp(dt*1.41),paper.get_center())
	if motion.length_squared()>.0036:
		if ruler.active:
			var speed=398. if not Input.is_key_pressed(KEY_SHIFT) else 92.
			ruler.move(self,motion.limit_length()*dt*speed)
			return
		browse_map(centre+motion.limit_length()*dt*546./scale_map)
		pointer_active=false
		hover=""
		map_pan=true
func browse_map(focus):
	centre=focus
	limit_paper()
	if itinerary.opened:return
	var id=nearest_on_paper(paper.get_center())
	if location!=id:show_evidence=false
	location=id
	map_mouse=centre
	map_choice=location<0
	selection="travel"
func map_page():
	background()
	page_title(tr2("Map of Cusco","Mapa del Cusco"),"map",1)
	comparison.tabs(self)
	var x=left_margin()
	var edge=right_margin()
	var start=top_margin()+134.
	var base=base_margin()-22.
	var split=edge-427.
	paper=Rect2(x,start,split-x-34.,base-start)
	if itinerary.opened and itinerary.fit_pending:itinerary.fit(self)
	limit_paper()
	draw_map_surface()
	if ruler.active:ruler.draw_panel(self,split,edge,start,base)
	elif itinerary.opened:itinerary.draw_panel(self,split,edge,start,base)
	else:map_notes(split,edge,start,base)
	var f=footer()
	var a=f.x
	a+=clue(input.movement_name(true),tr2("Move","Mover") if ruler.active else tr2("Pan","Mover"),a,f.y)
	a+=clue("LT  RT" if input.pad else "−  +","Zoom",a,f.y)
	a+=clue("LS ↓" if input.pad else "C","Puma" if ruler.active else tr2("Centre","Centrar"),a,f.y)
	if itinerary.opened:a=itinerary.footer(self,a,f.y)
	elif ruler.active:
		a+=clue("D-pad" if input.pad else "←  →",tr2("Places","Lugares"),a,f.y)
		a+=clue("X" if input.pad else "T",tr2("Undo","Deshacer"),a,f.y)
		if ruler.fixed.size()==2:
			a+=clue("RS" if input.pad else "Q  E",tr2("Profile","Perfil"),a,f.y)
		else:a+=clue("A" if input.pad else "Enter",tr2("Select","Elegir"),a,f.y)
	else:
		a+=clue("X" if input.pad else "T",tr2("Pin","Marcar"),a,f.y)
		a+=clue("Start" if input.pad else OS.get_keycode_string(ruler.shortcut(self)),tr2("Measure","Medir"),a,f.y)
		a+=clue(itinerary.hint(self),tr2("Trail","Ruta"),a,f.y,nav.trail.active)
		a+=clue(input.label("guide"),tr2("Field guide","Guía"),a,f.y)
	label("© OpenStreetMap contributors  ·  SRTM",edge,f.y,14,MUTED,medium,RIGHT,edge-a-6.)
func map_notes(x,edge,top,base):
	var area=edge-x
	if location<0:
		var pos=map_mouse if map_choice else centre
		var dist=pos.distance_to(nav.scene)
		var setpoint=nav.present and nav.tracked<0 and pos.distance_to(nav.objective)<12.
		var q=nav.nearest(pos)
		var title0=tr2("My pin","Mi marca") if setpoint else tr2("Map point","Punto del mapa")
		var y=(top+base)*.5
		lozenge(x+area*.5,y-168.,43.,alpha(GOLD,.43),false)
		icon("pin",x+area*.5,y-166.,43.,GOLD)
		heading(title0,x+area*.5,y-83.,34,PAPER,CENTER,area-12.)
		var txt=tr2("Near ","Cerca de ")+nav.title(q,lang)
		label(txt,x+area*.5,y-32.,21,LIGHT,medium,CENTER,area-10.)
		caps(nav.measure(dist,lang==1),x+area*.5,y+14.,16,GOLD,CENTER)
		if comparison.state:
			label(comparison.location(pos,lang==1),x+area*.5,y+52.,17 if not large else 18,SEA,medium,CENTER,area-16.)
		paragraph(tr2("Travel is available at places in the guide. Set a pin to find your own way here.","Puedes viajar a los lugares de la guía. Pon una marca para llegar aquí por tu cuenta."),x+area*.5,y+(106. if comparison.state else 81.),area-24.,19,MUTED,28.,4,regular,CENTER)
		bar("travel",tr2("Remove pin","Quitar marca") if setpoint else tr2("Pin this point","Marcar este punto"),Rect2(x,base-57.,area,55.),"pin",true)
		return
	var row=book.notes[location]
	var ph=clampf((base-top)*.405,219.,279.)
	photo_plate(Rect2(x,top,area,ph),location,true)
	var below=top+ph
	instrument(row,x+4.,below+30.,area)
	if nav.seen(location):
		icon("check",edge-25.,below+30.,23.,SEA,2.2)
	label(row.caption[lang],x+1.,below+74.,22 if not large else 23,PAPER,bold,LEFT,area-9.)
	var txt=nav.DESCRIPTIONS[int(row.evidence)][lang] if show_evidence else row.body[lang]
	var rows=7
	var size0=20 if large else 18
	var space=base-64.-(below+100.)
	var step=minf(27.,space/rows)
	paragraph(txt,x+1.,below+115.,area-7.,size0,LIGHT,step,rows)
	folio_buttons(x,base-57.,area)
func draw_map_surface():
	rectangle(paper,BLACK)
	var origin=point_on_page(Vector2(-1440.,-1440.))
	var side=2880.*scale_map
	var frame=Rect2(origin,Vector2(side,side))
	var clip=frame.intersection(paper)
	if book.has_map() and book.atlas:
		var src=Rect2((clip.position-origin)*(4096./side),clip.size*(4096./side))
		draw_texture_rect_region(book.atlas,clip,src)
		comparison.paint(self,clip,origin,side)
		if ruler.active:ruler.draw_linework(self,clip)
		else:
			itinerary.chart(self,clip)
			draw_markers(clip)
	else:
		caps(tr2("Drawing the map","Dibujando el mapa"),paper.get_center().x,paper.get_center().y)
	outline(paper,alpha(GOLD,.55))
	border(paper,GOLD,18.)
	var x=paper.position.x+37.
	var yt=paper.position.y+48.
	var last=paper.end.y-33.
	tool("magnify","more",x,yt-11.,PAPER,false,39.)
	tool("reduce","less",x,yt+31.,PAPER,false,39.)
	tool("locate","origin",x,yt+86.,PAPER,false,39.)
	tool("whole","full",x,yt+129.,PAPER,false,39.)
	tool("ruler","ruler",x,yt+184.,BRIGHT if ruler.active else PAPER,false,39.)
	if not ruler.active:tool("trail","flag",x,yt+227.,BRIGHT if itinerary.opened or nav.trail.active else PAPER,false,39.)
	var length0=100.
	for test0 in [500.,250.,200.,100.,50.,25.,10.,5.]:
		length0=test0
		if length0*scale_map<=124.:break
	var m=length0*scale_map
	x-=8.
	bevel(Rect2(x-13,last-21,m+101.,41.),alpha(BLACK,.81),3.)
	line(x,last,x+m,last,PAPER,2.)
	for k in 3:
		var at=x+k*m*.5
		line(at,last-5.,at,last+5.,PAPER,2.)
	label(str(int(length0))+" m",x+m+13.,last-.7,15,PAPER,bold)
	var cx=paper.end.x-42.
	var cy=paper.position.y+47.
	circle(cx,cy,27.,alpha(BLACK,.83))
	ring(cx,cy,23.5,alpha(GOLD,.73),1.2)
	label("N",cx,cy-9.,14,PAPER,bold,CENTER)
	polygon([cx,cy-1,cx+7,cy+13,cx,cy+9,cx-7,cy+13],GOLD)
	if map_pan and not ruler.active:
		var at=paper.get_center()
		ring(at.x,at.y,11.,INK,3.6)
		ring(at.x,at.y,11.,WHITE,1.51)
		for d in [Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT]:
			draw_line(at+d*15.,at+d*21.,INK,3.5)
			draw_line(at+d*15.,at+d*21.,WHITE,1.5)
	if book.has_map() and book.atlas:comparison.controls(self)
func draw_markers(clip):
	var display=clip.grow(-18.)
	var stack=[]
	var wide=scale_map>=.519
	var final=[]
	var highlights=[location,nav.tracked]
	if itinerary.opened:highlights.append(itinerary.track.stops[itinerary.leg+1])
	for which in [[0,19,25,26,33,40,42,45,46,47],range(book.notes.size())]:
		for i in which:
			if i in highlights or i in final:continue
			final.append(i)
	var above=-1
	if hover.begins_with("mark") and pointer_active:above=int(hover.trim_prefix("mark"))
	if above>=0 and above not in highlights:
		final.erase(above)
		final.append(above)
	for i in highlights:
		if i>=0 and i not in final:final.append(i)
	var hero=point_on_page(nav.scene)
	for index in final:
		var pos=point_on_page(book.positions[index])
		if not display.has_point(pos):continue
		var focus=index in highlights or index==above
		var overlap=false
		if not focus:
			for other in stack:
				if other.distance_squared_to(pos)<(29.*29. if wide else 20.*20.):
					overlap=true
					break
			if pos.distance_to(hero)<16.:overlap=true
		var small=overlap or not wide and not focus
		var rad=16.2 if focus else (6.1 if small else 12.1)
		if not overlap:stack.append(pos)
		var r=Rect2(pos-Vector2.ONE*(rad+1.),Vector2.ONE*(rad*2.+2.))
		var active=hot("mark"+str(index),r,false)
		var color=BRIGHT if focus else (SEA if nav.seen(index) else PAPER)
		var route_start=itinerary.opened and index==location
		var route_end=itinerary.opened and index==itinerary.track.stops[itinerary.leg+1]
		if not focus and comparison.in_modern(pos):
			if not comparison.occupied(pos):
				circle(pos.x,pos.y,5.8,alpha(BLACK,.79))
				lozenge(pos.x,pos.y,3.8,color)
			continue
		if focus:
			circle(pos.x,pos.y,rad+3.,alpha(BLACK,.8))
			ring(pos.x,pos.y,rad+2.6,itinerary.SEA_FOAM if route_start else BRIGHT,1.5)
		circle(pos.x,pos.y,rad+1.,alpha(BLACK,.92))
		circle(pos.x,pos.y,rad,itinerary.SEA_FOAM if route_start else (itinerary.WALK if route_end else (GOLD if focus else INK)))
		if small:lozenge(pos.x,pos.y,3.47,color)
		else:
			if not focus:ring(pos.x,pos.y,rad-.9,alpha(color,.8),1.)
			icon("flag" if route_end else ("pin" if index==nav.tracked else book.notes[index].kind),pos.x,pos.y,21. if focus else 15.3,WHITE if route_end else (INK if focus else color),2.)
	if nav.present:
		var pinat=point_on_page(nav.objective)
		if display.has_point(pinat):
			var radius=21. if nav.tracked>=0 else 14.
			ring(pinat.x,pinat.y,radius,RUST,2.7)
			if nav.tracked<0:
				hot("custom",Rect2(pinat-Vector2.ONE*13.,Vector2.ONE*26.),false)
				circle(pinat.x,pinat.y,12.,INK)
				icon("pin",pinat.x,pinat.y,19.,GOLD)
	if display.has_point(hero):
		var offset=hero
		if host.main_started or not file.next_at.is_empty():
			var phi=-nav.facing
			var direction=Vector2.UP.rotated(phi)
			var right=Vector2.RIGHT.rotated(phi)
			for k in [1.27,.96]:
				var points=PackedVector2Array([offset+direction*14.*k,offset+(-direction*9.+right*9.)*k,offset-direction*4.*k,offset+(-direction*9.-right*9.)*k])
				draw_colored_polygon(points,BLACK if k>1. else Color("7af4ee"))
	var index=above if above>=0 else (-1 if itinerary.opened else location)
	if index>=0:
		var target=point_on_page(book.positions[index])
		if display.has_point(target):
			var text0=comparison.place(self,index,target)
			var tw=width(text0,17,bold)+27.
			var cx=clampf(target.x,clip.position.x+tw*.5+7.,clip.end.x-tw*.5-7.)
			var cy=comparison.tag_y(target,clip)
			if itinerary.opened:
				for sign0 in [1.,-1.]:
					var at=target.y-47.*sign0
					var title_box=Rect2(cx-tw*.5-17.,at-35.,tw+34.,70.)
					if at>clip.position.y+22. and at<clip.end.y-22. and not title_box.has_point(point_on_page(book.positions[location])) and not title_box.has_point(point_on_page(book.positions[itinerary.track.stops[itinerary.leg+1]])):
						cy=at
						break
			draw_line(target+target.direction_to(Vector2(cx,cy))*20.,Vector2(cx,cy),alpha(INK,.91),1.4)
			bevel(Rect2(cx-tw*.5,cy-17.,tw,34.),alpha(BLACK,.94),3.)
			label(text0,cx,cy-.35,17,PAPER,bold,CENTER)
func folio_mouse(e):
	if host.mode=="guide":
		if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			change_place(location+(1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1))
			return true
		return false
	if host.mode!="map":return false
	if comparison.mouse(self,e):return true
	if e.button_index==MOUSE_BUTTON_LEFT and not e.pressed and map_drag:
		map_drag=false
		if map_moved:return true
		if not paper.has_point(pointer):return true
		if ruler.active:
			if ruler.by_mouse(self,pointer):
				host.sound.cue("accept")
				ruler.set_point(self,true)
		elif hover.begins_with("mark"):folio_act(hover)
		elif itinerary.opened:return true
		else:
			map_mouse=on_land(pointer).clamp(Vector2(-1365.,-1365.),Vector2(1365.,1365.))
			if hover=="custom":map_mouse=nav.objective
			location=-1
			map_choice=true
			show_evidence=false
			selection="travel"
			if not paper.has_point(pointer):map_choice=false
		return true
	if not paper.has_point(pointer) or not e.pressed:return false
	if e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		zoom_map(pow(1.29,(1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else -1)*clampf(e.factor,.2,3.)),pointer)
		return true
	if e.button_index==MOUSE_BUTTON_RIGHT:
		if itinerary.opened:
			host.back()
			return true
		if ruler.active:
			if ruler.fixed.is_empty():host.back()
			else:
				ruler.undo(self)
				host.sound.cue("back")
			return true
		var v=on_land(pointer)
		if hover=="custom":nav.erase()
		elif hover.begins_with("mark"):
			location=int(hover.trim_prefix("mark"))
			toggle_pin()
		elif absf(v.x)<=1366. and absf(v.y)<=1366.:
			map_mouse=v
			location=-1
			map_choice=true
			custom_pin()
		return true
	if e.button_index==MOUSE_BUTTON_LEFT and (hover.is_empty() or hover.begins_with("mark") or hover=="custom"):
		map_drag=true
		map_moved=false
		map_last=pointer
		map_pan=false
		return true
	return false
func folio_drag(e):
	if host.mode=="map" and comparison.move_grip(e.position):return true
	if host.mode=="map" and comparison.dragging_over(hover) and not map_drag:return false
	if host.mode=="map" and ruler.active and not map_drag and ruler.fixed.size()<2:
		return ruler.by_mouse(self,e.position)
	if host.mode=="map" and map_drag:
		if map_last.distance_squared_to(e.position)>9. or map_moved:
			map_moved=true
			centre-=(e.position-map_last)/scale_map
			limit_paper()
			map_last=e.position
			if ruler.active and ruler.fixed.size()<2:
				if not paper.has_point(point_on_page(ruler.cursor)):ruler.align_to(self,centre,false)
			hover=""
			return true
	return false
func folio_key(e,key,btn,echo):
	if host.mode=="map":
		if key==comparison.shortcut(self):
			if not echo:
				host.sound.cue("accept")
				comparison.switch(self,(comparison.state+1)%3)
			return true
		if not ruler.active and itinerary.key(self,key,btn,echo):return true
		if key==ruler.shortcut(self) or btn==JOY_BUTTON_START:
			if not echo:host.sound.cue("accept");folio_act("ruler")
			return true
		if ruler.active:
			if key in [KEY_DELETE,KEY_T] or btn==JOY_BUTTON_X:
				if not echo:
					host.sound.cue("back")
					ruler.undo(self)
				return true
			if key in [KEY_I,KEY_U] or btn==JOY_BUTTON_RIGHT_STICK:return true
	if host.mode=="guide":
		if key==KEY_V or btn==JOY_BUTTON_LEFT_STICK:
			if not echo:
				if full_plate:host.back()
				else:
					host.sound.cue("accept")
					frame_plate(true)
			return true
		if full_plate:
			if key==KEY_HOME:change_place(0)
			elif key==KEY_END:change_place(book.notes.size()-1)
			elif key in [KEY_Q,KEY_PAGEUP] or btn==JOY_BUTTON_LEFT_SHOULDER:change_chapter(-1)
			elif key in [KEY_E,KEY_PAGEDOWN] or btn==JOY_BUTTON_RIGHT_SHOULDER:change_chapter(1)
			elif key==KEY_T or btn==JOY_BUTTON_X:
				if not echo:toggle_pin()
			elif input.used(e)=="guide":host.back()
			elif input.used(e)=="map":host.open("map",true)
			else:return false
			queue_redraw()
			return true
	if not echo:
		var used=input.used(e)
		if used=="map" or used=="guide":
			if host.mode==used:host.back()
			else:host.open(used,true)
			return true
		if key==KEY_U or (btn==JOY_BUTTON_START and show_evidence):
			host.open("about")
			return true
		if key==KEY_I or btn==JOY_BUTTON_RIGHT_STICK:
			show_evidence=not show_evidence
			queue_redraw()
			return true
		if key==KEY_T or btn==JOY_BUTTON_X:
			toggle_pin()
			queue_redraw()
			return true
	if host.mode=="guide":
		if key in [KEY_Q,KEY_PAGEUP] or btn==JOY_BUTTON_LEFT_SHOULDER:change_chapter(-1)
		elif key in [KEY_E,KEY_PAGEDOWN] or btn==JOY_BUTTON_RIGHT_SHOULDER:change_chapter(1)
		elif key==KEY_HOME:change_place(0)
		elif key==KEY_END:change_place(book.notes.size()-1)
		elif (key in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE] or btn==JOY_BUTTON_A) and selection.begins_with("site"):
			if not echo:host.travel(location)
		else:return false
		return true
	elif host.mode=="map":
		var mid=paper.get_center()
		if key in [KEY_PLUS,KEY_EQUAL,KEY_KP_ADD] or btn==JOY_BUTTON_RIGHT_SHOULDER:zoom_map(1.31,mid)
		elif key in [KEY_MINUS,KEY_KP_SUBTRACT] or btn==JOY_BUTTON_LEFT_SHOULDER:zoom_map(1./1.31,mid)
		elif key in [KEY_HOME,KEY_C] or btn==JOY_BUTTON_LEFT_STICK:centre_on_puma()
		elif key==KEY_0:folio_act("whole")
		elif key==KEY_DELETE:nav.erase()
		else:return false
		return true
	return false
func folio_direction(dx,dy):
	if host.mode=="guide":
		if full_plate:change_place(location+dx+dy)
		elif dx!=0:change_chapter(dx)
		elif dy!=0:change_place(location+dy)
	elif host.mode=="map":
		if ruler.active:ruler.step(self,dx+dy)
		elif itinerary.opened:
			host.sound.cue("wood")
			itinerary.choose(self,itinerary.leg+dx+dy)
		else:change_place(maxi(0,location)+dx+dy)
