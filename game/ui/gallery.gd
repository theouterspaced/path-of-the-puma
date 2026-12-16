extends "res://ui/options.gd"
## The original photos are local PNG files. On desktops with a document
## portal an explicit Save As selection grants access to just that copy.
var album=preload("res://scripts/album.gd").new()
var image_index=0
var frame_only=false
var image_full=false
var sending=false
var album_path=false
var release_id=""
var import_visible=false
var base_album=false
var has_native=false

func prepare_album():
	album.scan()
	base_album=album.names.size()>0
	album.clear()
	has_native=DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE)
func start_album():
	album.scan()
	image_index=0
	image_full=false
	frame_only=false
	album_path=false
	base_album=album.names.size()>0
	selection="item0" if base_album else "back"
func photo_added(name0,image0):
	var hour=host.sun.hours
	var weather=host.photo_weather if host.mode=="photo" else s.weather
	var at=host.camera.global_position
	var idx=nav.nearest(Vector2(at.x,at.z))
	album.add(name0,image0,idx,hour,weather,host.sun.season,host.sun.selected_day)
	base_album=true
func gallery_bounds():
	return Rect2(left_margin(),top_margin()+140.,right_margin()-left_margin(),base_margin()-top_margin()-167.)
func gallery_page():
	if image_full:
		show_frame()
		return
	background()
	page_title(tr2("Photographs","Fotografías"),"gallery")
	var area=gallery_bounds()
	var x=area.position.x
	var y=area.position.y
	var edge=area.end.x
	var n=album.names.size()
	if n<1:
		var cx=area.get_center().x
		var cy=area.get_center().y
		icon("photo",cx,cy-112.,81.,GOLD,1.26)
		heading(tr2("A view to remember","Un recuerdo del valle"),cx,cy-10.,43,PAPER,CENTER,750.)
		var txt=tr2("Press %s on your walk or use Photo mode to save a picture here.","Pulsa %s durante el paseo o usa el modo foto para guardar una imagen aquí.")%input.label("shot")
		if album.failed:txt=tr2("Photos could not be opened. Check the folder below.","No se pudieron abrir las fotos. Revisa la carpeta indicada abajo.")
		paragraph(txt,cx,cy+53.,748.,22,LIGHT,34.,3,regular,CENTER)
	else:
		var colspace=23.
		var rowspace=23.
		var ws=(area.size.x-2.*colspace)/3.
		var hs=(area.size.y-rowspace)*.5
		var page=image_index/6
		for i in 6:
			var k=page*6+i
			if k>=n:break
			var item=album.get_card(k)
			var r=Rect2(x+(i%3)*(ws+colspace),y+(i/3)*(hs+rowspace),ws,hs)
			var name0="item"+str(k)
			var on=hot(name0,r)
			var a=r.position.x
			var b=r.end.x
			var top=r.position.y
			var bottom=r.end.y
			rectangle(r,BLACK)
			if item.tex:cover(item.tex,Rect2(a,top,ws,hs-48.))
			else:missing_picture(a+ws*.5,top+(hs-48.)*.5)
			var cp=INK if on else PAPER
			if on:
				box(a,bottom-48.,ws,48.,GOLD)
				outline(r,BRIGHT,2.)
			else:
				box(a,bottom-48.,ws,48.,GREEN)
				outline(r,alpha(GOLD,.352))
			var lbl=nav.title(item.id,lang) if item.id>=0 else album.date_text(k)
			label(lbl,a+16.,bottom-26.,21 if large else 19,cp,bold if on else medium,LEFT,ws-117.)
			if item.hour>=0.:label(nav.clock(item.hour),b-17.,bottom-26.,18,INK if on else LIGHT,bold,RIGHT)
			if on:
				var card=Rect2(b-48.,top+12.,36.,36.)
				bevel(card,alpha(BLACK,.762))
				icon("full",card.get_center().x,card.get_center().y,22.,BRIGHT)
		var yy=top_margin()+61.
		var pages=ceili(float(n)/6.)
		if pages>1:
			tool("prior_six","prev",edge-440.,yy,GOLD,false)
			tool("next_six","next",edge-223.,yy,GOLD,false)
		label("%d   /   %d"%[page+1,pages],edge-328.,yy,19,GOLD,bold,CENTER,153.)
	var f=footer()
	if n>0:
		f.x+=clue("A" if input.pad else tr2("Enter","Intro"),tr2("Open","Abrir"),f.x,f.y)
		f.x+=clue("LB  RB" if input.pad else "Q  E",tr2("Page","Página"),f.x,f.y)
		label(tr2("%d saved","%d guardada" if n==1 else "%d guardadas")%n,edge-306.,f.y,18,LIGHT,medium,RIGHT)
	bar("album_path",tr2("Photo folder","Carpeta de fotos"),Rect2(edge-270.,f.y-23.,270.,46.),"info")
	if album_path:folder_panel()
func missing_picture(x,y):
	icon("gallery",x,y-27.,48.,MUTED)
	label(tr2("Image unavailable","Imagen no disponible"),x,y+28.,19,LIGHT,medium,CENTER)

func show_frame():
	box(.0,.0,w,h,Color("040809"))
	var tex=album.picture(image_index)
	if tex:contain(tex,Rect2(.0,.0,w,h))
	else:missing_picture(w*.5,h*.5)
	if frame_only and not album_path:return
	fade_v("photo_id",0.,0.,w,145.,Color("02070aff"),Color("02090e00"))
	fade_v("photo_keys",0.,h-134.,w,134.,Color("030c1500"),Color("02070aff"))
	var x=56.
	var edge=w-56.
	var data=album.get_card(image_index)
	var name0=nav.title(data.id,lang) if data.id>=0 else tr2("Photograph","Fotografía")
	heading(name0,x,49.,34,PAPER,LEFT,w*.58)
	var facts=album.date_text(image_index)+"    ·    %d × %d"%[data.width,data.height]
	if data.hour>=0:facts=nav.clock(data.hour)+"    ·    "+WINDS[data.weather][lang]+"      /      "+facts
	if data.date>=0:facts=short_date(data.date)+" 1450   "+facts
	elif data.season>=0:facts=SEASONS[data.season][lang]+"   "+facts
	label(facts,x,93.,17,PAPER,medium,LEFT,w*.65,.78)
	bar("closed_view",tr2("Back","Volver"),Rect2(edge-152.,25.,152.,51.),"back")
	if album.names.size()>1:
		tool("prior_one","prev",56.,h*.5,GOLD,false,52.)
		tool("next_one","next",w-56.,h*.5,GOLD,false,52.)
	var y=h-47.
	label("%d  /  %d"%[image_index+1,album.names.size()],x,y,18,BRIGHT,bold,LEFT,135.,.85)
	x+=162.
	x+=clue("←  →",tr2("Browse","Explorar"),x,y,true)
	x+=clue("Y" if input.pad else "H",tr2("Hide","Ocultar"),x,y,true)
	if has_native and tex:
		bar("export",tr2("Save a copy","Guardar copia"),Rect2(edge-230.,y-26.,230.,52.),"download",true,not sending)
		edge-=245.
	bar("album_path",tr2("Photo folder","Carpeta de fotos"),Rect2(edge-235.,y-26.,235.,52.),"info")
	if album_path:folder_panel()
func folder_panel():
	box(0.,0.,w,h,alpha(BLACK,.854))
	hotspots.clear()
	order.clear()
	var x=w*.5
	var y=h*.5
	var r=Rect2(x-551.,y-164.,1102.,328.)
	rectangle(r,INK)
	outline(r,alpha(GOLD,.58))
	border(r,GOLD,17.)
	heading(tr2("Photo folder","Carpeta de fotos"),x,y-101.,33,PAPER,CENTER,950.)
	var txt=tr2("Open this path in your file manager to find the original PNGs.","Abre esta ruta en el gestor de archivos para encontrar los PNG originales.")
	label(txt,x,y-47.,20,LIGHT,regular,CENTER,959.)
	label(album.folder(),x,y+6.,20,GOLD,bold,CENTER,1037.)
	if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		bar("copy_path",tr2("Copy path","Copiar ruta"),Rect2(x-255.,y+66.,238.,54.))
		bar("hide_path",tr2("Close","Cerrar"),Rect2(x+17.,y+66.,238.,54.),"back")
	else:bar("hide_path",tr2("Close","Cerrar"),Rect2(x-119.,y+66.,238.,54.),"back")

func select_image(delta):
	if album.names.size()<1:return
	image_index=posmod(image_index+delta,album.names.size())
	if not image_full:selection="item"+str(image_index)
	hover=""
	pointer_active=false
	host.sound.cue("wood")
	queue_redraw()

func gallery_back():
	if album_path:
		album_path=false
		selection="album_path"
	elif image_full:
		image_full=false
		frame_only=false
		selection="item"+str(image_index)
		album.full=null
		album.full_id=-1
	else:return false
	host.sound.cue("back")
	queue_redraw()
	return true

func gallery_dir(dx,dy):
	if album_path:move_selection(dx+dy)
	elif image_full:
		if dx!=0:select_image(dx)
		elif dy!=0:move_selection(dy)
	elif selection=="album_path" and album.names.size()>0:choose("item"+str(image_index))
	elif album.names.size()>0:
		if selection.begins_with("item"):image_index=int(selection.trim_prefix("item"))
		if dy>0 and (image_index%6>=3 or image_index+3>=album.names.size()):choose("album_path")
		elif dy<0 and image_index%6<3:choose("album_path")
		else:select_image(dx+dy*3)
func gallery_act(id):
	if album_path:
		if id=="copy_path":
			DisplayServer.clipboard_set(album.folder())
			host.notice("Folder path copied","Ruta de carpeta copiada",1.7)
			gallery_back()
		if id=="hide_path":gallery_back()
		return
	match id:
		"prior_one":select_image(-1)
		"next_one":select_image(1)
		"prior_six":turn_sheet(-1)
		"next_six":turn_sheet(1)
		"closed_view":gallery_back()
		"album_path":
			album_path=true
			selection="hide_path"
		"export":export_photo()
		_:
			if id.begins_with("item"):
				image_index=int(id.trim_prefix("item"))
				image_full=true
				selection="closed_view"
				frame_only=false
				hover=""
				pointer_active=false
	queue_redraw()
func turn_sheet(n):
	var pages=ceili(float(album.names.size())/6.)
	if pages<2:return
	var j=posmod((image_index/6)+n,pages)
	select_image(mini(album.names.size()-1,j*6+image_index%6)-image_index)
func gallery_key(key,btn,echo):
	if album_path:
		if key in [KEY_ENTER,KEY_SPACE,KEY_ESCAPE,KEY_KP_ENTER] or btn in [JOY_BUTTON_A,JOY_BUTTON_B]:return false
		if key in [KEY_UP,KEY_DOWN,KEY_LEFT,KEY_RIGHT,KEY_TAB] or btn in [JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_RIGHT,JOY_BUTTON_DPAD_LEFT]:move_selection(1)
		return true
	var d=0
	if key in [KEY_Q,KEY_PAGEUP] or btn==JOY_BUTTON_LEFT_SHOULDER:d=-1
	elif key in [KEY_E,KEY_PAGEDOWN] or btn==JOY_BUTTON_RIGHT_SHOULDER:d=1
	if d:
		if image_full:select_image(d)
		else:turn_sheet(d)
		return true
	if not image_full:return false
	if key in [KEY_H,KEY_SPACE] or btn==JOY_BUTTON_Y or btn==JOY_BUTTON_A and frame_only:
		if not echo:frame_only=not frame_only
		queue_redraw()
		return true
	if key==KEY_S or btn==JOY_BUTTON_X:
		if not echo:export_photo()
		return true
	return false
func gallery_mouse(e):
	if not e.pressed or album_path:return false
	if e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		var dir=1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1
		if image_full:select_image(dir)
		else:turn_sheet(dir)
		return true
	if image_full and e.button_index==MOUSE_BUTTON_LEFT and (frame_only or not hover):
		frame_only=not frame_only
		return true
	return false
func export_photo():
	if sending or not image_full or image_index<0:return
	if not has_native:
		gallery_act("album_path")
		return
	var name0=album.names[image_index]
	sending=true
	var path=OS.get_system_dir(OS.SYSTEM_DIR_PICTURES)
	var result=DisplayServer.file_dialog_show(tr2("Save a copy","Guardar una copia"),path,name0,false,DisplayServer.FILE_DIALOG_MODE_SAVE_FILE,PackedStringArray(["*.png;PNG;image/png"]),export_result.bind(name0))
	if result!=OK:
		sending=false
		gallery_act("album_path")
func export_result(ok,paths,_which,name0):
	sending=false
	if ok and not paths.is_empty():
		if album.copy_png(name0,paths[0]):
			host.notice("PNG copy saved","Copia PNG guardada")
		else:host.notice("Could not save the copy. Choose a new .png file.","Error al guardar la copia. Elige un archivo .png nuevo.")
	queue_redraw()
