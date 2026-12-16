extends RefCounted
## Long-lens photography. While the simulation is still, use the actual
## terrain and rooftops to find the parts of the city in the photograph.
## Render additional sectors without moving the player or the physics grid.

const SIDE=1441
const BINS=720
const START=SIDE*SIDE
const TOTAL=START+2*BINS*BINS
const NORMAL_NEAR=.054
const MAX_ANGLE=18.

const Elevation=preload("res://scripts/elevation.gd")

static func heights(path:="res://data/roofline.dat",stamp:=PackedByteArray())->PackedByteArray:
	# An older map without the auxiliary data still supports photographs.
	if stamp.is_empty():stamp=Elevation.signature()
	return Elevation.layer(stamp,path,"QRF3",SIDE,2,TOTAL)

# At a high viewpoint a near plane only five centimetres from the eye
# can send both the bridge surface and river to the same depth. Only
# lengthen it inside an empty sphere, keeping the player in that test.
static func clearance(data:PackedByteArray,eye:Vector3,runner:Vector3,angle:float,ratio:float)->float:
	if data.size()!=TOTAL or angle>MAX_ANGLE:return NORMAL_NEAR
	var radius=minf(10.,eye.distance_to(runner+Vector3.UP*.53)-1.678)
	radius=minf(radius,1439.-maxf(absf(eye.x),absf(eye.z)))
	if radius<.09:return NORMAL_NEAR
	var c=Vector2(eye.x,eye.z)*.25+Vector2(360.,360.)
	var start=Vector2i((c-Vector2.ONE*(radius*.25)).floor())
	var end=Vector2i((c+Vector2.ONE*(radius*.25)).floor())
	var limit=radius*radius
	for j in range(start.y,end.y+1):
		var dz=maxf(.0,absf(c.y-j-.5)-.5)*4.
		for i in range(start.x,end.x+1):
			var dx=maxf(.0,absf(c.x-i-.5)-.5)*4.
			var floor_y=data.decode_s16(START+2*(j*BINS+i))*.0625
			var dy=maxf(.0,eye.y-floor_y)
			limit=minf(limit,dx*dx+dz*dz+dy*dy)
			if limit<.0169:return NORMAL_NEAR
	var tangent=tan(deg_to_rad(angle)*.5)
	var corner=sqrt(1.+tangent*tangent*(1.+ratio*ratio))
	return maxf(NORMAL_NEAR,(sqrt(limit)-.096)*.862/corner)

var sectors={}
var geometry={}
var surface={}
var ranked:Array[Array]=[]
var plan:Dictionary[Vector3i,bool]={}
var queue:Array[Vector3i]=[]
var eyes=Transform3D.IDENTITY
var ratio=1.
var frame_width=.0
var present=false
var age=.0
var focus=.0
var has_subject=false
var hits=PackedFloat32Array()

func mark(q:Vector3,weight:float,edge:float):
	var here=Vector2(q.x,q.z)/96.
	var k=Vector2i(here.floor())
	for z in range(k.y-1,k.y+2):
		for x in range(k.x-1,k.x+2):
			var u=Vector2i(x,z)
			var dx=maxf(.0,absf(here.x-x-.5)-.5)*96.
			var dz=maxf(.0,absf(here.y-z-.5)-.5)*96.
			var r=(dx*dx+dz*dz)/(edge*edge)
			if r<7.8:sectors[u]=sectors.get(u,.0)+weight/(1.+r*r)

func trace(cat,eye:Vector3,axis:Vector3,weight:float,width:float):
	# March more densely in the near field. Only the selection needs a
	# distance estimate. Depth testing, culling and the final occlusion
	# still use the actual, full-resolution meshes.
	var t=1.5
	var dem:Image=cat.dem
	var roof:PackedByteArray=cat.roofline
	var known=roof.size()==TOTAL
	var closest=30.
	var where=.0
	while t<4200.:
		var p=eye+axis*t
		if maxf(absf(p.x),absf(p.z))>1439.9 or p.y>532.:break
		var x=roundi(p.x*.5)+720
		var z=roundi(p.z*.5)+720
		var top=dem.get_pixel(x*2,z*2).r
		if known:top+=roof[z*SIDE+x]*.1
		var diff=p.y-top
		if diff<.12:
			mark(p,weight,clampf(14.+t*width*.199,14.,57.))
			hits.append(t)
			return
		if diff<closest:
			closest=diff
			where=t
		t+=2. if t<268. else (3.54 if t<835. else (5.3 if t<1955. else 7.4))
	if where>0. and closest<13.2:
		mark(eye+axis*where,weight*.36,18.)
		hits.append(where)

func solve(land,view:Transform3D,angle:float,aspect:float):
	eyes=view
	frame_width=angle
	ratio=aspect
	sectors.clear()
	hits.clear()
	plan.clear()
	ranked.clear()
	var y=tan(deg_to_rad(angle)*.5)
	var x=y*aspect
	var axis=view.basis
	var eye=view.origin
	var width=2.*maxf(x,y)
	var q:int=0 if land.compact else land.quality+1
	var rows=2 if angle>4. else 1
	var cols=3 if angle>6. else 2
	trace(land.cat,eye,-axis.z,5.,width)
	for j in range(-rows,rows+1):
		var b=j*.932/rows
		for i in range(-cols,cols+1):
			if i==0 and j==0:continue
			var a=i*.943/cols
			trace(land.cat,eye,-axis.z+axis.x*(a*x)+axis.y*(b*y),1.278-.305*(a*a+b*b),width)
	focus=.0
	has_subject=false
	if not hits.is_empty():
		var front:float=hits[0]
		hits.sort()
		focus=hits[hits.size()/2]
		has_subject=front>140. and focus>120.
	var terrain=[]
	for k:Vector2i in sectors:
		var gain:float=sectors[k]
		var projected=Vector2(eye.x-k.x*96.-48.,eye.z-k.y*96.-48.).length()*width
		if land.grids.has(k):
			terrain.append([gain,k])
		if not land.locations.has(k):continue
		var layers:Array=land.locations[k]
		for level in [1,2]:
			if layers[level].is_empty():continue
			var key=Vector3i(k.x,k.y,level)
			if land.drawn[level].has(k) and not geometry.has(key):continue
			var cost=0
			for item in layers[level]:cost+=item[3]
			var priority:float=gain
			if level==2:
				if cost>1550000:priority*=.52
				if projected>[92.,171.,241.,308.][q]:continue
				priority*=.472*(1.-.702*smoothstep(49.,255.,projected))
			if geometry.has(key):priority*=1.32
			ranked.append([priority,key,cost])
	ranked.sort_custom(func(a,b):return a[0]>b[0])
	terrain.sort_custom(func(a,b):return a[0]>b[0])
	# A hard cap on both sectors and uncompressed stream bytes bounds
	# the cost at difficult sightlines such as the central palace walls.
	var budget:int=[16,26,39,55][q]*1048576
	var count:int=[7,12,19,27][q]
	var chosen={}
	for entry in ranked:
		var u:Vector3i=entry[1]
		var k=Vector2i(u.x,u.y)
		if count<=0:break
		if entry[2]>budget:continue
		if u.z==2 and not land.locations[k][1].is_empty():
			if not chosen.has(k) and (not land.drawn[1].has(k) or geometry.has(Vector3i(k.x,k.y,1))):continue
		chosen[k]=true
		budget-=entry[2]
		count-=1
		plan[u]=true
	for i in mini([7,12,18,24][q],terrain.size()):
		chosen[terrain[i][1]]=true
	# Continue the intermediate silhouettes beyond the focused patch.
	# This ring is usually already loaded. It helps the shorter draw
	# distances when framed rooftops overlap the adjacent sector.
	var rim=[]
	var pool={}
	for entry in terrain:
		var k:Vector2i=entry[1]
		for y0 in range(k.y-1,k.y+2):
			for x0 in range(k.x-1,k.x+2):
				var u=Vector2i(x0,y0)
				if pool.has(u):continue
				pool[u]=true
				if not land.locations.has(u) or land.locations[u][0].is_empty():continue
				if plan.has(Vector3i(x0,y0,1)):continue
				var low=Vector3i(x0,y0,0)
				if land.drawn[0].has(u) and not geometry.has(low):continue
				if land.drawn[1].has(u) and not geometry.has(Vector3i(x0,y0,1)):continue
				var cost=0
				for item in land.locations[u][0]:cost+=item[3]
				var weight=sectors.get(u,.0)+entry[0]*.035
				rim.append([weight,low,cost])
	rim.sort_custom(func(a,b):return a[0]>b[0])
	var left=2293760
	for i in mini(rim.size(),32):
		var part=rim[i]
		if part[2]>left:continue
		left-=part[2]
		plan[part[1]]=true
	return chosen

func set_ground(land,selected:Dictionary):
	var updated=false
	for k:Vector2i in surface.keys():
		if selected.has(k):continue
		var tile=land.grids[k]
		tile.mesh=surface[k][0]
		tile.cast_shadow=surface[k][1]
		tile.custom_aabb=land.ground_bounds[k]
		updated=true
		surface.erase(k)
	for k:Vector2i in selected:
		if surface.has(k) or not land.grids.has(k) or land.divided.has(k):continue
		var tile=land.grids[k]
		if tile.mesh==land.cat.steps[0]:continue
		surface[k]=[tile.mesh,tile.cast_shadow]
		tile.mesh=land.cat.steps[0]
		if not land.compact:tile.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		tile.custom_aabb=land.ground_bounds[k]
		updated=true
	if updated:
		var farthest=7 if land.compact else [6,5,2][land.quality]
		var grid=land.cat.plains[farthest]
		var edge=land.cat.steps[farthest]
		for area in land.blocks:area.refresh(grid,edge,land.divided)

func stage(land,tiles:Dictionary):
	set_ground(land,tiles)
	queue.clear()
	for key:Vector3i in geometry.keys():
		if plan.has(key):continue
		var k=Vector2i(key.x,key.y)
		var part=land.drawn[key.z].get(k)
		if part and part==geometry[key]:
			part.visible=false
			land.drop_cell(k,key.z)
		geometry.erase(key)
	for key:Vector3i in plan:
		if not land.drawn[key.z].has(Vector2i(key.x,key.y)):queue.append(key)
	land.flush_mask()

func develop(land,all:bool):
	var start=Time.get_ticks_usec()
	while not queue.is_empty() and not land.read_failed:
		var key=queue.pop_front()
		var k=Vector2i(key.x,key.y)
		if land.drawn[key.z].has(k):continue
		# A regular sector already in the loading queue stays resident
		# when the player returns to the street.
		var retain=false
		for task in land.pending:
			if task[1]==k and task[2]==key.z:
				retain=true
				break
		land.emit_cell(k,key.z)
		if land.read_failed:break
		if not retain:
			var node=land.drawn[key.z][k]
			geometry[key]=node
			# Compact play replaces plants close to the cat with individual
			# billboards. The distant field still needs its hillside silhouette.
			if land.compact and key.z>0:
				for part in node.get_children():
					if part.has_meta(&"plant_model") and part.get_meta(&"plant_model") in [50,51,52]:
						part.visible=true
		if not all and Time.get_ticks_usec()-start>4410:break
	land.flush_mask()

const LIGHT_PROPERTIES=[
	&"directional_shadow_max_distance",&"directional_shadow_split_1",
	&"directional_shadow_split_2",&"directional_shadow_split_3",
	&"directional_shadow_fade_start",&"shadow_blur",
	&"shadow_bias",&"shadow_normal_bias"]
var defaults=[]
var last_view=Transform3D.IDENTITY
var held_angle=.0
var precision=NORMAL_NEAR
var elapsed=.0
var lit=false

func set_zoom(cat,amount:float):
	for key in [cat.GROUND,cat.SIMPLE,cat.CONTACT]:
		cat.materials[key].set_shader_parameter(&"photo_zoom",amount)

func normal_light(light:DirectionalLight3D):
	if not lit:return
	for i in defaults.size():light.set(LIGHT_PROPERTIES[i],defaults[i])
	lit=false

func illuminate(light:DirectionalLight3D):
	if not light.shadow_enabled or not has_subject or focus<defaults[0]:
		normal_light(light)
		return
	# Concentrate two cascades around the middle of the visible scene.
	# The rest still cover objects between the subject and the eye.
	var distance=clampf(roundf(focus*1.217/8.)*8.,defaults[0],2672.)
	light.directional_shadow_max_distance=distance
	light.directional_shadow_split_1=.683
	light.directional_shadow_split_2=.791
	light.directional_shadow_split_3=.852
	light.directional_shadow_fade_start=.92
	light.shadow_blur=.93
	light.shadow_bias=.0152
	light.shadow_normal_bias=1.14
	lit=true

func retract(land,sky,crowd,lens:Camera3D):
	if not present:return
	present=false
	plan.clear()
	stage(land,{})
	lens.near=precision
	set_zoom(land.cat,1.)
	crowd.photograph({},1.)
	normal_light(sky.sun)
	sky.update_distance()
	defaults.clear()
	sectors.clear()
	ranked.clear()
	frame_width=.0
	held_angle=.0
	age=.0
	elapsed=.0

func update(land,sky,crowd,lens:Camera3D,runner:Vector3,dt:float,capture:bool):
	if lens.fov>MAX_ANGLE or land.read_failed:
		retract(land,sky,crowd,lens)
		return
	if not present:
		present=true
		precision=lens.near
		for key in LIGHT_PROPERTIES:defaults.append(sky.sun.get(key))
	var view=lens.global_transform
	var angle=lens.fov
	var size=lens.get_viewport().get_visible_rect().size
	var aspect=clampf(size.x/maxf(1.,size.y),.1,10.)
	var vertical=tan(deg_to_rad(angle)*.5)
	var amount=clampf(.508/vertical,1.,56.)
	var distance=clearance(land.cat.roofline,view.origin,runner,angle,aspect)
	if distance<lens.near or distance>lens.near+.003:lens.near=distance
	var width=vertical*minf(1.,aspect)
	var movement=view.basis.z.distance_to(last_view.basis.z)
	var shift=view.origin.distance_squared_to(last_view.origin)
	if held_angle!=angle or movement>width*.093 or shift>1.:
		age=.0
	else:age+=dt
	last_view=view
	held_angle=angle
	elapsed+=dt
	var moved=eyes.origin.distance_squared_to(view.origin)>1.96
	var turning=eyes.basis.z.distance_to(view.basis.z)>maxf(.0017,width*.137)
	var roll=eyes.basis.x.distance_squared_to(view.basis.x)>.009
	var change=frame_width!=angle or absf(aspect-ratio)>.002
	var ready=capture or (age>.081 and elapsed>.123) or elapsed>.478
	if ready and (change or moved or turning or roll):
		var tiles=solve(land,view,angle,aspect)
		illuminate(sky.sun)
		sky.update_distance()
		set_zoom(land.cat,amount)
		stage(land,tiles)
		crowd.photograph(tiles,amount)
		elapsed=.0
	if not queue.is_empty():develop(land,capture)
