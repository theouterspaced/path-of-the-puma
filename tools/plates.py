"""Pack the engine's camera plates as offline field guide illustrations."""
import json
from pathlib import Path
from PIL import Image
def package():
 out=Path('game/data/plates');out.mkdir(exist_ok=True)
 for row in json.load(open('game/data/guide.json')):
  src=Path('qa/plates')/(row['id']+'.png')
  dst=out/(row['id']+'.art')
  if dst.exists() and dst.stat().st_mtime>=src.stat().st_mtime:continue
  original=Image.open(src).convert('RGB')
  if original.width<1440 or original.height<810:raise RuntimeError('Render at 1440×810 or larger: '+str(src))
  original.resize((1440,810),Image.Resampling.LANCZOS).save(dst,format='WEBP',quality=91,method=6)
 print(len(list(out.glob('*.art'))),'illustrations',sum(p.stat().st_size for p in out.glob('*.art')),'bytes')
if __name__=='__main__':package()
