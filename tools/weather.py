from relief import *
# Tileable, multiscale density field with an integral erosion term and two
# statistically independent samples for atmospheric and surface variation.
def wrapnoise(seed,N,W=1024):
 arr=np.random.default_rng(seed).standard_normal((N,N)).astype('f')
 return ndi.zoom(arr,W/N,order=3,mode='grid-wrap',grid_mode=True)
def fbm(seed,n,oct,persistence):
 raw=sum(wrapnoise(seed+i,n*(1<<i))*persistence**i for i in range(oct))
 return np.clip(.5+(raw-raw.mean())/raw.std()*.17,0,1)
def make():
 m=fbm(18,8,7,.54)
 c=fbm(44,7,8,.61)
 fine=fbm(1001,31,5,.65)
 d=fbm(38,11,5,.51)
 v=np.stack([c,fine,d,m],-1)
 Path('game/data/noise.dat').write_bytes(np.uint8(np.clip(v,0,1)*255).tobytes())
if __name__=='__main__':make()
