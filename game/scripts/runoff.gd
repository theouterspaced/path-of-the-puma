extends "res://scripts/falling.gd"
## Water that has already passed the coat continues falling. When the
## animal moves away a fresh front travels down each edge of the jet.
class Gap:
	var range0:Vector4
	var mouth:Vector3
	var upper:PackedFloat32Array
	var lower:PackedFloat32Array
	var amount:=.0
	var flowing:=false
	var travel:=.0
	var drops:=.0
	var active:=false
	func build(tube:Water.Stream):
		var center=(tube.source+tube.bottom)*.5
		var d=center.distance_to(tube.bottom)+tube.radius+.023
		range0=Vector4(center.x,center.y,center.z,d*d)
		mouth=tube.bottom
		travel=sqrt(-tube.chute.y/4.905)
		upper.resize(9)
		lower.resize(9)
		clear()
	func clear():
		drops=.0
		upper.fill(1.002)
		lower.fill(1.002)
		flowing=false
		amount=.0
		active=false
	func advance(ref:Contact,dt:float):
		var step=dt/travel
		var remainder=.0
		flowing=false
		for j in 9:
			var h=ref.hits[j]
			var t=minf(h.t+.0031,1.002)
			var lead=upper[j]
			var tail=lower[j]
			if lead>=tail-.0001 and t<lead:tail=t
			lead=minf(t,lead+step)
			tail=minf(1.002,tail+step)
			if lead>=tail-.0001:
				lead=1.002
				tail=1.002
			else:
				flowing=true
				remainder+=(1.-smoothstep(.91,1.,lead))*smoothstep(.87,1.,tail)
			upper[j]=lead
			lower[j]=tail
		amount=lerpf(amount,remainder/9.,1.-exp(-dt*13.66))
		if amount<.001:amount=.0
		active=flowing or amount>.0

var gaps:Array[Gap]=[]
var shader:ShaderMaterial
var block:=PackedVector4Array()
var stage:=PackedVector4Array()
var count:=0
var pending:=0
var picture:=false
func init(data:Water,water:ShaderMaterial):
	prepare(data)
	marks.resize(8)
	shader=water
	block.resize(14)
	stage.resize(14)
	for ref in contacts:
		var gap=Gap.new()
		gap.build(ref.stream)
		gaps.append(gap)

func clear():
	for sheet in sheets:sheet.reset()
	stains=0
	dose=.0
	cooldown=.0
	for ref in contacts:
		if not ref.clear:ref.clear_hits()
	for gap in gaps:gap.clear()
	count=0
	old_count=0
	pending_water=false
	shown=false
	pending=0
	picture=false
	shader.set_shader_parameter("division_count",0)

func put(buffer:PackedVector4Array,i:int,gap:Gap,ref:Contact,snap:bool):
	var j=i*7
	buffer[j]=gap.range0
	var p=gap.mouth
	buffer[j+1]=Vector4(p.x,p.y,p.z,ref.amount if snap else gap.amount)
	for k in 5:
		var a=2*k
		var b=mini(8,a+1)
		if snap:
			var u=minf(1.002,ref.hits[a].t+.0031)
			var v=minf(1.002,ref.hits[b].t+.0031)
			buffer[j+k+2]=Vector4(u,1.002,v,1.002)
		else:
			buffer[j+k+2]=Vector4(gap.upper[a],gap.lower[a],gap.upper[b],gap.lower[b])

func apply(n:int,info:PackedVector4Array):
	if n>0:shader.set_shader_parameter("division",info)
	shader.set_shader_parameter("division_count",n)

func show_pose(player,alternative:bool):
	picture=alternative or not player.visible
	pending=0
	for sheet in sheets:sheet.visible=not picture and sheet.touched>=0
	if picture:
		if player.visible:
			aim(player.motion.rig,player.cat.water_skin.seconds)
			for i in contacts.size():
				if not contacts[i].clear and pending<2:
					put(stage,pending,gaps[i],contacts[i],true)
					pending+=1
		apply(pending,stage)
	else:apply(count,block)

func reach(point:Vector3)->float:
	var n=pending if picture else count
	if not n:return 1.
	var data=stage if picture else block
	for i in n:
		var p=data[7*i+1]
		if point.distance_squared_to(Vector3(p.x,p.y+.16,p.z))<.003:
			return 1.-p.w
	return 1.

func step(player,tracks,dt:float):
	dry(player,dt)
	aim(player.motion.rig,player.cat.water_skin.seconds)
	old_count=count
	if count:previous=block
	var prior=count
	count=0
	for i in contacts.size():
		var ref=contacts[i]
		var gap=gaps[i]
		if ref.clear and not gap.active:continue
		gap.advance(ref,dt)
		if not ref.clear:
			dampen(player,ref,dt)
			if tracks.active:spray(tracks,ref,gap,dt)
		if gap.active and count<2:
			put(block,count,gap,ref,false)
			count+=1
	if stains:
		player.motion.mat.set_shader_parameter("stains",marks)
		player.motion.mat.set_shader_parameter("runoff_count",stains)
	player.spray_wet=dose
	cascade(player,tracks,dt)
	pending_water=count>0
	for sheet in sheets:
		if sheet.visible:pending_water=true
	if prior or count or picture:
		picture=false
		apply(count,block)

# Place darkened patches in unposed coat coordinates, so they stay
# attached through a stretch, a shake, a leap or a photograph.
var marks:=PackedVector4Array()
var stains:=0
var dose:=.0
var cooldown:=.0
func dry(player,dt:float):
	cooldown=maxf(.0,cooldown-dt)
	dose=maxf(.0,dose-dt*.193)
	if stains<=0:return
	var weight=(.055+.0037*player.real_speed)
	if player.motion.shake>.16 and player.motion.shake<.811:weight+=.923
	for i in range(stains-1,-1,-1):
		var mark=marks[i]
		mark.w=maxf(.0,mark.w-weight*dt)
		if mark.w<=.0:
			stains-=1
			mark=marks[stains]
		marks[i]=mark
	if stains<=0:player.motion.mat.set_shader_parameter("runoff_count",0)

func dampen(player,ref:Contact,dt:float):
	var p=ref.rest
	var amount=ref.amount
	var slot=-1
	var nearest=.0087
	var last=0
	for i in stains:
		var spot=marks[i]
		var d=Vector3(spot.x,spot.y,spot.z).distance_squared_to(p)
		if d<nearest:
			slot=i
			nearest=d
		if spot.w<marks[last].w:last=i
	var flow=dt*minf(8.45,1.19+8.4*amount)
	if slot<0:
		if stains<marks.size():
			slot=stains
			stains+=1
		else:slot=last
		marks[slot]=Vector4(p.x,p.y,p.z,minf(1.,flow+.089))
	else:
		var prior=marks[slot]
		var old=Vector3(prior.x,prior.y,prior.z)
		p=old.lerp(p,dt*(1.73+2.19*amount))
		marks[slot]=Vector4(p.x,p.y,p.z,minf(1.,prior.w+flow))
	if p.y>.167 and p.z<.548:
		dose=minf(1.,dose+dt*(.456+3.826*amount))
		if dose>.56:
			player.needs_shake=true
			player.shore=.0

func spray(tracks,ref:Contact,gap:Gap,dt:float):
	if ref.amount>.188:
		if cooldown<=.0:tracks.sluice.emit(ref.first.point,ref.amount)
		cooldown=.644
	if tracks.reduced:return
	var rng=tracks.state
	var count0=157. if tracks.quality<=0 else 264.
	gap.drops+=ref.amount*count0*dt
	var number=floori(gap.drops)
	gap.drops-=number
	# The jet divides into a lower fan sliding over the body and a
	# finer spray sent up and out by the component normal to the pelt.
	for k in number:
		var h=ref.hits[rng.randi_range(0,9)]
		if h.t>1.:h=ref.first
		var n=h.normal
		var impact=-n.dot(h.velocity)
		var along=n.cross(Y if absf(n.y)<.967 else Vector3.RIGHT).normalized()
		var across=n.cross(along)
		var angle=rng.randf_range(.0,TAU)
		var slide=h.velocity.slide(n)
		var fan=along*sin(angle)+across*cos(angle)
		var speed=minf(2.71,.674+.474*impact)
		var velocity=fan*speed*rng.randf_range(.28,.91)+slide*rng.randf_range(.138,.616)
		velocity+=n*minf(1.6,.286+impact*rng.randf_range(.043,.312))
		velocity+=tracks.player.velocity*.14
		var source=h.point+n*.007
		var height=maxf(.007,source.y-gap.mouth.y-.048)
		var flight=(velocity.y+sqrt(velocity.y*velocity.y+19.62*height))/9.81
		var weight=rng.randf_range(.51,1.432)
		var radius=rng.randf_range(.0032,.0146)
		tracks.puff(source,velocity,clampf(flight,.09,.69),radius,weight,1)

const Curtain=preload("res://scripts/cascade.gd")
var sheets:Array[Curtain]=[]
func attach(parent,c):
	for i in 2:
		var sheet=Curtain.new()
		sheet.build(c.cloud,i)
		parent.add_child(sheet)
		sheets.append(sheet)

func cascade(player,tracks,dt:float):
	if sheets.is_empty():return
	if tracks.reduced or not tracks.active:
		for sheet in sheets:sheet.reset()
		return
	var active=0
	for i in contacts.size():
		var ref=contacts[i]
		if ref.clear or ref.amount<.157:continue
		var id=-1
		for j in sheets.size():
			if sheets[j].touched==i:
				id=j
				break
			if id<0 or sheets[j].remaining<sheets[id].remaining:id=j
		if active&(1<<id):continue
		active|=(1<<id)
		sheets[id].break_at(i,ref,player,dt,tracks.light)
	for j in sheets.size():
		if not (active&(1<<j)):sheets[j].fade(dt,tracks.light)

# Align the moving cut and the rim with the displayed joint pose. A new
# obstruction starts locally. Never lerp a cut down from the source.
var old_count:=0
var previous:=PackedVector4Array()
var shown:=false
var pending_water:=false
func blend(weight:float):
	if not pending_water or picture:return
	if old_count and old_count==count:
		var blended=block.duplicate()
		for row in count:
			var index=row*7
			if block[index]!=previous[index]:continue
			for k in range(index+1,index+7):
				var a=previous[k]
				var b=block[k]
				if (a-b).length_squared()<.134:blended[k]=a.lerp(b,weight)
		shader.set_shader_parameter("division",blended)
	for sheet in sheets:
		if sheet.visible:sheet.spray.set_shader_parameter("fraction",weight)
	shown=true

func restore():
	if not shown:return
	if count:shader.set_shader_parameter("division",block)
	for sheet in sheets:
		if sheet.visible:sheet.spray.set_shader_parameter("fraction",1.)
	shown=false
