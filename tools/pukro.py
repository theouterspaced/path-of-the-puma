"""The smaller limestone passage on the east side of the basin.
The outlines here are constrained by the modern bare rock and the
group of clefts shown on the 2010 plan of Wakas II. The winding route,
clearances, exposed joints, carving and height are interpretations.
"""
from limestone import *
from scipy.interpolate import PchipInterpolator
from saykuska import path
O=-204.571-1157.761j
F=U(.27-1j)
H=180.453
START=[(-205.39,-1144.89),(-199.93,-1147.63),(-203.37,-1155.81),
 (-201.79,-1157.91),(-203.76,-1160.38),(-198.95,-1159.43),
 (-196.51,-1164.47),(-196.83,-1166.22),(-196.78,-1167.93),
 (-197.74,-1169.89),(-199.72,-1170.56),(-202.03,-1168.92),
 (-205.01,-1166.58),(-209.83,-1162.31),(-211.76,-1160.63),
 (-212.36,-1158.32),(-213.44,-1156.03),(-208.34,-1147.13)]
def curve(s):
 t=PchipInterpolator([-16,-12,-8,-4,1.4,3.6,7.8,12.6,17],
                 [2.6,1.9,-.79,-2.99,-2.571,-1.654,1.368,1.323,1.837])
 return t(np.clip(s,-16.,17.)).astype('f')
def at(s,d=0.):return O+F*complex(s,float(curve(s))+d)
def floor(s):return -.0521*s
def passage():
 k=Ridge(START,O,H,-4.186,9.168,94563,.121)
 q=((k.dx+1j*k.dz)-O)/F
 t=q.real
 cap=6.719+.488*np.sin(k.x*.796+k.z*.33)+.522*np.cos(k.z*.751)-.0347*t
 cap-=.0434*np.maximum(.0,abs(t)-4.396)**2
 cap-=.318*np.cos(q.imag*.767+t*.448)
 k.form(cap,-3.747,.163,.768)
 k.ell(.812,1.236,6.721,4.319,4.481,3.111,smooth=.33)
 k.ell(1.162,.786,-4.041,4.69,4.212,3.107,smooth=.417)
 faults(k,[(-5.436+.3j,-.871,.685,1.876,-.146,4.431),
           (1.726-6.342j,-.807,.759,3.171,.166,8.728),
           (-2.04-3.123j,1.158,.506,3.791,.174,7.824),
           (2.313+5.11j,.063,.782,1.614,.261,5.349),
           (-1.269+8.777j,-1.348,.681,2.942,.068,5.118),
           (4.462-9.398j,-.949,.799,1.113,.186,3.173)])
 # A low opening that twists under the long spine. The wider places
 # just behind each turn leave space for a person to pass.
 e=q.imag-curve(t)
 h=k.y-floor(t)
 w=1.302+.183*np.cos(.964*t)+.339*np.abs(np.sin(t*.442))
 wall=np.abs(e+.079*h)-w+.168*np.maximum(.0,h-1.127)**2
 crown=2.637+.194*np.sin(t*.663)+.187*np.cos(t*1.383)
 tunnel=np.maximum(np.maximum(wall,h-crown+.13*e**2),-.953-h)
 k.join(tunnel,True,.226)
 k.ell(-4.684,1.355,1.962,1.982,1.746,1.553,True,.228)
 k.ell(-.342,1.592,-4.314,1.237,1.438,1.741,True,.156)
 k.weather(.174)
 # Staggered cuts outside the opening, a seat and a shallow recess.
 k.block(-3.091,7.06,.161,5.016,3.382,4.168,.109,True,yaw=.372)
 k.block(-3.911,6.597,1.61,1.179,3.917,2.465,.092,True,yaw=.372)
 k.block(2.167,2.638,6.918,4.627,1.632,2.277,.116,True,yaw=-.34)
 k.block(4.86,2.106,-10.147,2.239,1.164,5.627,.163,True,yaw=-.113)
 k.steps(.448,10.424,2.642,-1.,.682,.097,.466,6)
 k.block(-6.711,5.884,1.274,3.644,6.137,3.846,.153,True,yaw=-.527)
 return k
def chica(W):
 def level(x,z):
  local=(x+1j*z-O)/F
  return H+floor(local.real)
 W.flatten(Polygon(START),level,1.213,6.891)
 k=passage()
 k.submit(W,1,tint=(1.176,1.21,1.251))
 s=rect(-217.,-1174.,-194.,-1141.)
 x,z=layout(s)
 v=(x+1j*z-O)/F
 move=v.imag-curve(v.real)
 thin=ss(4.32,1.579,abs(move))*ss(13.247,8.22,abs(v.real))
 W.ao[s]=np.minimum(W.ao[s],1.-.618*thin)
 path(W,[xz(at(t)) for t in (-15.3,-11.942,-8.1,-4.,.0,3.,6.,8.,11.5,15.163)],2.089)
 W.quantity('stone_passages')
 W.log("Chinkana Chica passage")
