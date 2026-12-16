extends SceneTree
const Scenes=preload("res://scripts/room_tone.gd")
const Halls=preload("res://scripts/room_light.gd")
var fails=0
var tests=0
func expect(ok,tag=""):
 tests+=1
 if not ok:
  fails+=1
  if fails<14:printerr("FAIL ",tag)
func _init():call_deferred("go")
func go():
 var h=Halls.new()
 expect(h.read(FileAccess.get_file_as_bytes("res://data/daylight.dat")))
 var d=h.data
 var counts=[0,0,0,0,0]
 var maxstep=.0
 var above=0
 var positions=0
 var gates=0
 var minair=1.
 var minfront=1.
 var lo=.0
 var all=Time.get_ticks_usec()
 for i in range(0,d.size(),h.STRIDE):
  if d[i+4]==.0:continue
  var mid=Vector3(d[i],d[i+6]+.52,d[i+1])
  var a=Vector3(d[i+2],.0,d[i+3])
  var b=a.cross(Vector3.UP)
  var v=Scenes.room(h,mid)
  counts[int(v.x)]+=1
  if d[i+14]<.999:
   expect(v==Vector4.ZERO,"unfinished")
   continue
  expect(v.x>=1. and v.x<=4. and v.y>.56 and v.z>.999,"indoor")
  expect(v==Scenes.room(h,mid),"stable")
  if Scenes.room(h,mid+Vector3.UP*(1.29+d[i+7]))!=Vector4.ZERO:above+=1
  for door in roundi(d[i+9]):
   gates+=1
   var x=(float(door)-(d[i+9]-1.)*.5)*d[i+10]
   var start=mid+a*x+b*d[i+5]*.5
   var prior=Scenes.room(h,start+b*1.5)
   for j in range(-29,1+roundi((.64+d[i+8])*20.)):
    var p=start-b*(float(j)/20.)
    var q=Scenes.room(h,p)
    maxstep=maxf(maxstep,absf(q.y-prior.y))
    expect(q.is_finite())
    expect(q.y>=.0 and q.y<=1. and q.z>=.0 and q.z<=1. and q.w>=.0 and q.w<=1.001)
    if j==0:
     minfront=minf(minfront,q.w)
     expect(q.w>.79 and q.y<.008 and q.z>.65,"portal")
    if j>0:
     expect(q.y>prior.y-.004,"falling")
     expect(q.z>.76,"roof")
    if j>0 and j%7==0:lo=maxf(lo,absf(q.w-prior.w))
    prior=q
    positions+=1
   minair=minf(minair,prior.y)
   expect(prior.y>.61,"entered")
 print(counts," rooms ",gates," entrances ",positions," positions ",Time.get_ticks_usec()-all," us")
 print("Min cover ",minair," openness ",minfront," Max change over .05m ",maxstep," clear change ",lo," above ",above)
 expect(maxstep<.233,"slope")
 expect(counts==[10,2556,74,352,60],"rooms")
 expect(above==0,"sky")
 print("ROOMS ",tests," checks ",fails," failures")
 quit(1 if fails else 0)
