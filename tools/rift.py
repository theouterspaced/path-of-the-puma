"""Molloqocha, Huallatapampa. A proposal for the clefts, masonry and water.

The outlying fragments, groups of limestone and bends in the walls are
set out from the 100 m scale on sheet 06 (Guevara & Torres 2006, in
Sánchez Pari & Pérez Gil 2026, pp. 114–119, 155–156). Registered to the
centre of the outcrop with the paper turned clockwise a quarter turn.
The direction of Puqro, road bends and corners of the Pukamoqo terraces
all support this orientation over the arrow printed on the sheet.
Compared with the field notes and compass directions of Anspach (2016,
12-2, pp. 409–410). Georeferencing and the state before disturbance
are uncertain. Use the broad landform, orientations and relationships.
This is no measured model of the rock. Passage widths, upper relief,
carving, the form of the pool and access to the water are interpretations.
"""
from limestone import Ridge,faults
from karst import *

ORIGIN=-19.04-1175.39j
H=160.36
# Plan in east / south metres. The outcrop was damaged in recent times.
# The plan preserves scattered groups of limestone. Bridge some of the
# gaps above the clefts. The east ledge and carved stair project beyond
# the broken edges of the stone recorded in the trench plan.
SHAPE=[(-6.441,-4.168),(-5.535,-5.841),(-6.634,-8.683),(-4.237,-9.023),
       (-2.011,-10.374),(-.902,-9.649),(2.294,-10.441),(4.026,-10.741),
       (3.615,-8.246),(.915,-7.011),(2.462,-5.596),(4.311,-4.631),
       (5.872,-3.781),(6.038,-2.274),(5.454,-1.632),(7.413,-1.302),
       (8.695,.281),(6.616,.81),(6.329,1.697),(8.312,2.335),
       (8.127,3.536),(7.144,6.336),(5.116,5.661),(4.587,6.743),
       (3.777,4.841),(1.282,3.957),(-.456,5.516),(-.077,8.711),
       (-.705,9.794),(-3.494,10.496),(-5.859,10.309),(-7.109,9.917),
       (-7.824,8.427),(-7.31,6.181),(-9.178,4.37),(-9.592,2.624),
       (-8.978,.681),(-6.147,-1.339),(-6.496,-2.496),(-4.471,-3.246)]
def west(z):
 return -4.162+.317*z+.241*np.sin((z-.617)*.843)-.401*ss(3.12,6.3,z)
def east(z):
 return 1.966+.492*z+.189*np.sin(z*.942+1.048)
def upper(x):
 return -1.073-.159*x+.147*np.sin(.634*x)
def lower(x):
 return 4.11-.245*x+.28*np.cos(.538*x+.662)
def gate(k,across,run,wide,arch=None,height=2.31,lip=.973):
 # Across and along the passage. Preserve a continuous walking strip
 # below the shoulders of each short opening. Bevel the heels of the rock.
 across=across+np.clip(k.y-.54,0.,4.3)*.068*np.sin(run*1.29+k.y)
 slope=np.minimum(.0,k.y-.068)
 width=wide+.023*k.y+.047*np.sin(run*1.196)+.062*np.sin(k.y*.876-run*2.862)+.12*slope
 width+=.055*np.sin(k.y*4.95+run*1.202)
 section=np.abs(across)-width
 if arch is not None:
  roof=height-.683+.683*np.sqrt(np.maximum(.0,1.-(across/np.maximum(.42,width))**2))
  crown=k.y-roof+.089*np.cos(1.411*run)
  section=np.maximum(section,np.minimum(crown,lip-np.abs(run-arch)+.042*k.y))
 k.join(section,True,.111)

def recesses(k):
 # A row of short trapezoidal niches facing south, above the first crossing.
 for x in (-2.337,-1.001,.328,1.721):
  z=upper(x)-1.218
  side=np.abs(k.x-x)-(.464-.086*k.y)
  depth=np.abs(k.z-z)-.623
  k.join(np.maximum(np.maximum(side,depth),abs(k.y-1.288)-.546),True,.057)
 # The stepped relief faces the eastern fissure.
 for i in range(-3,4):
  z=.381*i+.316
  x=east(z)+1.474
  k.block(x,1.571,z,.851,2.148-.394*abs(i),.549,.049,True,-.054,-.51)
 # Sitting ledges under the eastern shoulder and the rock on the pool.
 k.block(2.647,1.448,5.487,2.953,1.957,2.429,.171,True,-.107,-.331)
 k.block(2.511,2.058,5.657,1.188,1.684,2.288,.141,True,-.119,-.331)
 k.block(-8.387,1.544,3.175,2.779,2.274,2.564,.118,True,-.097,-.4)
 k.block(-5.517,1.288,4.33,1.626,1.772,1.385,.083,True,.095,-.146)

def ledges(k):
 # The principal raised surface looks east, slightly towards the north.
 k.block(6.536,5.337,3.3,5.841,4.744,4.491,.118,True,.0,-pi/12.)
 k.block(7.843,5.117,2.787,4.299,5.,3.854,.13,True,.0,-pi/12.)
 k.block(8.712,4.398,2.327,3.671,4.292,3.327,.093,True,.0,-pi/12.)
 k.ell(5.97,3.023,3.69,.614,.533,.466,True)
 k.block(6.713,2.993,3.461,3.129,.532,.259,.095,True,.0,-pi/12.)
 k.block(-1.323,5.673,1.43,5.112,4.32,4.222,.093,True,.0,-.234)
 k.block(-.547,5.308,3.1,4.488,4.338,2.496,.098,True,.0,-.234)
 k.ell(-2.462,3.496,1.068,.474,.417,.479,True)
 k.block(-2.051,3.53,2.017,.261,.546,2.986,.088,True,.0,.369)
 # Weather pits and smaller cut lips on the west bank.
 for x,z,h,w in [(-3.183,-4.281,4.37,.624),(-.613,-4.53,4.19,.566),
                  (1.412,-5.77,3.872,.513),(3.617,-3.623,3.761,.618),
                  (-6.33,8.302,2.542,.718),(-7.017,2.119,3.232,.581)]:
  k.ell(x,h,z,w,.969,w*.846,True)
 k.block(-5.428,4.382,8.981,4.073,3.83,3.691,.158,True,.0,.168)
 k.steps(-7.912,4.182,1.711,-1.,.307,1.417,.307,5)
 k.block(-6.474,4.872,3.515,2.762,4.136,2.036,.105,True,.0,-.189)

FLIGHT=complex(1.742,10.209)
RUN=.372
RISE=.261
COUNT=9
WIDE=2.382
def steps(k):
 # Low stair on the outer face, up to an overlook of the reservoir.
 x,z=FLIGHT.real,FLIGHT.imag
 k.block(x,1.061,8.14,3.587,3.782,4.679,.483,tilt=.038,lean=.076,smooth=.288)
 k.block(x,4.94,6.31,3.412,5.162,2.534,.107,True)
 k.steps(x,z,WIDE,-1.,RUN,.014,RISE,COUNT)
 # Remove the ridge beyond the toe and keep the stone spanning
 # the lower crossing. The raised stair ends at the upper landing.
 k.block(x,2.127,10.85,WIDE+.094,4.911,1.312,.033,True,smooth=.025)
def deposit():
 k=Ridge(SHAPE,0j,H,-2.921,6.498,145110,.084,pad=1.799)
 x,z=k.x,k.z
 h=4.316+.261*np.sin(.61*x+.16*z)+.184*np.sin(.847*z-.38*x)
 h-=.041*abs(x+z*.36)+.057*np.maximum(.0,abs(z)-5.51)**2
 h-=.41*ss(2.813,7.481,z)*ss(-6.936,-1.036,x)
 k.form(h,-2.382,.078,.79)
 k.ell(-1.269,1.43,-3.698,4.798,3.154,3.627,smooth=.266)
 k.ell(.796,.81,1.217,4.541,3.457,3.708,smooth=.218)
 k.ell(-5.44,.147,-2.761,2.736,3.173,3.441,smooth=.334)
 k.ell(-6.017,.567,2.475,2.636,3.156,3.049,smooth=.277)
 k.ell(5.689,.201,3.238,3.407,3.452,2.989,smooth=.239)
 k.ell(-6.124,.491,7.293,2.102,2.697,2.687,smooth=.243)
 faults(k,[(-4.122-8.241j,-.789,.386,1.873,.062,2.263),
           (-2.794-5.14j,-.911,.465,2.056,.127,2.702),
           (1.612-4.531j,.452,.347,2.293,.112,3.628),
           (8.178+3.694j,-.476,.361,1.587,-.136,2.211),
           (3.072+6.164j,.918,.543,1.148,.194,3.689)])
 # Leave a narrow support clear of the stair cut beside the second arch.
 k.block(-.317,1.391,5.612,3.478,5.127,4.026,.687,tilt=-.17,smooth=.228)
 gate(k,x-west(z),z,1.181,-3.887,2.47,.903)
 gate(k,x-east(z),z,1.258)
 gate(k,z-upper(x),x,1.154)
 gate(k,z-lower(x),x,1.166+.463*ss(-4.144,-6.711,x),-.276,2.411,.777)
 k.weather(.219)
 recesses(k)
 ledges(k)
 steps(k)
 # A continuous bed below the cut floors keeps the closed volume intact.
 k.block(.0,-1.857,.0,18.122,1.696,19.477,.758,smooth=.206)
 k.reductions={62382:.046,21013:.108,1421:.422}
 k.origin=ORIGIN
 return k

def form(W):
 k=deposit()
 start=ORIGIN+FLIGHT
 base=H+.014
 top=base+RISE*COUNT
 levels=[[[WIDE/2.,-.019,.054,base+RISE*(i+1)]] for i in range(COUNT)]
 W.flights.append([start.real,start.imag,.0,-1.,WIDE-.115,base,top,RUN,levels])
 W.quantity('stairs')
 def grade_steps(pts):
  x,y,z=pts.T
  d=FLIGHT.imag-z
  y0=.014+np.clip(d/RUN,0,COUNT)*RISE
  use=(abs(x-FLIGHT.real)<WIDE/2.+.066)&(d>=-.218)&(d<RUN*COUNT+.131)&(y>=y0-.226)&(y<y0+.583)
  y[use]=y0[use]
 k.put(W,ORIGIN,1.,H,62382,21013,1421,tint=(1.176,1.204,1.252),contact=grade_steps)
 # Darken the ground where the two sets of passages meet.
 for x in (-1.6,2.):
  q=ORIGIN+x
  W.shade(q-5.72j,q+5.417j,1.621,.421)
 for z in (-1.488,3.823):
  W.shade(ORIGIN-7.+z*1j,ORIGIN+8.1+z*1j,1.772,.37)
 W.quantity('stone_passages',2)
