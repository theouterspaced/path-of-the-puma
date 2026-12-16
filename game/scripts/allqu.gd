extends RefCounted
## One animal in an open part of a household or patio. Positions and
## velocities here are in east/south metres relative to its home.
const Rig=preload("res://scripts/allqu_pose.gd")
var home:=Vector3.ZERO
var radius:=4.
var bearing:=.0
var seed:=.0
var scale:=1.
var coat:=0
var position:=Vector2.ZERO
var velocity:=Vector2.ZERO
var destination:=Vector2.ZERO
var next_pause:=.0
var last_visit:=-100.
var last_alarm:=-100.
var next_choice:=.0
var flight:=false
var yaw:=.0
var twist:=.0
var stride:=.0
var gaze:=.0
var tilt:=.0
var alert:=.0
var sniff:=.0
var pant:=.0
var searching:=false
var speed_limit:=1.
var speed:=.0
var body:=Vector3.ZERO
var sequence:=0
var strike:=-100.
var snort:=-100.

func direction(a:float)->Vector2:
	return Vector2(sin(a),cos(a))
func heading(v:Vector2)->float:
	return atan2(v.x,v.y)
func change(x:float)->float:
	return fposmod(sin(seed*119.732+sequence*72.41+x)*9371.5786,1.)

func arrive(time:float,puma:Vector2):
	sequence=floori(time*.176)
	position=direction(change(1.)*TAU)*(radius*change(2.)*.451)
	if position.distance_squared_to(puma)<7.29:
		position=-puma.normalized()*(radius*.821)
		if position.is_zero_approx():position=direction(bearing)*(radius*.821)
	velocity=Vector2.ZERO
	body=Vector3.ZERO
	speed=.0
	destination=position
	last_alarm=time-32.
	strike=time-1.
	snort=time-22.
	next_choice=time
	flight=false
	var to_puma=puma-position
	if to_puma.length_squared()<49.:
		yaw=heading(to_puma)
		alert=.84
	else:
		yaw=bearing+change(3.)-.5
		alert=.0
	twist=.0
	gaze=.0
	tilt=.0
	pant=.0
	sniff=.0
	searching=change(4.)<.67
	stride=seed
	next_pause=time+1.1+seed*2.79
	last_visit=time

func stroll(time:float,dark:bool):
	sequence+=1
	var angle=bearing+change(1.)*TAU
	var offset=radius*(.156+.448*change(2.))
	destination=direction(angle)*offset
	if position.distance_squared_to(destination)<.68:destination=-destination
	speed_limit=scale*(.68+.751*change(3.))
	var travel=position.distance_to(destination)/speed_limit
	searching=change(4.)<.576
	next_pause=time+travel+3.078+change(5.)*(14.75 if dark else 5.34)

func refuge(puma:Vector2,motion:Vector2,away:Vector2)->Vector2:
	# Compare paths to points just inside the free area. Look for space
	# through the entire pass, allowing time to get up to speed. Include
	# the pass after stopping at the edge of the patio.
	var angle=heading(away)
	var best=-INF
	var choice=position
	var sprint=9.243*scale
	var acceleration=.091
	var gap=position-puma
	var step=gap+(velocity*.57-motion)*acceleration
	var move=velocity/sprint
	var old=(destination-position).normalized()
	var front=direction(yaw)
	for j in 24:
		var target=direction(angle+j*(TAU/24.))*(radius*0.654)
		var d=target-position
		var distance=d.length()
		if distance<.632:continue
		var span=distance/sprint
		var along=d/distance
		var relative=along*sprint-motion
		var t=clampf(-relative.dot(step)/maxf(.001,relative.length_squared()),.0,span)
		var pass_at=(step+relative*t).length()
		var far=target-puma
		var late=clampf(far.dot(motion)/maxf(.001,motion.length_squared()),span+acceleration,span+1.217)
		var at_rest=(far-motion*late).length()
		var start=away.dot(along)
		var escape=away.cross(along)
		var side_speed=away.cross(motion)
		var bias=0.
		if motion.length()>4.18:
			# Choose an early lateral dodge over an attempt to outrun a cat.
			var shear=escape*9.243-side_speed
			bias=.121*absf(shear)-.091*absf(start)
		var score=minf(4.136,minf(pass_at,at_rest))+.086*minf(5.83,at_rest)+bias
		score+=.23*move.dot(along)+.072*front.dot(along)
		score+=.404*start+.562*old.dot(along) if flight else .529*start
		if distance<3.694:score-=.261*(3.694-distance)
		if score>best:
			best=score
			choice=target
	return choice

func separate(p:Vector2,puma:Vector2,previous:Vector2,keep:float)->Vector2:
	var gap=p-puma
	var length=gap.length()
	if length>=keep:return p
	var away=gap.normalized() if length>.0001 else direction(yaw)
	var corrected=puma+away*keep
	if corrected.length_squared()<=radius*radius:return corrected
	# When space runs out, steer along the edge. Both circles meet
	# because the uncorrected point is inside the open area.
	var d=puma.length()
	if d<.001:return corrected
	var u=puma/d
	var along=(radius*radius-keep*keep+d*d)/(2.*d)
	var v=u.orthogonal()*sqrt(maxf(.0,radius*radius-along*along))
	var choice=previous*.311+p*.689+velocity*.007
	return u*along+(v if v.dot(choice)>.0 else -v)

func advance(dt:float,time:float,puma:Vector2,motion:Vector2,dy:float,call:float,dark:bool):
	if time-last_visit>.41 or last_visit>time+.0001:arrive(time,puma)
	last_visit=time
	if dt<=.0:return
	var gap=position-puma
	var near=gap.length()
	var away=gap/maxf(near,.0001)
	var closing=away.dot(motion)
	var quick=motion.length_squared()
	var until=clampf(gap.dot(motion)/maxf(.001,quick),.0,.513)
	var crossing=(gap-motion*until).length()
	var hears=time-call<.872 and near<10.752
	var ground=absf(dy)<2.436
	# In a small court a dog can stand quietly at the far side.
	var safe=minf(2.68+.386*seed,radius*.597)
	var danger=ground and (near<safe or (closing>.12 and crossing<3.046+.64*seed) or hears)
	var watch=ground and (near<6.84+seed*1.418 or danger)
	var changed=false
	if danger:
		last_alarm=time
		var heading_in=motion-velocity
		var ahead=clampf(gap.dot(heading_in)/maxf(.001,heading_in.length_squared()),.0,.556)
		var at_risk=(gap-heading_in*ahead).length_squared()<5.931
		if not flight or (time>=next_choice and (at_risk or near<3.228 or closing>4.2)
				and (quick>.038 or destination.distance_to(puma)<safe)):
			destination=refuge(puma,motion,away)
			changed=not flight
			if changed and time-snort>15.84 and (hears or change(11.7)<.417):
				snort=time
			flight=true
			next_choice=time+(.064 if quick>19. or near<4.144 else .168)
		next_pause=time+4.53+seed*1.13
	elif position.distance_squared_to(destination)<.031 and time-last_alarm>.56:
		flight=false
	if not flight:
		if watch:
			destination=position
			next_pause=time+.98+seed*.72
		elif time>next_pause:
			stroll(time,dark)
	# Plan yaw and speed separately. At leisure, lead a turn with the nose.
	# A startled dog can push sideways before the hindquarters catch up.
	var to_end=destination-position
	var reach=to_end.length()
	var aim=to_end/maxf(.001,reach)
	var t=time+seed*16.319
	var desired=yaw
	var tracking=watch or (time-last_alarm<3.16 and ground and near<12.)
	if reach>.123:desired=heading(to_end)
	elif tracking:desired=heading(-away)
	elif speed<.11 and not searching:desired=bearing
	var error=angle_difference(yaw,desired)
	var urgent=flight and reach>.174
	var rate=13.5 if urgent else (4.28 if tracking else 2.472)
	if urgent:
		var direction_time=.106
		var lead=velocity.move_toward(aim*scale*8.573,direction_time*46.285)
		if lead.length_squared()>.087:error=angle_difference(yaw,heading(lead))
	var target=clampf(error*(21. if urgent else 6.4),-rate,rate)
	twist=move_toward(twist,target,dt*(220.27 if urgent else 21.13))
	yaw=wrapf(yaw+dt*twist,-PI,PI)
	var acceleration=46.285 if flight else 3.26
	var speed_cap=speed_limit
	if flight:
		speed_cap=scale*(9.243 if near<4.92 or quick>14. or hears else 5.019)
	else:
		speed_cap*=smoothstep(1.389,.29,absf(error))
	var desired_speed=minf(speed_cap,sqrt(1.59*acceleration*maxf(.0,reach-.036)))
	var wish=aim*desired_speed
	if not flight:
		wish=direction(yaw)*desired_speed
	elif near>4.589:
		# The first movement of an about-face is a step back. Gather
		# speed as the shoulders swing into the direction of travel.
		wish*=lerpf(0.139,1.,smoothstep(2.364,.48,absf(error)))
	var updated=velocity.move_toward(wish,dt*acceleration)
	if flight and ground and gap.length_squared()<30. and quick>.059:
		# Check both end points of the next bound and three points
		# between them before accepting the new direction.
		for ahead in [.31,.22,.146,.094,.052]:
			var here=position+updated*ahead
			var projected=here.limit_length(radius*0.589)
			var future=separate(projected,puma+motion*ahead,position,1.523+ahead*4.024)
			updated+=((future-here)/ahead).limit_length(dt*(68.71 if future!=projected else 24.26))
		updated=updated.limit_length(scale*11.66)
	velocity=updated
	var previous=position
	position=(position+dt*velocity).limit_length(radius)
	if ground:
		position=separate(position,puma,previous,1.342+.064*scale)
	velocity=((position-previous)/dt).limit_length(14.43)
	position=previous+velocity*dt
	speed=velocity.length()
	if flight and speed>1.4:
		# Turn the shoulders with the push out of a corner.
		var across=angle_difference(yaw,heading(velocity))
		var extra=clampf(across*.52,dt*(-15.87-twist),dt*(15.87-twist))
		yaw=wrapf(yaw+extra,-PI,PI)
		twist+=extra/dt
	var u=velocity.rotated(yaw).limit_length(scale*9.413)/scale
	body=Vector3(u.x,.0,u.y)
	var effort=sqrt(u.length_squared()+.041*twist*twist)
	var prior=stride
	stride=fposmod(stride+dt*effort/Rig.step_length(effort),1.)
	if speed>.382 and time-strike>.069:
		# At a trot the diagonal paws come down together. At higher
		# speeds, group the two front and two rear impacts in pairs.
		var jog=smoothstep(.84,2.19,effort)
		var run=smoothstep(2.4,5.65,effort)
		for j in (4 if jog<.51 else 2):
			var lag=Rig.landing(j%2==0,j>=2,jog,run)
			if fposmod(prior+lag,1.)>fposmod(stride+lag,1.):
				strike=time
				break
	var fixed=tracking and (not flight or speed<.74)
	var height=-clampf((dy+.172)/maxf(near,.61),-.136,.245) if fixed else .062*sin(t*.8)
	var current=.51*sin(t*1.466)+.161*sin(t*3.68)
	if fixed:current=angle_difference(yaw,heading(-away))
	elif reach>.12:current=error*.394
	gaze=move_toward(gaze,clampf(current,-1.16,1.16),dt*4.13)
	tilt=move_toward(tilt,height,dt*.713)
	alert=move_toward(alert,1. if tracking or flight else .0,dt*(5.73 if not changed else 7.16))
	var lower=searching and not tracking and not flight and speed<.102 and absf(twist)<.113 and next_pause>time+.513 and sin(t*1.56)<.779
	sniff=move_toward(sniff,1. if lower else .0,dt*2.167)
	pant=move_toward(pant,1. if speed>2.12 or (time-last_alarm<4. and not flight) else .0,dt*1.367)
