"""Compile all geometry with --all. --stage and --continue reuse *local,
trusted* city snapshots for fast iteration during development."""
import sys,time,os,pickle
from city import *
import precincts,canals,architecture
def stage(label,W,saved=None):
 if '--stage' not in sys.argv:return
 with open('cache/'+label+'.stage','wb') as f:pickle.dump((W,saved,r.getstate()),f,protocol=5)
 W.log('saved '+label)
def again(label):
 with open('cache/'+label+'.stage','rb') as f:W,saved,state=pickle.load(f)
 W.t0=perf_counter()
 r.setstate(state)
 W.log('restored '+label)
 return W,saved
def use(label):return '--'+label in sys.argv or '--all' in sys.argv
def bake():
 channel_layout(False)
 go=sys.argv[sys.argv.index('--continue')+1] if '--continue' in sys.argv else ''
 if not go:
  W=City()
  precincts.heart(W)
  if use('temple'):
   import sanctuaries
   sanctuaries.temple(W)
  if use('hill'):
   import sanctuaries
   sanctuaries.hill(W)
   import shrines
   shrines.build(W)
  sites=None
  if use('wards'):
   import neighbourhoods
   sites=neighbourhoods.build(W)
  import kusikancha
  kusikancha.finish(W)
  import aqllawasi
  aqllawasi.finish(W)
  import pukamarka
  pukamarka.finish(W)
  if sites is not None:stage('wards',W,sites)
 else:W,sites=again(go)
 if go in ('','wards'):
  if use('fields') and sites is not None:
   import terraces
   terraces.build(W,sites)
  canals.build(W)
  architecture.thresholds(W)
  if hasattr(W,"kusi_datum"):
   import kusikancha
   kusikancha.lanes(W)
  if hasattr(W,"workshop_doors"):
   import aqllawasi
   aqllawasi.level(W)
  if hasattr(W,"puka_slots"):
   import pukamarka
   pukamarka.aprons(W)
  if use("hill"):
   import mesa
   mesa.build(W)
  import bedrock
  W.log("fitted the first course at "+str(bedrock.trim(W.height,W.flights))+" terrain points")
  stage('land',W)
 if go!='nature':
  import upper,roadcuts,uplands
  upper.build(W)
  roadcuts.build(W)
  uplands.weather(W)
  import outroads
  outroads.build(W)
 if use('nature') and go!='nature':
  import botany
  botany.build(W)
  uplands.scatter(W)
  stage('nature',W)
 if use('life'):
  import details
  details.build(W)
 if use("hill"):
  import terrace_court
  terrace_court.build(W)
  if hasattr(W,"works"):
   import plateau
   plateau.build(W)
 if use('temple') and use('wards'):
  import ceques
  ceques.build(W)
 if use("wards"):
  import qarmenqa
  qarmenqa.build(W)
  if use("hill"):
   import saykuska
   saykuska.build(W)
  if hasattr(W,"northern_plan"):
   import suchuna
   suchuna.build(W)
   if hasattr(W,"displaced"):
    import rodadero
    rodadero.build(W)
   import calca
   calca.build(W)
  import wind
  wind.build(W)
  import mollo
  mollo.build(W)
  import puqro
  puqro.build(W)
  import huallata
  huallata.build(W)
  if hasattr(W,"displaced_east"):
   import pukamuqu
   pukamuqu.build(W)
  if hasattr(W,"western_plots"):
   import westfield
   westfield.build(W)
  if use("life"):
   import porters
   porters.build(W)
 if '--guide' in sys.argv or '--all' in sys.argv:
  import locations
  locations.build(W)
 if hasattr(W,"northern_plan"):
  import suchuna
  suchuna.build(W)
  if hasattr(W,"displaced"):
   import rodadero
   rodadero.build(W)
 # Fit the paving to the final, metre-by-metre relief.
 if hasattr(W,"drainage"):
  import gutters
  gutters.lay(W)
 architecture.gate_feet(W)
 if use('nature'):
  import botany
  botany.distant_stones(W)
 if hasattr(W,"work_beds"):
  import quarry
  for bed in W.work_beds:quarry.finish(W,*bed)
 W.archive()
 import underfoot,jars
 underfoot.bake()
 if use("life"):
  import earthen
  earthen.bake()
  import earlier
  earlier.bake()
 import shallows
 shallows.bake()
 import spills
 spills.bake()
 jars.bake()
 if use("life"):
  import husbandry
  husbandry.build()
  import placeware
  placeware.build()
 if "--fast" not in sys.argv:
  import longview
  longview.bake()
  import roofline
  roofline.bake()
  import slant
  slant.bake()
  import contours
  contours.bake()
 Path('game/data/streams.json').write_text(json.dumps(RIVERS))
if __name__=='__main__':bake()
