extends RefCounted
## Local obstacle probes for the head and tail. Only the player body is
## a physical collider. These secondary joints yield to the surroundings.
const Y=Vector3.UP
const Z=Vector3.BACK
const X=Vector3.RIGHT
const HEART=Vector3(.0,.49,-.122)
var actor
var to_world:Transform3D
var to_body:Transform3D
var rest_shift:Array[Vector3]=[Vector3.ZERO,Vector3.ZERO,Vector3.ZERO,Vector3.ZERO]
var guard=Vector3.ZERO
var walls:Array[Plane]=[]
var floor_marks=PackedFloat32Array()
var memory=1.
var prior=PackedVector3Array()
var keep:=Basis.IDENTITY
var tread_lock:Array[Vector3]=[Vector3.INF,Vector3.INF,Vector3.INF,Vector3.INF]
var shifts:Array[Vector3]=[Vector3.ZERO,Vector3.ZERO,Vector3.ZERO,Vector3.ZERO]
var pad_lean:Array[Vector3]=[Y,Y,Y,Y]
var available=false
var small:Array=[]
var bales:Array=[]
var parcel=[-1,-1,-1,-1]
var reach_to:Array[Vector3]=[Vector3.ZERO,Vector3.ZERO,Vector3.ZERO,Vector3.ZERO]
var step_around:Array[Vector2]=[Vector2.ZERO,Vector2.ZERO,Vector2.ZERO,Vector2.ZERO]
var last_pad=[Vector3.INF,Vector3.INF,Vector3.INF,Vector3.INF]
var release=PackedFloat32Array([.0,.0,.0,.0])
var lift_off=[.0,.0,.0,.0]
var snug:=false
var hearth:=-1
var advances=PackedFloat32Array([.0,.0,.0,.0])
var sole_normals:Array[Vector3]=[Y,Y,Y,Y]
var follow=.577
var step_limit=.21
var overhead=INF
var carry=.0
const HIP=Vector3(.0,.38,.151)
const FAN=[Vector3(.0,.217,1.47),Vector3(-.846,.217,1.174),Vector3(.846,.217,1.174),Vector3(-1.14,.217,.47),Vector3(1.14,.217,.47)]
# Support points on the rounded underside of the sculpted paw.
# The rear ankles sit two millimetres higher above their toes.
const PAD=[
	Vector3(-.017,-.046,-.082),Vector3(.017,-.046,-.082),
	Vector3(-.022,-.044,-.082),Vector3(.022,-.044,-.082),
	Vector3(-.046,-.049,-.053),Vector3(.046,-.049,-.053),
	Vector3(-.0545,-.026,-.027),Vector3(.0545,-.026,-.027),
	Vector3(-.043,-.048,-.067),Vector3(.043,-.048,-.067),
	Vector3(0,-0.052,-0.028),Vector3(0.006,-0.052,-0.018),Vector3(-0.006,-0.052,-0.018),
	Vector3(0.013,-0.051,-0.015),Vector3(-0.013,-0.051,-0.015),Vector3(0.041,-0.051,-0.049),
	Vector3(-0.041,-0.051,-0.049),Vector3(0.044,-0.05,-0.048),Vector3(-0.044,-0.05,-0.048),
	Vector3(0.016,-0.051,-0.065),Vector3(-0.016,-0.051,-0.065),Vector3(0,-0.048,0.001),
	Vector3(0,-0.043,0.014),Vector3(0,-0.038,0.027),Vector3(0,-0.029,0.038),
	Vector3(0,-0.019,0.047),Vector3(0.017,-0.048,-0.004),Vector3(-0.017,-0.048,-0.004),
	Vector3(0.032,-0.044,-0.005),Vector3(-0.032,-0.044,-0.005),Vector3(0.038,-0.042,-0.018),
	Vector3(-0.038,-0.042,-0.018),Vector3(0.046,-0.04,-0.016),Vector3(-0.046,-0.04,-0.016),
	Vector3(0.047,-0.046,-0.038),Vector3(-0.047,-0.046,-0.038),Vector3(0.048,-0.035,-0.004),
	Vector3(-0.048,-0.035,-0.004),Vector3(0.049,-0.032,0.003),Vector3(-0.049,-0.032,0.003),
	Vector3(0.04,-0.035,0.005),Vector3(-0.04,-0.035,0.005),Vector3(0.025,-0.038,0.016),
	Vector3(-0.025,-0.038,0.016),Vector3(0.038,-0.051,-0.052),Vector3(-0.038,-0.051,-0.052),
	Vector3(0.043,-0.05,-0.053),Vector3(-0.043,-0.05,-0.053),Vector3(0.049,-0.047,-0.057),
	Vector3(-0.049,-0.047,-0.057),Vector3(0.053,-0.042,-0.055),Vector3(-0.053,-0.042,-0.055),
	Vector3(0.056,-0.036,-0.054),Vector3(-0.056,-0.036,-0.054),Vector3(0.037,-0.048,-0.069),
	Vector3(-0.037,-0.048,-0.069),Vector3(0.045,-0.044,-0.077),Vector3(-0.045,-0.044,-0.077),
	Vector3(0.045,-0.037,-0.084),Vector3(-0.045,-0.037,-0.084),Vector3(0.054,-0.033,-0.076),
	Vector3(-0.054,-0.033,-0.076),Vector3(0.014,-0.05,-0.072),Vector3(-0.014,-0.05,-0.072),
	Vector3(0.014,-0.046,-0.086),Vector3(-0.014,-0.046,-0.086),Vector3(0.014,-0.04,-0.093),
	Vector3(-0.014,-0.04,-0.093),Vector3(0.014,-0.035,-0.096),Vector3(-0.014,-0.035,-0.096),
	Vector3(0.014,-0.028,-0.098),Vector3(-0.014,-0.028,-0.098),Vector3(0.025,-0.032,0.031),
	Vector3(-0.025,-0.032,0.031),Vector3(0.018,-0.021,0.043),Vector3(-0.018,-0.021,0.043),
	Vector3(0.04,-0.022,0.025),Vector3(-0.04,-0.022,0.025),Vector3(0.045,-0.024,0.016),
	Vector3(-0.045,-0.024,0.016),
]
const JOINTS=[3,6,10,6,10,10,10]

func _init(body):
	actor=body
	floor_marks.resize(11)
	reset()
func reset():
	bowl=Vector4.ZERO
	rim_y.fill(-INF)
	rest_shift.fill(Vector3.ZERO)
	overhead=INF
	carry=.0
	hearth=-1
	small.clear()
	bales.clear()
	parcel.fill(-1)
	reach_to.fill(Vector3.ZERO)
	snug=false
	step_around.fill(Vector2.ZERO)
	lift_off.fill(.0)
	release.fill(.0)
	last_pad.fill(Vector3.INF)
	guard=Vector3.ZERO
	memory=1.
	floor_marks.fill(-.21)
	sole_normals.fill(Y)
	advances.fill(.0)
	tread_lock.fill(Vector3.INF)
	shifts.fill(Vector3.ZERO)
	pad_lean.fill(Y)
	prior.resize(11)
	prior.fill(Vector3.ZERO)
	walls.clear()

func sample(t:Transform3D,m,dt:float):
	keep=t.basis.transposed()*to_world.basis if prior[0].length_squared()>.0001 else Basis.IDENTITY
	follow=1.-exp(-dt*35.)
	step_limit=dt*18.3
	to_world=t
	to_body=t.affine_inverse()
	# The leading foot can arrive a step before the torso enters the
	# wet ground mask. Test the few circular basins by distance.
	var was_near=bowl.w>.0
	bowl=Vector4.ZERO
	for pool:Vector4 in actor.cat.pools:
		if pool.w>1.5:continue
		var delta=Vector2(t.origin.x-pool.x,t.origin.z-pool.z)
		if delta.length_squared()<14.44:
			bowl=pool
			if not was_near:align_plinth()
			break
	if was_near and bowl.w==.0:rim_y.fill(-INF)
	hearth=actor.cat.hearths.nearest(actor.global_position)
	actor.cat.pottery.nearby(actor.global_position,small)
	actor.cat.bundles.nearest(actor.global_position,bales)
	snug=false
	for i:int in small:
		var data=actor.cat.pottery.data
		var q=to_body*Vector3(data[i+1],data[i+3],data[i+2])
		if absf(q.x)<.472 and q.z<.736 and q.z>-.981 and q.y>-.172 and q.y<.243:snug=true
		if q.z>-.094 and q.z<2.185 and absf(q.x)<1.161:
			var edge=maxf(absf(q.x)-data[i+5]-.472,maxf(q.z-1.735,.197-q.z))
			var height=clampf(q.y+data[i+4]-data[i+3]+.123,.0,.917)
			for j in 11:
				var r=maxf(edge,absf(q.z-(.478+.103*j))-.711)
				floor_marks[j]=maxf(floor_marks[j],minf(.536+.038*j,height*(1.-smoothstep(.0,.506,r))))

	available=actor.cat.treads.cells.has(actor.cat.treads.key(t.origin))
	walls.clear()
	if m.across!=Vector3.ZERO:
		walls.append(Plane(m.across,m.low_wall))
		walls.append(Plane(-m.across,-m.high_wall))
	var hip=to_world*HIP
	# A jump inside a room can bring the back just under a roof
	# or lintel. The upper face must never become the new floor.
	var headroom=actor.cast(hip,hip+Y*1.03) if actor.air>.04 or actor.jumped>.0 else {}
	overhead=(to_body*headroom.position).y-.074 if headroom and headroom.normal.y<-.52 else INF
	var low_reach=.0
	# The five rays in front of the swept tail let it start curling
	# before the tip touches. Follow the moving arc as well. Probe
	# below a raised tail to keep clearing a box as the cat turns.
	for ray in FAN.size()+JOINTS.size():
		var end:Vector3
		if ray<FAN.size():
			end=FAN[ray]
		else:
			var k=ray-FAN.size()
			var j=JOINTS[k]
			var ref:Vector3=m.rig.get_bone_pose(25+j)*m.vertebrae[j+1]
			if k>=3:
				if walls.is_empty() and low_reach<.02 and carry<=.0:break
				ref.y=.185
				if k>=5:ref.x+=.218 if k==5 else -.218
			end=ref+(ref-HIP).normalized()*(.249 if k>=3 else .124)
		var r=actor.cast(hip,to_world*end)
		if not r or absf(r.normal.y)>.62:continue
		var n=to_body.basis*r.normal
		var above=actor.cast(hip+Y*.571,to_world*end+Y*.571)
		if not above and actor.stair_time>.0:continue
		if not above or absf(r.normal.dot(above.position-r.position))>.134:
			var inner=r.position-r.normal*.036
			var cap=actor.cast(inner+Y*.714,inner-Y*.216)
			if cap and cap.normal.y>.77:
				var top=to_body*cap.position
				if top.y<minf(.825,overhead) and top.y>.17:
					if ray==0 or ray>=FAN.size() or Vector2(end.x-top.x,end.z-top.z).length()<1.04:
						low_reach=maxf(low_reach,top.y+.068)
					continue
		var plane=Plane(n,to_body*r.position)
		var duplicate=false
		for previous in walls:
			if plane.normal.dot(previous.normal)>.982:
				duplicate=true
				break
		if duplicate:continue
		walls.append(plane)
	# On stairs the height of the soil under the tail can differ from the
	# support plane by more than the height of the cat. Probe the tip as
	# well as the descending part of the chain.
	var bridge=actor.stair_time>.0 or actor.up.y<.994 or absf(m.trail_ground)>.037 or walls.size()>0
	if not small.is_empty() or actor.quality>=1 or bridge or available or low_reach>0. or carry>0.:
		var last=0
		var low=-.05
		for i in [3,6,8,10]:
			var point:Vector3=m.rig.get_bone_pose(25+i)*m.vertebrae[i+1]
			var pos=Vector3(point.x,.0,point.z)
			var projected=to_world*pos
			var flight=actor.cat.treads.find(projected,.16,1.31) if available else null
			var h=-.183
			if flight:
				var gradient=flight.height/flight.span
				var local_y=to_world.basis.y
				var slope=gradient*local_y.dot(flight.uphill)
				var d=flight.away(projected)
				var ramp=flight.ramp(d)
				var margin=flight.rise*1.14+.034
				var contact=(ramp+margin-projected.y)/maxf(.52,local_y.y-slope)
				var beyond=(flight.height+flight.lower+.039-projected.y)/local_y.y
				h=clampf(minf(contact,beyond),-.18,1.166)
			else:
				var floor0=actor.paw_cast(to_world*(pos+Y*minf(.837,overhead)),to_world*(pos-Y*.282))
				if floor0 and floor0.normal.y>.583:
					h=clampf((to_body*floor0.position).y,-.183,.681)
			for j in range(last,i+1):
				var k=float(j+1-last)/float(i+1-last)
				var y=lerpf(low,h,k)
				floor_marks[j]=maxf(y,floor_marks[j]-dt*1.68)
			last=i+1
			low=h
	else:floor_marks.fill(-.06)
	carry=move_toward(carry,low_reach,dt*(8.65 if low_reach>carry else 1.07)) if prior[0].length_squared()>.0 else low_reach
	if carry>.0:
		for j in 11:
			floor_marks[j]=maxf(floor_marks[j],minf(carry,.556+.046*j))
	if overhead<1.:
		carry=.0
		for j in 11:floor_marks[j]=minf(overhead-.477,floor_marks[j])
	for j in range(9,-1,-1):
		floor_marks[j]=maxf(floor_marks[j],floor_marks[j+1]-.024)
	for j in range(1,11):
		floor_marks[j]=maxf(floor_marks[j],floor_marks[j-1]-.03)

func around(j:int,ankle:Vector3,dt:float,s:float,air:float,future:Vector3)->Vector3:
	var last=step_around[j]
	var want=Vector2.ZERO
	if not small.is_empty() and air<.37:
		var below=Vector3(.0,-.052,-.038)
		if pad_lean[j]!=Y:below=Quaternion(Y,pad_lean[j])*below
		var point=to_world*(ankle+below)
		var axis=to_world.basis.x*(1. if j%2==0 else -1.)
		if s>.0:point+=to_world.basis*future
		want=actor.cat.pottery.foothold(small,point,axis,last,actor.cat.jars,actor.vessels)
		if s>.0:want*=1.-.798*smoothstep(.072,.33,s)*smoothstep(.821,.339,s)
	var shift=last.move_toward(want,dt*(1.936+.412*actor.real_speed))
	step_around[j]=shift
	return to_body.basis*Vector3(shift.x,.0,shift.y)

func inside_wall(ankle:Vector3)->Vector3:
	# A planted foot may stay behind for a few frames on a tight turn.
	# Test the solid wall above the pad, including the end of a screen.
	# The dome of a pot and individual stair risers stay walkable.
	var anchor=actor.global_position+Y*.551
	var mark=to_world*(ankle+Vector3(.0,-.051,-.038))
	var reach=Vector3(mark.x-anchor.x,.0,mark.z-anchor.z)
	if reach.length_squared()<.092:return ankle
	var end=anchor+reach+reach.normalized()*.132
	var hit=actor.cast(anchor,end)
	if not hit or absf(hit.normal.y)>.352:return ankle
	var n=Vector3(hit.normal.x,.0,hit.normal.z).normalized()
	var gap=(mark-hit.position).dot(n)
	if gap>.098:return ankle
	var high=actor.cast(anchor+Y*.366,end+Y*.366)
	if not high or high.normal.dot(n)<.89 or absf((high.position-hit.position).dot(n))>.085:return ankle
	var offset=n*minf(.342,.098-gap)
	return ankle+to_body.basis*offset

func avoid_lip(ankle:Vector3)->Vector3:
	var point=to_world*(ankle+Vector3(.0,-.052,-.044))
	var clear:Vector3=actor.cat.hearths.clearance(hearth,point,to_world.origin)
	return ankle+to_body.basis*clear

func footing(j:int,ankle:Vector3,lift:float,old:float,dt:float,air:float)->float:
	# Probe below the load-bearing toes in this frame's pose. Keep the
	# height of the swinging paw relative to the step that it is over.
	var target=.0
	var bearing=Y
	var angle=Y
	var forward=.0
	var balanced=false
	parcel[j]=-1
	var tracking=actor.is_on_floor() or actor.climbing or actor.stair_time>.0 or (actor.since_ground<.068 and actor.jumped<=.0 and not actor.in_water)
	if tracking and air<.55:
		var low=ankle+Vector3(.0,-.052-lift-old,-.069)
		var origin=to_world*low
		var floor0=actor.cast(origin+Y*.347,origin-Y*.384)
		if actor.near_channel:actor.cat.gutters.resolve(floor0)
		if floor0 and floor0.normal.y>.562:
			if not bales.is_empty():parcel[j]=actor.cat.bundles.find(bales,floor0.position)
			bearing=to_body.basis*floor0.normal
			var slope=maxf(.5,bearing.y)
			target=(floor0.position-origin).dot(floor0.normal)/slope
			if not actor.woven.is_empty():
				var cloth:float=actor.cat.bedding.surface(actor.woven,origin,.048)
				if cloth>floor0.position.y+.006 and cloth<floor0.position.y+.346:
					var sole=(cloth-origin.y-.003)/maxf(.61,to_world.basis.y.y)
					bearing=to_body.basis.y
					target=maxf(target,sole)
			# A paw crossing a grade break can be on a different plane
			# from its partner. Yield the wrist towards the pad normal.
			var pressure=(1.-smoothstep(.024,.098,lift))*(1.-air)
			angle=(Y+(bearing-Y).limit_length(.513)*pressure).normalized()
			# The back of the pad can still rest on the upper tread
			# when the toes are already over its edge. Make room for
			# the whole pad on the lower step before taking weight.
			if lift<.057 and air<.21:
				var heel=origin+to_world.basis.z*.086
				var back=actor.cast(heel+Y*.359,heel-Y*.378)
				if back and back.normal.y>.56:
					var overhang=(back.position-floor0.position).dot(floor0.normal)
					if overhang>.032 and overhang<.42:
						var front=origin-to_world.basis.z*.081
						var check=actor.cast(front+Y*.351,front-Y*.379)
						if check and absf((check.position-floor0.position).dot(floor0.normal))<.036:
							forward=.078
	# When the chest is pitched up at a parcel, the collision
			# ledge can be under a toe even though the heel is clear.
			# Put the paw further onto the broad top before loading it.
			if j<2 and parcel[j]>=0 and air<.033 and lift<.061 and target>.142 and bearing.z<-.195 and actor.real_speed<2.46:
				var edge=origin+to_world.basis.z*.169
				var back=actor.cast(edge+Y*.472,edge-Y*.487)
				if back and floor0.position.y-back.position.y>.204:
					var upper=origin-to_world.basis.z*.107
					var next=actor.cast(upper+Y*.461,upper-Y*.281)
					if next and absf(next.position.y-floor0.position.y)<.051:
						forward=.189*smoothstep(2.46,.479,actor.real_speed)
						balanced=true
	var gain=dt*(1.93 if balanced else 4.02 if forward>.0 else (1.74 if lift>.013 else .86))
	advances[j]=move_toward(advances[j],forward,gain)
	target+=advances[j]*bearing.z/maxf(.5,bearing.y)
	var pad=sole_normals[j].lerp(angle,1.-exp(-dt*57.)).normalized()
	if pad.y>.9999999:pad=Y
	sole_normals[j]=pad
	if pad.y<1. and bearing.y<1.:
		var foot=Vector3(.0,-.052,-.069)
		var change=Quaternion(Y,pad)*foot-foot
		target-=change.dot(bearing)/maxf(.5,bearing.y)
	var stance=clampf(1.-absf(ankle.z)*.47,.52,1.)
	var reach_down=.148*stance
	# The leading foot can be over the level landing while the body
	# is still climbing. Let the elbow open to take the first stride.
	if available and bearing.y<.994 and bearing.y>.76 and bearing.z<-.15 and ankle.z<-.11:
		reach_down+=.057*smoothstep(-.15,-.359,bearing.z)
	target=clampf(target,-reach_down,.211)*(1.-air)
	var rate=4.61 if target>old else 3.62
	return move_toward(old,target,dt*rate)

func stair_pose(j:int,ankle:Vector3,lift:float,contact:bool,dt:float,air:float)->Vector3:
	var target=Vector3.ZERO
	var lean=sole_normals[j]
	var leg=to_world*ankle
	var at=leg
	var loaded=false
	if available and air<.37:
		var heading=-to_world.basis.z
		heading.y=.0
		heading=heading.normalized()
		# At ground contact the pad must fit on one stone. Keep its
		# position across stance, including a turn at the very edge.
		at=leg+heading*.038-Y*(.052+lift)
		var stair=actor.cat.treads.find(at,.058,.428)
		if stair:
			var d=stair.away(at)
			var x=stair.across(at)
			var index=stair.number(d,x)
			var start=index*stair.run
			var stone=stair.stone(index,x)
			var stop=start+stair.run
			var offset=clampf(d,start+stone[1]+stone[2]+.073,stop-.084)-d
			var point=at+stair.uphill*offset
			point.y=stone[3]
			# The metacarpal can reach either side of the nosing. When
			# the lower step is closer, leave space for the toes on it.
			if d-start<.053 and index==0:
				var lower=at+stair.uphill*(start-d-.069)
				var landing=actor.cast(lower+Y*.342,lower-Y*.411)
				lower.y=landing.position.y if landing and landing.normal.y>.58 else stair.lower
				var cost=point.distance_squared_to(at)
				if lower.distance_squared_to(at)<cost*.857:point=lower
			var lock=tread_lock[j]
			if lock.is_finite() and (contact or lift<.032):
				var separation=Vector2(lock.x-at.x,lock.z-at.z).length()
				if separation<(.195 if contact else .129):point=lock
			tread_lock[j]=point if contact or lift<.021 else Vector3.INF
			var weight=(1.-smoothstep(.024,.123,lift))*(1.-smoothstep(.0,.36,air))
			var shift=point-at
			shift.x*=weight
			shift.z*=weight
			if shift.y<.0:shift.y*=weight
			else:shift.y*=.711+.289*weight
			target=to_body.basis*shift.limit_length(.256)
			lean=lean.lerp(to_body.basis.y,weight).normalized()
			loaded=true
	if not loaded:tread_lock[j]=Vector3.INF
	pad_lean[j]=lean
	shifts[j]=shifts[j].move_toward(target,dt*((14.36 if contact else 8.73) if loaded else (7.66 if contact else 4.88)))
	return ankle+shifts[j]

# Press a little way into the weave. At the edge, the rounded sides
# support less than the flat contact box under the front toes.
func balance(j:int,pad:Vector3,paw:Basis,lift:float,dt:float)->Vector3:
	var i:int=parcel[j]
	var adjust=Vector3.ZERO
	if i>=0:
		var cloth=actor.cat.bundles
		var data=cloth.items
		var pull=Vector3(data[i]-pad.x,.0,data[i+1]-pad.z)
		var uv:Vector2=cloth.local(i,pad)
		var r=Vector2(uv.x/.221,uv.y/.179).length()
		if r>1.:
			adjust=pull.limit_length(.143).normalized()*minf(.143,pull.length()*(1.-1./r))
			var side=to_world.basis.x*(1. if j%2==0 else -1.)
			side.y=.0
			side=side.normalized()
			var cross=adjust.dot(side)
			if cross<-.061:adjust+=side*(-.061-cross)
		var contact=pad+adjust
		var shoe=to_world.basis*paw
		var floor0:float=cloth.height(i,contact)
		for sample in [Vector3(.0,.0,-.031),Vector3(.0,.0,.035),Vector3(.027,.0,.0),Vector3(-.027,.0,.0)]:
			var around=shoe*sample
			floor0=maxf(floor0,cloth.height(i,contact+around)-around.y-.004)
		adjust.y=clampf(floor0+lift-pad.y-.008,-.109,.126)
		adjust*=1.-smoothstep(.038,.204,lift)
	reach_to[j]=reach_to[j].move_toward(adjust,dt*(2.524+.42*actor.real_speed))
	return to_body.basis*reach_to[j]

# A paw entirely off the line of stones needs no correction. Where the
# five samples lie on one plane, project the whole pad onto that plane.
# Spend the additional queries at the rim or a change of grade.
const BOUNDS=[Vector3(-.058,-.036,-.101),Vector3(.058,-.036,-.101),
	Vector3(-.058,-.036,.05),Vector3(.058,-.036,.05)]
func bank(j:int,origin:Vector3,dirs:Basis)->float:
	var bed=actor.cat.gutters
	var center=origin+dirs*Vector3(.0,-.036,-.026)
	var id:int=bed.find(center)
	var plane=.0
	var n=Y
	if id>=0:
		plane=bed.level(id,center)
		n=bed.normal(id)
		if n.y>.81:n/=n.y
		else:n=Y
	var edge=false
	for corner in BOUNDS:
		var pt=origin+dirs*corner
		var y:float=bed.stone(pt)
		if id<0:
			if y< -999.:continue
		elif y> -999. and absf((pt-center).dot(n)+y-plane-(pt.y-center.y))<.0013:
			continue
		edge=true
		break
	var gap=-.1
	if not edge:
		if id<0 or plane-center.y<-.133:return .0
		var bearing=dirs.transposed()*n
		var limit=1000.
		for vertex:Vector3 in PAD:limit=minf(limit,bearing.dot(vertex))
		gap=plane-center.y-(origin-center).dot(n)-limit
	else:
		for mark:Vector3 in PAD:
			var point=origin+dirs*mark
			var rise:float=bed.stone(point)-point.y
			if rise<.208:gap=maxf(gap,rise)
	if gap>.208:return .0
	return maxf(.0,gap+(.002 if j>1 else .0003))

func fold_paw(ankle:Vector3,paw:Basis,air:float)->Vector3:
	# Test the whole pad at the height of the outstretched front foot.
	# The wrist can flex on a corner that will clear the neck.
	var middle=to_world*(ankle+paw*Vector3(.0,-.023,-.031))
	var source=actor.global_position
	source.y+=clampf(middle.y-source.y,.129,.491)
	var delta=middle-source
	if delta.length_squared()<.043:return ankle
	var side=Vector3(delta.z,.0,-delta.x).normalized()
	var ray=delta+delta.normalized()*.084
	var extra=Vector3.ZERO
	for lateral in [.0,.061,-.061]:
		var hit=actor.cast(source,source+ray+side*lateral+extra)
		if not hit or absf(hit.normal.y)>.373:continue
		var n:Vector3=hit.normal
		var margin=.073-(middle+extra-hit.position).dot(n)
		if margin>.0:extra+=n*minf(.171,margin)
	return ankle+to_body.basis*(extra.limit_length(.268)*smoothstep(.064,.212,air))

# A shallow foundation can stand proud of a wall and brush just one
# toe. Shift the planted paw along the floor to make room for its
# full outline. Where the whole foot is on the block, load the top.
func at_rest(j:int,dt:float,ankle:Vector3,paw:Basis,air:float,lift:float)->Vector3:
	var last:Vector3=rest_shift[j]
	var target=Vector3.ZERO
	if actor.real_speed<.921 and air<.062 and lift<.051 and actor.is_on_floor() and parcel[j]<0 and not actor.near_channel and actor.lip_rise<=.0:
		var base=to_world*ankle
		var shoe=to_world.basis*paw
		var pad=base+shoe*Vector3(.0,-.052,-.038)
		var center=actor.cast(pad+Y*.134,pad-Y*.046)
		if center and center.normal.y>.63:
			var height:float=center.position.y-pad.y
			var adjustment=.0
			if height>.011:
				adjustment=minf(.146,height-.002)
			elif height>-.022:
				var aim=pad+Y*.041
				for i in [52,53,70,71,74,75,38,39,60,61]:
					var reach=base+shoe*PAD[i]-pad
					var edge=actor.cast(aim,aim+Vector3(reach.x,.0,reach.z)*1.069)
					if not edge or absf(edge.normal.y)>.134:continue
					var normal:Vector3=edge.normal
					var projection=shoe.transposed()*normal
					var margin=(base+target-edge.position).dot(normal)
					var shortest=.0
					for mark:Vector3 in PAD:shortest=minf(shortest,mark.dot(projection))
					if margin+shortest<.002:target+=normal*(.002-margin-shortest)
					if target.length_squared()>.000001:break
				for i in [10,4,5,70,71,25,38,39]:
					var q=base+target+shoe*PAD[i]
					var floor0=actor.cast(q+Y*.045,q-Y*.003)
					if floor0 and floor0.normal.y>.59 and floor0.position.y>q.y+.008:
						adjustment=maxf(adjustment,floor0.position.y-q.y-.003)
			target.y=adjustment
		target*=smoothstep(.921,.227,actor.real_speed)*smoothstep(.051,.009,lift)
	if target==Vector3.ZERO and last==Vector3.ZERO:return ankle
	var move=last.move_toward(target,dt*1.804)
	rest_shift[j]=move
	return ankle+to_body.basis*move

# Narrow annular lips can fit between the heel and toe samples. Keep
# a contact target in world space as the body changes pitch. Raise the
# wrist on approach and release it gradually beyond the supporting edge.
var bowl:=Vector4.ZERO
var inlet:=Vector2.ZERO
var rim_y:=PackedFloat32Array([-INF,-INF,-INF,-INF])
func align_plinth():
	# The long axis of this single stone lies along the water jet.
	inlet=Vector2.ZERO
	var center=Vector2(bowl.x,bowl.z)
	for stream in actor.cat.falls.streams:
		var source=Vector2(stream.source.x,stream.source.z)
		if source.distance_squared_to(center)<.81:
			inlet=center.direction_to(source)
			return
func basin_step(j:int,ankle:Vector3,paw:Basis,dt:float)->Vector3:
	var base=to_world*ankle
	var pose=to_world.basis*paw
	var pad=base+pose*Vector3(.0,-.052,-.038)
	var center=Vector2(pad.x-bowl.x,pad.z-bowl.z)
	var height=bowl.y+.067
	var deck=bowl.y-.266
	var bottom=bowl.y-.212
	var crown=bowl.y+.781
	var stride=clampf(actor.real_speed*.021,.0,.228)
	var edge=INF
	var offset=Vector2.ZERO
	var support=.0
	if inlet!=Vector2.ZERO:
		var along=center.dot(inlet)
		var across=inlet.cross(center)
		edge=maxf(absf(along-.13)-1.836,absf(across)-1.589)
		# Fold the leg around the nearer side of the pier. Keep the pad
		# flat on its cap for as long as the wrist still carries weight.
		var pier=Vector2(along-1.212,across)
		var blocks=abs(pier)-Vector2(.374,.445)
		var gap=maxf(blocks.x,blocks.y)
		if gap<.189 and pad.y<crown+.132:
			var on_cap=smoothstep(crown-.271,crown-.128,pad.y)
			support=on_cap*(1.-smoothstep(.057,.172+stride*.41,gap))
			var extent=Vector2(.094,.089)+Vector2(.058 if pier.x>.0 else .005,.06)*(1.-smoothstep(deck+.149,deck+.229,pad.y))
			var slide=(extent-blocks).max(Vector2.ZERO)
			var ratio=blocks.x-blocks.y
			slide.x*=smoothstep(-.086,.0,ratio)
			slide.y*=1.-smoothstep(.0,.086,ratio)
			slide*=pier.sign()*(1.-on_cap)
			# If a sprint ends against the back face, the extended leading
			# wrist can need nearly the entire last half stride to fold back.
			offset=slide.limit_length(.479 if pier.x>.0 else .293)
		# At the tip of the outlet there is still space to land below
		# the stream. Draw the paw toward the hollow just while passing it.
		var tip=along+offset.x
		if tip>.492 and tip<1.02:
			var lip=1.-smoothstep(.115,.219,absf(across+offset.y))
			var rise=pad.y-(bowl.y+.475)
			lip*=smoothstep(-.279,-.165,rise)*(1.-smoothstep(.102,.241,rise))
			offset.x-=minf(.221,maxf(.0,tip-.553))*lip
		offset=inlet*offset.x+Vector2(-inlet.y,inlet.x)*offset.y
		center+=offset
	var distance=center.length()
	var left=bowl.w-.056
	var right=bowl.w+.244
	var reach=.142+stride
	var shape=smoothstep(left-reach,left,distance)*(1.-smoothstep(right,right+reach,distance))
	var floor0=pad.y
	if support>.0 or (distance<1.24 and floor0<height+.096) or (edge<.326 and floor0<deck+.096):
		for mark:Vector3 in PAD:
			floor0=minf(floor0,base.y+pose.x.y*mark.x+pose.y.y*mark.y+pose.z.y*mark.z)
	var target=lerpf(floor0,maxf(floor0,height+.001),shape)
	if distance<left:target=maxf(target,bottom-.002)
	if floor0<deck:
		var onto=1.-smoothstep(.072,.172+.67*stride,edge)
		target=maxf(target,lerpf(floor0,deck-.002,onto))
	var cap=lerpf(floor0,crown-.001,support)
	var touch=maxf(minf(target,height+.001),cap if support>.0 else -INF)
	var fall=dt*(3.46+actor.real_speed*.361)
	if rim_y[j]>height+.029:fall+=dt*3.927
	rim_y[j]=minf(crown-.001,maxf(touch,rim_y[j]-fall))
	var raise=clampf(rim_y[j]-floor0,.0,.384)
	return ankle+to_body.basis*Vector3(offset.x,raise,offset.y)
func pad_clearance(j:int,dt:float,swing:float,ankle:Vector3,paw:Basis,air:float,lift:float)->Vector3:
	# Check both ends of the swinging paw, with allowance for the width
	# of the pads. On the approach to the next lip the wrist rises first.
	ankle=at_rest(j,dt,ankle,paw,air,lift)
	if not actor.vessels.is_empty() and air<.477:
		var pad0=to_world*(ankle+paw*Vector3(.0,-.019,-.042))
		var clear:Vector3=actor.cat.jars.pad_space(pad0,actor.vessels)
		ankle+=to_body.basis*clear
	if parcel[j]>=0 or reach_to[j]!=Vector3.ZERO:
		var contact=to_world*(ankle+paw*Vector3(.0,-.052,-.038))
		ankle+=balance(j,contact,paw,lift,dt)
	if actor.crowd and actor.crowd.cast and not actor.crowd.cast.cavies.crossing.is_empty():
		var center0=to_world*(ankle+paw*Vector3(.0,-.052,-.038))
		var lift0:float=actor.crowd.cast.cavies.lift(center0)
		if lift0>.0:ankle+=to_body.basis.y*minf(.197,lift0)
	if actor.near_channel and air<.39:
		# A pad can straddle the two surfaces. Allow for the heel and
		# each of the four toes when releasing the load from a lip.
		var gap=bank(j,to_world*ankle,to_world.basis*paw)
		if gap>.0:ankle+=to_body.basis.y*gap
	if air<.37 and not actor.woven.is_empty():
		# The heel and toes can be on different layers of a folded
		# blanket. Check the full length of the pad, even in swing.
		var base=to_world*ankle
		var bearing=to_world.basis*paw
		var gap=.0
		for z0 in [-.085,-.061,-.038,-.012]:
			var pt=base+bearing*Vector3(.0,-.051,z0)
			var top:float=actor.cat.bedding.surface(actor.woven,pt,.021)
			if top<pt.y+.331:gap=maxf(gap,top-pt.y-.002)
		gap=maxf(gap,actor.cat.bedding.under_pad(actor.woven,base,bearing,PAD))
		if gap>.0:ankle+=to_body.basis.y*minf(.246,gap)
	if not small.is_empty():
		var pad=to_world*(ankle+paw*Vector3(.0,-.052,-.038))
		var step=Vector3.ZERO
		if last_pad[j].is_finite():step=pad-last_pad[j]
		last_pad[j]=pad
		var swing_rise=smoothstep(.0,.137,swing)*smoothstep(.946,.724,swing)
		var soft=lerpf(.039,minf(.36,.161+actor.real_speed*.037),maxf(swing_rise,smoothstep(.0,.069,lift)))
		var horizon=Vector3(step.x,.0,step.z).limit_length(.203)
		var up:float=actor.cat.pottery.rise(small,pad,.076,soft,.021)
		if horizon.length_squared()>.00039:
			var future:float=actor.cat.pottery.rise(small,pad+horizon,.071,minf(soft*1.26,.316),.021)
			up=maxf(up,future*.717)
		# Keep the extra room above a vessel continuous as the trailing
		# leg moves from a planted position into a full swing. The
		# minimum clearance takes precedence over the smooth curve.
		var pace=dt*(2.31+minf(actor.real_speed,6.34)*.256)
		if up>lift_off[j]+pace:
			var clear:float=actor.cat.pottery.rise(small,pad,.067,.013,.014)
			up=maxf(clear,lift_off[j]+pace)
		lift_off[j]=maxf(up,lift_off[j]-dt*2.63)
		if lift_off[j]>.0:ankle+=to_body.basis.y*minf(.274,lift_off[j])
	else:
		lift_off[j]=.0
		last_pad[j]=Vector3.INF
	if actor.lip_rise>.0 or release[j]>.0:
		var needed:float=actor.ledge_paw(to_world*ankle,to_world.basis*paw) if actor.lip_rise>.0 else .0
		release[j]=maxf(needed,release[j]-dt*5.73)
		ankle+=to_body.basis.y*release[j]
	if air>.06 and j<2 and (actor.is_on_floor() or (actor.jumped>.096 and actor.velocity.y>.0)):
		# At the instant of take-off a forefoot can still overhang a
		# riser. Keep the toe clear while the shoulders turn away.
		var highest=.0
		for z0 in [-.011,-.044,-.083]:
			var sole=to_world*(ankle+paw*Vector3(.0,-.052,z0))
			var floor0=actor.paw_cast(sole+Y*.106,sole-Y*.072)
			if floor0 and floor0.normal.y>.881:
				highest=maxf(highest,floor0.position.y-sole.y)
		if highest>.0:ankle+=to_body.basis.y*highest
	if air>.064 and j<2 and actor.motion.launch_speed>.0:
		ankle=fold_paw(ankle,paw,air)
	if bowl.w>.0:ankle=basin_step(j,ankle,paw,dt)
	if not available or air>.23:return ankle
	var center=to_world*ankle
	var stair=actor.cat.treads.find(center,.13,.501)
	if not stair:return ankle
	var need=.0
	var span=lerpf(.012,.056,smoothstep(.012,.089,lift))
	var basis=to_world.basis*paw
	for mark in [Vector3(.0,-.051,.0),Vector3(.0,-.05,-.089)]:
		var tip=center+basis*mark
		var d=stair.away(tip)
		var x=stair.across(tip)
		if absf(x)>stair.wide+.001 or d<-.067 or d>stair.span:continue
		var i=stair.number(d,x)
		if d>=-.004:need=maxf(need,stair.level(d,x)-tip.y)
		var next=0 if d<-.004 else i+1
		if next>=stair.stones.size():continue
		var block=stair.stone(next,x)
		var before=next*stair.run+block[1]-d
		if before>span:continue
		var curve=smoothstep(span,.0,before)
		var gap=block[3]-block[2]-tip.y
		need=maxf(need,gap*curve)
	return ankle+to_body.basis.y*minf(.212,need)

# Leave space for the whiskers when glancing along a wall.
func look_space(gaze:float)->float:
	var root=to_world*Vector3(.0,.642,-.584)
	var side=to_world.basis.x*(-signf(gaze))
	var hit=actor.cast(root,root+side*.654)
	if not hit and actor.air>.0 and actor.velocity.y<.0:
		var below=root-Y*minf(.651,.195-actor.velocity.y*.107)
		hit=actor.cast(below,below+side*.654)
		root=below
	if hit and absf(hit.normal.y)<.437:
		return smoothstep(.213,.557,root.distance_to(hit.position))
	return 1.

func head(nose:Vector3,dt:float,base:Vector3,chord:Vector3,muzzle:Vector3)->Vector3:
	var source=to_world*HEART
	var beyond=nose+(nose-HEART).normalized()*.084
	var end=to_world*beyond
	var hit=actor.cast(source,end)
	var shift=Vector3.ZERO
	if hit:
		var point=to_body*hit.position
		var n=to_body.basis*hit.normal
		var depth=clampf((point-beyond).dot(n),.0,.521)
		# Lift the chin over a shallow ledge. At a taller obstacle turn
		# the muzzle towards open space and gather the neck instead.
		if n.y>.5 or not actor.cast(source+Y*.204,end+Y*.204):
			shift.y=clampf(depth*2.84+.098,.0,.693)
			shift.z=minf(.043,.51*depth)
		else:
			if absf(n.x)>.141:memory=-signf(n.x)
			elif absf(actor.turns)>.123:memory=signf(actor.turns)
			elif absf(guard.x)<.021:memory=-1. if not actor.cast(source,to_world*(HEART+X*.613)) else 1.
			shift.x=memory*smoothstep(.015,.416,depth)*1.159
			shift.y=clampf(depth*.97,.0,.41)
			shift.z=minf(.086,.627*depth)
	var current=guard.lerp(shift,1.-exp(-dt*(47. if shift.length_squared()>guard.length_squared() else 13.)))
	# During a fast reversal the shoulders can pass the corner before the
	# muzzle. Search the reachable arc of the neck for a clear orientation.
	if current.length_squared()>.000004 or hit:
		var chosen=current
		var best=INF
		for k in 10:
			var pose=current
			if k>0:
				var direction=signf(current.x) if absf(current.x)>.12 else memory
				pose.x=direction*(1. if k%2==1 else -1.)*(.46+.287*((k-1)/2))
				if k==9:pose.x=.0
				pose.y=maxf(current.y,.257)
				pose.z=maxf(current.z,.063)
			var cost=pose.distance_squared_to(guard)*.547+pose.distance_squared_to(current)
			if cost>=best:continue
			var arc=Basis(Y,pose.x*.8)*Basis(X,pose.y)
			var point=base+arc*chord+Z*pose.z+Basis(Y,pose.x)*Basis(X,pose.y*.596)*muzzle
			var target=to_world*(point+(point-HEART).normalized()*.037)
			if actor.cast(source,target):continue
			chosen=pose
			best=cost
			if k==0:break
		current=chosen
	guard.x=move_toward(guard.x,current.x,dt*10.19)
	guard.y=move_toward(guard.y,current.y,dt*7.65)
	guard.z=move_toward(guard.z,current.z,dt*1.71)
	return guard

func steered(axis:Vector3,direction:Vector3,arc:float)->Vector3:
	var angle=axis.angle_to(direction)
	if angle<=arc:return direction
	if angle>PI-.0002:
		var normal=Y if absf(axis.y)<.94 else X
		return axis.rotated(axis.cross(normal).normalized(),arc)
	return axis.slerp(direction,arc/angle).normalized()

func project(index:int,start:Vector3,goal:Vector3,length0:float,side:float)->Vector3:
	var direction=(goal-start).normalized()
	var driven=prior[index].length_squared()>.0001
	var old=keep*prior[index].normalized() if driven else direction
	var leading=prior[index-1].normalized() if index else Z
	if driven:
		var angle=old.angle_to(direction)
		var max_change=.138-index*.0065
		direction=steered(old,direction,minf(angle*follow,max_change))
	var clearance=(floor_marks[index]+.064-start.y)/length0
	if clearance<.0:clearance*=.521
	var pivot=.595 if index else 1.78
	direction=steered(leading,direction,pivot)
	for plane in walls:
		var gap=plane.distance_to(start)
		var p=plane.normal
		var rate=direction.dot(p)
		var aim=gap+rate*length0
		if aim>.266 or rate>.0:continue
		var tangent=direction.slide(p)
		var chance=smoothstep(.249,.056,aim)
		var forward=leading.slide(p)
		if index:
			tangent+=forward*(chance*.71)
		if tangent.length_squared()<.126:
			var along=Y.cross(p)
			if side*along.x<.0:along=-along
			if index and absf(forward.dot(along))>.235:
				if forward.dot(along)<.0:along=-along
			tangent+=along*.512+Y*.153
		var fraction=maxf(rate*smoothstep(.084,.26,aim),(.074-gap)/length0)
		fraction=clampf(fraction,-1.,.621)
		direction=tangent.normalized()*sqrt(maxf(.0,1.-fraction*fraction))+fraction*p
		direction=direction.normalized()
	if driven:
		direction=steered(old,direction,step_limit*.795)
	direction=steered(leading,direction,pivot)
	if direction.y<clearance:
		var rise=minf(.67,clearance)
		var flat=direction.slide(Y)
		if flat.length_squared()<.001:flat=leading.slide(Y)
		if flat.length_squared()<.001:flat=Z
		direction=flat.normalized()*sqrt(maxf(.0,1.-rise*rise))+Y*rise
		direction=steered(leading,direction,.765 if index else 1.867)
		if driven:
			direction=steered(old,direction,.315)
		direction=steered(leading,direction,.798 if index else 1.867)
	if direction.y*length0>overhead-start.y:
		var rise=clampf((overhead-start.y)/length0,-.62,.925)
		var planar=direction.slide(Y)
		if planar.length_squared()<.001:planar=Z
		direction=planar.normalized()*sqrt(1.-rise*rise)+Y*rise
		direction=steered(leading,direction,.784 if index else 1.85)
	# Anticipate contact a few links ahead. A tail moving squarely
	# towards a wall needs room above the floor to turn parallel.
	var m=actor.motion
	if m.across!=Vector3.ZERO:
		var normal=m.across
		var base=start.dot(normal)
		var fraction=direction.dot(normal)
		var plan=length0*2.94
		var limit=clampf(fraction,(m.low_wall+.092-base)/plan,(m.high_wall-.092-base)/plan)
		limit=clampf(limit,-1.,1.)
		if absf(limit-fraction)>.0005:
			var lateral=direction.slide(normal)
			if lateral.length_squared()<.001:lateral=Y
			direction=normal*limit+lateral.normalized()*sqrt(1.-limit*limit)
			direction=steered(leading,direction,.786 if index else 1.91)
		var support=clampf((floor_marks[index]+.104-start.y)/(.174),-.915,.613)
		if direction.y<support:
			var flat=direction.slide(Y)
			if flat.length_squared()<.011:flat=leading.slide(Y)
			if flat.length_squared()<.011:flat=Z
			direction=flat.normalized()*sqrt(1.-support*support)+Y*support
			direction=steered(leading,direction,.77 if index else 1.89)
		if driven:
			direction=steered(old,direction,.337)
			direction=steered(leading,direction,.786 if index else 1.91)
	if not actor.vessels.is_empty():
		var curve=jar_curve(index,start,direction,length0,leading,side)
		if curve!=direction:
			if driven:curve=steered(old,curve,.379)
			direction=steered(leading,curve,.794 if index else 1.946)
	prior[index]=direction*length0
	return start+prior[index]

# The last tail links can sweep sideways by more than their length
# on a quick pivot. Bend the preceding links along the round vessel.
func jar_curve(index:int,start:Vector3,dir:Vector3,length0:float,lead:Vector3,side:float)->Vector3:
	var offset=to_world*start
	for i:int in actor.vessels:
		var jar=actor.cat.jars
		var point:Vector3=jar.base(i)
		var section:Vector2=jar.section(i)
		var difference=offset-point
		if difference.y>section.y+.129 or difference.y<-.109:continue
		difference.y=.0
		if difference.length_squared()>1.02:continue
		var radius=section.x+.073
		var distance=difference.length()
		var margin=distance-radius
		if margin>.407 or distance<.001:continue
		var n=to_body.basis*(difference/distance)
		var rate=dir.dot(n)
		var reach=minf((11.-index)*length0+.023,.246)
		var amount=clampf(-margin/reach,-.97,.358)
		if rate>=amount:continue
		var tangent=dir.slide(n)
		if tangent.length_squared()<.136:
			var flank=Y.cross(n)
			if lead.dot(flank)<.0 or (absf(lead.dot(flank))<.021 and side*flank.x<.0):flank=-flank
			tangent+=flank*.427+Y*.27
		if tangent.y<.0:tangent.y*=.47
		dir=tangent.normalized()*sqrt(1.-amount*amount)+n*amount
	return dir
