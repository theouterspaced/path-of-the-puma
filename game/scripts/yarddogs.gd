extends RefCounted
## A handful of dogs can be visible at once. A shared texture holds the
## complete joint transforms for one frame, including directional shadows.
const Dog=preload("res://scripts/allqu.gd")
const Rig=preload("res://scripts/allqu_pose.gd")
const Surface=preload("res://scripts/skin.gd")
const SLOTS=8
const UP=Vector3.UP
const STRIDE=8
var yards:Array[Dog]=[]
var active:=0
var rig=Rig.new()
var poses=PackedFloat32Array()
var bones:ImageTexture
var skin:Image
var previous:=Vector3.ZERO
var footfalls:=0
var warnings:=0
var pads:=Vector3.ZERO
var voice:=Vector3.ZERO
var volume:=.0
var throat:=.0
var pitch:=1.
var fresh:=true

func read(raw:PackedByteArray)->bool:
	if raw.size()<8 or raw.slice(0,4).get_string_from_ascii()!="QYD1":return false
	var n=raw.decode_u32(4)
	if n<1 or n>256 or raw.size()!=8+4*n*STRIDE:return false
	var rows=raw.slice(8).to_float32_array()
	var pets:Array[Dog]=[]
	for j in range(0,rows.size(),STRIDE):
		for k in STRIDE:
			if not is_finite(rows[j+k]):return false
		var dog=Dog.new()
		dog.home=Vector3(rows[j],rows[j+1],rows[j+2])
		if absf(dog.home.x)>1256. or absf(dog.home.z)>1256. or absf(dog.home.y)>514.:return false
		dog.radius=rows[j+3]
		dog.bearing=rows[j+4]
		dog.scale=rows[j+5]
		if dog.radius<3.55 or dog.radius>6.43 or absf(dog.bearing)>3.142:return false
		if dog.scale<.87 or dog.scale>1.112:return false
		if rows[j+6]<.0 or rows[j+6]>9. or rows[j+6]!=floorf(rows[j+6]):return false
		dog.coat=int(rows[j+6])
		dog.seed=rows[j+7]
		if dog.seed<.0 or dog.seed>1.:return false
		for other in pets:
			var d=dog.home-other.home
			if d.x*d.x+d.z*d.z<82.*82.:return false
		pets.append(dog)
	yards=pets
	return true

func prepare(cat,library)->bool:
	if not read(FileAccess.get_file_as_bytes("res://data/kennels.dat")):return false
	for pet in yards:
		if absf(cat.height(pet.home.x,pet.home.z)-pet.home.y)>.146:return false
	var mat=cat.material("dog",["cloud"])
	var coat=Surface.coat_texture()
	if not coat:return false
	mat.set_shader_parameter(&"fibers",coat)
	poses.resize(384*SLOTS)
	skin=Image.create_from_data(96,SLOTS,false,Image.FORMAT_RGBAF,poses.to_byte_array())
	bones=ImageTexture.create_from_image(skin)
	mat.set_shader_parameter(&"poses",bones)
	if not library.add_models(mat,["allqu"]):return false
	for i in 3:
		if not library.meshes.has("dog"+str(i)):return false
	cat.materials[104]=mat
	return true

func arrive():
	fresh=true
	for pet in yards:pet.last_visit=-100.

func slope(cat,p:Vector3)->Vector3:
	const B=.083
	var dx=cat.height(p.x-B,p.z)-cat.height(p.x+B,p.z)
	var dz=cat.height(p.x,p.z-B)-cat.height(p.x,p.z+B)
	return Vector3(dx,2.*B,dz).normalized()

func listen(pet:Dog,crowd,start:float,center:Vector3):
	var step=pet.strike>start
	var call=pet.snort>start
	if not (step or call):return
	var p=center+Vector3(pet.position.x,.0,pet.position.y)
	p.y=crowd.land.height(p.x,p.z)
	var d=p.distance_to(crowd.player)
	if d>=13.:return
	var hush=1.
	var n=ceili(d/.347)
	for i in range(1,n):
		if crowd.ground.free_at(p.lerp(crowd.player,float(i)/n))<.119:
			hush=.217
			break
	pitch=1./pet.scale
	if step and d<9.32:
		footfalls+=1
		pads=p+UP*.026
		volume=(.058+.226*smoothstep(.21,5.54,pet.speed))*smoothstep(9.32,4.15,d)*hush
	if call:
		warnings+=1
		voice=p+UP*.427*pet.scale
		throat=.328*smoothstep(13.,7.14,d)*hush

func show(pet:Dog,center:Vector3,crowd,bodies:Array,limit:float,time:float):
	var land=crowd.land
	var xz=pet.position
	var p=Vector3(center.x+xz.x,.0,center.z+xz.y)
	p.y=land.height(p.x,p.z)
	var d=p.distance_to(crowd.focus)
	if p.distance_squared_to(crowd.player)<68.:
		crowd.notice(pet,p+UP*(.323*pet.scale),3.422+.147*minf(3.,pet.speed))
	if d>=limit or active>=SLOTS:return
	if crowd.framing and crowd.outside(p,.926,d,true):return
	var view=d/crowd.eye_zoom
	var b=crowd.flat_basis(pet.yaw,pet.scale)
	var tr=Transform3D(b,p)
	rig.pose(land,tr,pet.scale,pet.body,pet.twist,pet.stride,time,pet.seed,pet.gaze,pet.tilt,pet.alert,pet.sniff,pet.pant)
	rig.transfer(poses,active)
	var opacity=1.-smoothstep(limit*.859,limit,d)
	var q=2 if view<(2.81 if crowd.compact else 4.36+crowd.quality*.811) else (1 if view<(9.46 if crowd.compact else 17.12) else 0)
	bodies[q].put(p,b,active,pet.coat,opacity,.0)
	if view<18.:
		var flat=crowd.slope_basis(pet.yaw,slope(land,p),Vector3(.247,1.,.413)*pet.scale)
		crowd.shades.put(p+UP*.008,flat,.0,.0,.0,.0,.449)
		if view<8.2:
			for j in 4:
				var amount=rig.contact[j]
				if amount<.124:continue
				var foot=tr*rig.feet[j]
				var a=crowd.slope_basis(pet.yaw,slope(land,foot),Vector3(.068,1.,.094)*pet.scale)
				crowd.shades.put(foot+UP*.004,a,.0,.0,.0,.0,.592*amount)
	active+=1

func animate(dt:float,crowd,bodies:Array,hour:float):
	active=0
	if not crowd.enabled:
		fresh=true
		return
	var limit=41. if crowd.compact else 57.
	var cutoff=(limit+9.)*(limit+9.)
	var puma:Vector3=crowd.player
	var h=minf(.2,dt)
	var shift=puma-previous
	if fresh or shift.length_squared()>16. or dt<=.0:shift=Vector3.ZERO
	var motion=shift.limit_length(h*12.061)/maxf(h,.0001)
	if not fresh and dt>.0:motion=motion.lerp(crowd.prediction/.367,.124)
	if dt>.0 or fresh:previous=puma
	fresh=false
	var steps=clampi(ceili(h*60.-.00001),1,12)
	var step=h/steps
	var time:float=crowd.time
	for pet in yards:
		var center=pet.home
		if center.distance_squared_to(crowd.focus)>cutoff:continue
		for j in steps:
			var left=steps-j-1
			var diff=puma-center-shift*(float(left)/steps)
			pet.advance(step,time-step*left,Vector2(diff.x,diff.z),Vector2(motion.x,motion.z),diff.y,crowd.call_at,hour<5. or hour>19.7)
		if step>.0:listen(pet,crowd,time-h+.00001,center)
		show(pet,center,crowd,bodies,limit,time)
	if active:
		skin.set_data(96,SLOTS,false,Image.FORMAT_RGBAF,poses.to_byte_array())
		bones.update(skin)
