extends RefCounted
## Ogg data is shipped in the pack and parsed on the loading thread.
const LOOPS=["air","ridge","saphi","coals","voices","rain","insects","hover","thatch"]
const PIECES=["light","roads","highland","watercourse","milkyway"]
const CUES=["wood","accept","back","travel","arrive","record","snap"]
const FAMILIES={"puma":5,"breath":4,"bird":7,"llama":5,"wings":3,"sand":5,"grass":5,"stone":5,"timber":5,"earth":5,"water":5,"shake":3,"wool":5,"cuy":4,"scurry":4,"trot":5,"huff":4,"lap":6,"dig":5,"sod":4,"row":5,
	"sandal_soil":4,"sandal_dust":4,"sandal_pave":4,"sandal_plank":4,"sole_soil":4,"sole_dust":4,"sole_pave":4,"sole_plank":4,"pad_soil":4,"pad_dust":4,"pad_pave":4,"pad_plank":4,"dress":6}
var files={}
var count=0
var length=0.
var valid=false
var missing=[]
func prepare():
	var names=LOOPS+PIECES+CUES
	for key in FAMILIES:
		for n in FAMILIES[key]:names.append(key+str(n))
	for id in names:
		var path="res://sound/"+id+".snd"
		if not FileAccess.file_exists(path):
			missing.append(id)
			continue
		var f=FileAccess.get_file_as_bytes(path)
		var track=AudioStreamOggVorbis.load_from_buffer(f)
		if track==null:
			missing.append(id)
			continue
		if id in LOOPS:track.loop=true
		files[id]=track
		count+=1
		if id in PIECES:length+=track.get_length()
	valid=missing.is_empty()
	return valid
