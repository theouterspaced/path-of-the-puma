extends RefCounted
## Individual stones used for the pad, tail and shadow contacts. The main
## collider remains a continuous grade, so the view never judders on a stair.
const CELL=16.
var cells:Dictionary={}
var count=0

class Flight:
	var start:Vector2
	var along:Vector2
	var lateral:Vector2
	var uphill:Vector3
	var wide:float
	var lower:float
	var height:float
	var rise:float
	var run:float
	var span:float
	var stones:Array
	func _init(d:Array):
		start=Vector2(d[0],d[1])
		along=Vector2(d[2],d[3]).normalized()
		lateral=Vector2(-along.y,along.x)
		uphill=Vector3(along.x,0.,along.y)
		wide=.5*d[4]
		lower=d[5]
		height=d[6]-lower
		run=d[7]
		stones=d[8]
		rise=height/stones.size()
		span=run*stones.size()
	func away(p:Vector3)->float:
		return (Vector2(p.x,p.z)-start).dot(along)
	func across(p:Vector3)->float:
		return (Vector2(p.x,p.z)-start).dot(lateral)
	func ramp(d:float)->float:
		return lower+clampf(d/span,0.,1.)*height
	func stone(row:int,x:float)->Array:
		for part in stones[row]:
			if x<=part[0]:return part
		return stones[row].back()
	func number(d:float,x:float)->int:
		var i=clampi(floori(d/run),0,stones.size()-1)
		if i+1<stones.size() and d>(i+1)*run+stone(i+1,x)[1]:return i+1
		return i
	func level(d:float,x:float)->float:
		var i=number(d,x)
		var block=stone(i,x)
		return block[3]-maxf(.0,block[1]+block[2]-(d-i*run))
	func accepts(p:Vector3,pad:float,limit:float)->bool:
		var d=away(p)
		return d>=-.004-pad and d<=span+pad and absf(across(p))<=wide+minf(pad,.033) and absf(p.y-ramp(d))<limit
	func ease(p:Vector3)->float:
		# Smooth half a rise into and out of each landing.
		var d=away(p)
		return smoothstep(-.426,.437,minf(d,span-d))*.485*rise

func key(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func read()->bool:
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://data/treads.json"))
	if not data is Array or data.is_empty():return false
	for d in data:
		if not d is Array or d.size()!=9 or d[7]<=0. or d[8].is_empty():return false
		var f=Flight.new(d)
		var b=f.start+f.along*f.span
		var r=Vector2.ONE*(f.wide+1.71)
		var lo=(f.start.min(b)-r)/CELL
		var hi=(f.start.max(b)+r)/CELL
		for x in range(floori(lo.x),floori(hi.x)+1):
			for z in range(floori(lo.y),floori(hi.y)+1):
				var k=Vector2i(x,z)
				if not cells.has(k):cells[k]=[]
				cells[k].append(f)
		count+=1
	return true

func find(p:Vector3,pad:float=.0,limit:float=.061)->Flight:
	var k=key(p)
	if cells.has(k):
		for f:Flight in cells[k]:
			if f.accepts(p,pad,limit):return f
	return null

func surface(hit:Dictionary)->Dictionary:
	if not hit or hit.normal.y<.456:return hit
	var p:Vector3=hit.position
	var f=find(p)
	if f:
		p.y=f.level(f.away(p),f.across(p))
		hit.position=p
		hit.normal=Vector3.UP
		hit.step=f
	return hit
