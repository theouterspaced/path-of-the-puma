extends SceneTree
## Work only inside a fresh, uniquely named test directory.
const Log=preload("res://scripts/journey.gd")
var dir=""
var path=""
var faults=0
var tests=0
func check(ok,label0):
	tests+=1
	if not ok:
		faults+=1
		printerr("FAIL ",label0)
	else:print("  OK ",label0)
func start(silent=false):
	var record=Log.new()
	record.path=path
	record.prepare(silent)
	return record
func write(ext,text):
	var f=FileAccess.open(path+ext,FileAccess.WRITE)
	f.store_string(text)
	f.close()
func checksum(data):
	var text=JSON.stringify(data,"",true,true)
	return text.sha256_text()+"\n"+text
func _init():
	dir="user://check-journey-%d-%d/"%[OS.get_process_id(),Time.get_ticks_usec()]
	if DirAccess.make_dir_absolute(dir)!=OK:quit(2);return
	path=dir+"walk"
	var first=start()
	check(first.first_time and first.allowed and not first.recovered,"clean profile")
	first.next_at=[1.,3.52,-18.,-.42,.873,.411]
	first.settings.language=1
	first.settings.season=3
	first.keys.jump=KEY_K
	first.visits={"sun":true,"pumakurku":true}
	first.walk=1213.1234
	first.weather_clock=14500.7324
	check(first.commit(),"initial save")
	var b=start()
	check(int(b.keys.jump)==KEY_K and b.next_at==first.next_at and is_equal_approx(b.walk,first.walk) and b.visits==first.visits and b.settings.language==1 and not b.recovered and b.settings.season==3,"complete round trip")
	b.walk=2345.682
	check(b.commit() and b.commit(),"repeated rotation")
	var c=start()
	check(is_equal_approx(c.walk,b.walk) and not c.recovered,"last complete write")
	write(".json","damaged")
	c=start()
	check(c.recovered and is_equal_approx(c.walk,b.walk) and c.visits==b.visits,"previous save after damage")
	c.walk=4125.97
	check(c.commit() and is_equal_approx(start().walk,4125.97),"repair")
	var kept=false
	for n in DirAccess.get_files_at(dir):
		if n.begins_with("walk.damaged-"):kept=FileAccess.get_file_as_string(dir+n)=="damaged"
	check(kept,"retained unreadable file")
	DirAccess.rename_absolute(path+".json",path+".next")
	var d=start()
	check(d.recovered and is_equal_approx(d.walk,c.walk),"power loss during replace")
	d.next_at=[5.,-140.,0.,.0,5.3,.2]
	d.walk=5100.3
	check(d.commit() and is_equal_approx(start().next_at[1],-140.),"post-recovery rotation")
	check(is_equal_approx(d.decode(path+".bak").get("metres",0),c.walk),"recovered file kept as backup")
	d.next_at=[.0,2.,1.e9,.0,0.,.1]
	d.settings.quality=627
	d.settings.season=14
	d.track=Log.Guide.place_count()
	d.target=["far",2.123]
	d.keys.jump=d.keys.run
	check(d.commit(),"checksummed invalid fields")
	c=start()
	check(c.next_at.is_empty() and c.track==-1 and c.target.is_empty() and c.settings.quality==1 and int(c.keys.jump)==KEY_SPACE and c.settings.season==0,"invalid values rejected")
	var other=start()
	c.track=Log.Guide.place_count()-1
	c.walk=5437.
	check(c.commit() and start().track==103,"last guide entry retained")
	check(not other.commit() and not other.allowed and other.read_only=="changed","unpackaged second writer yields")
	check(start().walk==5437.,"first writer protected")
	var guest=start(true)
	var old_digest=c.identity()
	check(not guest.allowed and guest.commit() and guest.next_at.is_empty() and guest.identity()==old_digest,"guest preserves local progress")
	OS.set_environment("QOSQO_READ_ONLY","busy")
	var locked=start()
	check(locked.read_only=="busy" and not locked.allowed and locked.walk==5437.,"concurrent window reads the saved position")
	locked.walk=5874.
	check(locked.commit() and locked.identity()==old_digest,"second window cannot overwrite")
	OS.unset_environment("QOSQO_READ_ONLY")
	var next_gen=c.data()
	next_gen.version=Log.EDITION+1
	write(".json",checksum(next_gen))
	var newer=start()
	old_digest=newer.identity()
	check(not newer.allowed and newer.read_only=="version" and newer.commit() and newer.identity()==old_digest,"unknown edition preserved despite valid backup")
	path=dir+"empty"
	write(".json","bad")
	var lost=start()
	check(lost.first_time and lost.damaged and not lost.recovered,"damage without backup reported accurately")
	check(lost.commit() and not start().damaged,"start after damage")
	path=dir+"denied"
	var blocked=start()
	DirAccess.make_dir_absolute(path+".next")
	check(not blocked.commit() and not blocked.written,"staging failure is reported")
	DirAccess.remove_absolute(path+".next")
	check(blocked.commit() and blocked.written,"retry after restoring storage")
	for n in DirAccess.get_files_at(dir):DirAccess.remove_absolute(dir+n)
	check(DirAccess.remove_absolute(dir)==OK,"temporary files removed")
	print("Progress test ",tests," checks with ",faults," failures")
	quit(int(faults>0))
