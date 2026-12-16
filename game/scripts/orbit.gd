extends Camera3D
## Third-person orbit. The pivot follows the chest, with stronger damping
## in the vertical axis. A small sphere tests the whole camera path each tick.
var runner
var cat
var yaw:=0.
var elevation:=.21
var distance:=3.41
var desired_distance:=3.41
var sweep:=PhysicsShapeQueryParameters3D.new()
var ball:=SphereShape3D.new()
var ray:=PhysicsRayQueryParameters3D.new()
var anchor:=Vector3.ZERO
var focus:=Vector3.ZERO
var boom:=3.5
var horizontal:=Vector3.ZERO
var motion:=Vector2.ZERO
var sensitivity:=1.
var invert:=false
var automatic:=true
var influence:=0.
var friction:=0.
var normal_fov:=62.
var reduced:=false
var photo:=false
var drone:=Vector3.ZERO
var ease:=0.
var radius:=.156
var prior:={}
var lower:=.038
var anchored:=false
var climb_bias:=.0
var correction:=0.
var aim_bias:=.0
var pitch_offset:=.0
var previous_look:=Vector2.ZERO
var turning:=Vector2.ZERO
var headwater:=false
var outlet=null

func setup(player,book):
	runner=player
	cat=book
	near=.054
	far=32200.
	fov=normal_fov
	glass.radius=.103
	eye.shape=glass
	eye.collision_mask=1
	ball.radius=radius
	sweep.shape=ball
	sweep.collision_mask=1
	sweep.margin=.012
	ray.collision_mask=1
	ray.hit_back_faces=true
	make_current()

func snap(heading:float,pitch:=.205):
	yaw=heading
	elevation=pitch
	anchor=runner.global_position+Vector3.UP*1.002
	distance=desired_distance
	correction=.0
	aim_bias=.0
	pitch_offset=.0
	previous_look=Vector2(yaw,elevation)
	turning=Vector2.ZERO
	passage=.0
	boom=distance
	motion=Vector2.ZERO
	friction=1.25
	influence=0.
	fov=normal_fov
	drone=Vector3.ZERO
	anchored=true
	advance(0.,true)
	reset_physics_interpolation()

func rotate_view(by:Vector2):
	if by==Vector2.ZERO:return
	if photo:
		# At long focal lengths, keep a small motion of the mouse or
		# right stick proportional to its displacement on the screen.
		by*=minf(1.,tan(deg_to_rad(fov)*.5)/.55)
	friction=2.92
	yaw=wrapf(yaw-by.x,-PI,PI)
	elevation=clampf(elevation+(-by.y if invert else by.y),-1.27,1.32)

func drag(amount:Vector2):
	rotate_view(amount*sensitivity*.00278)

func wheel(steps:float):
	desired_distance=clampf(desired_distance*exp(-steps*.115),.86 if photo else 1.79,16.5 if photo else 7.5)

func search() -> Vector2:
	return Vector2(wrapf(runner.yaw-yaw,-PI,PI)*.28,clampf(.21-elevation,-.43,.41)*.53)

func direction(input:Vector2)->Vector3:
	return Basis(Vector3.UP,yaw)*Vector3(input.x,0.,input.y)

func recenter():
	friction=0.
	ease=.53

func set_photo(now:bool):
	if now==photo:return
	photo=now
	drone=Vector3.ZERO
	if now:
		prior={ "distance":desired_distance, "yaw":yaw, "elevation":elevation }
	else:
		desired_distance=prior.distance
		snap(prior.yaw,prior.elevation)

func fly(dt:float,input:Vector3,fast:bool):
	var d=(basis*Vector3(input.x,0.,input.z)+Vector3.UP*input.y)
	if d.length_squared()<.000001:return
	var center=runner.global_position+Vector3.UP*.545
	var step=(drone+d.limit_length()*(9.45 if fast else 2.83)*dt).limit_length(25.)-drone
	if step.length_squared()<.000001:return
	var state=get_world_3d().direct_space_state
	sweep.transform=Transform3D(Basis.IDENTITY,center+drone)
	sweep.motion=step
	var cast=state.cast_motion(sweep)
	if cast.size()>=2:step*=maxf(.0,cast[0]-.004)
	drone+=step
	var at=center+drone
	drone.y+=maxf(.0,cat.height(at.x,at.z)+.175-at.y)

# A shape cast can exclude a whole concave surface when the camera
# pivot is already close to it. Check the near plane independently.
var eye=PhysicsShapeQueryParameters3D.new()
var glass=SphereShape3D.new()
var previous_arm:=Vector3.ZERO
var manual:=Vector2.ZERO
var previous_angle:=Vector2.ZERO

func sheltered(start:Vector3,from:Vector3,desired:Vector3)->bool:
	if intersects(desired):return false
	ray.from=start
	ray.to=desired
	var state=get_world_3d().direct_space_state
	if not state.intersect_ray(ray).is_empty():return false
	ray.from=from
	if not state.intersect_ray(ray).is_empty():return false
	return true

# The camera may rise past a low parapet or retract behind a jamb.
# Keep these corrections separate from the player's own orbit input.
func steady(center:Vector3,arm:Vector3,dt:float,hard:bool)->Vector3:
	var desired=arm
	var turn=Vector2(angle_difference(previous_angle.x,yaw),elevation-previous_angle.y)
	if dt>.0 and not hard and not photo and previous_arm!=Vector3.ZERO and turn.length()<.146:
		var from=previous_arm.rotated(Vector3.UP,turn.x)
		var change=arm-from
		var high=dt*8.21+absf(turn.y)*from.length()
		# At a low parapet let a rising eye clear the top in time,
		# especially as the cat stops beside the masonry.
		if outdoors and correction>.209 and change.y>.0:
			high+=dt*3.67*smoothstep(.209,.455,correction)
		var far=dt*(9.09+minf(from.length(),4.)*1.784+5.68*smoothstep(.29,.764,change.length()))+turn.length()*from.length()*.346
		if absf(change.y)>high or change.length_squared()>far*far:
			# At steep elevation the vertical motion is mostly the
			# retraction under a roof. Preserve the clearance angle.
			var tilt=absf(sin(elevation))
			var angle=smoothstep(.302,.501,tilt)
			var side=change
			var slope=high+angle*dt*19.2
			side.y=clampf(side.y,-slope,slope)
			far=maxf(far,dt*(12.379+14.03*angle))
			far=maxf(far,dt*(12.379+6.34*crossing))
			# When rounding a grazing corner the incoming arm may
			# already be shorter than the last safe position.
			if outdoors and from.length()-arm.length()>.21 and runner.real_speed<5.7:
				far=maxf(far,dt*lerpf(14.2,23.76,smoothstep(.217,.401,from.length()-arm.length())))
			var start=from+side.limit_length(far)
			for j in 4:
				var option=start.lerp(arm,j*.25)
				if sheltered(center,position,center+option):
					desired=option
					break
		# A falling shoulder can still see the player-side face of a fork
		# when the smoothed pivot no longer can. Draw in on that line
		# while ensuring the previous and new eye positions are connected.
		var reach=dt*21.883+turn.length()*from.length()
		var breast=runner.coat.global_position+Vector3.UP*(.469-.111*influence)
		# In the angle under a spout a small movement close to the
		# shoulders has a much larger effect on the view.
		if headwater:
			var clear=position.distance_to(breast)
			reach*=.497+.503*smoothstep(.642,1.243,clear)
			# Ease around the shoulder on leaving the water. Once very
			# close, leave room to draw back before the next stride.
			if not runner.in_water:reach=minf(reach,maxf(.212,clear*(dt*9.35+turn.length())))
		var end=center+desired
		# As the shoulders rise out of a basin the orbit can tilt up
		# at the same time. Limit the combined lift over free water.
		if headwater and elevation<.641 and runner.air<.092 and end.y>position.y+10.12*dt and not hard:
			var lower=end
			lower.y=position.y+10.12*dt
			if sheltered(breast,position,lower):
				end=lower
				desired=end-center
		var trace=false
		if position.distance_squared_to(end)>reach*reach:
			trace=true
		else:
			ray.from=end
			ray.to=breast
			trace=not get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
		if trace:
			desired=trace_subject(breast,position,end,reach)-center
		# At the very end of the arm even a short sidestep can otherwise
		# whip the viewing direction around the animal in a single tick.
		var close_arm=center+desired-breast
		var span=close_arm.length()
		if span<1.472 and span>.071:
			var axis=close_arm/span
			var lag=basis.z.angle_to(axis)
			var space=deg_to_rad(fov)*.299+dt*5.143+turn.length()
			if lag>space and lag<2.27:
				var bearing=basis.z.slerp(axis,space/lag).normalized()
				for factor in [1.,.857,.693,.538]:
					var alternate=breast+bearing*(span*factor)
					if alternate.distance_squared_to(position)<reach*reach*1.308 and sheltered(breast,position,alternate):
						desired=alternate-center
						break
	manual=turn
	previous_angle=Vector2(yaw,elevation)
	previous_arm=desired
	return desired

func intersects(p:Vector3)->bool:
	eye.transform=Transform3D(Basis.IDENTITY,p)
	return not get_world_3d().direct_space_state.intersect_shape(eye,1).is_empty()

func skirt(point:Vector3,arm:Vector3)->Vector3:
	# Let the eye slide on the underside of a steep eave while the
	# arm extends. The pivot may be touching that very same surface.
	var result=point+arm
	var state=get_world_3d().direct_space_state
	for j in 4:
		eye.transform=Transform3D(Basis.IDENTITY,result)
		var touch=state.get_rest_info(eye)
		if not touch:break
		var normal:Vector3=touch.normal
		var edge:Vector3=touch.point
		var push=glass.radius+.016-(result-edge).dot(normal)
		result+=normal*maxf(push,.013)
	if not intersects(result) and result.distance_to(point+arm)<.392:
		ray.from=point
		ray.to=result
		if state.intersect_ray(ray).is_empty():return result-point
	return Vector3.ZERO

func keep_clear(point:Vector3,shift:Vector3)->Vector3:
	if not intersects(point+shift):return shift
	var edge=skirt(point,shift)
	if edge!=Vector3.ZERO:return edge
	var reach=shift.length()
	var dir=shift.normalized()
	var lo=reach
	var hi=lo
	for j in 14:
		lo=maxf(.016,lo-maxf(.063,reach*.077))
		if not intersects(point+dir*lo):
			for k in 4:
				var mid=(lo+hi)*.5
				if intersects(point+dir*mid):hi=mid
				else:lo=mid
			return dir*maxf(.016,lo-.009)
		hi=lo
		if lo<=.016:break
	return shift

func limit(from:Vector3,dir:Vector3,len_m:float)->float:
	var state=get_world_3d().direct_space_state
	sweep.transform=Transform3D(Basis.IDENTITY,from)
	sweep.motion=dir*len_m
	var hit=state.cast_motion(sweep)
	var safe=len_m*hit[0] if hit.size()>=2 else len_m
	# Some concave faces can start inside the sweep.
	if safe>=len_m*.99:
		ray.from=from
		ray.to=from+dir*len_m
		var test=state.intersect_ray(ray)
		if test:safe=maxf(.05,from.distance_to(test.position)-radius)
	return minf(len_m,maxf(.064,safe-.022))

func ledge_clearance(origin:Vector3,eye:Vector3)->float:
	# A low wall can lie below the boom but still hide the cat. Probe
	# the lower chest and find a higher viewpoint if that line is blocked.
	ray.from=origin
	ray.to=eye
	var world=get_world_3d().direct_space_state
	if world.intersect_ray(ray).is_empty():return .0
	var extra=.57
	for k in 6:
		ray.to=eye+Vector3.UP*extra
		if world.intersect_ray(ray).is_empty():return extra+.16
		extra+=.46
	return 2.92

var unobstructed:=Vector3.ZERO

func draw_in(dist:float,angle:float)->float:
	var ease_in=minf(5.937*dist,1.37+boom*7.82)
	var catch_up=smoothstep(.044,.257,angle)
	return minf(32.25,lerpf(ease_in,maxf(ease_in,dist*4.68),catch_up))

# At a low parapet the eye may clear the stone even when the camera's
# support sphere just touches it. Prefer a few degrees of upward travel
# over collapsing several metres of the arm. This allowance is only
# predictive. The final direction is always checked at its true height.
var bank_lift:=.0
var outdoors:=true
var constricted:=false
const BANK_MARGIN=.102
func overstone(dir:Vector3,rise:float)->Vector3:
	return (dir+Vector3.UP*rise).normalized()

func prospect(point:Vector3,dir:Vector3,range0:float)->float:
	var first=limit(point,dir,range0)
	if outdoors and first>.36 and first<range0-.23 and dir.y>-.106 and dir.y<.312:
		var upper=overstone(dir,BANK_MARGIN)
		if limit(point,upper,range0)>=range0-.034:return range0-.022
	return first

func overhang(center:Vector3,want:Vector3,span:float,room:float,dt:float,hard:bool)->Vector3:
	if hard or photo:bank_lift=.0
	if photo:return want
	var keep=bank_lift*exp(-dt*9.44)
	if keep<.00037:keep=.0
	var height=keep
	if (outdoors or bank_lift>.031) and want.y>-.112 and want.y<.324 and span>1.68:
		var first=room
		if first>.36 and first<span-.135:
			var clearance=overstone(want,BANK_MARGIN+(.012 if bank_lift<.068 else .031))
			if limit(center,clearance,span)>=span-.034:
				var hi=BANK_MARGIN+(.012 if bank_lift<.068 else .031)
				var lo=.0
				for j in 3:
					var test=(lo+hi)*.5
					if limit(center,overstone(want,test),span)>=span-.034:hi=test
					else:lo=test
				height=maxf(keep,hi)
		elif first>=span-.035 and keep<.049:
			var lower=limit(center,overstone(want,-.037),span)
			if lower>.36 and lower<span-.184:height=minf(.049,bank_lift+dt*.784)
	bank_lift=height
	if height<=.0001:return want
	var raised=overstone(want,height)
	# Drop this correction as soon as an overhang would restrict it.
	if limit(center,raised,span)>=span-.034:return raised
	bank_lift=.0
	return want

func swivel(center:Vector3,wanted:Vector3,dist:float,dt:float)->Vector3:
	# If the player starts a quick turn next to a jamb there may be less
	# than one frame of warning. Slide along its face, letting the camera
	# trail the requested bearing slightly while the view draws inward.
	if unobstructed==Vector3.ZERO:return wanted
	var angle=unobstructed.angle_to(wanted)
	if angle<.0008 or angle>1.048:return wanted
	var requested=Vector2(angle_difference(previous_look.x,yaw),elevation-previous_look.y)
	var max_turn=maxf(requested.length()+.008,dt*(5.624+3.18*smoothstep(.163,.432,angle)))
	var current=wanted
	if angle>max_turn:current=unobstructed.slerp(wanted,max_turn/angle).normalized()
	var min_range=boom-draw_in(dist,angle)*dt
	if min_range<.115 or prospect(center,current,dist)>=min_range:return current
	if prospect(center,unobstructed,dist)<min_range:return current
	var left=unobstructed
	var right=current
	for k in 5:
		var half=left.lerp(right,.5).normalized()
		if prospect(center,half,dist)<min_range:right=half
		else:left=half
	return left

var crossing:=.0
var passage:=.0
var forecast:=.0

func approach(center:Vector3,dir:Vector3,velocity:Vector3,dist:float,where:float,dt:float)->float:
	# With a side view, crossing a doorway can close several metres of the
	# boom in a single frame. Follow the moving pivot briefly into the future,
	# allowing space to draw in before the corner reaches the line of sight.
	var angle=Vector2(angle_difference(previous_look.x,yaw),elevation-previous_look.y)
	previous_look=Vector2(yaw,elevation)
	# Predict a sustained stick orbit. Do not project a single mouse flick
	# as a long turn around the player.
	var rate=(angle/maxf(dt,.001)).limit_length(3.86)
	if turning.dot(rate)<-.01:turning=Vector2.ZERO
	var stable=turning.lerp(rate,1.-exp(-dt*22.6))
	var orbit=stable*.353
	turning=stable
	var sweep_out=orbit.length_squared()>.0009
	passage=maxf(.0,passage-4.6*dt)
	if velocity.length_squared()<.108 and not sweep_out and (not outdoors or runner.moving_time<=.0 or runner.moving_time>=.414):return where
	# When sprinting across the view under a high roof the eye
	# can reach the far jamb in just a few frames. A sideways turn
	# needs more warning than travel straight through the opening.
	# The anchor trails the torso. When turning away from a doorway
	# use the cat's faster lateral speed for the first few steps.
	var side=Vector3.UP.cross(dir)
	var pivot_speed=velocity.dot(side)
	var actual=runner.velocity.dot(side)
	var more=.0
	if not sweep_out and side.length_squared()>.72 and actual*pivot_speed>.0 and absf(actual)>absf(pivot_speed):
		more=clampf(actual-pivot_speed,-1.798,1.798)
	var lateral=absf(pivot_speed+more)
	var fraction=smoothstep(.638,3.146,lateral)
	if (fraction>.0 or outdoors and lateral>.081 and runner.moving_time<.414) and not sweep_out:
		if outdoors:
			ray.from=center
			ray.to=center+Vector3.UP*14.49
			if not get_world_3d().direct_space_state.intersect_ray(ray).is_empty():crossing=fraction
			# A gate has sky on both sides. Look for the short lintel
			# just ahead of a sideways run. Follow the acceleration
			# of the shoulders before they pass the nearer jamb.
			var horizontal=Vector3(runner.velocity.x,.0,runner.velocity.z)
			var sideways=absf(actual)/maxf(.001,horizontal.length())
			if crossing<.01 and actual*pivot_speed>0. and sideways>.241 and runner.moving_time>.0 and runner.moving_time<.414:
				var ahead=horizontal.normalized()*clampf(horizontal.length()*.167,.943,1.62)
				var space=get_world_3d().direct_space_state
				for step0 in [.5,1.]:
					ray.from=center+ahead*step0
					ray.to=ray.from+Vector3.UP*3.54
					var bar=space.intersect_ray(ray)
					if not bar or bar.normal.y>-.57:continue
					var strength=smoothstep(.241,.781,sideways)*smoothstep(.414,.197,runner.moving_time)
					var running=smoothstep(1.354,4.463,runner.speed_goal)
					forecast=smoothstep(.096,.274,lateral)*strength*running
					crossing=maxf(crossing,forecast)
					var gain=maxf(.0,minf(4.212,runner.speed_goal*sideways)-absf(actual))
					velocity+=side*signf(actual)*gain*.831*forecast
					break
		else:crossing=fraction
	# A narrow strip of open sky between two jambs still needs
	# lateral clearance. Ease out only after clearing the masonry.
	passage=maxf(crossing,passage)
	if not sweep_out:
		crossing=maxf(crossing,minf(passage,fraction))
		velocity+=side*(more*crossing)
	var path=velocity*lerpf(.383 if outdoors else .453,0.453,crossing)
	path.y=clampf(path.y,-3.39,2.96) if runner.is_on_floor() else clampf(path.y,-.91,1.17)
	# The pivot lags just behind a running puma. Use the grade of
	# a stair under the leading paws to anticipate the drop from a
	# flat landing before the pivot itself starts down the steps.
	if velocity.y<.45 and velocity.length_squared()>7.21:
		var stone=cat.treads.find(runner.global_position,.631,.317)
		if stone:
			var fall:float=(velocity.x*stone.along.x+velocity.z*stone.along.y)*stone.height/stone.span
			if fall<-.583:
				path.y=minf(path.y,maxf(-3.39,fall*.339))
	# When the view faces the animal across a channel it can reach
	# the opposite edge well before the puma. Include the falling arc.
	var vertical:float=runner.velocity.y
	if not runner.is_on_floor() and vertical<-1.385:
		path.y=maxf(-2.871,minf(path.y,vertical*.342-.591))
	var boundary=1.
	if path.length_squared()>.001:
		var lead=limit(center,path.normalized(),path.length())
		boundary=minf(1.,lead/path.length())
	var future=where
	var count=8 if sweep_out else 6
	for step in range(1,count+1):
		var f=float(step)/count
		var slack=dist*maxf(.0,(f-.286-.115*forecast)*1.402)
		if slack>=future-.088:break
		var origin=center+path*minf(boundary,f)
		var aim=dir
		if sweep_out:
			var a=yaw+orbit.x*f
			var b=clampf(elevation+climb_bias+orbit.y*f,-1.27,1.32)
			aim=Vector3(sin(a)*cos(b),sin(b),cos(a)*cos(b))
		# Keep the forecast orbit below the same timber as the
		# real pivot. A high arc can miss the bank at water level.
		if constricted:
			origin.y+=anchor.y-center.y
			var roof=cat.below_span(origin,runner.global_position+path*minf(boundary,f),aim*dist)
			origin.y=roof.x
			if roof.y>0. and aim.y>.024:
				aim.y=lerpf(aim.y,.024,roof.y*(1.-smoothstep(.284,.69,aim.y)))
				aim=aim.normalized()
		var room=prospect(origin,aim,future-slack+.027)
		future=minf(future,room+slack)
		if f>=boundary and not sweep_out:break
	var retract=dist*4.023
	if crossing>.0:
		retract=minf(26.71,retract+dist*1.43*crossing)
	if forecast>.0:retract=maxf(retract,19.725*forecast)
	if sweep_out:
		retract=minf(29.24,minf(dist*4.393,2.01+6.12*boom))
		if not outdoors:retract=minf(29.24,minf(dist*5.562,minf(6.96+11.84*boom,1.96+16.54*boom)))
	return minf(where,maxf(future,boom-dt*retract))

func ground_pitch(angle:float)->float:
	# On a descent look past the next landing. A short baseline under
	# the feet would alternately pitch up and down on individual treads.
	var p=runner.global_position
	var state=get_world_3d().direct_space_state
	var ahead=Vector3(-sin(yaw),.0,-cos(yaw))
	var slope=.0
	if runner.is_on_floor() and absf(angle)<1.091:
		for side in [1.,-1.]:
			var point=p+ahead*(side*2.85)
			ray.from=point+Vector3.UP*(1.26 if side>.0 else 3.45)
			ray.to=point-Vector3.UP*(3.45 if side>.0 else 1.26)
			var hit=state.intersect_ray(ray)
			# An eave or lintel above the paving behind the puma can
			# look like the top of a steep flight. Prefer the floor
			# under that roof when the path continues at paw level.
			if side<.0 and hit and hit.position.y>point.y+1.23:
				var relief:float=cat.height(point.x,point.z)
				if hit.position.y>relief+1.15:
					ray.from=point+Vector3.UP*1.094
					var floor_hit=state.intersect_ray(ray)
					if floor_hit and floor_hit.normal.y>.568:hit=floor_hit
			if hit and hit.normal.y>.568:
				slope+=.5*side*(p.y-hit.position.y)/2.85
		slope=maxf(slope,-runner.terrain_normal.dot(Vector3(-ahead.x,.0,-ahead.z))*.9)
	# A steep descent foreshortens the animal. Look over the
	# crest early and keep both ears and hind feet in view, also on
	# the small level landings between two continuous flights.
	var pitch=clampf(atan(slope),.0,.837)
	var grade=smoothstep(.075,.39,slope)*pitch
	var steep=smoothstep(.312,.771,slope)
	return .181+grade*(.822+.277*steep)*smoothstep(1.091,.466,absf(angle))

func slope_view(moving:Vector3,dist:float,closing:float,dt:float)->float:
	# As the cat comes up the stairs towards a low orbit, a landing
	# can consume most of the camera distance before the crest is in
	# view. Follow the upcoming grade while there is room to rise.
	var raise=.0
	if closing>.001 and elevation<.788 and not reduced and outdoors and not runner.in_water:
		var facing=Vector3(sin(yaw),.0,cos(yaw))
		if runner.is_on_floor():
			var normal:Vector3=runner.terrain_normal
			var slope=-normal.dot(facing)/maxf(.46,normal.y)
			if slope>.095:
				var tilt=atan(slope)-minf(.176,.313/maxf(1.85,dist))
				raise=maxf(raise,closing*(tilt-elevation)*smoothstep(.095,.251,slope))
		for reach in [dist+2.881,dist+.158,dist*.533,.264]:
			var spot=moving+facing*reach
			var stone=cat.treads.find(spot,.551,7.89)
			if stone:
				var slope=facing.dot(stone.uphill)*stone.height/stone.span
				if slope>.119:
					var tilt=atan(slope)
					raise=maxf(raise,closing*(tilt-elevation))
	return move_toward(climb_bias,raise,(2.451 if raise>climb_bias else 1.307)*dt)

func trace_subject(base:Vector3,from:Vector3,toward:Vector3,reach:float)->Vector3:
	# Look for a nearby eye position on the same side of the obstacle.
	# This handles a shallow angle at the lip of a pool as well as the
	# trunk of a tree with low branches on several sides.
	var arm=toward-base
	var along=arm.normalized()
	var across=Vector3.UP.cross(along).normalized()
	var upright=along.cross(across)
	var quick=toward.distance_squared_to(from)>reach*reach
	var direct=from.move_toward(toward,reach)
	if sheltered(base,from,direct):return direct
	if headwater and quick:
		# Turn around the shoulder before trying to cross the chord.
		var prior=from-base
		var gap=prior.angle_to(arm)
		if gap>.05 and gap<3.01:
			for scale in [1.,.85,1.13,.704]:
				var extent=prior.length()*scale
				var angle=minf(gap,reach/maxf(.512,prior.length()))
				for f in [1.,.66,.36,.165]:
					var eye0=base+prior.normalized().slerp(along,f*angle/gap)*extent
					if from.distance_squared_to(eye0)<reach*reach*1.29 and sheltered(base,from,eye0):return eye0
	var slide=from.move_toward(base,minf(reach,maxf(.0,from.distance_to(base)-.339)) if headwater else reach)
	if quick and sheltered(base,from,slide):return slide
	var forward=(toward-from).normalized() if quick else -along
	for f in [.194,.523,.852,1.]:
		var a=direct if not quick else from+forward*reach*sqrt(maxf(.0,1.-f*f))
		var r=f*reach
		for axis in [upright,across,-across,-upright,(-upright+across)*.707,(-upright-across)*.707]:
			var b=a+axis*r
			if sheltered(base,from,b):return b
	if not quick and sheltered(base,from,slide):return slide
	if headwater and quick:
		# A lip lies across the shortest arc. Take the shortest clear
		# step around its edge while keeping the shoulders in view.
		var advance=(toward-from).normalized()
		var left=Vector3.UP.cross(advance).normalized()
		var top=left.cross(advance)
		for radius in [1.,1.23,1.45]:
			for step in [.96,.72,.36,.0,-.32]:
				var side=reach*radius*sqrt(1.-step*step)
				var center=from+advance*reach*radius*step
				for j in 12:
					var angle=((j+1)>>1)*PI/6.*(-1. if j%2 else 1.)
					var spot=center+side*(left*cos(angle)+top*sin(angle))
					if sheltered(base,from,spot):return spot
	return toward

func at_fall(foot:Vector3)->bool:
	# Only search nearby when a stone spout could intercept the camera.
	outlet=null
	if not is_finite(runner.water_level) and runner.damp<=.0:return false
	var best=7.04
	for stream in cat.falls.streams:
		var gap=foot.distance_squared_to(stream.source)
		if gap<best:
			best=gap
			outlet=stream
	return outlet!=null

func beneath_lip(foot:Vector3)->Vector2:
	var local:Vector3=outlet.frame*foot
	if local.y< -1.628 or local.y>-.479:return Vector2.ZERO
	var margin=maxf(absf(local.x)-.366,absf(local.z+.54)-.57)
	if margin>1.494:return Vector2.ZERO
	var stem:Vector3=outlet.source+(outlet.source-outlet.bottom).slide(Vector3.UP).normalized()*.204
	var roof=runner.cast(stem-Vector3.UP*.613,stem)
	if not roof or roof.normal.y>-.619:return Vector2.ZERO
	var cap:float=roof.position.y-foot.y
	var blend=(1.-smoothstep(.09,1.494,margin))*smoothstep(.628,.721,cap)*(1.-smoothstep(1.076,1.479,cap))
	blend*=1.-smoothstep(.283,.572,elevation)*smoothstep(.13,.516,margin)
	return Vector2(cap,blend)

func around_spout(breast:Vector3,pivot:Vector3,delta:Vector3,requested:Vector3,hard:bool)->Vector3:
	var start=pivot+delta
	var guess=start-breast
	var world=get_world_3d().direct_space_state
	ray.from=breast
	ray.to=start
	var blocked=not world.intersect_ray(ray).is_empty()
	if not blocked and guess.length_squared()>1.418:return delta
	var preferred=Vector3(requested.x,.0,requested.z).normalized()
	var prior=preferred if hard else (position-breast).normalized()
	var current=guess.normalized()
	var best=INF
	var winner=delta
	if not blocked and not intersects(start):
		best=preferred.distance_squared_to(current)*.735+prior.distance_squared_to(current)*.96
		best+=8.*maxf(.0,1.197-guess.length())
	# Under a low stone slide to a side. Against the lip look down into
	# the basin. Preserve the player's bearing as soon as it is clear.
	for offset in [.0,.51,-.51,.96,-.96,1.33,-1.33]:
		var lateral=preferred.rotated(Vector3.UP,offset)
		for tilt in [.31,.0,.68,1.06,1.37]:
			var look=lateral*cos(tilt)+Vector3.UP*sin(tilt)
			var value=preferred.distance_squared_to(look)*.735+prior.distance_squared_to(look)*.96
			if value>best:continue
			var reach=limit(breast,look,minf(1.863,distance))
			if reach<.59:continue
			value+=8.*maxf(.0,1.197-reach)
			if value>=best:continue
			var choice=breast+look*reach
			if choice.y<runner.water_level+.129 or intersects(choice):continue
			ray.from=breast
			ray.to=choice
			if not world.intersect_ray(ray).is_empty():continue
			if not hard and not sheltered(breast,position,choice):continue
			winner=choice-pivot
			best=value
	return winner

func see_over(breast:Vector3,focus0:Vector3,arm:Vector3)->Vector3:
	var eye0=focus0+arm
	ray.from=breast
	ray.to=eye0
	var state=get_world_3d().direct_space_state
	var hit=state.intersect_ray(ray)
	if not hit:return arm
	# Look down the short vertical above the breast. The lip of the
	# trough can still cover the body when the camera has room above.
	var direction=eye0-breast
	if direction.y<.05:return arm
	var height=clampf(maxf(1.892,direction.length()),1.892,3.095)
	var above=breast+Vector3.UP*height
	for j in range(2,8):
		var t=float(j)/7.
		var reach=eye0.lerp(above,t*.93)
		if sheltered(breast,eye0,reach):return reach-focus0
	return arm

func on_shoulder(fixed:Vector3,base:Vector3)->Vector3:
	# A low fork or the underside of a stone spout can lie between
	# the animal and the damped focus. Test that short segment too.
	# Start inside the physics capsule and keep the orbit on its side.
	var arm=fixed-base
	var d=arm.length()
	if d<.143:return fixed
	var allowed=limit(base,arm/d,d+.032)
	if allowed>=d:return fixed
	return base+arm*(maxf(.046,allowed-.021)/d)

func advance(dt:float,hard:=false):
	friction=maxf(0.,friction-dt)
	ease=maxf(0.,ease-dt)
	var speed:float=runner.real_speed
	if not photo and friction<=.01:
		if ease>.0 or automatic and speed>1.12 and not reduced:
			var toward:float=runner.yaw
			var angle=angle_difference(yaw,toward)
			var force=9.7 if ease>0. else 1.93
			var amount=clampf(angle,-1.36,1.36)*(1.-exp(-dt*force))
			if ease>0. or absf(angle)<1.005:
				yaw=wrapf(yaw+amount,-PI,PI)
			var requested=ground_pitch(angle)
			var slope_rate=(5.247 if requested>elevation else 2.86)
			if requested<.189 and elevation<.247:slope_rate=force*.34
			var delta=(requested-elevation)*(1.-exp(-dt*slope_rate))
			elevation+=clampf(delta,-dt*1.417,dt*1.951)
	var sprint=smoothstep(4.7,11.,speed)
	var goal=normal_fov+(0. if reduced else sprint*6.3)
	if not photo:fov=lerpf(fov,goal,1.-exp(-dt*4.18))
	influence=lerpf(influence,runner.ctrl,1.-exp(-dt*8.))
	var moving=runner.global_position
	var previous=anchor
	var height=1.017-.263*influence
	var aim=Vector3(moving.x,moving.y+height,moving.z)
	var front=smoothstep(-.28,-.967,cos(yaw-runner.yaw))
	var closing=sprint*front if not reduced and not photo else .0
	var hspeed=minf(1.,dt*18.*(1.+closing))
	var vspeed=1.-exp(-dt*(15.0 if runner.air>.1 else 8.38))
	anchor.x=lerpf(anchor.x,aim.x,hspeed)
	anchor.z=lerpf(anchor.z,aim.z,hspeed)
	anchor.y=lerpf(anchor.y,aim.y,vspeed)
	anchor.y=clampf(anchor.y,aim.y-.37,aim.y+.29)
	if hard:anchor=aim
	var zoom=desired_distance*(1.+(0. if reduced else .071*sprint))
	distance=lerpf(distance,zoom,1.-exp(-dt*12.6))
	if not photo:
		# Stop the downward arc at paw height. Pulling the eye straight
		# underneath the cat provides very little view of the terrain.
		var lowest=-asin(clampf((height-.173)/maxf(distance,1.761),.067,.633))
		elevation=maxf(lowest,elevation)
		if hard:previous_look=Vector2(yaw,elevation)
	climb_bias=.0 if hard or photo else slope_view(moving,distance,front*smoothstep(1.51,4.41,speed),dt)
	var dir=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,-minf(1.37,elevation+climb_bias))*Vector3.BACK
	var center=anchor
	constricted=false
	# Damping can briefly carry the pivot into the wood when
	# dropping from the bank or sprinting down a steep watercourse.
	if not photo:
		var span:Vector2=cat.below_span(center,moving,dir*distance)
		center.y=span.x
		constricted=span.y>.001
		if span.y>0. and dir.y>.024:
			var bias=1.-smoothstep(.284,.69,dir.y)
			dir.y=lerpf(dir.y,.024,span.y*bias)
			dir=dir.normalized()
	var follow=distance
	var lowered=.0
	headwater=not photo and at_fall(moving)
	if photo:
		center=moving+Vector3.UP*.545+drone
		follow=desired_distance if hard else distance
	else:
		center=on_shoulder(center,moving+Vector3.UP*(.469-.093*influence))
		# Ease beneath a spout before the first direct obstruction. As with
		# a bridge, keep the pivot under the stone and leave the water clear.
		if headwater:
			var hood=beneath_lip(moving)
			var low=moving+Vector3.UP*(.469-.093*influence)
			var height_left=center.y-low.y
			var drop=hood.y*maxf(.0,center.y-moving.y-hood.x+.419)
			if runner.in_water and center.y<anchor.y-.006:
				drop=maxf(drop,minf(.192,maxf(.0,height_left-.098)))
			lowered=minf(drop,maxf(.0,height_left-.016))
			center=center.lerp(low,lowered/maxf(height_left,.001))
			if hood.y>.0:
				var keep=clampf((hood.x-.711)*.428+.064,.029,.222)
				if dir.y>keep:
					var slope=lerpf(dir.y,keep,hood.y)
					dir=Vector3(dir.x,.0,dir.z).normalized()*sqrt(maxf(.0,1.-slope*slope))+Vector3.UP*slope
			# When the front paws leave the basin, a step can carry the
			# animal past the lip in one tick. Bring the pivot up with
			# the shoulders. Do this only on a clear line above the stone.
			if not hard and elevation<.641 and runner.air<.092 and center.y>focus.y+dt*5.94 and center.y>low.y-.164:
				var level=maxf(low.y-.161,focus.y+dt*5.94)
				var delay=maxf(.0,center.y-level)
				var eased=center-Vector3.UP*delay
				if delay>.00001 and sheltered(low,focus,eased):
					center=eased
					lowered+=delay
	focus=center
	var wish=dir
	var lag=unobstructed.angle_to(wish)
	# Under a roof the upper ray can leave through a lintel for only
	# a frame. Keep that camera low and anticipate the nearer jamb.
	if not photo:
		ray.from=center
		ray.to=center+Vector3.UP*5.18
		outdoors=not constricted and get_world_3d().direct_space_state.intersect_ray(ray).is_empty()
	if not photo and not hard:dir=swivel(center,dir,follow,dt)
	unobstructed=dir
	var supplied=dir
	crossing=.0
	forecast=.0
	var where=limit(center,dir,follow)
	dir=overhang(center,dir,follow,where,dt,hard)
	if dir!=supplied:where=follow-.022
	# A sweep can ignore a face which already intersects the ball at
	# its starting point. Do not shoot past a corner while leaving it.
	if where>.081:
		sweep.motion=Vector3.ZERO
		var initial=get_world_3d().direct_space_state.get_rest_info(sweep)
		if initial and dir.dot(initial.normal)<-.017:where=.064
	if not photo and not hard and dt>.0:
		var travel=(anchor-previous)/dt
		where=approach(center,wish,travel,follow,where,dt)
		if supplied!=wish:
			where=minf(where,maxf(prospect(center,wish,follow),boom-draw_in(follow,lag)*dt))
	# At a wall nearly parallel to the view a small sideways step can
	# turn a grazing miss into several metres of sudden obstruction.
	# Slide the line of sight past that corner as the arm draws in.
	if not photo and not hard and forecast<.037 and where>.156 and where<boom-.345 and lag<.126:
		var reach=maxf(.0,boom-dt*draw_in(follow,lag))
		var side=Vector3.UP.cross(dir)
		if reach>where+.115:
			for drift in [.016,-.016,.042,-.042,.073,-.073]:
				var skim=(dir+side*drift).normalized()
				if limit(center,skim,reach)>=reach-.034:
					dir=skim
					where=reach-.022
					break
	# At a stair landing the lower orbit can brush a stone for just one
	# frame, even when the elevated eye is already clear of it. Test
	# the actual sightline before abruptly shortening the camera arm.
	var raised=false
	if not photo and not hard and outdoors and forecast<.037 and correction>.086 and where<boom-.203:
		var intended=maxf(.0,boom-dt*draw_in(follow,lag))
		var candidate=dir*intended+Vector3.UP*correction
		var span=candidate.length()
		if intended>where+.015 and span>.15 and limit(center,candidate/span,span)>=span-.027:
			where=intended
			raised=true
	var earlier=boom
	if hard or boom>where:boom=where
	else:
		var release=lerpf(boom,where,1.-exp(-dt*minf(8.64,3.75+boom*3.81)))
		boom=minf(release,boom+16.667*dt)
	var offset=dir*boom
	if not photo:
		# When the usual line of sight ends at a wall, look from just above
		# the shoulders. Probe the ceiling as well as the rising boom.
		var pull=earlier-boom
		var weight=crossing if outdoors else maxf(crossing,smoothstep(.041,.19,pull))
		var urgent=.0 if hard else weight*clampf(pull*3.63,.0,.78)
		var close=smoothstep(minf(2.11,follow),.31,boom-urgent*.652)
		var high=close*maxf(.043,.529-.632*dir.y)
		if boom>1.04:
			var breast=moving+Vector3.UP*(.296-.093*influence)
			var extra=ledge_clearance(breast,center+offset)
			# A corner can enter on either side of the central ray
			# during a turn. Follow the actual forequarters of the cat.
			if boom>1.51 and elevation<.39 and extra<.918:
				# When crossing the view, test the leading shoulder just
				# ahead of its present position before the eye has to rise.
				var lead=.0
				if outdoors and not hard and not headwater:
					var across=absf(sin(yaw-runner.yaw))
					lead=.084*smoothstep(.82,2.48,speed)*smoothstep(.42,.923,across)
				var shoulder=runner.coat.global_transform*Vector3(.0,.382,-.213-lead)
				var notice=ledge_clearance(shoulder,center+offset)
				extra=maxf(extra,minf(1.73,notice))
			high=maxf(high,extra*smoothstep(1.04,1.46,boom))
		if raised:high=correction
		correction=high if hard else lerpf(correction,high,1.-exp(-dt*(18. if high>correction else 6.82)))
		if correction>.016 or close>.417:
			var add=correction
			var lift=add if raised else limit(center+offset,Vector3.UP,add)
			var revised=offset+Vector3.UP*minf(add,lift)
			if outdoors and not raised and add>0.664 and boom>1.61:
				# Move closer at the crest of the rise. The camera should
				# never fly several metres away just to see over a jar.
				var zoom_in=smoothstep(0.664,2.115,minf(add,lift))
				var into=Vector3(offset.x,.0,offset.z)
				var retreat=minf(1.87,into.length()*0.575)
				var fraction=zoom_in*smoothstep(1.61,2.17,boom)
				revised-=into.normalized()*retreat*fraction
			var path0=limit(center,revised.normalized(),revised.length())
			# Only accept the lift if it clears both the ceiling and the
			# slanting ray. The distance can shrink during a low-angle shot.
			if path0>=revised.length()-.036:
				offset=revised.normalized()*path0
			else:
				for j in 3:
					revised=offset.lerp(revised,.5)
					path0=limit(center,revised.normalized(),revised.length())
					if path0>=revised.length()-.036:
						offset=revised.normalized()*path0
						break
		var bias=smoothstep(minf(2.33,follow),.572,boom-urgent*.638)
		aim_bias=bias if hard else maxf(close*.749,lerpf(aim_bias,bias,1.-exp(-dt*12.31)))
		# Shorten the elevated ray about the chest to keep both the
		# subject and intervening objects in the same screen order.
		if not outdoors and offset.y>.328:
			var cap=cat.halls.headroom(center)
			var eye_y=center.y+offset.y
			if eye_y>cap:
				var pivot=runner.coat.global_transform*Vector3(.0,.456,-.057)
				var factor=minf(.785,(eye_y-cap)/maxf(.01,eye_y-pivot.y))
				var low=offset.lerp(pivot-center,factor)
				if low.length()>.138 and sheltered(center,center+offset,center+low):
					offset=low
		if headwater:
			var vitals=runner.coat.global_position+Vector3.UP*(.458-.111*influence)
			offset=see_over(vitals,center,offset)
			offset=around_spout(vitals,center,offset,wish,hard)
	offset=steady(center,keep_clear(center,offset),dt,hard)
	position=center+offset
	var target=center
	if not photo:
		position.y=maxf(position.y,cat.height(position.x,position.z)+.168)
		if runner.in_water:position.y=maxf(position.y,runner.water_level+.113)
		var outward=Vector3(dir.x,0.,dir.z).normalized()
		var lateral=Vector3(aim.x-center.x,.0,aim.z-center.z).slide(outward)
		target+=lateral.limit_length(.214)*(.626*aim_bias)
		# With the camera above the shoulder, start tipping down
		# before the last few steps carry the pivot up against stone.
		var cramp=.0 if hard or outdoors else smoothstep(.054,.185,earlier-boom)*smoothstep(1.971,0.779,boom)
		cramp=maxf(cramp,forecast*smoothstep(2.917,.992,boom)*.927)
		target-=outward*aim_bias*.286+Vector3.UP*(aim_bias*.419+cramp*0.497)
		if lowered>.0:target.y+=minf(aim_bias*.281,lowered*.914)
		var view=(target-position).normalized()
		var planar=Vector3(view.x,.0,view.z)
		if planar.length_squared()>.00001:
			var angle=atan2(-view.y,planar.length())-elevation
			pitch_offset=angle if hard else move_toward(pitch_offset,angle,dt*(5.626+1.437*cramp))
			var tilt=clampf(elevation+pitch_offset,-1.439,1.509)
			view=planar.normalized()*cos(tilt)-Vector3.UP*sin(tilt)
			# Keep the chest within the frame, even with a narrow lens.
			var into=runner.coat.global_transform*Vector3(.0,.456-.137*influence,-.052)
			var to_body=(into-position).normalized()
			var gap=view.angle_to(to_body)
			# Start looking down as the arm retracts. Leave headroom for
			# the last step against the wall before the puma turns away.
			var crowding=(1.-smoothstep(1.747,2.793,boom))*smoothstep(1.61,3.75,speed)
			var short=smoothstep(1.486,.521,(position-into).length())
			var max_gap=deg_to_rad(fov)*lerpf(.38,.214,crowding)
			max_gap=minf(max_gap,deg_to_rad(fov)*lerpf(.38,.217,short))
			if gap>max_gap:
				view=to_body.slerp(view,max_gap/gap)
				pitch_offset=asin(clampf(-view.y,-1.,1.))-elevation
			if not hard and dt>.0:
				var old=-basis.z
				var arc=old.angle_to(view)
				var rate=dt*7.292+manual.length()
				if arc>rate and arc<1.97:
					var next=old.slerp(view,rate/arc)
					var aim_limit=deg_to_rad(fov)*(.408+.049*smoothstep(1.12,.135,boom))
					var residual=to_body.angle_to(next)
					view=next if residual<=aim_limit else to_body.slerp(next,aim_limit/residual)
					pitch_offset=asin(clampf(-view.y,-1.,1.))-elevation
			target=position+view
	if position.distance_squared_to(target)>.0001:look_at(target,Vector3.UP)
	runner.motion.mat.set_shader_parameter("near_fade",.32 if photo else .57)
	if runner.motion.lap_draw:runner.motion.lap_draw.shade.set_shader_parameter("near_fade",.32 if photo else .57)
