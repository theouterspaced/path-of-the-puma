"""Finalize the joint tables, body models and cast as a single version.

Run after changes to the shared animations, the city population, textiles,
ground clearance or the small animals. Requires only the Python standard library.
"""
from pathlib import Path
from hashlib import sha256
from struct import pack
import argparse,os

DIRECTORY=Path(__file__).resolve().parent.parent/'game/data'
NAMES=('residents.json','clearance.dat','moves.art','handwoven.art',
       'people.art','ages.art','wild.art','caravan.art','cuy.art','cuartos.dat',
       'allqu.art','kennels.dat')

def record(path):
 size=path.stat().st_size
 if not 0<size<=64*1024*1024:raise ValueError('Invalid size for '+path.name)
 digest=sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(524288),b''):
   digest.update(block)
 return pack('<I',size)+digest.digest()

def make(directory=DIRECTORY,check=False):
 index=directory/'actors-index.dat'
 body=b'QAC1'+b''.join(record(directory/name) for name in NAMES)
 if check:
  if not index.exists() or body!=index.read_bytes():
   raise SystemExit('Animation assets changed. Check the update, then run python3 tools/actor_index.py.')
 else:
  tmp=index.with_suffix('.next')
  tmp.write_bytes(body)
  os.replace(tmp,index)
 print('Verified' if check else 'Indexed',len(NAMES),'cast files')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--check',action='store_true',help='Check existing index without changing it.')
 make(check=parser.parse_args().check)
