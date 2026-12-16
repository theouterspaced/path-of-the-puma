"""Small deterministic, offline sound design library for Qosqo.
All sources are synthesis and noise. PCM is retained only for inspection.
"""
from pathlib import Path
from math import *
import numpy as np
import scipy.signal as sg
import soundfile as sf
import json,subprocess
SR=44100
F=np.float32
ROOT=Path('game/sound')
ROOT.mkdir(exist_ok=True,parents=True)
CACHE=Path('cache/sound')
CACHE.mkdir(exist_ok=True,parents=True)
def start(n):
 global rng,rand,choose
 if "rng" in globals():rng.bit_generator.state=np.random.default_rng(n).bit_generator.state
 else:rng=np.random.default_rng(n)
 rand=rng.uniform
 choose=rng.choice
start(6582)
def span(t):return np.arange(round(t*SR),dtype=F)/SR
def noise(x):return rng.standard_normal(x.size,dtype=F)
def crest(x):return np.max(np.abs(x))
def sec(x):return len(x)/SR
def limit(a):return np.clip(a,0,1)
def curve(a,b,x):
 f=limit((x-a)/(b-a));return f*f*(3.-2.*f)
def rms(x):return np.sqrt(np.mean(np.square(x),dtype=np.float64))
def norm(x):return x/max(1.e-10,float(rms(x)))
def contour(t,points):
 q=np.asarray(points);return np.interp(t,q[:,0],q[:,1]).astype(F)
def flank(t,in0=.14,out0=.24):
 return curve(0,in0,t)*curve(t[-1],t[-1]-out0,t)
def phase(f):return np.cumsum(np.broadcast_to(f,np.shape(f)),dtype=np.float64)*(tau/SR)
def osc(t,f,p=0.):return np.sin(phase(np.broadcast_to(f,t.shape))+p).astype(F)
def filter0(x,a,b=0,n=2):
 mode='bandpass' if b>0 else ('highpass' if a<0 else 'lowpass')
 cut=(a,b) if b>0 else abs(a)
 sos=sg.butter(n,cut,btype=mode,fs=SR,output='sos')
 # Double precision in the recursive stages to retain the wind's lowest octaves.
 return sg.sosfilt(sos,x,axis=0).astype(F)
def air(t,a,b=0,n=2):return norm(filter0(noise(t),a,b,n))
def mod(t,rate=5,amt=.29):
 q=np.arange(-1./rate,t[-1]+2./rate,1./rate)
 data=rng.uniform(-amt,amt,q.size)
 y=np.interp(t,q,data)
 return y.astype(F)
def tone(x,f,q):
 b,a=sg.iirpeak(f,q,fs=SR);return norm(sg.lfilter(b,a,x)).astype(F)
def ease(x,width=1.29):
 split=min(len(x)//2,round(width*SR))
 a=x[:-split].copy()
 w=np.linspace(0.,pi*.5,split,dtype=F)
 if a.ndim==2:w=w[:,None]
 a[:split]=a[:split]*np.sin(w)+x[-split:]*np.cos(w)
 return a
def combine(samples,at,data,gain=1.,pan=0.):
 pos=int(round(at*SR));stop=min(len(samples),pos+len(data));z=max(0,pos)
 if z>=stop:return
 x=data[z-pos:stop-pos]*gain
 if samples.ndim==2 and data.ndim==1:
  samples[z:stop,0]+=x*sqrt(1.-pan)
  samples[z:stop,1]+=x*sqrt(1.+pan)
 else:samples[z:stop]+=x
def silence(length,stereo=False):return np.zeros((round(length*SR),2) if stereo else round(length*SR),dtype=F)
def reverb(x,span0=1.46,wet=.22,pre=.071):
 # Two independent diffusing impulse responses with early terrain echoes.
 out=np.zeros((x.shape[0],2),dtype=F)
 t=span(span0)
 mono=x if x.ndim==1 else x.mean(axis=1)
 for side in range(2):
  k=.57
  prompt=np.zeros_like(t)
  for r in [0.,.019,.042,.086,.154,.271,.413]:
   j=int((pre+rand(.0,.009)+r)*SR)
   if j>=len(t):continue
   prompt[j]=rand(.354,.669)*(-1 if rand()<.48 else 1)
  field=(tone(noise(t),745+side*94,.541)*.255+air(t,55,5031)*.23+air(t,171,1624)*.845)*(.016+.008*side)
  decay=np.exp(-t*(6.38/span0))*curve(pre,pre+.146,t)
  ir=field*decay+prompt*np.exp(-t*(4.71/span0))*.36
  impulse=sg.oaconvolve(mono,ir,mode='full')[:len(x)]
  out[:,side]=(x if x.ndim==1 else x[:,side])+wet*norm(impulse)*rms(x)
 return out
def stereo(a,b):return np.column_stack([a,b])
def write(name,x,peak=.784,mean=None,loop=None,keep=False,level=.51):
 if loop is not None:x=ease(x,loop)
 x=x.astype(F)
 x=filter0(x,-27.)
 if mean is not None:
  x*=mean/float(rms(x))
  # Soft knee for stray high peaks.
  x=np.where(abs(x)<.64*peak,x,np.sign(x)*peak*(.64+.36*np.tanh((np.abs(x)/peak-.64)/.36)))
 else:x=x*peak/float(max(1.e-9,crest(x)))
 if loop is None:
  a=flank(np.arange(len(x),dtype=F)/SR,.0014,.019)
  x*=a[:,None] if x.ndim==2 else a
 else:
  # Remove any subsonic edge difference in the last few samples.
  count=round(.013*SR);alpha=np.linspace(.0,1.,count,dtype=F)**2
  x[-count:]+=(alpha[:,None] if x.ndim==2 else alpha)*(x[0]-x[-1])
 dest=ROOT/(name+'.snd')
 subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac',str(2 if x.ndim==2 else 1),'-i','pipe:0','-c:a','libvorbis','-q:a',str(level*10),'-f','ogg','-y',str(dest)],input=x.astype('<f').tobytes(),check=True)
 print(name,round(sec(x),3),round(20*log10(rms(x)),2),'dBFS',round(float(crest(x)),2),'peak',dest.stat().st_size//1024,'KiB',flush=True)
 if keep:sf.write(CACHE/(name+'.wav'),x,SR,subtype='PCM_16')
 return x
