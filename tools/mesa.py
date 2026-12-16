"""Rocks by the Q'enqo stream.

Anspach 2016, site 12-38, pp. 429–430. Agurto 1980 lists a route by
Mesa Redonda and Tete Ccaca and channel work at Mesa Redonda. The GPS
point in the former falls close to this reach of the stream. Only one
point, general descriptions and ledge bearings are available to us.
The surrounding terraces, sizes and approach on foot are interpretations.
The old alignment of the hillside watercourse is unknown.
"""
from karst import *
from precincts import slab
from eastern import flight
from hillside import perpendicular, bank
# East, south in the local metre grid. Use the reported point for the
# northwest rock, leaving room for the open channel and a path beside it.
ROUND=967.18-311.86j
SEATS=984.57-311.825j
CLIFF=984.81-298.93j
TINT=(1.154,1.161,1.117)
def round_rock(W):
 k=Karst(14.2,7.34,14.2,.076,-4.3,32817)
 # Convex natural core. A long fracture cuts across the weathered edge.
 radius=np.hypot(k.x+.106*k.y,k.z*.984-.071*k.y)
 k.join(np.maximum(radius+.139*k.y-5.07,np.abs(k.y-1.32)-4.47),False,.19)
 k.ell(-2.44,1.37,2.84,3.06,3.851,2.221)
 k.ell(3.1,1.22,-1.62,2.393,3.719,3.18)
 k.block(-4.378,2.529,.41,.415,7.31,8.665,.12,True,.217,-.344,.06)
 k.weather(.238)
 # One continuous flat surface with concentric shoulders left in the rock.
 # The remains offer too little to restore a superstructure above it.
 k.join(4.858-k.y,True,.028)
 for z,h in [(3.148,4.579),(3.791,4.279),(4.281,3.994)]:
  k.join(np.maximum(h-k.y,z-np.hypot(k.x-.14,k.z+.19)),True,.042)
 # Broad stepped lips, incomplete at the break in the natural stone.
 k.block(.62,5.67,4.097,5.136,5.43,2.26,.097,True,.011,.242)
 k.block(.77,4.861,4.989,4.59,5.62,2.387,.089,True,.008,.242)
 k.block(3.86,5.13,.241,2.481,4.825,3.523,.096,True,.031,-.25)
 k.steps(-2.638,5.44,1.436,-1.,.552,.259,.269,8)
 k.put(W,ROUND,angle(-.112),41.919,17562,6466,482,tint=TINT)
 W.shade(ROUND,w=4.632,t=.438,blur=1.509)
def north_ledge(W):
 # Local +z faces 330 degrees, the bearing of the second group of cuts.
 u=angle(5.*pi/6.)
 k=Karst(17.6,7.88,13.93,.078,-4.12,1704)
 k.block(-1.,.85,.146,11.659,9.228,8.074,1.636,tilt=-.136,lean=.056)
 k.block(2.81,.688,-.218,7.39,9.731,7.752,1.486,yaw=.372,tilt=.14,lean=.222)
 k.ell(-2.41,1.043,2.977,4.367,3.232,2.369)
 k.ell(4.111,1.641,1.968,2.683,3.361,3.583)
 k.block(1.406,3.27,.0,.474,8.99,11.87,.12,True,.189,-.167)
 k.block(-4.122,3.,-3.928,6.109,9.163,.246,.073,True,.13,.721,.219)
 k.weather(.297)
 k.block(-1.339,6.042,2.294,7.982,6.759,4.869,.153,True)
 k.block(-1.62,5.675,3.691,7.04,7.16,5.028,.083,True)
 k.block(-1.339,5.48,4.513,8.076,8.205,4.692,.114,True)
 k.block(-1.36,4.718,5.714,8.209,8.181,3.962,.115,True)
 k.block(4.376,5.081,4.553,2.683,5.837,4.771,.09,True,.054)
 k.steps(4.214,5.84,1.814,-1.,.478,.112,.234,8)
 k.put(W,SEATS,u,44.327,17771,5619,473,tint=TINT)
 W.shade(SEATS,w=5.041,t=.432,blur=1.942)
def high_rock(W):
 # High cuts on the east side, well above eye height.
 k=Karst(14.83,11.732,14.36,.084,-3.866,3161)
 k.block(-.45,2.39,-.078,8.93,11.981,9.28,1.746,tilt=.15,yaw=.23,lean=.026)
 k.block(2.23,1.133,-.591,4.865,8.29,7.902,1.712,yaw=-.317,tilt=.159,lean=.14)
 k.ell(-1.899,5.519,-2.647,3.268,3.981,2.739)
 k.ell(2.183,2.127,2.71,3.234,4.373,2.841)
 k.ell(-1.306,1.291,2.11,3.538,4.314,3.506)
 k.block(1.28,4.,-.41,.33,13.6,12.26,.088,True,.167,-.234,.021)
 k.block(-2.127,5.61,2.815,6.967,13.6,.214,.063,True,-.013,.13,.18)
 k.weather(.294)
 k.block(3.061,9.217,.38,5.734,6.839,5.762,.135,True,.011,.09)
 k.block(4.287,8.472,.478,5.422,7.035,5.836,.116,True,.011,.09)
 k.block(4.537,7.51,1.543,4.36,7.026,3.565,.093,True,.01,.09)
 k.block(3.182,6.957,-1.212,3.453,6.372,1.971,.101,True,.04,.09)
 k.put(W,CLIFF,angle(.012),40.247,18732,6425,536,tint=TINT)
 W.shade(CLIFF,w=4.96,t=.46,blur=1.71)

def side(W,a,b,lo,hi,w=.682,mat=POLY,t=.841):
 slab(W,a,b,hi,hi,lo,lo,w,mat,t,batter=.086)
 W.avoid(LineString([xz(a),xz(b)]).buffer(w+.35))

def treadway(W,course,width=1.277,fall=3.112):
 # Grade a walking strip along the exposed ends of a terrace, returning
 # gradually to the natural slope at the outside of each bend.
 pts,y=zip(*course)
 length=np.cumsum([.0]+[abs(b-a) for a,b in zip(pts,pts[1:])])
 shape=LineString([xz(p) for p in pts])
 s,X,Z,_=patch(shape,width+fall+1.)
 d,side,station,total=perpendicular(pts,X,Z)
 a=1.-ss(width,width+fall,d)
 # The original watercourse and bank are independent of the work here.
 a*=ss(2.148,3.411,(X-954.)-(Z+333.)*12./71.)
 grade(W.height,s,np.interp(station,length,y),a)
 W.avoid(shape.buffer(width+1.05))
 for p,q in zip(pts,pts[1:]):W.track(p,q,width*1.31,False,.618)
def platforms(W):
 # The lower trail remains continuous with the bridge. Two landings break
 # the climb between the outcrops. A third leads above the northern ledges.
 shelf=[
  (ROUND-.118+.217j,10.62,9.873,41.922,2.381),
  (SEATS+.71,12.736,10.534,44.338,3.415),
  (CLIFF+1.181,10.313,8.715,40.312,2.287),
  (998.782-299.874j,13.121,7.258,41.546,2.865),
  (995.773-310.606j,11.134,5.684,44.341,3.12),
  (988.283-318.479j,21.362,4.857,46.046,2.551),
  (969.164-320.13j,10.019,3.118,45.982,2.443),
  (976.063-325.184j,15.68,6.011,48.431,6.424),
  (991.811-326.74j,15.385,6.131,49.767,6.752),
  (994.692-335.98j,22.96,5.281,53.631,7.715)]
 for p,w,d,y,border in shelf:
  plat=rectpoly(p,1.,w,d)
  W.flatten(plat,y,.117,border)
  W.avoid(plat.buffer(1.67))
  W.paint(plat,'sand',.218,1.707)
 # Battered retaining walls. The earth meets the coping from
 # behind. Low extensions keyed into the hillside close each end.
 for pts,y,drop in [
  ([963.726-305.04j,967.02-305.28j,971.388-305.39j],41.985,1.844),
  ([978.881-305.039j,989.063-305.199j,998.064-306.694j],44.362,2.696),
  ([996.16-295.795j,1004.653-295.795j],41.577,1.835),
  ([989.852-315.331j,997.479-315.956j],46.252,2.288),
  ([967.686-322.119j,974.31-321.833j,982.263-321.734j],48.504,2.682),
  ([985.222-322.693j,991.546-322.993j,998.756-323.678j],49.847,3.726),
  ([980.616-332.63j,990.217-333.261j,1007.195-332.737j],53.683,3.52)]:
  n=len(pts)
  # Keep the earth below the rear of the facing, with a 1.2 m return.
  for a,b in zip(pts,pts[1:]):
   u=U(b-a);k=1j*u
   s,X,Z,d,t=segment(a,b,4.)
   along=(X-a.real)*k.real+(Z-a.imag)*k.imag
   on=np.clip(1.-ss(1.013,2.55,d),.0,1.)
   lower=y-.21-drop*ss(-1.47,-.348,along)
   grade(W.height,s,np.minimum(W.height[s],lower),on)
  bank(W,pts,[y]*n,[y-drop-1.121]*n,depth=1.823,tilt=.269,material=CELLULAR,fill=DRY)
 # Two low foundations. Their openings and heights are conjectural.
 for p,w,d,h in [(976.416-325.797j,8.971,3.857,48.431),(991.47-327.471j,8.177,3.982,49.767)]:
  x=w*.5;z=d*.5
  def e(a,b,y):side(W,p+a,p+b,h-.733,h+y,.572,STONE,.787)
  e(-x-z*1j,x-z*1j,.69)
  e(-x-z*1j,-x+z*1j,.61)
  e(x-z*1j,x+z*1j,.524)
  e(-x+z*1j,-1.061+z*1j,.462)
  e(x+z*1j,1.097+z*1j,.428)
 treadway(W,[(964.051-301.978j,39.076),(962.19-304.666j,40.179),(960.801-308.364j,41.39),(960.901-311.913j,42.35),(961.741-316.72j,44.781),
              (962.186-319.512j,45.906),(969.181-319.874j,46.008),(974.451-319.829j,46.303)],1.33,1.799)
 treadway(W,[(997.251-302.79j,41.841),(1001.286-305.178j,42.867),(1001.638-310.329j,44.532),
              (1002.17-316.497j,46.624),(1003.578-321.78j,48.169),(1003.789-327.649j,50.106),
              (1000.284-330.641j,50.416),(995.21-330.91j,50.179),(988.066-330.926j,50.162),
              (978.126-329.687j,49.035),(970.83-329.376j,48.883),(965.273-326.782j,47.86),(961.994-319.72j,45.931)],1.582,2.741)
 treadway(W,[(977.692-319.739j,46.199),(986.194-319.068j,46.134),(994.832-318.97j,46.104),
              (999.436-319.693j,47.247),(1002.539-320.388j,47.809)],1.716,2.181)
 treadway(W,[(993.494-317.551j,46.11),(996.941-317.059j,46.143),(1002.11-316.522j,46.619)],1.237,1.638)
 for p,q,w,n,lo,hi in [
  (974.26-289.315j,975.05-297.57j,2.41,18,36.176,39.552),
  (975.05-300.14j,975.13-307.916j,2.38,19,39.552,43.191),
  (975.111-311.47j,975.15-318.577j,2.12,15,43.494,46.278)]:
  flight(W,p,q,lo,hi,w,n)
  W.track(p+1.18j,q-1.15j,w-.08,True,.756)
 W.track(972.321-284.777j,974.26-289.351j,2.12,False,.78)
 W.track(975.097-319.872j,962.175-319.219j,1.92,False,.71)
 W.track(976.16-319.091j,986.77-318.202j,1.957,False,.86)
 W.track(988.767-318.279j,995.164-317.814j,1.78,False,.719)
 W.track(993.134-293.033j,993.21-304.217j,2.17,False,.787)
 W.track(993.21-304.217j,1004.25-304.753j,1.392,False,.537)
 # Keep the path beside the channel and the original river banks intact.
 W.track(963.745-302.847j,974.931-298.792j,1.68,False,.627)
 W.track(963.745-302.847j,960.817-310.492j,1.521,False,.683)
 W.track(960.817-310.492j,962.32-319.216j,1.571,False,.673)
def build(W):
 state=r.getstate()
 r.seed(231185)
 platforms(W)
 round_rock(W)
 north_ledge(W)
 high_rock(W)
 W.quantity('east_foundations',2)
 W.log('the three outcrops by Mesa Redonda')
 r.setstate(state)
