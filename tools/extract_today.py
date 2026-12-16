"""Make a small ODbL extract for the optional 2026 comparison map.

Source for this edition: Geofabrik's December 12, 2026 Peru file, obtained
from https://download.geofabrik.de/south-america/peru-latest.osm.pbf
Save it as research/osm.pbf. The renderer does not need the .pbf or pyosmium
if the supplied JSON extract is present. Way geometry only, no account data.
"""
import json,osmium,re
from pathlib import Path

EPOCH='2026-12-12T21:21:21Z'
WEST,SOUTH=71.97878,13.51631
def local(n):
 return [round((n.lon+WEST)*108251,2),round((-SOUTH-n.lat)*110637,2)]
def detail(t,closed):
 h=t.get('highway')
 if h and h in ('primary','primary_link','trunk','trunk_link','secondary','secondary_link','tertiary','tertiary_link','residential','unclassified','living_street','track','steps','pedestrian','footway','cycleway','path','service'):
  if t.get('indoor')=='yes':return
  if closed and t.get('area')=='yes':return 'court'
  return 'street.'+h
 if t.get('railway') in ('rail','narrow_gauge'):return 'rail'
 if t.get('waterway') in ('river','canal','stream','ditch','drain') and not (t.get('tunnel') or t.get('covered')=='yes'):return 'channel'
 if not closed:return
 if t.get('building') and t['building']!='no':
  if t.get('amenity') in ('place_of_worship','marketplace','townhall') or t['building'] in ('church','cathedral','chapel','civic') or t.get('tourism')=='museum':return 'landmark'
  return 'building'
 if t.get('natural')=='water' or t.get('amenity')=='fountain':return 'water'
 if t.get('natural') in ('bare_rock','rock'):return 'rock'
 if t.get('landuse') in ('meadow','orchard','farmland','grass','flowerbed') or t.get('natural')=='grassland':return 'grass'
 if t.get('natural') in ('wood','scrub') or t.get('landuse')=='forest':return 'wood'
 if t.get('leisure') in ('park','garden','common','pitch','playground'):return 'green'
 if t.get('place')=='square':return 'court'
 if t.get('historic') in ('ruins','archaeological_site','castle','citywalls'):return 'heritage'
 if t.get('landuse') in ('residential','retail','commercial','industrial','recreation_ground','cemetery','religious'):return 'urban'
def extract(path='research/osm.pbf',out='tools/today.json'):
 src=osmium.FileProcessor(path).with_locations("sparse_mem_array").with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
 stamp=src.header.get('osmosis_replication_timestamp')
 print('Source',stamp,flush=True)
 if stamp!=EPOCH:raise ValueError('Date changed. Review geometry, labels and date references before updating.')
 data=[]
 for way in src:
  nn=way.nodes
  if len(nn)<2:continue
  n=nn[0].location
  if not n.valid() or abs(n.lon+WEST)>.094 or abs(n.lat+SOUTH)>.094:continue
  k=detail(way.tags,nn[0].ref==nn[-1].ref)
  if k is None:continue
  pts=[local(n.location) for n in nn if n.location.valid()]
  if len(pts)<2 or any(min(a)>1456 or max(a)<-1456 for a in zip(*pts)):continue
  name=way.tags.get('name','') if k in ('landmark','court') or k.startswith('street.') else ''
  if name and (len(name)>100 or any(ch in name for ch in '<>:/@')):name=''
  data.append([k,name,pts])
 db={'copyright':'© OpenStreetMap contributors','license':'https://opendatacommons.org/licenses/odbl/1-0/','source':'https://download.geofabrik.de/south-america/peru.html','utc':stamp,'origin_lat_lon':[-SOUTH,-WEST],'units':'east metres with 108251 m/degree, south metres with 110637 m/degree','fields':['drawing style','name or empty string','way coordinates (E,S)'],'ways':data}
 Path(out).write_text(json.dumps(db,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
 print('Ways',len(data))
if __name__=='__main__':extract()
