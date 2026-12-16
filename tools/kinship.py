"""Distribute the ages of the people in the city. This is a staging
decision informed by later accounts of work in the Andes. The counts
and ages cannot be inferred from a census for this site and date."""
from collections import Counter
from math import hypot
import random
import numpy as np
from scipy.spatial import cKDTree

def arrange(data):
 rng=random.Random(371905)
 rows=data['idle']
 xyz=np.asarray([row[5:8] for row in rows])
 places=xyz[:,::2]
 adults={i for i,row in enumerate(rows) if row[0].startswith('p')}
 animals=places[[i for i,row in enumerate(rows) if row[0] in ['llama','fleece']]]
 pasture=cKDTree(animals)
 nodes=cKDTree(places)
 # The dusk thresholds also order the morning arrival. Select
 # companions after that order has been established. Leave their
 # feet in place and maintain each existing patch of free space.
 def old(row):row[0]='p10' if int(row[0][1:])%2 else 'p9'
 def smaller(row,model,height):
  row[0]=model
  row[3]=round(height,4)
 locks=set()
 dependants=[]
 eligible=[]
 for i in sorted(adults):
  m,act,hue,size,phase,x,y,z,yaw=rows[i]
  if act in ['idle','chat'] and not 64<=hue<=96 and .32<phase<.922:
   if hypot(x+17,z-50)<17. or hypot(x-340,z-446)<108.:continue
   if z< -731. and -566<x<-133:continue
   near=nodes.query_ball_point([x,z],2.84)
   company=[k for k in near if k!=i and k in adults and rows[k][1] in ['chat','idle','spin','serve']
       and abs(rows[k][6]-y)<.312 and rows[k][4]+.046<phase]
   if not company:continue
   j=min(company,key=lambda k:np.linalg.norm(places[i]-places[k]))
   eligible.append((i,j))
 rng.shuffle(eligible)
 # The youngest group stays with an adult already on the same level.
 for i,j in eligible:
  if i in locks or j in locks or rng.random()>.538:continue
  m=rows[i][0]
  height=rng.uniform(.617,.728)
  smaller(rows[i],'p13' if int(m[1:])%2==0 else 'p14',height)
  locks.update((i,j))
  dependants.append((i,j))
 young=[]
 for i in sorted(adults):
  m,act,hue,size,phase,x,y,z,yaw=rows[i]
  if i in locks:continue
  female=int(m[1:])%2==1
  if act=='listen':
   smaller(rows[i],'p11',rng.uniform(.782,.866))
   continue
  # The seated herder near the river, the spinner in the eastern
  # settlement, and the loom near Awacpinta are field-guide examples.
  herd=hypot(x-273.,z-596.)<1.2
  spinner=act=='spin' and hypot(x-722.,z-110.)<1.3
  loom=act=='weave' and hypot(x-153.,z-405.)<1.
  if loom:
   smaller(rows[i],'p10',.9262)
   continue
  if spinner:
   smaller(rows[i],'p12',.829)
   continue
  if act in ['idle','sit'] and (herd or len(pasture.query_ball_point([x,z],17.2))>=3 and rng.random()<.67):
   smaller(rows[i],('p12' if female or herd else 'p11'),rng.uniform(.786,.876))
   continue
  q=rng.random()
  # Only use the existing adjusting loom positions. Keep the miller,
  # roof workers and people carrying loads on their original rigs.
  if act in ['spin','chat','idle','reap'] and q<(.146 if act=='reap' else .168):
   if act=='spin' and not female:continue
   if act=='reap' and not female:continue
   if 64<=hue<=96 and act=='idle':continue
   smaller(rows[i],'p12' if female else 'p11',rng.uniform(.753,.88))
   young.append(i)
  elif act in ['weave','cook','spin','reap','serve','chat','idle','sit','thank']:
   if q>.857 or (act=='weave' and female and q>.392):
    if act in ['weave','cook'] and not female:continue
    old(rows[i])
  elif act=='grind' and q<.104:old(rows[i])
 for a,b in dependants:
  assert rows[a][4]>rows[b][4] and int(rows[b][0][1:])<=10
  assert np.linalg.norm(places[a]-places[b])<2.85
 # Routes and speed stay as laid out by the survey of the lanes.
 # Stride frequency rather than stride length adapts to the traveller.
 for _,_,group in data['paths']:
  for j,row in enumerate(group):
   if row[1]!='walk':continue
   female=int(row[0][1:])%2==1
   if j and group[j-1][1]=='walk' and group[j-1][5]==row[5] and rng.random()<.47:
    smaller(row,'p12' if female else 'p11',rng.uniform(.808,.879))
   elif row[4]<1.306 and rng.random()<.162:old(row)
 hist=Counter(x[0] for x in rows)
 hist.update(x[0] for path in data['paths'] for x in path[2])
 print('People by figure',sorted(hist.items()),flush=True)
 print(len(dependants),'accompanied children',len(young),'alongside the household groups',flush=True)
 duets(rows,dependants)
 return dependants

def duets(rows,companions):
 from companions import PAIRS
 import math
 counts=Counter()
 def angle(a,b):
  return abs(math.remainder(math.atan2(b[5]-a[5],b[7]-a[7])-a[8],math.tau))
 for i,j in companions:
  junior,senior=rows[i],rows[j]
  if max(angle(junior,senior),angle(senior,junior))>.253:continue
  if senior[1] not in ('idle','chat'):continue
  rng=random.Random(i*177+j*3+349571)
  phase=round(rng.uniform(.01,.99),5)
  mode=rng.choices((0,1,2),weights=(56,19,25))[0]
  # The pointing arm needs space. Give people with a mantle and
  # people close to a wall the quieter conversation.
  if senior[0] not in ('p0','p1','p2') and mode==1:mode=0
  senior[1],junior[1]=PAIRS[mode][:2]
  for one in junior,senior:one.append(phase)
  counts[senior[1]]+=1
 print('Exchanges',counts)
