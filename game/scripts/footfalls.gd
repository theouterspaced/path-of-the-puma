extends RefCounted
## A separate set of small positional voices. A busy road cannot
## cut off a song, a dog call or a cue from the player.
const UP:=Vector3.UP
const RANGE:=11.
const COUNT:=9
var voices:Array[AudioStreamPlayer3D]=[]
var history:Dictionary[String,int]={}
var head:=0
var stamps:=0
var last_time:=-1.
var allowance:=2.0
var rng:=RandomNumberGenerator.new()

func setup(parent:Node,bus:String):
	rng.randomize()
	for i in COUNT:
		var s=AudioStreamPlayer3D.new()
		s.bus=bus
		s.unit_size=3.524
		s.max_distance=18.
		s.max_db=.0
		s.panning_strength=.902
		s.attenuation_filter_cutoff_hz=5840.
		parent.add_child(s)
		voices.append(s)

func reset(quit:=false):
	allowance=2.
	last_time=-1.
	for voice in voices:
		voice.stop()
		if quit:voice.stream=null

static func floor_at(land,p:Vector3)->String:
	if land.timber_at(p):return "plank"
	if land.gutters.near(p):
		var i:int=land.gutters.find(p,true)
		if i>=0:
			var delta:float=p.y-land.gutters.level(i,p)
			if i<land.gutters.water_end and delta<.005 and delta>-.102:return "water"
			if absf(delta)<.146:return "pave"
	var h:int=land.half
	var v:Color=land.mask_cpu.get_pixel(clampi(roundi(p.x)+h,0,h*2),clampi(roundi(p.z)+h,0,h*2))
	if v.g>.52 or p.y>land.height(p.x,p.z)+.167:return "pave"
	return "dust" if v.b>.33 else "soil"

func play(bank,player,at:Vector3,scale_m:float,animal:bool,bare:bool,now:float,rain:float):
	var distance=player.global_position.distance_to(at)
	if distance>=RANGE:return
	# Allow close pairs of hind and fore feet. Recover the budget on
	# the simulation clock, independent of the number of drawn frames.
	if now<last_time:allowance=2.
	allowance=minf(2.,allowance+maxf(.0,now-last_time)*15.)
	last_time=now
	if allowance<1. or (distance>6.7 and allowance<1.58):return
	var gain=(.219 if animal else (.135 if bare else .202))*clampf(scale_m,.62,1.19)
	gain*=smoothstep(RANGE,2.87,distance)*(1.-.24*rain)
	if gain<.012:return
	# Use the animal as listener for occlusion, as for its own steps.
	# Projection of the free sound in stereo still follows the camera.
	if player.cast(at+UP*.464,player.global_position+UP*.719):return
	var surface:=floor_at(player.cat,at)
	var root:="pad_" if animal else ("sole_" if bare else "sandal_")
	var family:="water" if surface=="water" else root+surface
	if surface=="water":gain*=.671
	var n:int=bank.FAMILIES[family]
	var take:=rng.randi_range(0,n-1)
	if history.get(family,-1)==take:take=(take+1)%n
	var key:=family+str(take)
	if not bank.files.has(key):return
	history[family]=take
	allowance-=1.
	var voice=voices[head]
	voice.stream=bank.files[key]
	voice.pitch_scale=clampf(rng.randf_range(.961,1.064)/sqrt(scale_m),.836,1.24)
	voice.volume_db=linear_to_db(gain)
	voice.position=at+UP*.071
	voice.play()
	head=(head+1)%COUNT
	stamps+=1
