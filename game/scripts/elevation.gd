extends RefCounted
## Validate optional height layers against the final build of the city.
## One digest covers the ground, packed models and every sector index.

static func signature()->PackedByteArray:
	var ref=HashingContext.new()
	ref.start(HashingContext.HASH_SHA256)
	for name in ["city","gardens","nature","streets"]:
		var file=FileAccess.open("res://data/"+name+"-index.dat",FileAccess.READ)
		if not file or file.get_length()!=80:return PackedByteArray()
		ref.update(file.get_buffer(80))
	var terrain=FileAccess.open("res://data/relief.dat",FileAccess.READ)
	if not terrain or terrain.get_length()<36:return PackedByteArray()
	terrain.seek_end(-32)
	ref.update(terrain.get_buffer(32))
	var hash0=FileAccess.get_sha256("res://data/models.dat")
	if hash0.length()!=64:return PackedByteArray()
	ref.update(hash0.hex_decode())
	return ref.finish()

static func layer(stamp:PackedByteArray,path:String,tag:String,side:int,scale:int,total:int)->PackedByteArray:
	var none:=PackedByteArray()
	if stamp.size()!=32:return none
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<84 or f.get_length()>total+128:return none
	if f.get_buffer(4).get_string_from_ascii()!=tag or f.get_32()!=side or f.get_32()!=scale:return none
	if stamp!=f.get_buffer(32):return none
	var check=f.get_buffer(32)
	var packed=f.get_buffer(f.get_length()-76)
	if packed.size()!=f.get_length()-76 or packed.decode_u32(0)!=0xfd2fb528:return none
	var digest=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(packed)
	if check!=digest.finish():return none
	var body=packed.decompress(total,FileAccess.COMPRESSION_ZSTD)
	return body if body.size()==total else none
