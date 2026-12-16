"""Alternative skyline meshes for resource-constrained GPUs. Each grade
samples the same georeferenced DEM and joins the same edge of the valley."""
from land import *
import escarpment
def build():
 zstd=zstandard.ZstdCompressor(level=7)
 survey=escarpment.Survey()
 path=Path('game/data/skyline.dat')
 tmp=Path('cache/latest-skyline')
 with tmp.open('wb') as f:
  def emit(m):
   comp=zstd.compress(m)
   f.write(struct.pack('<II',len(m),len(comp))); f.write(comp)
  for step,drop in [(2,2.27),(4,4.38),(8,7.41),(12,11.54),(16,12.3)]:
   emit(grid(step,drop))
  for grade in range(3):
   sectors=list(escarpment.generate(survey,grade))
   f.write(struct.pack('<I',len(sectors)))
   for m in sectors:emit(m)
   print(grade,len(sectors),sum(struct.unpack('<III',m[:12])[2]//3 for m in sectors),f.tell(),flush=True)
  for step,drop in [(1,1.34),(2,2.27),(4,4.38)]:emit(grid(step,drop,24))
 tmp.replace(path)
if __name__=='__main__':build()
