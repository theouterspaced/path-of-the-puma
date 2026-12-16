extends SceneTree
## Exercise the same archive readers as the player, without touching a save.
const Book=preload("res://scripts/archive.gd")
var errors:=0
var tests:=0

func _init():
	call_deferred("run")

func require(ok:bool,detail:String):
	tests+=1
	if not ok:
		errors+=1
		if errors<16:printerr("FAIL ",detail)

func run():
	for family in ["Manrope", "Cinzel"]:
		var face=load("res://ui/"+family+".ttf")
		require(face!=null and face is Font,"Typeface "+family)
		if face and face is Font:
			for glyph in "ñóíÁÉÍÓÚü¿¡0123456789":
				require(face.has_char(glyph.unicode_at(0)),"Glyph "+glyph+" in "+family)
	require(load("res://art/icon.png")!=null,"Application icon")
	var book=Book.new()
	book.open()
	require(book.error=="",book.error)
	if book.error!="":
		quit(1)
		return
	require(book.cover!=null,"Title artwork")
	require(book.sounds.valid and book.sounds.count==174,"Sounds "+str(book.sounds.missing))
	book.begin()
	while not book.finished():await process_frame
	require(book.error=="",book.error)
	if book.error!="":
		quit(1)
		return
	require(book.pelts.size()==3 and book.pelts[0].rig.count==37,"Puma representations")
	require(book.cat.valid and book.cat.sierra.size()==4,"Terrain")
	require(book.atlas!=null,"Historical plan")
	require(book.illustration("today",false)!=null,"Comparison plan")
	for i in book.notes.size():
		var img=book.plate(i)
		var p=book.positions[i]
		require(img!=null,"Illustration "+str(book.notes[i].id))
		require(p.is_finite() and absf(p.x)<=1368. and absf(p.y)<=1368.,"Stop "+str(i))
		require(is_finite(book.cat.height(p.x,p.y)),"Elevation at "+str(i))
		require(book.recent.size()<=6,"Plate cache")
	var f=FileAccess.open("res://data/daystrip.dat",FileAccess.READ)
	if f!=null:
		var head=f.get_buffer(20*144*8)
		var start=20*144*8
		var images=0
		if head.size()==start:
			for i in 20*144:
				var pos=head.decode_u32(i*8)
				var size=head.decode_u32(i*8+4)
				if not size:
					require(pos==0,"Calendar interpolation marker")
					continue
				require(pos==start and pos+size<=f.get_length(),"Calendar frame "+str(i))
				if size>1048576 or pos!=start or pos+size>f.get_length():break
				var pic=Image.new()
				require(pic.load_webp_from_buffer(f.get_buffer(size))==OK and pic.get_size()==Vector2i(948,232),"Calendar image "+str(i))
				start+=size
				images+=1
		require(images==1320 and start==f.get_length(),"Incomplete calendar")
		print(images," calendar frames")
	else:require(false,"Missing calendar")
	print(book.notes.size()," stops, ",book.sounds.count," sounds, ",book.pelts.size()," puma meshes")
	book.shutdown()
	print(tests," checks with ",errors," failures")
	quit(1 if errors else 0)
