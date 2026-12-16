extends RefCounted
## All the openings in a room face one front wall. Retain the complete
## room whenever its contents could be visible, including shadow passes.
## Keep the batches by object type. Exterior goods always stay in place.

const STRIDE=16
const REACH=.47
var eye:=Vector3(INF,INF,INF)
var changed:=false
var forward:=Vector3.ZERO
var stores:Dictionary[Vector3i,Store]={}

class Group:
	var batch:MultiMesh
	var node:MultiMeshInstance3D
	var lists:Dictionary[int,PackedFloat32Array]={}
	var updated:=false
	func show(active:Dictionary):
		var keep:=PackedFloat32Array()
		for r:int in lists:
			if r<0 or active.get(r,true):
				keep.append_array(lists[r])
		var count=keep.size()/16
		node.visible=count>0
		if count:
			keep.resize(batch.instance_count*16)
			batch.buffer=keep
			batch.visible_instance_count=count
		updated=true

class Store:
	var groups:Dictionary[int,Array]={}
	var active:Dictionary[int,bool]={}
	func inside(d:PackedFloat32Array,i:int,p:Vector3,f:Vector3)->bool:
		if i<0 or i+15>=d.size() or d[i+14]<.999:return true
		var dx:=p.x-d[i]
		var dz:=p.z-d[i+1]
		var x:=absf(dx*d[i+2]+dz*d[i+3])
		var z:=dz*d[i+2]-dx*d[i+3]
		var w:=d[i+4]*.5
		var depth:=d[i+5]*.5
		# Keep the whole footprint. From outside, sight lines into
		# the room must cross the inner face of the front wall.
		if x<w+1. and z>=-depth-1. and z<=depth+1.:return true
		var front:=depth-d[i+8]
		if z<front-1.:return false
		# Does any part of the facade extend in front of the camera?
		# Enclose the entire line of lintels in a sphere. Enlarge by
		# more than the movement and rotation between updates.
		var top:=d[i+12]*.5
		var delta:=Vector3(-dx-d[i+3]*front,d[i+6]+top-p.y,-dz+d[i+2]*front)
		return f.dot(delta)> -w-top-1.-.13*delta.length()
	func update(d:PackedFloat32Array,p:Vector3,f:Vector3):
		var dirty:Dictionary[Group,bool]={}
		for i:int in groups:
			var state:=inside(d,i,p,f)
			if active.has(i) and active[i]==state:continue
			active[i]=state
			for g:Group in groups[i]:
				if g.updated or not state:dirty[g]=true
		for g:Group in dirty:g.show(active)

# Return the offset in the same table used for interior illumination.
static func address(alpha:float)->int:
	var v=absf(alpha)
	if v<.03125:return -1
	var shift=0 if v>=.5 else (1 if v>=.25 else (2 if v>=.125 else 3))
	return (1024*shift+roundi(v*float(2048<<shift))-1024)*STRIDE

func collect(cell:Vector2i,lod:int,node:MultiMeshInstance3D,items:PackedFloat32Array):
	var key:=Vector3i(cell.x,cell.y,lod)
	var g:=Group.new()
	g.batch=node.multimesh
	g.node=node
	for j in range(0,items.size(),16):
		var i:=address(items[j+15])
		if not g.lists.has(i):g.lists[i]=PackedFloat32Array()
		g.lists[i].append_array(items.slice(j,j+16))
	if g.lists.size()==1 and g.lists.has(-1):return
	# Lock distance-based detail to the original footprint, even
	# when only a few pots in a whole street remain visible.
	g.batch.custom_aabb=g.batch.get_aabb()
	if not stores.has(key):stores[key]=Store.new()
	var store=stores[key]
	for i:int in g.lists:
		if i<0:continue
		if not store.groups.has(i):store.groups[i]=[]
		store.groups[i].append(g)
	changed=true
func remove(cell:Vector2i,lod:int):
	stores.erase(Vector3i(cell.x,cell.y,lod))
func refresh(d:PackedFloat32Array,p:Vector3,f:Vector3=Vector3.ZERO):
	if not changed and eye.distance_squared_to(p)<REACH*REACH and forward.distance_squared_to(f)<.01:return
	changed=false
	eye=p
	forward=f
	for key:Vector3i in stores:stores[key].update(d,p,f)
