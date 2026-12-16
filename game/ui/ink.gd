extends "res://ui/glyphs.gd"
## Common typesetting and drawing for the field guide, menus and HUD.
const BLACK=Color("091317")
const INK=Color("102025")
const PANEL=Color("142a2e")
const GREEN=Color("203b3c")
const PAPER=Color("fff4dc")
const WHITE=Color("fffdf4")
const LIGHT=Color("d9e1db")
const MUTED=Color("a9bbb5")
const GOLD=Color("eabc76")
const BRIGHT=Color("ffdc95")
const BRONZE=Color("9f7547")
const RED=Color("c55a3f")
const SEA=Color("79cec4")
const GREY=Color("596e69")
const RULE=Color("8ba7a445")
const RUST=Color("ac4d37")
const TYPE=preload("res://ui/Manrope.ttf")
const DISPLAY=preload("res://ui/Cinzel.ttf")
const LEFT=HORIZONTAL_ALIGNMENT_LEFT
const RIGHT=HORIZONTAL_ALIGNMENT_RIGHT
const CENTER=HORIZONTAL_ALIGNMENT_CENTER
var host
var file
var book
var nav
var input
var s
var w=1440.
var h=810.
var x0=0.
var y0=0.
var lang=0
var dark=false
var large=false
var pointer=Vector2(-2000.,-2000.)
var regular:FontVariation
var medium:FontVariation
var bold:FontVariation
var serif:FontVariation
var logo:FontVariation
var tracked:FontVariation
var smallcaps:FontVariation
var widthmap={}
var gradients={}
var selection=""
var hover=""
var hotspots={}
var order=[]
var pointer_active=false
var pick_time=0.
var focus_age=.0
var time=0.
var timer=0.
var flash=0.
var message=""
var remains=.0
var shift=0.
var stage=""
var prev=""
var grip=""
var mobile=false
var fxlayer=0
var diagnostics=false

func setup_canvas(main):
	host=main
	input=host.input
	nav=host.nav
	file=host.file
	book=host.book
	s=file.settings
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	regular=font(TYPE,494)
	medium=font(TYPE,603)
	bold=font(TYPE,763)
	tracked=font(TYPE,783,2)
	smallcaps=font(TYPE,745,4)
	serif=font(DISPLAY,604,0)
	logo=font(DISPLAY,537,3)
	resized.connect(queue_redraw)
	measure()

func font(which,weight:int,space:=0):
	var f=FontVariation.new()
	f.base_font=which
	f.variation_opentype={2003265652:weight}
	f.spacing_glyph=space
	return f

func measure():
	w=size.x
	h=size.y
	x0=roundf((w-1440.)*.5)
	y0=roundf((h-810.)*.5)
	lang=s.language
	dark=bool(s.contrast)
	large=bool(s.large)
	mobile=w<1480. and h>896.

func begin():
	measure()
	hotspots.clear()
	order.clear()
func finish():
	if not selection.is_empty() and not hotspots.has(selection):selection=""
	if selection.is_empty() and order.size()>0:selection=order[0]

func tr2(a,b):return b if s.language else a
func alpha(c:Color,opacity:float):return Color(c,clampf(opacity,0.,1.)*c.a)
func box(x,y,wide,high,color0):
	draw_rect(Rect2(x,y,wide,high),color0)
func rectangle(r,c):draw_rect(r,c)
func outline(r,c,thick=1.):
	draw_rect(r,c,false,thick,true)
func circle(x,y,rad,c):
	draw_circle(Vector2(x,y),rad,c,true,-1.,true)
func ring(x,y,rad,c,thick=1.5):
	draw_arc(Vector2(x,y),rad,.0,TAU,48,c,thick,true)
func bevel(r,c,n=5.):
	var x=r.position.x
	var y=r.position.y
	var u=r.end.x
	var v=r.end.y
	polygon([x+n,y,u-n,y,u,y+n,u,v-n,u-n,v,x+n,v,x,v-n,x,y+n],c)
func band(id,p,q,horizontal:bool,colors,stops=PackedFloat32Array()):
	if not gradients.has(id):
		var tex=GradientTexture2D.new()
		tex.width=256 if horizontal else 4
		tex.height=4 if horizontal else 256
		tex.gradient=Gradient.new()
		tex.gradient.colors=PackedColorArray(colors)
		if stops.size()==colors.size():tex.gradient.offsets=stops
		tex.fill_to=Vector2.RIGHT if horizontal else Vector2.DOWN
		gradients[id]=tex
	draw_texture_rect(gradients[id],Rect2(p,q),false)
func fade_h(id,x,y,wide,high,a,b):
	band(id,Vector2(x,y),Vector2(wide,high),true,[a,b])
func fade_v(id,x,y,wide,high,a,b):
	band(id,Vector2(x,y),Vector2(wide,high),false,[a,b])
func cover(texture,dest:Rect2,align=Vector2(.5,.5),tint=Color.WHITE):
	if not texture:
		rectangle(dest,INK)
		return
	var full=texture.get_size()
	var factor=maxf(dest.size.x/full.x,dest.size.y/full.y)
	if factor<=0.:return
	var vis=dest.size/factor
	draw_texture_rect_region(texture,dest,Rect2((full-vis)*align,vis),tint)
func contain(texture,dest:Rect2):
	if not texture:return
	var full=texture.get_size()
	var total=full*minf(dest.size.x/full.x,dest.size.y/full.y)
	draw_texture_rect(texture,Rect2(dest.get_center()-total*.5,total),false)
func width(txt,pt,font0=null):
	var f=font0 if font0!=null else medium
	var id=f.get_instance_id()
	var size0=roundi(pt)
	var unique=id^size0
	if not widthmap.has(unique):widthmap[unique]={}
	var cache=widthmap[unique]
	if cache.size()>1250:cache.clear()
	if cache.has(txt):return cache[txt]
	var wid=f.get_string_size(str(txt),LEFT,-1,size0).x
	cache[txt]=wid
	return wid
func label(txt,x,y,pt=20,c=PAPER,font0=null,align=LEFT,maxw=-1.,shade=.0):
	if txt==null or str(txt)=="":return
	var f=font0 if font0!=null else medium
	var point=roundi(pt)
	var ax=x
	var ww=width(txt,point,f)
	if maxw>0 and ww>maxw:
		point=maxi(9,floori(point*maxw/ww))
		ww=width(txt,point,f)
		while point>9 and ww>maxw:
			point-=1
			ww=width(txt,point,f)
	if align==CENTER:ax-=ww*.5
	elif align==RIGHT:ax-=ww
	var base=roundf(y+(f.get_ascent(point)-f.get_descent(point))*.5)
	var pos=Vector2(roundf(ax),base)
	if shade>.0:
		draw_string_outline(f,pos+Vector2(.0,1.),str(txt),LEFT,-1,point,3,Color(.018,.038,.041,shade*c.a))
	draw_string(f,pos,str(txt),LEFT,-1,point,c)
func caps(txt,x,y,pt=14,c=GOLD,align=LEFT,maxw=-1.):
	label(str(txt).to_upper(),x,y,pt,c,tracked,align,maxw)
func heading(txt,x,y,pt=43,c=PAPER,align=LEFT,maxw=-1.):
	label(txt,x,y,pt,c,serif,align,maxw)
func lines(txt,wide,points,font0=null):
	var f=font0 if font0 else regular
	var output=[]
	for part in str(txt).split("\n"):
		var current=""
		var run=0.
		var space=width(" ",points,f)
		for word in part.split(" ",false):
			var weight=width(word,points,f)
			if run+weight>wide-2 and current!="":
				output.append(current)
				current=""
				run=.0
			run+=weight+space
			if current!="":current+=" "
			current+=word
		output.append(current)
	return output
func paragraph(txt,x,y,wide,pt=19,c=LIGHT,height=28.,maxlines=8,font0=null,align=LEFT):
	var f=font0 if font0 else regular
	var block=lines(txt,wide,pt,f)
	var point=pt
	while block.size()>maxlines and point>13:
		point-=1
		block=lines(txt,wide,point,f)
	var spacing=minf(height,height*float(pt+point)/(2.*pt))
	for wordline in block:
		label(wordline,x,y,point,c,f,align,wide)
		y+=spacing
	return y

func hot(id,r:Rect2,focus=true):
	hotspots[id]=r
	if focus:order.append(id)
	return focused(id)
func focused(id):
	if pointer_active and hover!="":return id==hover
	return id==selection
func locate(pos):
	var keys=hotspots.keys()
	for i in range(keys.size()-1,-1,-1):
		var id=keys[i]
		if hotspots[id].has_point(pos):return id
	return ""
func choose(id,sound=true):
	pointer_active=false
	hover=""
	if id!=selection and id!="":
		selection=id
		pick_time=time
		focus_age=.0
		if sound:host.sound.cue("wood")
		queue_redraw()
func move_selection(dir):
	if order.is_empty():return
	var i=order.find(selection)
	choose(order[posmod(i+dir,order.size())])
func keytag(txt,x,y,pt=15,c=PAPER,fill=true):
	var wide=maxf(27.,width(txt,pt,bold)+16.)
	var r=Rect2(x,y-13.5,wide,27)
	if fill:bevel(r,alpha(BLACK,.71),3.)
	outline(r,alpha(c,.62))
	label(txt,r.get_center().x,y-.6,pt,c,bold,CENTER,wide-7.)
	return wide
func clue(key,txt,x,y,bright=false):
	var c=WHITE if bright else LIGHT
	var wide=keytag(key,x,y,15,c)
	label(txt,x+wide+9.,y,16 if not large else 18,c,medium,LEFT,-1,.51 if bright else .0)
	return wide+11.+width(txt,16 if not large else 18)+21.
func bar(id,txt,r,mark="",primary=false,enabled=true):
	var on=hot(id,r) if enabled else false
	var c=INK if on else (GOLD if primary else PAPER)
	if not enabled:c=GREY
	if on:
		bevel(r,BRIGHT if dark else GOLD,4.5)
		line(r.position.x+6,r.position.y+1,r.end.x-6,r.position.y+1,alpha(WHITE,.43),1.)
	else:
		bevel(r,alpha(GREEN,.73) if not primary else alpha(BRONZE,.199),4.5)
		outline(r,alpha(GOLD,.64 if primary else .22))
	var mid=r.get_center()
	var pt=20 if large else 18
	var ic=0 if mark=="" else 31
	var tx=mid.x+ic*.5
	var avail=r.size.x-28.-ic
	label(txt,tx,mid.y-.9,pt,c,bold,CENTER,avail)
	if mark!="":icon(mark,mid.x-(minf(avail,width(txt,pt,bold))+ic)*.5+10.,mid.y,22.,c,1.95)
	return on
func tool(id,mark,x,y,tint=LIGHT,selectable=true,d=42.):
	var r=Rect2(x-d*.5,y-d*.5,d,d)
	var on=hot(id,r,selectable)
	bevel(r,GOLD if on else alpha(BLACK,.743),3.)
	if not on:outline(r,alpha(tint,.42))
	icon(mark,x,y,d*.56,INK if on else tint,1.94)
	return on
func border(r,c=GOLD,sz=11):
	var a=r.position
	var b=r.end
	for x in [a.x,b.x]:
		for y in [a.y,b.y]:
			var dx=sz if x==a.x else -sz
			var dy=sz if y==a.y else -sz
			line(x,y,x+dx,y,c,1.4)
			line(x,y,x,y+dy,c,1.4)
func rule(x,y,extent,c=GOLD):
	line(x,y,x+extent,y,alpha(c,.47))
	lozenge(x,y,2.7,c)
	lozenge(x+extent,y,2.7,c)
func ribbon(x,y,len0):
	var darkred=Color("401f1b")
	box(x,y,18,len0,darkred)
	for i in range(0,ceili(len0/38.)):
		var yt=y+i*38.
		var c=Color("bb6743") if i%2 else Color("ce9658")
		box(x+2,yt,14.,34.,Color("773427"))
		lozenge(x+9.,yt+16.,6.6,c)
		lozenge(x+9.,yt+16.,3.7,darkred)
		lozenge(x+9.,yt+5.,2.3,c)
		lozenge(x+9.,yt+27.,2.3,c)
		line(x+3.,yt+33.,x+15.,yt+33.,Color("b38758"))
	line(x+20.,y,x+20.,y+len0,alpha(BRONZE,.7),1.)
