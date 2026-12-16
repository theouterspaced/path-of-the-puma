"""Shared cyclic clip matrices. Each row contains 32 rigid transforms in
rest space, making dozens of independent poses cheap to render."""
from actor_mesh import *
def dyes():
 # Palettes specialize the same mesh into common, workshop and finer dress.
 # Deep chroma and the decorated borders are deliberately less common.
 hh=random.Random(5871)
 choose=hh.choice
 colors=[]
 for k in range(256):
  royal=64<=k<97
  ochre=choose(['873c23','71311e','894922','582718','7a3e2b','452622','6e3322'])
  base=choose(['a94a31','962e1b','914124','764033','95503a','442926','5b4538','c0a487','ecdfb9','cd8653','b8a78b','503429','593e39','774241','854826','b8864f','63362c','884936','714332','c9a87c','e3d5b9'])
  undyed=choose(['d7c9ab','d2b989','ddc79f','e4d6c2','c6a16e','a49276','ad845c','a87e5d','bcb6ae','675043','453a33','594235'])
  red=choose(['c34524','992517','b43821','983020','8a251e','b44a2a','9f2c17'])
  skin=choose(['ad6142','ac6041','aa6549','935437','a6644c','a85b3b','98553b','a76248','8e503a','8f5337','a96b4a','b36c4e','9b5b43','bf805d'])
  hair=choose(['211513','221b1b','211715','191517','251714','211715','2e201d'])
  metal=choose(['cb8740','c2a584','d5ae68','9f9384']) if royal else choose(['a27c53','a39076','92663c','795239'])
  light=choose(['f2ca82','c9973b','efc665','d39a3c','f6cda1'])
  dark=choose(['3f2122','2d1a17','2d211c','242022','292321','452a24','264136'])
  green=choose(['306252','32534b','266054','3a6040'])
  if royal:shirt=choose([red,red,dark,light,'dfc398',green]);trim=choose([light,dark,red])
  elif 97<=k<128:shirt=choose([ochre,undyed,undyed,base]);trim=choose([red,ochre,dark,undyed])
  else:shirt=choose([base,undyed,undyed,red,base]);trim=choose([red,ochre,dark,undyed,light])
  cloak=choose([red,dark,light,red,green]) if royal else choose([base,undyed,dark,red,ochre])
  if trim==shirt:trim=dark if shirt!=dark else light
  band=choose([red,light,red,dark,undyed])
  row=['ffffff',skin,hair,shirt,trim,cloak,'ffffff',band,metal,'4b2b1e','ffffff',choose([light,undyed]),base,hair,light,'c9a879']
  # Camelid coat and markings, saddlecloth and loads
  basefur=choose(['ded2b5','755036','aa6733','c89864','d6ad7c','c8a178','fff0d5','69574a','47392d','934c2e','c98044','efdbb0','d7c5b3','b3a496','dbbc94'])
  mark=choose(['f6eacb','fcf0d6',basefur,basefur,'4d4032','734430'])
  row+=[basefur,mark,choose(['362a23','3a2a24','282321']),'2b221e','56442d',red,light,'ffffff',dark,undyed,ochre,green]+[dark,red,('e2c07f' if royal else 'debc87'),light]
  colors.append([col(c) for c in row])
 return np.uint8(np.asarray(colors)*255+.5)
class Motion:
 def __init__(self):
  self.frames=[]
  self.meta={}
 def append(self,label,fn,length,count,loop=True):
  start=len(self.frames)
  self.meta[label]=[start,count,length,loop]
  for i in range(count+1):
   self.frames.append(fn((i%count if loop else i)/count))
 def save(self):
  out=Atlas('moves')
  data=np.asarray(self.frames,dtype='f')
  assert data.shape[1:]==(32,3,4) and np.isfinite(data).all()
  out.add('joints',data.astype('<f').tobytes())
  out.add('dyes',dyes().tobytes())
  out.finish(dict(actions=self.meta,rows=len(data)))
def rest():return np.tile(np.eye(4)[:3],(32,1,1))
if __name__=='__main__':
 clips=Motion()
 clips.append('bind',lambda k:rest(),2.,2)
 clips.save()
