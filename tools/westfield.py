"""Western bank of Puqro, facing the Pukamuqu terraces.

Plan alignment and recording limits as in pukamuqu.py. The parallel
courses on sheet 06 reach the edge of the excavated area. Short breaks
at grade where they meet the path are a proposal. The open meadows and the
ridge above mark the limit of this interpolation between the mapped
lines and the present relief. We do not know the state of these walls
in 1450 or what was grown here.
"""
from city import *
from clearings import Clearing
from pukamuqu import trace,refine,DEPTH,TILT
import puqro_plan
import pukamuqu

UPPER=[
 (-144.742,-913.662,163.351,1.652),
 (-145.49,-914.21,163.478,1.81),(-139.035,-926.642,155.677,1.949),
 (-135.08,-934.487,151.786,1.812),(-131.117,-942.334,150.563,1.935),
 (-126.742,-950.713,151.477,1.733),(-125.539,-950.167,151.438,1.627),
 (-120.811,-957.981,152.539,1.684),
 (-113.354,-970.516,153.085,1.155),(-104.371,-985.624,152.837,.685)]
RIDGE=[
 (-95.233,-1000.957,153.617,.851),(-84.592,-1017.667,155.166,1.442),
 (-78.939,-1014.667,154.703,1.363),(-68.699,-1031.127,155.687,1.375),
 (-58.19,-1048.173,155.549,.981),(-50.311,-1060.689,156.634,1.096),
 (-41.553,-1074.868,157.771,1.347),(-34.052,-1087.013,159.129,1.315),
 (-21.179,-1106.951,160.981,1.456),(-29.245,-1111.716,161.107,1.321),
 (-37.14,-1116.104,161.239,1.012),(-34.099,-1125.271,161.628,.875)]
# The lower course doubles back on itself. Approach the path from
# each side instead of cutting through the moving groups of walkers.
FOOT=[
 (-135.707,-917.647,157.503,1.704),(-130.701,-926.153,152.421,1.984),
 (-125.658,-934.72,149.222,1.798),(-120.627,-943.27,149.127,1.914),
 (-115.643,-951.742,150.527,1.653),(-110.643,-960.237,151.329,1.733),
 (-105.686,-968.675,151.823,1.466),(-100.636,-977.236,152.323,1.384),
 (-95.623,-985.768,152.616,1.287),(-92.42,-991.233,152.247,.777)]
RETURN=[
 (-83.793,-1005.89,153.418,1.184),(-80.555,-1011.115,153.79,1.245),
 (-76.977,-1009.381,153.572,1.141)]
CHANNEL=[
 (-67.303,-1004.74,152.68,1.16),(-55.59,-999.146,152.287,1.178),
 (-44.904,-1014.36,153.216,1.236),(-41.89,-1018.686,152.978,.674)]
REACH=[
 (-32.468,-1032.221,154.902,1.151),(-24.651,-1043.474,156.134,1.451),
 (-18.497,-1052.305,156.703,1.394)]
BANKS=[UPPER,RIDGE,FOOT,RETURN,CHANNEL,REACH]
ROAD=trace(puqro_plan.ROAD[:6])
def split(stations):
 a=stations[0];n=len(stations)
 if a.real< -109. or a.real> -31. or a.imag< -1094. or a.imag> -933.:return set()
 key=round(a.real),round(a.imag),n
 lo,hi={
  (-107,-936,5):(0,4),(-98,-949,9):(0,8),(-93,-967,12):(0,11),(-105,-978,11):(0,10),
  (-70,-1039,12):(0,4),(-33,-1092,24):(0,3)
 }.get(key,(0,0))
 return set(range(lo,hi))

def reserve(W,p,q):
 W.record_wall(p,q,.85)
 if not hasattr(W,'western_plots'):W.western_plots=[]
 W.western_plots.append((W.walls[-1],W.obstacles[-1]))

def release(W):
 lines,shapes=zip(*W.western_plots)
 drop=set(map(id,lines));lost=set(map(id,shapes))
 W.walls=[q for q in W.walls if id(q)not in drop]
 W.obstacles=[q for q in W.obstacles if id(q)not in lost]
 W.log('Removed %d field divisions west of Puqro'%len(drop))
 del W.western_plots

def survey(W):
 area=Polygon([
   (-154.613,-917.671),(-144.815,-953.639),(-127.445,-973.034),(-102.018,-999.296),
   (-93.934,-1016.04),(-82.151,-1028.913),(-75.832,-1046.201),(-59.586,-1063.013),
   (-49.863,-1084.619),(-44.723,-1107.757),(-40.255,-1132.32),(-26.471,-1130.31),
   (-13.328,-1108.445),(-23.781,-1088.55),(-40.119,-1059.648),
   (-13.281,-1061.521),(-11.491,-1048.347),(-27.194,-1030.183),
   (-50.497,-990.417),(-71.958,-994.283),(-89.233,-980.495),(-89.814,-960.671),
   (-93.082,-943.467),(-119.692,-914.094),(-137.455,-908.37),(-146.341,-907.414)])
 assert area.is_valid
 # Protect the trail, including the working width of a person or
 # pack animal with space to pass on the other side.
 area=area.difference(ROAD.buffer(2.32))
 near=shapely.STRtree(W.obstacles)
 for k in range(8):
  extra=[]
  for ix in near.query(area.buffer(.866)):
   g=W.obstacles[ix]
   if len(g.exterior.coords)==65 and g.distance(area)<.571 and not area.contains(g.buffer(.505)):
    extra.append(g.buffer(1.143))
  if not extra:break
  area=area.union(shapely.union_all(extra))
 return area.simplify(.025)

def details(W,area,data):
 import bedrock
 first=len(W.flights)
 for A,B,t,steps,width in [
  (UPPER[7],UPPER[8],.496,7,1.184),
  (FOOT[5],FOOT[6],.651,7,1.236),
  (RIDGE[3],RIDGE[4],.353,6,1.298),
  (RIDGE[6],RIDGE[7],.721,6,1.245)]:
  p=pt(A[:2]);q=pt(B[:2]);u=U(q-p)
  crest=mix(A[2],B[2],t)
  head=mix(p,q,t)-u*1j*(TILT+.135)
  foot,lo=pukamuqu.stair(W,head,u,steps*.374,width,crest+.016,steps)
  W.track(foot+u*1.054j,foot,width,False,.658)
  W.avoid(rectpoly(foot+u*.831j,u,width+.383,2.082))
 bedrock.trim(W.height,W.flights[first:])
 W.log('west bank, four flights')
 # Stairs break the two very long flights. Approach the fields
 # from beside the Puqro crossing, then follow the wall back.
 for course in [
   [-91.376-992.217j,-91.147-988.337j,-98.126-977.018j,-102.935-969.222j,-104.507-964.013j],
   [-110.063-967.122j,-111.984-965.443j,-114.195-962.473j],
   [-119.843-965.67j,-122.242-963.829j,-124.446-959.574j],
   [-58.673-1019.095j,-55.935-1023.823j,-57.512-1031.259j,-62.449-1035.599j],
   [-67.563-1038.703j,-69.818-1040.328j],
   [-20.934-1057.712j,-25.998-1062.317j,-30.216-1074.821j,-33.645-1082.051j],
   [-38.833-1085.241j,-40.835-1086.915j,-42.373-1092.113j]]:
  for p,q in zip(course,course[1:]):
   W.track(p,q,1.075,False,.71)
   W.avoid(trace([p,q]).buffer(.71))

# Reconstruct only parts of the fields. Allow the grassy shoulders to
# show between the strips of turned soil and the edges of the ravine.
PARCELS=[
 (-129.937-937.73j,-120.361-954.81j,4.02,'potato'),
 (-115.78-965.69j,-104.096-985.11j,3.956,'quinoa'),
 (-132.54-941.72j,-116.157-969.55j,-7.975,'potato'),
 (-115.331-970.603j,-105.432-987.1j,-6.648,'potato'),
 (-121.715-937.451j,-109.366-958.039j,6.824,'bare'),
 (-101.641-968.738j,-90.573-987.728j,7.041,'potato'),
 (-91.486-970.955j,-77.241-992.614j,6.951,'potato'),
 (-84.852-1006.379j,-68.828-1032.174j,-5.951,'potato'),
 (-75.603-1015.254j,-61.659-1037.67j,8.441,'potato'),
 (-64.819-1040.836j,-50.591-1063.278j,-7.194,'quinoa'),
 (-61.394-1039.702j,-46.717-1063.823j,9.61,'potato'),
 (-49.395-1067.385j,-35.741-1089.439j,-5.964,'stubble'),
 (-46.253-1064.497j,-34.976-1082.469j,7.547,'potato'),
 (-32.682-1089.708j,-21.122-1108.029j,-8.25,'potato'),
 (-37.37-1116.628j,-23.908-1109.181j,-5.631,'quinoa'),
 (-38.58-1035.651j,-23.771-1055.327j,-6.782,'bare'),
 (-60.696-1000.181j,-49.515-1016.24j,-7.785,'potato')]

def build(W):
 state=r.getstate()
 r.seed(931724)
 release(W)
 area=Clearing(W,survey(W))
 area.field_start=len(W.obstacles)
 data=pukamuqu.shape(W,area,BANKS)
 pukamuqu.banks(W,data)
 details(W,area,data)
 rows=pukamuqu.plantings(W,area,PARCELS)
 area.finish((40,41,42,43))
 pukamuqu.plant(W,area,rows)
 r.setstate(state)
 W.log('West of Puqro')
