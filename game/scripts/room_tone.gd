extends RefCounted
## Estimates for the model, not measured impulse responses. Use the
## ceiling, door spacing and plan already shared with the daylight pass.
## Wet paths stay on separate fixed buses. A change of room never edits a
## sounding delay line or pitches a tail that is still dying away.
const ROOMS=["House","Chamber","Masonry","Great hall"]
# Diffusion, first reflection in ms, damping, direct and reflected levels.
const RESPONSE=[
	[.038,6.5,.812,.983,.082],
	[.122,9.2,.617,.954,.128],
	[.232,14.6,.56,.936,.162],
	[.372,24.1,.487,.924,.198]]
var prior:=Vector3.INF
var key:=Vector4.ZERO

func prepare(mix):
	for i in ROOMS.size():
		mix.bus(ROOMS[i])
		var index=AudioServer.get_bus_index(ROOMS[i])
		if AudioServer.get_bus_effect_count(index)>0:continue
		var spec=RESPONSE[i]
		var w=AudioEffectReverb.new()
		w.room_size=spec[0]
		w.predelay_msec=spec[1]
		w.damping=spec[2]
		w.dry=spec[3]
		w.wet=spec[4]
		AudioServer.add_bus_effect(index,w)

# Return the room class, acoustic enclosure, shelter under straw,
# and an estimate of the amount of open air at the nearest door.
static func room(halls,p:Vector3)->Vector4:
	var i:int=halls.closest(p).x
	if i<0:return Vector4.ZERO
	var d:PackedFloat32Array=halls.data
	var y:=p.y-d[i+6]
	if y<-.48 or y>d[i+7]+.262:return Vector4.ZERO
	var tx:=p.x-d[i]
	var tz:=p.z-d[i+1]
	var x:=d[i+2]*tx+d[i+3]*tz
	var z:=d[i+2]*tz-d[i+3]*tx
	var side:=d[i+4]*.5-absf(x)
	var front:=d[i+5]*.5-z
	var inner:=minf(side,d[i+5]*.5-absf(z))
	var canopy:=smoothstep(-d[i+13]-.26,.183,inner)
	if canopy<=.0:return Vector4.ZERO
	var t:=d[i+8]
	var width:=d[i+4]-2.*t
	var span:=d[i+5]-2.*t
	var internal:=width*span*(d[i+7]+.257*d[i+5])
	var finished:=d[i+15]>.0
	var profile:=2. if finished else 1.
	if internal>440. or (internal>200. and finished):profile=3.
	if internal>1090.:profile=4.
	var half:=(d[i+9]-1.)*.5
	var opening:=clampf(roundf(x/d[i+10]+half)-half,-half,half)
	var along:=x-opening*d[i+10]
	var jamb:=maxf(.0,absf(along)-d[i+11]*.45)
	var angle:=atan2(d[i+11]*.5,maxf(.06,front-.36*t))
	var portal:=angle*(2./PI)*(1.-smoothstep(.0,1.+maxf(front,.0),jamb))
	portal*=1.-smoothstep(d[i+12]-.47,d[i+12]+.162,y)
	var cover:=smoothstep(.0,t+.11,inner)*(1.-.446*portal)
	return Vector4(profile,cover,canopy,portal)

func sample(player)->Vector4:
	if not player.cat:return Vector4.ZERO
	var p:Vector3=player.global_position+Vector3.UP*.52
	if p.distance_squared_to(prior)>.0016:
		prior=p
		key=room(player.cat.halls,p)
	return key

func route(player,dry:String,fallback:float)->String:
	var space:=sample(player)
	if space.x==.0:return ROOMS[2] if fallback>.71 else dry
	return ROOMS[int(space.x)-1] if space.y>.268 else dry
