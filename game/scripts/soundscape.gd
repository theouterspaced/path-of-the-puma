extends Node
## Main mix. Local sounds use the camera listener. Long signals are
## smoothed independently of the game clock to avoid a click on pause/travel.
const Bank=preload("res://scripts/soundbank.gd")
var bank:Bank
var player
var actors
var world
var sky
var theme:AudioStreamPlayer
var loopers={}
var level={}
var pool=[]
var spatial=[]
var pool_head:=0
var space_head:=0
var rng:=RandomNumberGenerator.new()
var last={}
var playing=""
var pause_between=15.
var music_clock=0.
var chosen_music=""
var volume:=.0
var music_scale:=1.
var active:=true
var play_sounds:=true
var strength=1.
var flap_delay=0.
var llama_delay=3.
var cuy_call=0
var steps_heard=0
var calls_heard=0
var song_delay=2.3
var pant_delay=1.
var click_delay=-300
var clock=0.
var primed=false
var calls=0
var rooms=preload("res://scripts/room_tone.gd").new()
var passers=preload("res://scripts/footfalls.gd").new()
var footsteps=0
var ambience=1.
var posture=0.
var last_theme=""
var scene_volume=1.
var paused=false
var pause_weight=0.
var last_flight=0.
var night_warning=false
const BUS_SCORE="Score"
const BUS_PLAYER="Puma"
const BUS_WORLD="Basin"
const BUS_UI="Menu"

# At high frame rates the scene can run through two frame boundaries
# while the driver is mixing a single audio block. Godot 4.7 retires
# old spatial bus data after one further frame. Ensure any mix still
# reading those positions has finished before the next cleanup.
# Do no work while holding the device lock.
func _process(_dt):
	AudioServer.lock()
	AudioServer.unlock()

# A host that removes the whole scene can bypass the ordinary fade
# on window close. Stop the loops before their nodes are destroyed.
# Give the driver time to release the final compressed packets, with
# a bound in case the audio device has been unplugged.
var stopped_at:=-1
func _exit_tree():
	if primed:end()
	if stopped_at<0:return
	var processed=0
	var last=Time.get_ticks_usec()-roundi(1.e6*AudioServer.get_time_since_last_mix())
	while Time.get_ticks_usec()-stopped_at<198000:
		OS.delay_usec(1400)
		var time=Time.get_ticks_usec()
		var stamp=time-roundi(1.e6*AudioServer.get_time_since_last_mix())
		if stamp>last+321:
			last=stamp
			processed+=1
			if processed>=2 and time-stopped_at>36500:break
	AudioServer.lock()
	AudioServer.unlock()

func bus(label0):
	if AudioServer.get_bus_index(label0)>=0:return
	AudioServer.add_bus()
	AudioServer.set_bus_name(AudioServer.bus_count-1,label0)
	AudioServer.set_bus_send(AudioServer.bus_count-1,"Master")
func master():
	# The built-in limiter on the final bus also covers overlapping cues.
	for label0 in [BUS_SCORE,BUS_PLAYER,BUS_WORLD,BUS_UI]:bus(label0)
	if AudioServer.get_bus_effect_count(0)==0:
		var peak=AudioEffectHardLimiter.new()
		peak.ceiling_db=-.94
		peak.pre_gain_db=.0
		peak.release=.139
		AudioServer.add_bus_effect(0,peak)
	rooms.prepare(self)
func level0(id,amount):
	var i=AudioServer.get_bus_index(id)
	if i<0:return
	AudioServer.set_bus_mute(i,amount<.002)
	AudioServer.set_bus_volume_db(i,linear_to_db(maxf(.0001,clampf(amount,.0,1.))))
func levels(all0,sounds,music,environment):
	level0("Master",all0)
	level0(BUS_SCORE,music)
	level0(BUS_PLAYER,sounds)
	for channel in rooms.ROOMS:level0(channel,sounds)
	level0(BUS_UI,sounds)
	level0(BUS_WORLD,environment)

func setup(assets,runner,crowd,weather,impressions,sun):
	bank=assets
	player=runner
	actors=crowd
	world=weather
	sky=sun
	rng.randomize()
	master()
	theme=AudioStreamPlayer.new()
	add_child(theme)
	theme.bus=BUS_SCORE
	theme.finished.connect(piece_over)
	for j in 16:
		var channel=AudioStreamPlayer.new()
		add_child(channel)
		pool.append(channel)
	for j in 17:
		var source=AudioStreamPlayer3D.new()
		source.unit_size=6.5
		source.max_distance=58.
		source.max_db=.0
		source.panning_strength=.833
		source.attenuation_filter_cutoff_hz=7324.
		add_child(source)
		spatial.append(source)
	for id in Bank.LOOPS:
		if not bank.files.has(id):continue
		var stem
		if id in ["coals","saphi","hover"]:
			stem=AudioStreamPlayer3D.new()
			stem.attenuation_model=AudioStreamPlayer3D.ATTENUATION_DISABLED
			stem.panning_strength=.681
			stem.attenuation_filter_db=.0
		else:stem=AudioStreamPlayer.new()
		add_child(stem)
		stem.bus=BUS_WORLD
		stem.volume_db=-80.
		stem.stream=bank.files[id]
		stem.play(rng.randf()*stem.stream.get_length())
		loopers[id]=stem
		level[id]=.0
	impressions.step_sound.connect(step_at)
	impressions.drink.connect(sip)
	impressions.sluice.connect(on_stream)
	actors.wings.connect(wings)
	actors.field_cue.connect(work_plot)
	passers.setup(self,BUS_WORLD)
	actors.foot_sound.connect(passing)
	player.call_sound.connect(call_puma)
	player.leap.connect(leap)
	player.shed_water.connect(shake_off)
	primed=true
func sample(key):
	if not Bank.FAMILIES.has(key):return key
	var count:int=Bank.FAMILIES[key]
	var n=rng.randi_range(0,count-1)
	if last.has(key) and last[key]==n:n=(n+1)%count
	last[key]=n
	return key+str(n)
func direct(key,strength0=1.,pitch=1.,to_bus=BUS_PLAYER):
	if not primed or not active:return
	var id=sample(key)
	if not bank.files.has(id):return
	var channel=pool[pool_head]
	pool_head=(pool_head+1)%pool.size()
	channel.stream=bank.files[id]
	channel.pitch_scale=pitch
	channel.volume_db=linear_to_db(maxf(.001,strength0))
	channel.bus=to_bus
	channel.play()
func emit(key,point:Vector3,strength0=1.,pitch=1.):
	if not primed or not active:return
	var id=sample(key)
	if not bank.files.has(id):return
	var source=spatial[space_head]
	space_head=(space_head+1)%spatial.size()
	source.stream=bank.files[id]
	source.pitch_scale=pitch
	source.volume_db=linear_to_db(maxf(.001,strength0))
	source.bus=BUS_WORLD
	source.position=point
	source.play()
func cue(what="accept"):
	var t=Time.get_ticks_msec()
	if what=="wood" and t-click_delay<67:return
	click_delay=t
	direct(what,.218 if what=="wood" else .526,rng.randf_range(.986,1.014),BUS_UI)
func player_bus()->String:
	return rooms.route(player,BUS_PLAYER,world.indoor)
func step_at(_pt,speed,ground,force):
	if not play_sounds:return
	var v=clampf(speed/10.,.13,1.)
	var local=.24+.326*v
	if player.ctrl>.4:local*=.594
	if ground=="water":local*=.821
	if ground=="wool":local*=.823
	var stretch=rng.randf_range(.917,1.079)
	if force>.25:
		local+=.174*force
		stretch*=.74
	if ground=="rill":
		direct("stone",local*.346,stretch,BUS_PLAYER)
		direct("water",local*.501,stretch*1.32,BUS_PLAYER)
	else:
		direct(ground,local,stretch,player_bus())
	footsteps+=1
func passing(at:Vector3,scale_m:float,camelid:bool,bare:bool):
	if not play_sounds or not primed or paused or scene_volume<.582:return
	passers.play(bank,player,at,scale_m,camelid,bare,actors.time,sky.rain)
func work_plot(kind:String,point:Vector3,gain:float):
	if not play_sounds or paused or scene_volume<.582:return
	var pitch=rng.randf_range(.993,1.007) if kind=="row" else rng.randf_range(.939,1.075)
	emit(kind,point,gain*(1.-.7*world.indoor),pitch)

func on_stream(point:Vector3,strength0:float):
	if not play_sounds:return
	emit("water",point,.164*strength0,rng.randf_range(.803,1.059))
func sip():
	if not play_sounds:return
	direct("lap",rng.randf_range(.209,.285),rng.randf_range(.968,1.051),player_bus())
func leap():
	if not play_sounds:return
	direct("breath",.436,rng.randf_range(.94,1.023),player_bus())
	pant_delay=.721
func shake_off():
	if not play_sounds:return
	direct("shake",.461,rng.randf_range(.981,1.019),player_bus())
func call_puma():
	if not play_sounds:return
	direct("puma",.618,rng.randf_range(.95,1.057),player_bus())
	pant_delay=2.
	calls+=1
func wings(p):
	if not play_sounds or flap_delay>0.:return
	emit("wings",p,.577,rng.randf_range(.878,1.137))
	flap_delay=.417

func piece_over():
	pause_between=rng.randf_range(26.,67.)
	if chosen_music=="light":pause_between=7.1
	last_theme=playing
	playing=""
func track_for(pos:Vector3):
	if chosen_music!="":return chosen_music
	if sky.night>.382:return "milkyway"
	if pos.z< -497. or pos.y>70.:return "highland"
	if world.distance_river<45. or pos.z>514.:return "watercourse"
	return "roads"
func start_piece(id):
	if not bank.files.has(id):return
	theme.stop()
	playing=id
	theme.volume_db=-70.
	music_clock=.0
	theme.stream=bank.files[id]
	theme.play()
	volume=0.
func start_menu():
	chosen_music="light"
	if playing=="":start_piece("light")
	music_scale=.919
	play_sounds=false
func explore():
	chosen_music=""
	play_sounds=true
	music_scale=.532
func set_paused(on:bool):
	paused=on
	play_sounds=not on and chosen_music==""
func settle():
	flap_delay=1.
	llama_delay=2.
	song_delay=rng.randf_range(.934,4.65)
	pant_delay=1.1
	passers.reset()
	for speaker in spatial:speaker.stop()
	rooms.prior=Vector3.INF
	for k in ["coals","saphi","voices","hover","thatch"]:
		if level.has(k):
			level[k]=.0
			settle_loop(k)
func music(dt):
	music_clock+=dt
	if playing=="":
		pause_between-=dt
		if pause_between<.0 and scene_volume>.31 and not paused:
			var which=track_for(player.global_position)
			if which==last_theme:
				var order=[]
				if sky.daylight<.4:order=["watercourse","highland","milkyway"]
				else:order=["light","roads","watercourse","highland"]
				order.erase(which)
				which=order[rng.randi_range(0,order.size()-1)]
			start_piece(which)
		return
	var target=.64*music_scale*scene_volume*(1.-pause_weight*.32)
	if chosen_music=="" and music_clock>27. and playing=="milkyway" and sky.daylight>.82:
		target=.0
	if music_clock>36. and playing=="roads" and sky.night>.58:target=.0
	volume=lerpf(volume,target,1.-exp(-dt*(2.3 if music_clock<3. else .714)))
	theme.volume_db=linear_to_db(maxf(.0001,volume))
	if target==.0 and volume<.009 and music_clock>34. and scene_volume>.61:
		theme.stop()
		piece_over()
func loop_level(id,target:float,dt:float):
	if not loopers.has(id):return
	var node=loopers[id]
	var goal=target*scene_volume*(1.-pause_weight*.71)
	var prev=level[id]
	var response=3.52 if goal<prev else 1.876
	if id=="hover":response=14.5 if goal<prev else 9.13
	var now=lerpf(prev,goal,1.-exp(-dt*response))
	if goal<=.0 and now<.00002:now=.0
	level[id]=now
	node.volume_db=linear_to_db(maxf(.0000001,now))
	if id=="coals":node.position=world.hearth_pos
	elif id=="saphi":node.position=world.river_pos
func settle_loop(id):
	if loopers.has(id):loopers[id].volume_db=-76.
func advance(dt:float,amount:=1.):
	if not primed or not active:return
	dt=clampf(dt,.0,.2)
	clock+=dt
	scene_volume=lerpf(scene_volume,amount,1.-exp(-dt*4.93))
	pause_weight=lerpf(pause_weight,1. if paused else .0,1.-exp(-dt*4.7))
	music(dt)
	# Keep the camera clear of the sound transition. Only the animal's
	# crossing of the lintel changes how much of the street it hears.
	var inside:=Vector4.ZERO
	if chosen_music=="":inside=rooms.sample(player)
	var air=1.-world.indoor*.743
	if inside.x>.0:
		air=1.-maxf(.44*inside.z,.867*inside.y)
	var high=smoothstep(37.,156.,player.global_position.y)
	var daylight=sky.daylight
	var rain=sky.rain
	loop_level("air",air*(.133+.033*rain+.054*(1.-daylight)),dt)
	loop_level("ridge",air*(.037+.205*high+.151*rain),dt)
	var storm=pow(rain,.784)
	loop_level("rain",(.16+air*.84)*storm*.38,dt)
	loop_level("thatch",(.188*inside.z+.122*inside.y)*storm,dt)
	loop_level("insects",air*.10*sky.night*(1.-rain),dt)
	loop_level("saphi",(.16+.84*air)*.463*pow(smoothstep(33.,1.36,world.distance_river),2.),dt)
	loop_level("coals",.49*world.hearth_gain*pow(smoothstep(14.,1.23,world.distance_hearth),2.),dt)
	loop_level("voices",(.57+.43*air)*(1.-inside.y*.651)*(.256+.076*daylight)*smoothstep(.0,9.,float(actors.close_people)),dt)
	if not actors.cast:return
	# Brief wing hum within a few metres of the flowering shrubs.
	# Fade in and out as the bird backs away or leaves the plant.
	var visit=actors.cast.hummingbirds
	if loopers.has("hover"):
		var close=play_sounds and not paused and visit.near<6.42
		var flutter=.0
		if close:
			var speaker=loopers["hover"]
			speaker.position=visit.source
			speaker.pitch_scale=lerpf(speaker.pitch_scale,visit.beat/12.5,1.-exp(-dt*17.))
			flutter=.211*air*smoothstep(6.42,1.236,visit.near)
		loop_level("hover",flutter,dt)
	var animals=actors.cast.cavies
	var called=cuy_call!=animals.calls
	cuy_call=animals.calls
	var yards=actors.cast.dogs
	var contact=steps_heard!=yards.footfalls
	var dog_call=calls_heard!=yards.warnings
	steps_heard=yards.footfalls
	calls_heard=yards.warnings
	if not play_sounds or paused or scene_volume<.582:return
	if contact and yards.volume>.009:
		emit("trot",yards.pads,yards.volume*air,yards.pitch*rng.randf_range(.901,1.125))
	if dog_call and yards.throat>.014:
		emit("huff",yards.voice,yards.throat*air,yards.pitch*rng.randf_range(.95,1.064))
	if called and animals.vocal_distance<4.15:
		var weight=smoothstep(4.37,1.85,animals.vocal_distance)
		var strength=(.269 if animals.alarm else .189)*(.224+.776*weight)
		emit("scurry" if animals.alarm else "cuy",animals.voice,strength,rng.randf_range(.926,1.071))
	flap_delay-=dt
	pant_delay-=dt
	llama_delay-=dt
	song_delay-=dt
	if pant_delay<.0 and player.real_speed>7.1:
		pant_delay=rng.randf_range(.695,.851)
		direct("breath",.193,rng.randf_range(1.,1.11),player_bus())
	if actors.animal_d<18.4 and llama_delay<=.0:
		llama_delay=rng.randf_range(6.,14.)
		emit("llama",actors.nearby_animal,.397,rng.randf_range(.961,1.093))
	if song_delay<=.0 and daylight>.5 and rain<.73:
		song_delay=rng.randf_range(4.43,11.46)
		var p=actors.nearby_bird
		if actors.bird_d>20.:
			var angle=rng.randf()*TAU
			p=player.global_position+Vector3(sin(angle),.292,cos(angle))*rng.randf_range(14.,27.)
		emit("bird",p,.291*air,rng.randf_range(.871,1.05))
func end():
	if not primed:return
	active=false
	primed=false
	passers.reset(true)
	for channel in pool+spatial+loopers.values()+[theme]:
		channel.stop()
		channel.stream=null
	stopped_at=Time.get_ticks_usec()
