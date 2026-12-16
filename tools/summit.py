"""Western acropolis at Saqsaywaman. After the surviving foundations
discussed in Mar and Beltrán-Caballero, figs. 2, 3, 6. We use a conservative
approach to the elevation, leaving partial buildings and open works."""
from karst import *
from sanctuaries import ringwork,strip,steps,hall,slab

def terraces(W):
 r.seed(55513)
 o=-435.5-807.45j
 u=U(1.+.209j);n=u*1j
 def A(x,z):return o+u*complex(x,z)
 H=187.56
 # Principal western block and the foundations of the three tower structures.
 W.flatten(rectpoly(A(-5.,-3.),u,60.,58.8),H,1.,7.3)
 W.paint(rectpoly(A(-5.,-2.),u,61.,55.),'pave',.703,3.)
 def wall(x,z,xx,zz,h=.858,w=1.,base=H):
  a=A(x,z);b=A(xx,zz)
  height=h*rnd(.897,1.066)
  slab(W,a,b,base+height,base+height,base-.646,base-.646,w,ASHLAR,choose(.861,.934,.884),batter=.038)
  if w>.79:
   W.batch.M(a,DETAIL).box((a+b)*.5,U(b-a),abs(b-a)+.014,w-.062,base+height-.164,base+height+.017,STONE,.86,tip=.023)
 def frame(x,z,xx,zz,w=1.06,h=.84,base=H):
  wall(x,z,xx,z,h,w,base);wall(xx,z,xx,zz,h,w,base)
  wall(x,zz,xx,zz,h,w,base);wall(x,z,x,zz,h,w,base)
 # The central chamber has a diameter of about nine metres.
 ringwork(W,o,H,11.621,1.69,47,.187,5.913)
 ringwork(W,o,H,8.49,1.012,37,.459,6.24)
 ringwork(W,o,H,5.137,1.472,29)
 W.quantity('tower_ring_courses',3)
 for j in range(12):
  d=angle(tau*j/12+.215)
  if j not in (0,11):
   strip(W,o+d*5.65,o+d*7.916,H-.138,H+.331,.682,STONE,(.833,.85,.864))
   if j%3!=0:strip(W,o+d*8.95,o+d*11.153,H-.13,H+.376,.92,STONE,(.833,.85,.864))
 W.batch.M(o).capsule(v(o,H-.247),v(o,H+.082),4.66,4.57,STONE,.671,23)
 W.shade(o,w=9.4,t=.143)
 # North tower and subdivided store cells. The grid is partially built.
 frame(-20.75,-29.5,-4.87,-12.742,1.47,.837)
 for i in range(1,4):wall(-20.75+3.974*i,-29.31,-20.75+3.974*i,-12.84,rnd(.32,.684),.93)
 for i in range(1,5):wall(-20.75,-29.5+i*3.352,-4.87,-29.5+i*3.352,rnd(.33,.47),.84)
 # The western rectangle, two yards, channels and the rock in the south court.
 frame(-32.87,2.41,-14.04,15.83,1.44,1.135)
 for i in (6.77,11.36):wall(-32.87,i,-14.04,i,.697,.751)
 for i in (-26.45,-20.12):
  wall(i,2.46,i,6.74,.537,.758)
  wall(i,6.74,i,10.16,.73,.886)
  wall(i,11.39,i,15.83,.563,.784)
 frame(-35.11,-29.43,-22.03,-12.58,1.29,.695)
 frame(-33.2,-26.74,-23.28,-14.67,.74,.417)
 wall(-35.11,-12.7,-35.11,-4.74,1.11,1.45)
 wall(-35.11,-1.31,-35.11,21.4,.9,1.45)
 wall(-18.4,-12.59,-18.4,-3.62,.782,.921)
 frame(-17.3,-4.78,-13.32,-1.,.81,.48)
 wall(-13.,-11.89,-13.,12.71,.541,1.083)
 wall(-3.79,-29.4,4.,-29.4,.71,1.28)
 wall(4.,-29.4,4.,-13.93,1.086,1.397)
 for i in (-25.4,-21.92,-17.62,-13.11):wall(-4.84,i,4.,i,.38,.748)
 wall(-10.3,12.82,4.61,12.82,.683,1.007)
 wall(4.61,12.82,4.61,17.,.821,.982)
 wall(-10.43,12.44,-10.43,17,.81,.811)
 wall(-9.89,17.34,4.61,17.34,.887,.966)
 # East side galleries and the vestibule.
 wall(4.,-13.2,23.13,-13.2,.67,1.26)
 wall(12.6,-12.94,12.6,-3.,1.27,1.12)
 wall(12.6,2.,12.6,10.2,.91,1.28)
 for i in (16.1,19.32,23.14):wall(i,-13.4,i,4.03,.611,.93)
 frame(9.86,9.8,23.2,17.6,1.,.59)
 wall(9.86,9.25,19.5,9.25,.94,.737)
 wall(19.54,4.19,19.54,9.25,.79,.817)
 wall(6.77,18.32,23.3,18.32,.642,.783)
 wall(-11.9,29.3,-.2,29.3,.29,.697)
 wall(2.5,29.3,16.2,29.3,.832,.921)
 # Pale limestone outcrops associated with the buildings.
 def chamfer(m):
  m.block(.0,5.33,2.4,3.8,5.,4.56,.08,True)
  m.steps(-1.,-.561,2.15,-1.,.523,2.73,.35,4)
 limestone(W,A(-17.3,22.46),u,H,7.76,11.35,4.612,1751,cut=chamfer,pale=True)
 # Short open channels follow the spaces between the foundations.
 for aa,bb in [((-35.,-.78),(-12.6,-.78)),((-12.12,-12.42),(-12.12,13.24)),((-12.72,-12.25),(-6.35,-12.28)),((-35.32,16.94),(-20.43,16.94))]:
  a=A(*aa);b=A(*bb);axis=U(b-a);q=(a+b)*.5
  W.batch.M(q).box(q,axis,abs(b-a),.294,H-.048,H+.016,SOLID,(.214,.188,.164))
  for j in (-1,1):W.batch.M(q).box(q+.21j*axis*j,axis,abs(b-a),.154,H-.043,H+.126,STONE,.94)
 # Rectangular southern court and the bench just above it. Keep open
 # the path to the principal passage in the zigzag terraces.
 B=H-.526
 E=H-.94
 W.flatten(rectpoly(A(49.1,-14.35),u,43.,38.4),B,.87,5.)
 W.flatten(rectpoly(A(47.2,20.81),u,43.,27.73),E,.761,4.54)
 W.paint(rectpoly(A(47.2,20.81),u,42.,26.),'sand',.51,3.)
 W.track(A(21.,1.44),A(34.,1.44),3.53,True)
 W.track(A(24.84,4.7),A(34.,12.41),3.771,True)
 W.track(A(26.,10.76),A(26.,-27.86),3.09,True)
 for rect0 in [(28.92,-32.3,63.12,-32.3),(28.92,1.24,28.92,-32.3),(32.,5.2,48.,5.2),(52.,5.2,72.3,5.2),
               (38.65,-2.,38.65,4.86),(38.65,-1.16,43.21,-1.16),(32.,-9.,38.65,-9.),(33.8,-6.22,33.8,4.87),
               (53.,-32.3,53.,-25.3),(53.,-25.3,63.12,-25.3),(57.,-18.6,67.4,-23.45),(67.4,-23.45,69.73,-16.42),
               (67.42,-30.5,72.3,-21.41),(71.,-2.64,71.,4.63),(55.,.754,72.,.754)]:
  wall(*rect0,rnd(.44,1.19),rnd(.84,1.43),B)
 W.batch.M(A(39,5.5)).box(A(42.9,5.98),u,19.183,.89,E-.47,B+.081,ASHLAR,.826)
 W.batch.C(A(39,5.5)).box(A(42.9,5.98),u,19.183,.89,E-.47,B+.081)
 def cut(m):
  m.block(0.,5.,1.472,4.,6.,3.74,.045,True)
  m.block(0.,4.8,-.23,1.67,3.3,3.,.046,True)
 limestone(W,A(46.,-3.14),u,B,8.65,11.4,4.7,556,cut=cut)
 limestone(W,A(63.01,-13.91),u,B,4.2,9.1,3.94,563)
 wall(30.6,35.,68.41,35.,1.21,1.741,E)
 wall(69.,13.,69.,34.7,1.09,1.417,E)
 hall(W,A(58.3,29.55),-u,17.21,5.77,'work',doors=2,hip=.69,y=E,phase=.369)
 hall(W,A(40.,29.68),-u,15.2,5.81,'work',doors=2,hip=.65,y=E,phase=.62)
 # Distinct upper west terrace still clear of the major later construction.
 for a,b in [(A(-41.,-36.8),A(-41.,15.4)),(A(-41.,19.6),A(-41.,28.11))]:
  slab(W,a,b,W.y(a)+.381,W.y(b)+.393,W.y(a)-1.92,W.y(b)-2.27,1.462,POLY,.989)
 for a in [-507-827j,-447-842j]:
  def trim(m):
   m.block(.0,7.11,3.69,8.541,10.86,6.742,.149,True)
   m.block(-1.1,8.421,-.311,3.77,9.861,2.117,.043,True)
  limestone(W,a,u,W.y(a),11.,8.3,5.17,524+int(abs(a)),cut=trim)
 # Buildings outside the surviving great foundations represent temporary use.
 for p,axis,kind,cnt,sz,w,ph in [(-496-811j,u,'work',3,23.,6.54,.72),(-493-798j,u,'store',2,16.,5.5,1.),(A(21.51,33.94),-u,'work',2,13.68,5.371,.93),
   (-311-776j,-u,'home',1,11.,6.43,1.),(-251.55-887.63j,-1.,'work',2,16.,5.7,1.),(-506-935j,1.,'work',3,25.,6.,1.)]:
  hall(W,p,axis,sz,w,kind,doors=cnt,hip=.61,phase=ph)
 W.log('western acropolis and stone foundations')
