extends "res://ui/gallery.gd"
## Citations share their keys with the field notes. A press from a note
## selects that reference and marks every other key cited on the same page.
const SOURCE_ROWS=[
	["Plaza","Plaza",["P1","P2","P3","P4","P5","P6","P7","P8","P9"]],
	["City","Ciudad",["C1","C2","C3","C7","C10","C11","C12","C16"]],
	["Streets","Calles",["C4","C5","C6","C8","C9","C13","C14","C15"]],
	["Daily life","Vida diaria",["D1","D2","D3","D4","D5","D6","D7","D8","D9"]],
	["Temple","Templo",["Q1","Q2","Q3","Q4","Q5","Q6","Q7","Q8","Q9"]],
	["Ridge","Loma",["N1","N2","N3","N4","N5","N6","N7","N8","N9"]],
	["Landscape","Paisaje",["G1","G2","G3","G4","G5","G6","G7","G8"]],
	["Skills","Oficios",["W1","W2","W3","W4","W5","W6","W7","W8","W9"]],
	["At home","En casa",["H1","H2","H3","H4","H5","H6","H7","H8"]],
	["Shrines","Adoratorios",["S1","S2","S3","S4","S5","S6","S7","S8"]]]
var source_key="P1"
var from_guide=false
var related=PackedStringArray()
var works={}
var shelf=0
var right0=0.

# Preserve the guide and the rest of the bibliography when an optional
# reading is unavailable. A citation is copied only after all its fields,
# hyperlinks and examples have been checked against the current guide.
static func usable_source(obj,code:String,index:Array)->bool:
	if not obj is Dictionary or not obj.get("key") is String or obj.key!=code:return false
	if not obj.get("entry") is String or obj.entry.is_empty():return false
	for k in ["title","body"]:
		if not obj.get(k) is Array or obj[k].size()!=2:return false
		for value in obj[k]:
			if not value is String or value.is_empty():return false
	if not obj.get("links") is Array or obj.links.is_empty():return false
	for url in obj.links:
		if not url is String or not url.begins_with("https://") or url.length()<=8:return false
		if url.contains("\n") or url.contains("\r") or url.contains(" "):return false
	if not obj.get("examples") is Array or obj.examples.is_empty():return false
	for k in obj.examples:
		if (not k is float and not k is int) or not is_finite(k):return false
		if k<0 or k>=index.size() or k!=floorf(k):return false
		if not code in index[int(k)].refs.split(" · "):return false
	return true

static func references(index:Array,path:String="res://data/readings.json")->Dictionary:
	var valid={}
	var parsed=JSON.new()
	var f=FileAccess.open(path,FileAccess.READ)
	if f and f.get_length()<=1048576 and parsed.parse(f.get_as_text())==OK and parsed.data is Dictionary:
		for row in SOURCE_ROWS:
			for key in row[2]:
				if usable_source(parsed.data.get(key),key,index):
					valid[key]=parsed.data[key]
	return valid

func source_known(code:String)->bool:
	for group in SOURCE_ROWS:
		if code in group[2]:return true
	return false

func start_about(prior):
	if works.is_empty():works=references(book.notes)
	from_guide=prior in ["guide","map"] and location>=0
	related=PackedStringArray()
	if from_guide:
		related=book.notes[location].refs.split(" · ")
		source_key=related[0] if source_known(related[0]) else "P1"
		shelf=1
	else:
		shelf=0
		source_key="P1"
	set_shelf(shelf,false)

func set_shelf(i,with_cue=true):
	shelf=posmod(i,3)
	var new_id=["read_more","read_"+source_key,"scope_back"][shelf]
	choose(new_id,with_cue)
	queue_redraw()
func set_reading(code):
	if not source_known(code):return
	source_key=code
	choose("read_"+source_key)
	queue_redraw()
func about_key(key,btn,echo):
	if key in [KEY_Q,KEY_PAGEUP] or btn==JOY_BUTTON_LEFT_SHOULDER:set_shelf(shelf-1)
	elif key in [KEY_E,KEY_PAGEDOWN] or btn==JOY_BUTTON_RIGHT_SHOULDER:set_shelf(shelf+1)
	elif key==KEY_C and not echo and shelf==1:about_act("copy_cite")
	elif not echo and key in [KEY_HOME,KEY_END] and shelf==1:set_reading(SOURCE_ROWS.front()[2].front() if key==KEY_HOME else SOURCE_ROWS.back()[2].back())
	else:return false
	return true
func about_direction(dx,dy):
	if shelf==1:
		if selection=="copy_cite":
			if dy<0 or dx!=0:choose("read_"+source_key)
			else:set_reading("P1")
			return
		var row=0
		var col=0
		for i in SOURCE_ROWS.size():
			var list=SOURCE_ROWS[i][2]
			if list.has(source_key):
				row=i
				col=list.find(source_key)
				break
		if row+dy>=SOURCE_ROWS.size() and works.has(source_key) and DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
			choose("copy_cite")
			return
		row=posmod(row+dy,SOURCE_ROWS.size())
		var cells=SOURCE_ROWS[row][2]
		if dy:col=mini(cells.size()-1,col)
		else:col=posmod(col+dx,cells.size())
		set_reading(cells[col])
	elif dx!=0 or dy!=0:set_shelf(shelf+dx+dy)

func about_act(id):
	match id:
		"scope_back","scope":set_shelf(0)
		"read_more","sources":set_shelf(1)
		"authors":set_shelf(2)
		"copy_cite":
			if works.has(source_key) and DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
				var entry=works[source_key]
				DisplayServer.clipboard_set(entry.entry+"\n"+"\n".join(entry.links))
				host.notice("Reference copied","Referencia copiada",1.7)
		_:
			if id.begins_with("read_"):set_reading(id.trim_prefix("read_"))

func about_page():
	background()
	page_title(tr2("Reconstruction","Reconstrucción"),"sun")
	var x=left_margin()
	var edge=right_margin()
	var y=top_margin()+61.
	tabbutton("scope",tr2("Overview","Contexto"),"",edge-740.,y,175.,shelf==0)
	tabbutton("sources",tr2("Sources","Fuentes"),"",edge-546.,y,174.,shelf==1)
	tabbutton("authors",tr2("Credits","Créditos"),"",edge-353.,y,173.,shelf==2)
	var r=gallery_bounds()
	match shelf:
		0:overview(r)
		1:source_page(r)
		2:credits_page(r)
	var f=footer()
	f.x+=clue("LB  RB" if input.pad else "Q  E",tr2("Page","Página"),f.x,f.y)
	if shelf==1:
		f.x+=clue("↑  ↓  ←  →",tr2("Source","Fuente"),f.x,f.y)
		if works.has(source_key) and not input.pad and DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
			f.x+=clue("C",tr2("Copy reference","Copiar referencia"),f.x,f.y)
	if shelf==0:bar("read_more",tr2("See sources","Ver fuentes"),Rect2(edge-244.,f.y-23.,244.,46.),"guide",true)
	elif shelf==2:bar("scope_back",tr2("Overview","Contexto"),Rect2(edge-234.,f.y-23.,234.,46.),"back")
	else:caps("QOSQO   /   "+tr2("c. 1450","ca. 1450"),edge,f.y,15,GOLD,RIGHT)
func overview(r):
	var x=r.position.x
	var top=r.position.y
	var edge=r.end.x
	var mid=x+570.
	var wide=edge-mid
	var image0=Rect2(x,top,511.,r.size.y)
	cover(book.plate(19),image0,Vector2(.43,.5))
	fade_v("about_shade",x,r.end.y-181.,511.,181.,Color("01121c00"),Color("021218fa"))
	outline(image0,alpha(GOLD,.68))
	border(image0,GOLD,15.)
	heading("Qorikancha",x+30.,r.end.y-76.,37,PAPER)
	label(tr2("The western curve","La curva occidental"),x+32.,r.end.y-34.,19,WHITE,medium)
	var lift=top+(r.size.y-569.)*.36
	caps(tr2("Cusco    /    Around 1450","Cusco    /    Hacia 1450"),mid,lift+16.,15)
	heading(tr2("A city in the making","Una ciudad en obras"),mid,lift+70.,39,PAPER,LEFT,wide)
	var pt=22 if large else 20
	var gap=31. if large else 28.5
	var text1=tr2("No complete plan survives for this year. This walk imagines Cusco during the rebuilding traditionally associated with Pachakuti. You’ll see a roof going up at Qasana and unfinished terraces on the northern ridge.","No se conserva un plano completo de ese año. Este paseo imagina Cusco durante la renovación asociada por tradición a Pachakuti. Verás un techo en obras en Qasana y terrazas sin acabar en la loma norte.")
	var text2=tr2("The model uses metres. Modern relief, standing walls, published plans and written accounts help place landmarks. Many courtyards, roofs and paths are proposals. The field guide identifies the main evidence for each stop.","El modelo usa metros. El relieve actual, los muros conservados, los planos y los relatos ayudan a situar los lugares. Muchos patios, techos y caminos son propuestas. La guía indica en qué se basa cada parada.")
	var text3=tr2("A story gives the city a puma’s body, with its tail where the rivers meet. The puma is your way into that story. The animal’s freedom to enter homes and sacred spaces is imagined.","Un relato da a la ciudad el cuerpo de un puma, con la cola donde se unen los ríos. Como puma entras en esa historia. Su libertad para recorrer las viviendas y los espacios sagrados es imaginaria.")
	paragraph(text1,mid,lift+133.,wide,pt,PAPER,gap,4,regular)
	paragraph(text2,mid,lift+266.,wide,pt,LIGHT,gap,5,regular)
	rule(mid,lift+415.,wide-8.)
	paragraph(text3,mid,lift+456.,wide,pt,LIGHT,gap,4,regular)

func source_page(r):
	var x=r.position.x
	var top=r.position.y
	var edge=r.end.x
	var left=x+586.
	var wide=edge-left
	var grid0=top+60.
	var stride=clampf((r.size.y-119.)/SOURCE_ROWS.size(),41.,82.)
	var cw=40.
	var ch=minf(stride-5.,51.)
	caps(tr2("Source key","Clave de fuentes"),x,top+17.,16)
	if from_guide:
		label(nav.title(location,lang),x+523.,top+17.,19,SEA,bold,RIGHT,264.)
	for j in SOURCE_ROWS.size():
		var group=SOURCE_ROWS[j]
		var y=grid0+j*stride
		label(group[lang],x+2.,y+ch*.5,21 if large else 19,PAPER,medium,LEFT,131.)
		for i in group[2].size():
			var code=group[2][i]
			var rec=Rect2(x+139.+i*44.,y,cw,ch)
			var on=hot("read_"+code,rec)
			var active=source_key==code
			var link=code in related
			var tint=SEA if link else GOLD
			var c=INK if active else (BRIGHT if on else PAPER)
			bevel(rec,(BRIGHT if on else GOLD) if active else (GREEN if on else alpha(BLACK,.51)),4.)
			if not active:outline(rec,alpha(tint,.849 if on or link else .26))
			if link:lozenge(rec.end.x-7.,y+8.,3.2,INK if active else SEA)
			label(code,rec.get_center().x,rec.get_center().y,18 if code.length()>2 else 20,c,bold,CENTER)
	var foot=grid0+stride*SOURCE_ROWS.size()+23.
	lozenge(x+8.,foot,4.,SEA)
	var help0=tr2("The codes in the field guide lead here.","Los códigos de la guía llevan a estas fuentes.")
	if from_guide:help0=tr2("Cited on this page","Cita de esta página")+"    "+book.notes[location].refs
	label(help0,x+25.,foot,18 if large else 17,SEA,medium,LEFT,502.)
	line(left-37.,top,left-37.,r.end.y,RULE)
	if not works.has(source_key):
		var stop=location if from_guide else 0
		var frame=Rect2(left,top,wide,clampf(r.size.y-275.,156.,358.))
		cover(book.plate(stop),frame)
		outline(frame,alpha(GOLD,.51))
		border(frame)
		var baseline=frame.end.y+54.
		heading(tr2("Reference unavailable","Referencia no disponible"),left,baseline,31,PAPER,LEFT,wide-110.)
		caps(source_key,edge,baseline,19,BRIGHT,RIGHT)
		var help1=tr2("The game could not read this entry. You can still use the field guide and explore the city. Reinstall the game to restore the missing references.","No se pudo leer esta entrada. Puedes seguir usando la guía y recorriendo la ciudad. Vuelve a instalar el juego para recuperar las referencias que faltan.")
		paragraph(help1,left,baseline+62.,wide-4.,21 if large else 19,LIGHT,29.,5)
		return
	var entry=works[source_key]
	var i=entry.examples[0]
	if source_key in related:i=location
	var vh=clampf(r.size.y-398.,158.,371.)
	var shot=Rect2(left,top,wide,vh)
	cover(book.plate(i),shot,Vector2(.5,FRAME_Y.get(book.notes[i].id,.5)))
	fade_v("reference",left,top+vh-98.,wide,98.,Color("05151b00"),Color("0b1518fa"))
	outline(shot,alpha(GOLD,.541))
	border(shot)
	var details=shot.end.y
	heading(entry.title[lang],left+24.,details-39.,32,PAPER,LEFT,wide-133.)
	caps(source_key,edge-31.,details-39.,19,BRIGHT,RIGHT)
	paragraph(entry.entry,left,details+42.,wide-3.,20 if large else 19,PAPER,27.,4,medium)
	line(left,details+150.,edge,details+150.,RULE)
	paragraph(entry.body[lang],left,details+186.,wide-3.,21 if large else 19,LIGHT,28.,5)
	var last=r.end.y-24.
	var lettering=entry.links[0].trim_prefix("https://").split("/")[0]
	if lettering=="doi.org":lettering=entry.links[0].trim_prefix("https://")
	label(lettering,left,last,17,SEA,medium,LEFT,wide-262.)
	if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		bar("copy_cite",tr2("Copy reference","Copiar referencia"),Rect2(edge-236.,last-23.,236.,46.),"guide")

func credits_page(r):
	var left=r.position.x
	var top=r.position.y
	var edge=r.end.x
	var half=left+r.size.x*.5
	var text=[
		[tr2("The project","El proyecto"),tr2("Qosqo was created for this walk with OpenAI Codex. The puma, city plan, camera, guide, illustrations and sound were built for the game. All scenes are rendered in the game engine.","Qosqo se creó para este paseo con OpenAI Codex. El puma, trazado, cámara, guía, ilustraciones y sonido se hicieron para el juego. Todas las escenas provienen del motor.")],
		[tr2("Sound and movement","Sonido y movimiento"),tr2("Five original pieces use synthesised instruments. Melodies, tuning, daily scenes, the calls of animals and the crowd’s response to the puma are creative interpretations.","Cinco piezas originales usan instrumentos sintetizados. Las melodías, la afinación, escenas diarias, llamadas de animales y la reacción de la gente al puma son interpretaciones.")],
		[tr2("Terrain and sky","Relieve y cielo"),tr2("© OpenStreetMap contributors, ODbL. SRTM courtesy of USGS. Sky for 1450 using PyEphem, Yale BSC via NASA HEASARC, NASA SVS, ESA/Gaia/DPAC, LROC/ASU and NASA eclipse tables.","© Colaboradores de OpenStreetMap, ODbL. SRTM por cortesía del USGS. Cielo de 1450 con PyEphem, BSC de Yale vía NASA HEASARC, NASA SVS, ESA/Gaia/DPAC, LROC/ASU y eclipses de la NASA.")],
		[tr2("Engine","Motor"),tr2("Built with Godot Engine, distributed under the MIT license. © 2014–present Godot Engine contributors. © 2007–2014 Juan Linietsky and Ariel Manzur. godotengine.org/license","Creado con Godot Engine bajo licencia MIT. © 2014–presente colaboradores de Godot Engine. © 2007–2014 Juan Linietsky y Ariel Manzur. godotengine.org/license")],
		[tr2("Materials and type","Materiales y tipografía"),tr2("Surface samples by Poly Haven artists and human base geometry from MakeHuman are CC0. Cinzel and Manrope are provided under the SIL Open Font License.","Muestras de superficies de artistas de Poly Haven y geometría humana base de MakeHuman bajo CC0. Cinzel y Manrope se distribuyen con la licencia SIL Open Font License.")],
		[tr2("Local installation","Instalación local"),tr2("The Flatpak includes third-party notices at /app/share/doc/org.qosqo.Puma/. Place and terrain sources are keyed G1 and G2. Your progress and photographs stay on this device.","El Flatpak incluye los avisos de terceros en /app/share/doc/org.qosqo.Puma/. Las referencias de ubicación y relieve son G1 y G2. Tu progreso y tus fotos se guardan en este dispositivo.")]]
	var wide=r.size.x*.5-50.
	var stride=(r.size.y-34.)/3.
	line(half-2.,top+6.,half-2.,r.end.y-25.,RULE)
	for i in 6:
		var x=left+4. if i<3 else half+43.
		var y=top+20.+stride*(i%3)
		caps(text[i][0],x,y,16 if large else 15)
		paragraph(text[i][1],x,y+39.,wide,20 if large else 18,LIGHT,24.,5)
	line(left,r.end.y-15.,edge,r.end.y-15.,RULE)
	label("QOSQO     ·     "+str(ProjectSettings.get_setting("application/config/version"))+"      /      openstreetmap.org/copyright",left,r.end.y+7.,15,MUTED,medium)
