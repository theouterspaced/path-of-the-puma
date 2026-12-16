"""Small tree images for the far side of the valley.
Orthographic triangle projection using the actual species meshes.
No external tools or display server needed.
"""
from math import *
import numpy as np
from PIL import Image

def project(geometry,size,turn):
 v=np.frombuffer(geometry.v,dtype=np.float32).reshape(-1,14)
 out=np.array(v)
 out[:,0]=size*(.5+(v[:,0]*cos(turn)-v[:,2]*sin(turn))/framing.width)
 out[:,1]=size*(1.-(v[:,1]-framing.ground)/framing.height)
 out[:,2]=v[:,0]*sin(turn)+v[:,2]*cos(turn)
 return out,np.frombuffer(geometry.i,dtype=np.uint32).reshape(-1,3)

class framing:
 @classmethod
 def prepare(cls,m,idx):
  a=np.concatenate([np.frombuffer(m.model(j,mat).v,dtype=np.float32).reshape(-1,14)
                    for j in (idx,idx+10) for mat in (m.OPAQUE,m.FLOWER)])
  cls.width=np.ceil(np.hypot(a[:,0],a[:,2]).max()*2.03*4)/4
  cls.ground=-.36
  cls.height=np.ceil((a[:,1].max()-cls.ground+.062)*4)/4

def card(m,idx):
 framing.prepare(m,idx)
 # One vertical card facing the viewer. Positive local Y is world up.
 obj=m.model(idx+20,m.FLOWER)
 m.leaf(obj,0j,framing.ground,1.+0j,framing.width,framing.height,19+idx,
        m.WHITE,.331,0j,False,normal=(.0,1.,.0))

def raster(m,idx,pages,size=896,cultivated=False):
 if not cultivated:framing.prepare(m,idx)
 turn=.027 if cultivated else idx*2.3999632297+.811
 depth=np.zeros((size,size),np.float32)-100.
 image=np.zeros((size,size,4),np.float32)
 for group in ([idx] if cultivated else [idx,idx+10]):
  for mat in ([m.FLOWER] if cultivated else [m.OPAQUE,m.FLOWER]):
   v,faces=project(m.model(group,mat),size,turn)
   for ia,ib,ic in faces:
    a,b,c=v[ia],v[ib],v[ic]
    e=b-a
    f=c-a
    det=e[0]*f[1]-e[1]*f[0]
    if abs(det)<.112:continue
    x0=max(0,int(min(a[0],b[0],c[0])))
    x1=min(size,int(max(a[0],b[0],c[0]))+1)
    y0=max(0,int(min(a[1],b[1],c[1])))
    y1=min(size,int(max(a[1],b[1],c[1]))+1)
    if x0>=x1 or y0>=y1:continue
    x=(np.arange(x0,x1,dtype=np.float32)+.5-a[0])[None,:]
    y=(np.arange(y0,y1,dtype=np.float32)+.5-a[1])[:,None]
    s=(x*f[1]-y*f[0])/det
    t=(y*e[0]-x*e[1])/det
    z=a[2]+s*e[2]+t*f[2]
    zone=depth[y0:y1,x0:x1]
    hit=(s>=-.00028)&(t>=-.00028)&((s+t)<=1.00028)&(z>zone)
    if not np.any(hit):continue
    jj,ii=np.nonzero(hit)
    dstx=ii+x0;dsty=jj+y0
    rgb=a[10:13]+s[hit,None]*e[10:13]+t[hit,None]*f[10:13]
    z0=z[hit]
    if a[8]<0:rgb*=255
    elif mat==m.OPAQUE:
     rgb*=np.array([130,105,76] if idx<7 else [156,153,138])
    else:
     page=pages[round(a[8])-1]
     u=np.clip(((a[6]+s[hit]*e[6]+t[hit]*f[6])*len(page)).astype('i'),0,len(page)-1)
     w=np.clip(((a[7]+s[hit]*e[7]+t[hit]*f[7])*len(page)).astype('i'),0,len(page)-1)
     px=page[w,u]
     alpha=px[:,3]>.411*255.
     dx=dstx[alpha]
     dy=dsty[alpha]
     rgb=rgb[alpha]*px[alpha,:3]
     dstx=dx;dsty=dy
     z0=z0[alpha]
    depth[dsty,dstx]=z0
    occlusion=np.clip(.846+.161*(1.-dsty/size)+.144*z0/(framing.width*.53),.674,1.167)
    image[dsty,dstx,:3]=rgb*occlusion[:,None]
    image[dsty,dstx,3]=255
 return Image.fromarray(np.clip(image,0,255).astype('uint8'))
