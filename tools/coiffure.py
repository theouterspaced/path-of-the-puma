"""Close and gathered hair. Wrapped band or folded cloth on the head.
Garcilaso VII.9 and VIII.13 describe regional differences and long hair.
The cut and dressing of individual figures are interpretive details."""
from actor_mesh import *
from garments import cloth,HAIR,BAND,HEAD,CHEST,TRIM,CAPE
# The material also selects which garments vary by instance.
FLOWING,OPTIONAL_BAND,OPTIONAL_EDGE=13,36,37
def headwear(m,female,version,eye,style=""):
 gathered=style=="gather"
 cropped=style in ["crop","play"]
 column=m.q(12,22,48)
 age=version==1
 porter=version==2
 # Close crop round the nape. Leave both ears free of the hairline.
 rows=m.q(5,8,15)
 a=np.linspace(-pi,pi,column+1)[None,:]
 if m.quality==2:
  extra=np.array([.881,.983,1.102,1.141,1.202,1.256,1.374,1.891,2.035])
  a=np.sort(np.r_[a[0],extra,-extra])[None,:]
 t=np.linspace(.0,1.,rows)[:,None]
 def shape(a,d):
  c=np.cos(a)
  w=abs(a)
  rear=ss(1.7,2.19,w)
  ear=ss(1.219,1.415,w)*ss(2.102,1.799,w)
  front=ss(1.167,.735,w) if female else ss(1.113,.814,w)
  kick=.002*sin(.134+version)+.0022*np.sin(a*11.3+.31)
  forehead=.0471
  if female:
   forehead=.0458+.00492*np.cos(3.41*a-.15)+.00123*np.sin(11.*a)-.0047*np.exp(-((a+.072)/.138)**2)
  low=front*forehead+(1.-front)*((-.00683 if female else -.0122)+kick)
  low=mix(low,.0106-.00134*np.sin(a*7.),ear)
  low=mix(low,(-.057 if female else -.029-.014*porter)-.0039*np.cos(12.*a+.13),rear)
  if style in ('mature','gather'):
   low+=.0087*front+.0123*ear+.0061*ss(1.254,.739,w)
  if cropped:
   low+=.0091*ear
   if female:low+=.004*rear
   low-=.009*ss(1.056,.0,w)
   if style=="play":
    low-=.0062*ss(1.096,.0,w)*(.483+.517*np.sin(7.*a+1.91))
  theta=mix(np.arcsin(low/.113),pi*.5,d)
  radius=1.+.0092*np.cos(21.*a-d*2.69)+.0067*np.sin(11.*a+5.9*d)
  xx=.0836 if not female else .0827
  zz=.113-.0033*c+.002*rear
  x=xx*np.sin(a)*np.cos(theta)*radius
  y=eye+.113*np.sin(theta)
  z=.0029+zz*c*np.cos(theta)*radius
  if female:
   fringe=front*ss(.211,-.049,d)
   z-=.00243*fringe
   x*=1.-.016*fringe
   z-=.006*ss(.53,.0,d)*rear
   # A shallow part with two sweeps over the forehead.
   part=np.exp(-((a+.042-.073*d)/.067)**2)*ss(1.2,.0,d)
   y-=.0019*part
   z-=.0013*part
  else:
   # Taper the cut over the nape.
   nape=ss(.268,-.066,d)*rear
   x*=1.-.081*nape
   z+=.021*nape
  if cropped:
   # The shorter hair stands away from the forehead in soft waves.
   crown=ss(-.013,.069,low)*ss(.88,.03,d)
   x*=1.+.027*crown
   z+=crown*(.0033+.00133*np.sin(11.*a+1.13)+.0013*np.cos(15.*a+d*1.48))
   y+=.0047*ss(.0,.78,d)+.00241*crown*np.sin(13.*a+1.88)
   # Round the nape into the collar. Leave short uneven tufts at the edge.
   curve=rear*ss(.461,.0,d)
   z+=curve*(.045 if female else .016)
   x*=1.-curve*.148
   z+=curve*.0026*np.sin(21.*a+.755)
  # Tuck the thickest hair under the band at the back of the head.
  comb=ss(-.001,.016,y-eye)*ss(.089,.064,y-eye)*rear
  z+=(.0062 if female else .0033)*comb
  x*=1.-.024*comb
  y+=.0011*np.cos(8.*a-2.*d)*ss(.98,.807,d)
  return np.stack([x,y,z],axis=-1)
 p=shape(a,t)
 # Turn the hairline into the skin. The inset follows the same curve
 # as the outside, making the lower edge visible in a close orbit.
 p=np.concatenate([p[0:1]*[.762,1.,.757]+[.0,.00145,.0],p])
 w=.842+.094*np.cos(21.*a-t*2.88)+.064*np.sin(31.*a-t)
 k=np.concatenate([w[0:1]*.733,w],axis=0)
 cloth(m,p,k,HAIR,HEAD,(a+pi)/tau,np.arange(rows+1)[:,None]/rows,closed=True,lined=False)
 if m.quality==2:
  # Short strands along the turned temple edges, and an asymmetry
  # in the swept crown where light sometimes catches the fibres.
  for sign in (-1,1):
   for j in range(13):
    theta=sign*(1.013+j*.021)
    q=shape(theta+sign*np.linspace(.026,-.013,5),np.linspace(.23,.0,5))
    q[-1,1]-=.0032+.00172*cos(j*4.)
    q[-1,0]*=.975
    m.tube(q,[.0004,.0016,.00154,.00147,.00015],.92,HAIR,HEAD,3)
   if female and not age:
    for j in range(18):
     theta=sign*(.017+j*.055)+.006*sin(j*23.)
     u=np.linspace(.0,1.,5)
     q=shape(theta+sign*(.027-.058*u),np.linspace(.113,.0,5))
     q[-1,1]-=.00167+.00127*cos(j*3.612)
     q[-1,2]-=.00256
     q[-2:,0]*=.991
     m.tube(q,[.0004,.00091,.0011,.00089,.000111],.89,HAIR,HEAD,3)
   if not age:
    for j in range(11):
     theta=sign*(.19+j*.267)
     v=np.linspace(.541,.932+.033*sin(j*3.525),7)
     q=shape(theta+sign*(v-.675)*.236,v)
     q[:,1]+=.00037
     m.tube(q,np.sin(np.linspace(.083,pi-.043,7))*.00192,1.,HAIR,HEAD,4)
 # Garcilaso, Comentarios reales VIII.13, remembered long loose hair
 # often held by no more than a narrow band. Let it fall onto the
 # mantle. The shorter arrangement over a load is an interpretation.
 if gathered:
  # Hair folded into a loop at the nape. The crossover of the ties
  # remains just visible below the outer coil.
  m.ellip([.0,1.502,-.09],[.062,.051,.032],.86,HAIR,HEAD,m.q(1,2,2))
  m.ellip([.0,1.485,-.139],[.058,.048,.055],.91,HAIR,HEAD,m.q(1,2,3))
  if m.quality:
   for i in range(m.q(1,3,8)):
    a=np.linspace(.0,2.*pi,m.q(9,14,31))
    r=.028+i*.00483
    path=np.column_stack([np.sin(a+i*.329)*r,np.cos(a+i*.329)*r*.823,.0*a-.024*np.cos(i*.429)])
    path[:,2]-=.023+.0032*np.cos(3.*a)
    m.tube(path+[.0,1.485,-.134],.0068-.00038*i,.86+.078*cos(i*1.5),HAIR,HEAD,m.q(3,4,6))
   a=np.linspace(0,2*pi,17)
   for q in [-1.,1.]:
    m.tube(np.column_stack([.044*np.cos(a),1.486+.042*np.sin(a),-.121+.008*q*np.sin(a)]),.003,.876,TRIM,HEAD,4)
  return
 if female and not cropped:
  from scipy.interpolate import PchipInterpolator
  # Gather behind the ears, then fan out below the shoulders. Each
  # row gives height, half span, depth and centre, in mm.
  if porter:
   path=[(1561,47,21,-65),(1521,64,31,-82),(1484,59,28,-91),
         (1447,66,24,-109),(1415,69,25,-152),(1391,79,25,-205),
         (1374,95,23,-259),(1358,103,17,-302),(1342,93,10,-336)]
  elif version==3:
   path=[(1563,46,18,-72),(1524,64,34,-85),(1482,67,31,-95),
         (1444,70,27,-106),(1401,73,24,-118),(1345,85,24,-141),
         (1261,89,23,-159),(1172,83,22,-169),(1082,74,19,-164)]
  else:
   path=[(1563,43,20,-71),(1521,66,34,-85),(1487,64,30,-91),
         (1448,61,28,-108),(1401,71,24,-148),(1348,82,25,-182),
         (1265,94,26,-204),(1124,98,24,-211),(970,96,23,-216)]
  contour=PchipInterpolator(np.linspace(.0,1.,len(path)),np.array(path)*.001)
  def curtain(a,t):
   y,rx,rz,z0=contour(t).transpose((2,0,1))
   end=ss(.507,1.,t)
   k=a+.029*np.sin(3.*a+6.*t+.7)+.025*np.cos(7.*a-4.*t-.56)
   ridge=.43*np.sin(11.*k+.31)+.27*np.cos(19.*k+.81)+.192*np.cos(32.*k+1.)
   ripple=.0067*ridge*ss(.095,.307,t)
   taper=1.-ss(.918,1.018,t)*.84
   x=(rx+ripple)*np.sin(a)*(1.-end*.22)
   x+=.0061*np.sin(t*9.+.77)*ss(.15,.587,t)
   z=z0-(rz+ripple)*np.cos(a)*taper
   offset=.0135*np.sin(a*3.+.33)+.051*np.sin(a)**2+.029*ridge
   y=y+end*offset*(.365 if porter else .92)
   return np.stack([x,y,z],axis=-1),ridge
  t=np.linspace(.0,1.,m.q(7,12,21))[:,None]
  a=np.linspace(-pi,pi,m.q(8,18,62)+1)[None,:]
  p,ridge=curtain(a,t)
  # Close the ends inside the crown and turn the hem into a crease.
  p[-1,:,2]=p[-1,:,2].mean()
  w=wf(HEAD,CHEST,ss(.151,.514,t))
  light=.814+.24*ridge-.12*ss(.82,1.,t)
  cloth(m,p,light,FLOWING,w,(a+pi)/tau,t,closed=True)
  if m.quality==2:
   for i,azimuth in enumerate(np.linspace(-1.693,1.69,15)):
    u=np.linspace(.137+.069*sin(i*2.6),.992+.019*cos(i*3.567),17)[:,None]
    a0=azimuth+.038*np.sin(u*5.793+i*1.75)
    strand,_=curtain(a0,u)
    strand=strand[:,0]
    strand[:,2]+=.002
    d=np.linspace(.0,pi,17)
    radius=(.0063+.00211*sin(i*5.7))*np.sin(d)**.67
    radius[[0,-1]]=.00016
    attach=wf(HEAD,CHEST,ss(.151,.514,u[:,0]))
    m.tube(strand,radius,.817+.183*sin(i*3.713),FLOWING,attach,5,False,.724)
 if cropped and female and style=='play':
  # A short tied tail at the nape.
  p=[(1.526,.041,.023,-.075),(1.509,.036,.029,-.087),
     (1.488,.021,.021,-.093),(1.453,.039,.026,-.109),
     (1.423,.041,.021,-.138),(1.402,.021,.012,-.156)]
  m.ring(p[::-1],m.q(6,10,20),.87,HAIR,HEAD)
  if m.quality:
   a=np.linspace(.0,tau,18)
   for i in range(3):
    q=np.stack([.0261*np.sin(a),np.full_like(a,1.49-i*.00324),.025*np.cos(a)-.093],axis=1)
    m.tube(q,.00231,.815,TRIM,HEAD,4)
 if cropped and m.quality==2:
  # Short groups over the brow, thickening slightly above the tip.
  for i in range(53):
   a0=(i-26)*.0407+.013*cos(31.18*i)
   v=np.linspace(.0,1.,6)
   a1=a0+.033*np.sin(v*1.67+.09*i)+.019*np.sin(i*.618+v)
   arc=shape(a1,(.18+.077*cos(i*3.4))*v)
   arc[:,0]*=1.+.009*v
   arc[:,2]+=(.0004-.0021*v)*np.cos(a1)
   arc[:,1]-=.0029*(1.-v)**3*(1.+.475*cos(i*2.36))
   arc[0,2]-=.0014
   m.tube(arc,[.00022,.0011,.00187,.00231,.00232,.00023],.85+.141*sin(i*6.76),HAIR,HEAD,4)
 if style=='play' or cropped and female:return
 # The band wraps around a slanted plane to clear the ears. Use its
 # own edge bindings, rolled underneath rather than a second mesh.
 t=(np.array([.0,.193,.8,1.]) if not m.quality else np.array([.0,.08,.135,.323,.534,.697,.891,.97,1.]))[:,None]
 a=np.linspace(-pi,pi,column+1)[None,:]
 def unit_ring(x,z,y,c=.0):
  return np.stack(np.broadcast_arrays(np.sin(a)*x,y,.002+c+np.cos(a)*z),2)
 if female and age:
  # Folded head cloth. A broader, flatter crown and a slight fold
  # over the back of the hair distinguish it from a narrow band.
  d=t
  c=np.cos(a)
  rim=ss(.42,-1.,c)
  x=np.interp(d,[0.,.135,.535,.697,.891,.97,1.],[.088,.092,.093,.091,.077,.046,.0001])
  z=x*1.242+.0021
  y=eye+np.interp(d,[.0,.697,.891,1.],[.017,.094,.122,.131])
  y=y+.0061*c-.025*rim*(1.-d)**2+.002*np.cos(a*9)*ss(.846,.0,d)
  fold=.0021*np.sin(a*12+.4*d)+.0024*np.cos(a*5.-1.1*d)
  p=unit_ring(x+fold,z+fold+.015*rim*(1.-d),y)
  cloth(m,p,.876+.045*np.cos(a*5.-1.1*d),30,HEAD,(a+pi)/tau,d,closed=True)
  if m.quality:m.tube(p[0],.0036,.814,TRIM,HEAD,5)
  return
 thick=.0162 if version==3 or cropped else .0217 if female else .052 if age else .02 if porter else .029
 y=.0213+.0045*np.cos(a)+.002*np.sin(2*a+.34)+(.0017 if female else .0)
 y=y+thick*t
 rise=np.sqrt(1.-(.88*y/.118)**2)
 rd=.0023*np.cos(t*pi*3.1)*.617-.006*(1.-ss(.0,.08,t)+ss(.953,1.,t))+.00144*np.sin(7.*a+.31)
 p=unit_ring(.0875*rise+rd,.1152*rise+rd+.0031*ss(.0,-1.,np.cos(a)),eye+y)
 p[[0,-1],:,0]*=.922;p[[0,-1],:,2]*=.914
 band=OPTIONAL_BAND if female and not porter else BAND
 edge=OPTIONAL_EDGE if band==OPTIONAL_BAND else TRIM
 cloth(m,p,.907+.043*np.sin(t*15.)-.121*ss(.07,.0,t),band,HEAD,(a+pi)/tau,t,closed=True)
 if m.quality:
  for j in [1,-2]:m.tube(p[j],.00198,.816,edge,HEAD,5)
  if age:
   for i in [3,4,5]:m.tube(p[i],.0021,.78 if i!=4 else .961,TRIM if i!=5 else CAPE,HEAD,5)
