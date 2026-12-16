extends RefCounted
## Julian calendar and ephemeris for the valley. Dates are zero-based.
## Clocks and solar noon refer to the site, not to a modern time zone.
const PRESETS=[115,204,292,26]
const BEGIN=[0,31,59,90,120,151,181,212,243,273,304,334,365]
const DAYS=365
const DETAILS=12
const ITEMS=36
const ROWS=99
const ECLIPSE_WORDS=8+361*3
const ECLIPSES=DAYS*(DETAILS+ROWS*ITEMS)
const SIZE=4*(ECLIPSES+2*ECLIPSE_WORDS)
const JANUARY=26
const JULY=204
var readings:PackedFloat32Array

static func month(day:int)->int:
	return clampi(BEGIN.bsearch(day,false)-1,0,11)

static func season(day:int)->int:
	if day>=334 or day<59:return 3
	if day>=243:return 2
	if day>=151:return 1
	return 0

static func advance_month(day:int,shift:int)->int:
	var old=month(day)
	var next=posmod(old+shift,12)
	return mini(BEGIN[next+1]-1,BEGIN[next]+day-BEGIN[old])

func open(path:="res://data/year.dat")->bool:
	if not FileAccess.file_exists(path):return false
	var f=FileAccess.open(path,FileAccess.READ)
	if f==null or f.get_length()!=56+SIZE:return false
	if f.get_buffer(4).get_string_from_ascii()!="QSY1":return false
	for n in [1450,DAYS,ROWS,ITEMS,SIZE]:
		if f.get_32()!=n:return false
	var digest=f.get_buffer(32)
	var b=f.get_buffer(SIZE)
	var ctx=HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(b)
	if b.size()!=SIZE or ctx.finish()!=digest:return false
	var values=b.to_float32_array()
	for j in DAYS:
		var i=j*DETAILS
		var m=month(j)
		if values[i]!=j or values[i+1]!=m+1 or values[i+2]!=j-BEGIN[m]+1:return false
		if not (values[i+3]>16. and values[i+3]<18. and values[i+4]>=.0 and values[i+4]<=1.):return false
		if not (values[i+5]>=.0 and values[i+5]<=100. and values[i+6]>50. and values[i+6]<=90.):return false
		if not (values[i+8]>5. and values[i+8]<7. and values[i+9]>17. and values[i+9]<19.):return false
	for j in 2:
		var at=ECLIPSES+j*ECLIPSE_WORDS
		if values[at]!=[JANUARY,JULY][j] or not (values[at+2]>.016 and values[at+2]<.017):return false
		if not (values[at+3]>2. and values[at+3]<3. and values[at+4]>4. and values[at+4]<5.):return false
	readings=values
	return true

func fact(day:int,kind:int)->float:
	return readings[clampi(day,0,DAYS-1)*DETAILS+clampi(kind,0,DETAILS-1)]

func point(day:int,hour:float,orb:int)->Vector3:
	var key=clampf(hour,.0,24.)*4.
	var n=mini(95,int(key))
	var at=(clampi(day,0,DAYS-1)*ROWS+n+1)*ITEMS+DAYS*DETAILS+clampi(orb,0,1)*3
	return triple(at,key-n)

func triple(at:int,f:float)->Vector3:
	var a=trio(at-ITEMS)
	var b=trio(at)
	var c=trio(at+ITEMS)
	var d=trio(at+2*ITEMS)
	return b.cubic_interpolate(c,a,d,f).normalized()

func trio(at:int)->Vector3:
	return Vector3(readings[at],readings[at+1],readings[at+2])

func sample_orbit(day:int,hour:float)->PackedFloat32Array:
	var key=clampf(hour,.0,24.)*4.
	var n=mini(95,int(key))
	var f=key-n
	var at=(clampi(day,0,DAYS-1)*ROWS+n+1)*ITEMS+DAYS*DETAILS
	var data=PackedFloat32Array()
	data.resize(ITEMS)
	for j in ITEMS:
		var i=at+j
		if j==6:data[j]=lerp_angle(readings[i],readings[i+ITEMS],f)
		else:data[j]=cubic_interpolate(readings[i],readings[i+ITEMS],readings[i-ITEMS],readings[i+2*ITEMS],f)
	return data

# Apparent offset of the Earth's shadow in local celestial east and
# north, in lunar radii. Third component is the surviving direct light.
func shadow(day:int,hour:float)->Vector3:
	if day!=JANUARY and day!=JULY:return Vector3(.0,.0,1.)
	var base=ECLIPSES if day==JANUARY else ECLIPSES+ECLIPSE_WORDS
	var minute=(hour-readings[base+1])/readings[base+2]+180.
	if minute<=.0 or minute>=360.:return Vector3(.0,.0,1.)
	var i=floori(minute)
	var first=base+8+i*3
	return trio(first).lerp(trio(first+3),minute-i)

func shadow_size(day:int)->Vector2:
	var base=ECLIPSES if day==JANUARY else ECLIPSES+ECLIPSE_WORDS
	return Vector2(readings[base+3],readings[base+4])
