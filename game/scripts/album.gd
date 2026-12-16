extends RefCounted
const Guide=preload("res://scripts/wayfinding.gd")
## The PNG is always the original. Each optional card holds a small WebP
## and the place and solar hour. A missing card never loses the photograph.
const PHOTOS="user://photos/"
const CARDS="user://photos/.cards/"
const SIGNATURE=0x516f7301
const MAX_IMAGE=4096*12288
const MAX_FILE=1024*1024*160
var names=PackedStringArray()
var thumbs={}
var full:Texture2D
var full_id=-1
var failed=false

func scan():
	clear()
	if not DirAccess.dir_exists_absolute(PHOTOS):return
	if DirAccess.open(PHOTOS)==null:
		failed=true
		return
	for name0 in DirAccess.get_files_at(PHOTOS):
		if name0.begins_with("Qosqo-") and name0.ends_with(".png") and name0.length()<52 and name0.is_valid_filename():names.append(name0)
	# Shots from one second share a stem and gain -2, -3, ... suffixes.
	# Compare stems naturally, so the latest burst exposure appears first.
	var list=Array(names)
	list.sort_custom(newer)
	names=PackedStringArray(list)
static func newer(a:String,b:String):
	return a.get_basename().naturalnocasecmp_to(b.get_basename())>0
func clear():
	names=PackedStringArray()
	thumbs.clear()
	full=null
	full_id=-1
	failed=false
func card_path(name0):
	return CARDS+name0.get_basename()+".card"
func add(name0,im:Image,idx,hour,wthr,season=-1,day=-1):
	if DirAccess.make_dir_recursive_absolute(CARDS)!=OK:return
	var png=FileAccess.open(PHOTOS+name0,FileAccess.READ)
	if png==null:return
	var w=im.get_width()
	var h=im.get_height()
	var card=FileAccess.open(card_path(name0),FileAccess.WRITE)
	if card==null:return
	var fit=minf(1.,minf(646./w,492./h))
	if fit<1.:im.resize(maxi(1,roundi(w*fit)),maxi(1,roundi(h*fit)),Image.INTERPOLATE_BILINEAR)
	var content=im.save_webp_to_buffer(true,.86)
	card.store_32(SIGNATURE)
	card.store_32(png.get_length())
	card.store_32(idx+1)
	# A 32-bit thumbnail timestamp can round up to 24 in the last
	# few milliseconds. Store at most the previous representable hour.
	card.store_float(minf(hour,23.999998092651367))
	# One byte for weather, one for the season and an optional
	# zero-based date in the remaining word. Existing cards use 0.
	card.store_32(wthr+256*(season+1)+65536*(day+1))
	card.store_32(w)
	card.store_32(h)
	card.store_buffer(content)
	card.close()
func image_from(path):
	var f=FileAccess.open(path,FileAccess.READ)
	if f==null or f.get_length()>MAX_FILE or f.get_length()<64:return null
	f.big_endian=true
	if f.get_32()!=0x89504e47 or f.get_32()!=0x0d0a1a0a:return null
	f.seek(16)
	var w=f.get_32()
	var h=f.get_32()
	if w<1 or h<1 or w>16384 or h>16384 or w*h>MAX_IMAGE:return null
	f.seek(0)
	var im=Image.new()
	if im.load_png_from_buffer(f.get_buffer(f.get_length()))!=OK:return null
	return im
func get_card(index):
	if thumbs.has(index):return thumbs[index]
	var name0=names[index]
	var path=card_path(name0)
	var small=Image.new()
	var item={"id":-1,"hour":-1.,"weather":0,"season":-1,"date":-1,"tex":null,"width":0,"height":0}
	var card=FileAccess.open(path,FileAccess.READ)
	if card!=null and card.get_length()>60 and card.get_length()<1600000 and card.get_32()==SIGNATURE:
		var f=FileAccess.open(PHOTOS+name0,FileAccess.READ)
		if f and f.get_length()==card.get_32():
			var idx=card.get_32()-1
			var hr=card.get_float()
			if idx>=0 and idx<Guide.place_count():item.id=idx
			if is_finite(hr) and hr>=0. and hr<24.:item.hour=hr
			var state=card.get_32()
			item.weather=clampi(state%256,0,4)
			var period=((state>>8)&255)-1
			var day=(state>>16)-1
			if period>=0 and period<4:item.season=period
			if day>=0 and day<365:item.date=day
			item.width=clampi(card.get_32(),1,16384)
			item.height=clampi(card.get_32(),1,16384)
			var bytes=card.get_buffer(card.get_length()-card.get_position())
			if small.load_webp_from_buffer(bytes)!=OK:small=Image.new()
	if small.is_empty():
		small=image_from(PHOTOS+name0)
		if small:
			item.width=small.get_width()
			item.height=small.get_height()
			add(name0,small,-1,-1.,0)
	if small and not small.is_empty():
		small.generate_mipmaps()
		item.tex=ImageTexture.create_from_image(small)
	if thumbs.size()>=18:thumbs.erase(thumbs.keys()[0])
	thumbs[index]=item
	return item
func picture(index):
	if full_id==index:return full
	full_id=index
	full=null
	var im=image_from(PHOTOS+names[index])
	if im:
		im.generate_mipmaps()
		full=ImageTexture.create_from_image(im)
	return full
func date_text(i):
	var stem=names[i].get_basename().trim_prefix("Qosqo-")
	if stem.length()<19:return stem
	return stem.substr(0,10)+"    "+stem.substr(11,5).replace("-",":")
func folder():
	return ProjectSettings.globalize_path(PHOTOS)
func copy_png(name0,to):
	if not name0.is_valid_filename() or name0.get_extension()!="png":return false
	if not to.is_absolute_path() or to.get_extension().to_lower()!="png":return false
	if to.simplify_path()==ProjectSettings.globalize_path(PHOTOS+name0):return true
	if to.simplify_path().begins_with(ProjectSettings.globalize_path("user://")):return false
	var original=FileAccess.open(PHOTOS+name0,FileAccess.READ)
	if original==null or original.get_length()>MAX_FILE:return false
	var n=original.get_length()
	var bytes=original.get_buffer(n)
	if bytes.size()!=n or n==0:return false
	var f=FileAccess.open(to,FileAccess.WRITE)
	if not f:return false
	f.store_buffer(bytes)
	f.flush()
	var valid=f.get_error()==OK and f.get_length()==n
	f.close()
	return valid
