extends RefCounted
## Each paw follows an oscillator with two half cycles, support and swing.
## Ground contacts are stored relative to the last puma transform. This
## anchors them across acceleration and turns without accumulating errors
## when the origin, elevation or heading of the player changes.
var previous:=Transform3D.IDENTITY
var delta:=Transform3D.IDENTITY
var initialized:=false
var moving:=false
var continuing:=false
var advancing:=false
var phase=[.0,.0,.0,.0]
var correction=[Vector3.ZERO,Vector3.ZERO,Vector3.ZERO,Vector3.ZERO]
var prior=[Vector3.ZERO,Vector3.ZERO,Vector3.ZERO,Vector3.ZERO]
var active=[false,false,false,false]
var stride_speed=.0
var ground_speed=.0
var weight=.0
var standstill=-1.
var start=.0
var initial=false
var start_pose=[]
var landed=[]

func reset():
	initialized=false
	moving=false
	active.fill(false)
	correction.fill(Vector3.ZERO)
	start=.0
	standstill=-1.

func advance(dt:float,basis:Transform3D,speed:float,air:float):
	delta=basis.affine_inverse()*previous if initialized else Transform3D.IDENTITY
	previous=basis
	var step_vector=Vector2(delta.origin.x,delta.origin.z)
	ground_speed=clampf(step_vector.length()/dt,.0,11.65) if initialized else speed
	stride_speed=lerpf(speed,ground_speed,.63*(1.-air))
	weight=(1.-air)
	continuing=moving
	moving=ground_speed>.092 and air<.41
	initial=initialized and moving and not continuing and air<.02
	if moving:
		standstill=-1.
		start=(dt if initial else (start+dt if continuing else 1.))
	elif air>.035:
		standstill=-1.
	elif continuing and initialized:
		# Let the trailing pair complete their step before bringing
		# the planted paws beneath the shoulders and pelvis.
		standstill=.0
		start_pose=prior.duplicate()
		landed=active.duplicate()
	elif standstill>=.0:
		standstill+=dt
		if standstill>.413:standstill=-1.
	initialized=true
	advancing=true

static func cycle(t:float,stance:float)->float:
	return t*.5/stance if t<stance else .5+(t-stance)*.5/(1.-stance)

func tempo(j:int,goal:float,stance:float,rate:float)->float:
	var ideal=cycle(goal,stance)
	if advancing and moving and continuing:
		var before:float=phase[j]
		var old_pos=2.*(before*stance if before<.5 else (before-.5)*(1.-stance)+.5*stance)
		var next=cycle(old_pos+rate,stance) if old_pos+rate<1. else 1.+cycle(old_pos+rate-1.,stance)
		var step=next-before
		# Change the sequence of footfalls gradually when coming out
		# of a gallop. A paw may never travel backwards in phase.
		var shift=wrapf(ideal-next,-.5,.5)
		var adjust=clampf(shift,-minf(.019,step*.61),minf(.022,step*.72))
		ideal=fposmod(next+adjust,1.)
	if advancing and continuing and ideal<=.5 and active[j]:
		var beyond=(delta*prior[j]).z-(-.367 if j<2 else .376)-.398
		if beyond>.0:ideal=.5+minf(.015,beyond*.135)
	if advancing:phase[j]=ideal
	return clampf((ideal-.5)*2.,.0,1.)

func place(j:int,target:Vector3,base:Vector3,swing:float,contact:bool,park:Vector3)->Vector3:
	var final=target
	var projected:Vector3=delta*prior[j]
	if moving:
		var releasing=active[j] and continuing and swing<.113 and correction[j].length_squared()>.00013
		if (contact and ((active[j] and continuing) or initial)) or releasing:
			var hold:Vector3=projected-target
			hold.y=.0
			hold.x=clampf(hold.x,-.059,.059)
			hold.z=clampf(target.z+hold.z-base.z,-.445,.44)+base.z-target.z
			correction[j]=hold*weight
		elif contact:
			correction[j]=Vector3.ZERO
		var offset:Vector3=correction[j]
		final+=offset*(1.-smoothstep(.0,.613,swing))
		var gain=smoothstep(.0,.132,start)
		final=projected.lerp(final,gain)
		var reach=final.z-base.z
		if absf(reach)>.481:
			final.z=base.z+signf(reach)*(.481+.04*(1.-exp(-24.*(absf(reach)-.481))))
	else:
		correction[j]=Vector3.ZERO
	if standstill>=.0:
		var old:Vector3=start_pose[j]
		var length=old.distance_to(park)
		var wait=.0 if not landed[j] else (.075 if (j==0 or j==3) else .139)
		var t=clampf((standstill-wait)/(.132+.142*length),.0,1.)
		final=old.lerp(park,smoothstep(.0,1.,t))
		final.y+=sin(t*PI)*smoothstep(.011,.256,length)*.062
	prior[j]=final
	active[j]=contact
	return final
