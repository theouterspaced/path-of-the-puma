"""Worked rock northeast of Cusco. Anspach 2016, 12-6, 12-7, 11-36.

A field observation locates a group, not the centre of every cut.
The relative sizes, outlines, materials and spacing are proposals.
Positive X is east, positive Z is south. The open side is local +Z.
The recorded bearings constrain the cuts inside the weathered stone.
"""
from karst import *

def axis(bearing):
 return -angle(radians(bearing))

RIDGE=1048.77-1130.8j
SOUTH=1046.693-1121.687j
WEST=1039.15-1128.08j
PALE=(1.184,1.226,1.262)
GREY=(1.104,1.111,1.143)

# Set-asides used by the regional ground-cover and settlement surveys.
# Keep these coarse plan polygons independent of sculpted or simplified
# meshes. Trim local vegetation against the finished feet of the rocks.
RESERVES=[
 [
  (1200.610229,-380.153229),(1180.414307,-380.104858),(1178.234497,-379.284454),
  (1176.971191,-378.397583),(1176.848267,-376.71994),(1178.836914,-366.728607),
  (1180.326416,-365.743347),(1201.103149,-365.9039),(1202.303833,-366.487915),
  (1204.886719,-369.371887),(1203.230835,-378.658234),
 ],
 [
  (1050.560181,-1136.394409),(1043.959961,-1130.947998),(1044.455566,-1128.977051),
  (1048.672241,-1123.941284),(1051.669189,-1125.354492),(1055.866699,-1129.393188),
  (1055.716431,-1130.754395),(1053.917236,-1133.481567),(1051.740845,-1136.028198),
 ],
 [
  (1051.753418,-1123.338745),(1047.967163,-1119.980835),(1047.63623,-1118.225098),
  (1052.126465,-1114.618774),(1055.784424,-1117.739746),(1056.259888,-1118.781738),
  (1055.571411,-1121.005371),(1052.866577,-1123.090454),
 ],
 [
  (1039.227783,-1131.70813),(1037.34021,-1130.643188),(1035.521362,-1128.31311),
  (1036.129761,-1126.992188),(1038.735596,-1124.416992),(1042.516113,-1127.848633),
  (1042.416748,-1128.524536),
 ],
 [
  (1191.623901,-1257.611572),(1181.634766,-1254.771484),(1181.199219,-1253.069092),
  (1181.5448,-1243.012085),(1182.126587,-1241.194946),(1183.146362,-1240.31958),
  (1192.716797,-1240.535767),(1194.571899,-1241.557251),(1194.414917,-1254.217529),
  (1193.703003,-1256.054443),
 ],
]

def fix(W,m,q,u,h,slot,near,collision,far,tint,soft=.382):
 footprint=m.put(W,q,u,h,near,collision,far,soft,tint,False)
 reserve=Polygon(RESERVES[slot])
 W.obstacles.append(reserve)
 W.avoid(reserve)
 if not hasattr(W,'works'):W.works=[]
 W.works.append(footprint)
 W.paint(footprint,'shade',.354,1.171)

def silla(W):
 # The crest. Three ledges stepped back into the largest outcrop.
 # The shorter stones stand west and south, above the western bank.
 u=axis(315.)
 h=W.y(RIDGE)-.115
 m=Karst(12.31,6.128,11.27,.066,-2.73,1493)
 m.block(.227,.926,-.362,8.782,5.683,7.114,1.318,tilt=.042,lean=.123,yaw=.076)
 m.block(-.872,.444,.732,7.777,4.394,6.619,1.284,tilt=-.087,lean=-.048,yaw=-.14)
 m.ell(1.921,.739,.81,2.271,2.446,3.621)
 m.ell(.637,2.22,-1.531,3.434,1.995,2.483)
 m.ell(-2.468,.378,-1.834,2.411,3.146,2.41)
 m.ell(-3.221,-.188,1.647,1.263,1.827,2.215)
 m.weather(.179)
 for x,back,y,width in [(-.316,1.536,.763,6.101),(-.283,-.152,1.616,5.462),(-.062,-1.81,2.547,4.326)]:
  m.block(x,y+3.,back+3.76,width,6.,7.52,.084,True,smooth=.041)
 # A narrow joint runs across the middle tier, 30 degrees from north.
 # The partial fill is speculative in extent. No flowing water is assumed.
 clock=radians(30.-315.)
 span=angle(clock)*1j
 start=.746j
 cut=(m.x*span.imag-(m.z-start.imag)*span.real)
 st=m.x*span.real+(m.z-start.imag)*span.imag
 change=.023*np.sin(st*3.149)+.017*np.sin(st*8.737)+.042*(m.y-1.41)
 size=.182+.056*np.sin(st*1.117)-.031*np.cos(4.12*st)
 m.join(np.maximum(np.abs(cut+change)-size,1.267+.043*np.cos(st*3.56)-m.y),True,.063)
 fix(W,m,RIDGE,u,h,1,21768,7722,726,GREY,.298)
 seam=u*span
 p=RIDGE+u*start
 from ceques import round_stone
 cursor=-1.836
 for i,length in enumerate([.376,.211,.323,.441,.296,.27,.402,.186,.248,.355,.221]):
  t=cursor+length*.5;cursor+=length
  wobble=.023*sin(t*3.149)+.017*sin(t*8.737)
  width=.182+.056*sin(t*1.117)-.031*cos(4.12*t)
  q=p+seam*complex(t,wobble)
  # Bed of earth mortar set into the joint with small packing stones.
  y=h+1.452+.036*sin(t*2.58)
  W.batch.M(p).box(q,seam,length+.014,2.*width+.069,h+1.116,y,DIRT,(.603,.572,.514),tip=.012)
  W.batch.C(p).box(q,seam,length,2.*width,h+1.201,y)
  round_stone(W,q,seam*angle(.073*cos(i*1.821)),y-.153,length*.547,width*1.083,.256+.024*sin(1.13*i),
              (.821,.782,.715),140041+i,True,sharp=.57)
 W.quantity('rock_infill',i+1)
 # A single seat on the southern stone. One low shoulder projects
 # beyond its eastern edge. The seat is cut down and back in one piece.
 m=Karst(8.66,4.915,8.36,.069,-2.267,1494)
 m.block(.113,.587,-.243,5.543,4.503,5.336,1.221,tilt=-.127,lean=.094,yaw=-.176)
 m.ell(.842,.861,-1.289,1.846,2.444,1.812)
 m.ell(-1.186,.457,.609,1.919,1.468,2.348)
 m.ell(1.544,-.42,.846,1.745,1.898,1.593)
 m.weather(.157)
 m.block(.036,3.078,2.022,3.257,4.446,5.06,.089,True,smooth=.036)
 fix(W,m,SOUTH,u,W.y(SOUTH)-.184,2,9828,3398,373,GREY)
 # The western stone has traces consistent with rectangular recesses
 # and a bedding cut. Their completion and intended use are unknown.
 m=Karst(7.715,3.94,7.58,.058,-2.383,1495)
 m.block(.0,.221,-.227,4.765,3.498,3.948,.848,tilt=-.052,lean=.19,yaw=.159)
 m.ell(-.617,.377,-.822,1.887,1.976,1.579)
 m.ell(1.649,-.171,.213,1.177,1.377,1.937)
 m.weather(.123)
 m.block(-.017,3.232,.437,3.474,3.193,2.663,.048,True,smooth=.033)
 m.block(-.178,2.353,2.416,3.746,3.811,3.058,.071,True,smooth=.053)
 for x,back,w,bottom,top in [(-1.103,.246,.716,.688,1.266),(.361,.366,.968,.501,1.134)]:
  m.block(x,.5*(bottom+top),back+1.,w,top-bottom,2.,.041,True,smooth=.022)
 fix(W,m,WEST,u,W.y(WEST)-.067,3,8336,3242,344,(1.087,1.126,1.175),.279)
 W.quantity('rock_seats',2)

def hanan(W,q,h):
 # N2, 12-7. Leave ample natural stone between the worked faces.
 # Most cuts open to 85 degrees, and two projections share the NE arc.
 u=axis(85.)
 m=Karst(17.53,7.061,15.74,.086,-2.99,1341)
 m.ell(-.428,.556,-.123,7.232,5.11,6.364)
 m.ell(1.775,1.427,.316,4.992,4.118,5.638)
 m.ell(-2.54,.467,1.053,4.58,3.712,4.997)
 m.block(1.783,.36,-1.911,8.749,6.673,6.943,1.843,yaw=-.234)
 m.ell(-2.017,1.243,-2.911,4.297,3.439,3.271)
 m.ell(-3.417,1.117,.117,3.768,3.607,4.769)
 m.ell(3.443,.44,1.633,3.177,4.161,3.757)
 m.block(3.404,.844,2.052,4.12,5.519,4.816,1.049,yaw=-.237)
 m.weather(.213)
 def cut(x,z,y,w,d,yaw=.0,edge=.071):
  m.block(x,y+4.,z,w,8.,d,edge,True,yaw=yaw,smooth=.032)
 # Two projections on successively higher, flattened panels.
 cut(4.418,3.142,3.261,5.638,7.937)
 cut(3.586,5.026,2.719,4.636,4.988)
 for x,z,y,w,d,rise in [(3.942,1.621,3.261,.786,.816,.998),(3.177,3.35,2.719,.581,.574,.674)]:
  m.block(x,y+rise*.427,z,w,rise*1.146,d,.167,tilt=.061,lean=-.018,smooth=.138)
 # Seats and lower ledges on the east. Three open cuttings continue
 # from a broad central platform around the southern side of the stone.
 cut(-.941,4.121,2.13,3.742,5.161)
 cut(-.824,6.161,1.351,3.681,3.873)
 cut(-4.123,3.721,2.857,3.182,6.111)
 cut(-4.311,5.136,2.071,1.988,5.114)
 cut(-6.442,1.987,1.301,3.064,4.483,-.076)
 cut(-1.132,.521,3.976,3.658,3.754)
 cut(.179,-.976,4.789,3.018,1.952)
 # A run of lower footholds. At the foot the rock is partly unworked.
 m.steps(1.644,6.731,1.548,-1.,.583,.0,.343,8)
 cut(-7.874,-1.018,.444,1.626,2.103,edge=.035)
 for i in range(1,5):
  cut(-7.445+i*.679,-1.018,.444+i*.542,.719,2.103,edge=.035)
 # Western panels, then the return towards the two projections.
 cut(-3.158,-5.446,2.022,4.179,3.767)
 cut(-3.471,-3.064,3.246,3.521,2.49)
 m.steps(.074,-6.894,3.948,1.,.828,.232,.521,6)
 cut(4.791,-4.884,2.393,4.62,4.261)
 cut(6.726,-1.763,1.641,3.557,2.512,-.14)
 fix(W,m,q,u,h,4,29634,10334,1376,PALE,.275)
 W.quantity('stone_pegs',2)

def ledges(W,q,h):
 # N2, 11-36. The upper approach faces 30 degrees and the recesses
 # open at 210 degrees above the road. Their number is hypothetical.
 m=Karst(27.986,8.64,16.434,.112,-3.218,639)
 m.block(-1.163,1.432,-.316,21.163,8.558,10.881,1.663,tilt=.08,lean=.137,yaw=-.053)
 m.block(6.81,.926,-.526,10.006,7.878,10.378,1.749,tilt=.11,lean=.093,yaw=.135)
 m.block(-3.768,.781,2.016,14.541,6.747,7.277,1.218,tilt=-.043,lean=-.066,yaw=.037)
 m.block(5.794,2.298,2.088,7.412,7.211,6.211,1.443,yaw=.166)
 m.ell(-8.49,1.423,.283,3.997,3.939,5.126)
 m.ell(2.6,1.633,-2.714,8.033,4.932,3.878)
 m.ell(-3.686,2.391,-1.796,5.997,4.39,3.994)
 m.ell(9.91,.493,-.86,2.643,3.991,4.751)
 m.weather(.295)
 # Large, open cuttings. Smaller rectangular niches remain in two
 # of their back walls. Shallow steps turn into one of the side walls.
 for x,w,back,base,ceiling,depth in [
   (-7.924,3.56,1.212,.482,4.133,.0),(-2.741,4.477,.579,.674,4.548,1.224),
   (2.624,4.078,.959,.402,4.616,1.397),(7.631,3.481,1.426,.829,7.646,.0)]:
  m.block(x,(ceiling+base)*.5,back+3.613,w,ceiling-base,7.226,.101,True,smooth=.051)
  if depth:
   m.block(x-.166,base+1.806,back-.41*depth,1.343,1.638,1.18*depth,.082,True,smooth=.066)
   m.block(x-.182,base+1.044,back-.166,1.773,.218,.62,.054,True,smooth=.033)
  for i in range(3):
   m.block(x+w*.5+.176,base+.665+.456*i,4.425-i*.798,.543,.877,.852,.053,True,smooth=.028)
  m.block(x-.061,base+.431,5.113,w+.442,1.104,2.871,.074,True)
 # Broader stepped ledges face up the hill.
 for x,w,start,rise,n in [(-7.866,4.053,-6.643,.575,8),(-1.312,6.329,-6.988,.673,8),
                           (5.537,5.618,-6.859,.606,7),(9.347,2.52,-6.36,.471,6)]:
  m.steps(x,start,w,1.,.694,.074,rise,n)
 m.block(-8.842,6.147,-1.035,3.438,4.368,2.559,.079,True)
 m.block(2.87,6.221,-1.316,3.611,3.153,1.685,.067,True)
 fix(W,m,q,axis(210.),h,0,48346,17423,1939,PALE,.336)
 W.quantity('deep_niches',4)
