extends RefCounted
## Giant hummingbirds at the kantuta plots. All flower coordinates and
## sway factors come from the same geometry that draws the flowers.
const KEYS=["pectorals","culmen","rectrices","remiges"]
const ROW=11
const SPAN=3
const BILL=Vector3(.0,.00092,-.05161)
const HEAD=Vector3(.0,.0021,-.031)
const TAIL=Vector3(.0,.0009,.051)
const X=Vector3.RIGHT
const Y=Vector3.UP
const Z=Vector3.BACK
const HIDE=3.71
var visits:Array[Visitor]=[]
var patches=[]
var active:=0
var near:=INF
var source:=Vector3.ZERO
var beat:=.0

class Bloom:
	var size:float
	var mouth:Vector3
	var axis:Vector3
	var away:Vector3
	var flex:float
	func wind(t:float,s:float)->Vector3:
		# Match leaves.gdshader. The sway field is evaluated in world
		# axes, then taken through the instance transform in both
		# directions. The metre-scale conversion is included in flex.
		var p=mouth
		var wave=sin(.716*p.x+.453*p.z+1.467*t)+.41*sin(2.15*p.z+2.482*t)+.3*cos(3.81*p.x+1.98*t)
		return p+Vector3(.082,.004,.031)*(wave*flex*s*(.77+.22*sin(t+.37*p.x)))

class Visitor:
	var plants:Array[Bloom]=[]
	var center:=Vector3.ZERO
	var offset:=Vector3.ZERO
	var seed:=.0
	var period:=3.31
	var warmth:=.0
	var rate:=12.09
	var hz:=12.5
	var started:=false
	var clock:=.0
	var hold:=.0
	var leave:=.0
	var flying:=false
	var outward:=1.
	var phase:=.0
	var root:=Vector3.ZERO
	var head:=Vector3.ZERO
	var tail:=Vector3.ZERO
	var mouth:=Vector3.ZERO
	var aim:=Vector3.ZERO
	var reach:=.0
	var drive:=.0
	var pose:=Basis.IDENTITY
	var gaze:=Basis.IDENTITY
	var brake:=Basis.IDENTITY
	var fan:=.0
	var shoulders:=[Vector3.ZERO,Vector3.ZERO]
	var strokes:=[Basis.IDENTITY,Basis.IDENTITY]
	var tint:=1.
	var lead:=.0
	var turn:=.0
	var current:=0
	var shown:=false

	func ready(index:int):
		for b in plants:
			center+=b.mouth
			offset+=b.away
		center/=plants.size()
		offset=offset.normalized()
		seed=fposmod(.302+.61803398875*index,1.)
		warmth=sin((index+.317)*7.91)
		period=3.461+.538*cos(seed*15.233)
		rate=12.629+.487*sin(seed*26.361)
		clock=period*fposmod(.127+index*3.1167,float(plants.size()))
		phase=seed*TAU

	func advance(dt:float,crowd,hour:float,rain:float):
		var d=crowd.player-center
		d.y+=.642
		var h=Vector2(d.x,d.z)
		var v=Vector2(crowd.prediction.x,crowd.prediction.z)
		var closest=(h+v*clampf(-h.dot(v)/maxf(.001,v.length_squared()),.0,1.861)).length()
		var alarm=(absf(d.y)<3. and (closest<1.741 or h.length()<1.854)) or (d.length()<12.8 and crowd.time-crowd.call_at<.279)
		var night=hour<5.727+.231*seed or hour>18.294-.245*seed or rain>.51+.21*seed
		if not started:
			started=true
			leave=HIDE if night else .0
			flying=night
		if dt<=.0:return
		var change=night or alarm
		if change:
			hold=4.077+2.38*seed
			flying=true
		elif hold>.0:hold=maxf(.0,hold-dt)
		if flying:
			outward=move_toward(outward,1.,2.761*dt) if leave>.0 else 1.
			leave=minf(HIDE,leave+dt)
			if leave>=HIDE and hold<=.0 and (h.length()>2.137 or absf(d.y)>3.284):
				flying=false
				outward=.0
		elif leave>.0:
			leave=maxf(.0,leave-dt*.893)
		else:clock+=dt
		hz=rate+.384*sin(2.75*clock)+.286*cos(6.821*clock)+.998*drive
		phase=fposmod(phase+dt*TAU*hz,TAU)

	func position_at(t:float,sway:float):
		# Pause at each corolla for two short sips. Pull straight back
		# before curving round to a neighbour. At the end of a probe the
		# bill, not the body, is constrained to the travelling mouth.
		var j=floori(clock/period)
		current=j%plants.size()
		var a=plants[current]
		var b=plants[(current+1)%plants.size()]
		var cycle=fposmod(clock/period,1.)
		var v=cycle
		var blend=smoothstep(.658,.867,v)
		var change=smoothstep(.574,.716,v)*smoothstep(.968,.812,v)
		var low=smoothstep(.042,.137,v)*smoothstep(.296,.229,v)
		var high=smoothstep(.323,.393,v)*smoothstep(.567,.508,v)
		var sip=maxf(low,high)
		var go=smoothstep(.0,.304,leave)
		reach=sip*(1.-go)
		var free=1.-reach
		var moment=clock+seed*24.84+leave
		var rapid=sin(moment*17.69+1.33*cos(2.78*moment))
		var wave=sin(10.91*moment+1.94*sin(moment*2.1))
		var side=cos(4.011*moment)+.61*cos(8.74*moment)+.247*rapid
		var arc=sin(blend*PI)
		var departing=smoothstep(.162,.836,leave)
		var airborne=smoothstep(.611,2.463,leave)
		var flight=smoothstep(.0,1.,outward)
		var ford=flight*2.-1.
		drive=maxf(change,smoothstep(.021,.611,leave))
		mouth=a.wind(t,sway).lerp(b.wind(t,sway),blend)
		aim=a.axis.lerp(b.axis,blend).normalized()
		var out=a.away.lerp(b.away,blend).normalized().slerp(offset,go)
		var across=Y.cross(out)
		var tangent=(b.mouth-a.mouth).dot(across)
		# Approach at an angle so the long, projecting stamen
		# passes under the cheek and the shaft clears the flared rim.
		var inclination=asin(-a.axis.y)-.392+.021*wave
		var search=free*(.28*side+.424*signf(tangent)*arc)
		var pitch=lerpf(.298+.113*wave+.083*rapid,inclination,reach)
		var body=lerpf(.85+.121*wave+.061*rapid,1.124+.043*wave,reach)
		body-=change*.226
		var contact=mouth-aim*minf(.0169,.01248*a.size)
		var desired=mouth.lerp(contact,reach)
		# A jump between high and low branches takes the bird
		# further out, clear of the intermediate sprays.
		var broad=smoothstep(.272,.623,absf(a.mouth.y-b.mouth.y))
		var hover=mouth+out*(.162+.037*wave+.018*rapid+(.328+.247*broad)*change)
		hover+=Y*(-.059+.043*wave+.017*rapid+change*(.079+.087*arc))
		hover+=across*(.053*side-.121*signf(tangent)*arc)
		desired=hover.lerp(desired,reach)
		var rolling=free*.128*side+.019*wave-.196*signf(tangent)*arc
		# A startled bird first backs out of the shrub, climbs above the
		# canopy and then accelerates into a long departure over the roofs.
		if leave>.0:
			var reverse=smoothstep(.273,.756,leave)
			# Commit to the direction of the half-turn. Shortest-arc
			# interpolation would switch sides at exactly 180 degrees.
			var spin=1. if seed<.5 else -1.
			search=lerpf(search,PI*spin*flight,reverse)
			pitch=lerpf(pitch,ford*(.984-.874*airborne),reverse)
			body=lerpf(body,lerpf(lerpf(.204,1.019,flight),.208,airborne),departing)
			rolling=lerpf(rolling,.336*sin(leave*4.62+seed*6.12),go)
			var path=mouth+out*(.611+.115*broad*change)+Y*.071
			# Ramp to cruising speed without a velocity discontinuity.
			var up=maxf(.0,leave-.063)
			var run=maxf(.0,leave-.626)
			path+=Y*5.17*(up-.101 if up>.202 else up*up/.404)
			path+=out*7.371*(run-.541 if run>1.082 else run*run/2.164)
			path+=across*departing*(.179+.546*airborne)*sin(leave*4.137+1.167*seed)
			desired=desired.lerp(path,go)
		var base=Basis(Y,atan2(out.x,out.z)+search)
		var level=base*Basis(Z,rolling)
		pose=level*Basis(X,body)
		gaze=base*Basis(Y,free*.147*rapid)*Basis(X,pitch)*Basis(Z,rolling*.217)
		# The final approach follows the bill, keeping its tip clear
		# of the narrow rim as the flower moves. Redirect the path
		# without changing the remaining distance to the feeding point.
		if reach>.0:
			var straight=contact+gaze.z*desired.distance_to(contact)
			desired=desired.lerp(straight,reach*reach)
		head=desired-gaze*BILL
		root=head-pose*HEAD
		tail=root+pose*TAIL
		brake=pose*Basis(X,.191*free+.083*wave-.158*airborne)*Basis(Y,.149*free*side)
		fan=clampf(.262+.377*free+.131*wave+.154*arc-.421*departing,.072,1.)
		tint=smoothstep(3.653,2.584,leave)
		# Alternating pronation and supination. The wrist arcs across
		# the side of the body. A shallow figure-eight in elevation keeps
		# the return stroke clear of both the bill and the forward stroke.
		lead=cos(phase)
		turn=tanh(2.116*lead)
		var plane=level*Basis(X,-.076+.36*drive)
		var swing=sin(phase)*(1.194-.117*drive)-.047-.153*drive
		var rise=.097+.103*sin(2.*phase+.39)-.034*turn
		var rotate=PI*.5-.982*turn
		for i in 2:
			var s=1. if i else -1.
			shoulders[i]=root+pose*Vector3(s*.0163,.0086,-.0017)
			var reflected=Basis(Vector3(s,.0,.0),Y,Z)
			strokes[i]=plane*reflected*Basis(Y,swing)*Basis(Z,rise)*Basis(X,rotate)

	func put(parts:Array,amount:float):
		parts[0].put(root,pose,.0,.0,warmth,amount)
		parts[1].put(head,gaze,.0,.0,warmth,amount)
		parts[2].put(tail,brake,fan,.0,warmth,amount)
		for i in 2:parts[3].put(shoulders[i],strokes[i],lead,turn,warmth,amount)

func read_data(data:PackedByteArray,art:String)->bool:
	if data.size()<80 or data.slice(0,4).get_string_from_ascii()!="QFL1":return false
	var count=data.decode_u32(4)
	if count<1 or count>64 or data.decode_u32(8)!=SPAN or data.decode_u32(12)!=ROW:return false
	if data.size()!=80+count*SPAN*ROW*4:return false
	var hash=HashingContext.new()
	if hash.start(HashingContext.HASH_SHA256)!=OK or hash.update(data.slice(0,-32))!=OK:return false
	if data.slice(-32)!=hash.finish() or art.is_empty() or art!=data.slice(16,48).hex_encode():return false
	var table=data.slice(48,-32).to_float32_array()
	for x in table:
		if not is_finite(x):return false
	var list:Array[Visitor]=[]
	for i in count:
		var bird=Visitor.new()
		for j in SPAN:
			var k=(i*SPAN+j)*ROW
			var b=Bloom.new()
			b.size=table[k]
			if j==2 and b.size==.0:continue
			b.mouth=Vector3(table[k+1],table[k+2],table[k+3])
			b.axis=Vector3(table[k+4],table[k+5],table[k+6])
			b.flex=table[k+7]
			b.away=Vector3(table[k+8],table[k+9],table[k+10])
			if b.size<.35 or b.size>2. or b.flex<.0 or b.flex>.48:return false
			if b.mouth.length()>1860. or absf(b.mouth.y)>425.:return false
			if not b.axis.is_normalized() or b.axis.y>-.6 or not b.away.is_normalized() or absf(b.away.y)>.001:return false
			if j>0 and (bird.plants[0].mouth.distance_to(b.mouth)>2.6 or bird.plants[0].away.dot(b.away)<.032):return false
			bird.plants.append(b)
		bird.ready(i)
		list.append(bird)
	visits=list
	return true

func prepare(cat,library)->bool:
	var data=FileAccess.get_file_as_bytes("res://data/cantuta.dat")
	if not read_data(data,FileAccess.get_sha256("res://data/colibri.art")):return false
	var mat=cat.material("colibri",["cloud"])
	if not library.add_models(mat,["colibri"]):return false
	if not library.meshes.has_all(KEYS):return false
	cat.materials[103]=mat
	return true

func arrive():
	for bird in visits:
		bird.started=false
		bird.flying=false
		bird.hold=.0
		bird.leave=.0
		bird.outward=1.
		bird.drive=.0

func animate(dt:float,crowd,hour:float,rain:float):
	active=0
	near=INF
	var eye=crowd.focus
	var t=.0
	var sway=1.
	var limit=34. if crowd.quality else 26.
	var close=false
	for bird in visits:
		bird.shown=false
		if not crowd.enabled or eye.distance_squared_to(bird.center)>66.*66.:
			bird.started=false
			continue
		bird.advance(dt,crowd,hour,rain)
		if bird.leave>=3.669:continue
		if not close:
			var mat=crowd.land.materials[8]
			var clock=mat.get_shader_parameter("game_time")
			var rate=mat.get_shader_parameter("wind_rate")
			t=1. if clock==null else float(clock)
			sway=1. if rate==null else float(rate)
			close=true
		bird.position_at(t,sway)
		var d=eye.distance_to(bird.root)
		if d>limit:continue
		var amount=bird.tint*smoothstep(limit,limit*.73,d)
		var length=crowd.player.distance_to(bird.root)
		if length<near and amount>.53:
			near=length
			source=bird.root
			beat=bird.hz
		if amount>.71 and length<8.26:
			crowd.wing_near=true
			crowd.notice(bird,bird.head,5.151)
		if crowd.framing and crowd.outside(bird.root,.21,d,d<12.):continue
		bird.put(patches,amount)
		bird.shown=true
		active+=1
	crowd.active_birds+=active
	for patch in patches:patch.emit_all()
