import numpy as np, gzip,os,scipy.ndimage as ndi
LON,LAT=-71.97878,-13.51631
x_m=108251;z_m=110637
def demread():
 a=[np.frombuffer(gzip.open(f'research/S14W0{k}.hgt.gz','rb').read(),dtype='>i2').reshape(3601,3601).astype('f') for k in (73,72)]
 return np.hstack((a[0][:,:-1],a[1]))
def sample(d,x,z,order=1):
 x,z=np.broadcast_arrays(x,z)
 xi=(LON+73+x/x_m)*3600;zi=(-13-LAT+z/z_m)*3600
 return ndi.map_coordinates(d,[zi,xi],order=order,mode='nearest')
if __name__=='__main__':
 d=demread()
 print(d.shape)
 x,z=np.meshgrid(np.arange(-1200,1201,100),np.arange(-1300,1400,100))
 y=sample(d,x,z)
 for xv,zv,yv in zip(x,z,y):print(str(zv[0]).rjust(5),*(str(int(a)-3400).rjust(3) for a in yv))
