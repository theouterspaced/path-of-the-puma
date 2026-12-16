"""Low outcrops recorded north of the Suchuna basin.
See Sánchez Pari & Pérez Gil (2026), pp. 100–102 and map 04. García did not find evidence
for a second pool or fountain next to the small worked outcrop. Quarrying
greatly altered the area. The relief and individual cuts here are conjectural.
"""
from limestone import *
from architecture import slab
BED=[(-286.81,-1195.1),(-288.11,-1205.27),(-282.37,-1208.2),
     (-282.17,-1216.7),(-278.67,-1216.82),(-275.98,-1213.76),
     (-268.52,-1218.89),(-270.61,-1213.39),(-267.12,-1209.96),
     (-262.07,-1211.26),(-261.57,-1205.51),(-255.55,-1199.87),
     (-260.87,-1197.46),(-265.73,-1194.77),(-268.97,-1194.12),
     (-269.014,-1191.81),(-271.22,-1190.),(-270.331,-1185.436),
     (-273.244,-1184.96),(-276.66,-1190.46),(-280.39,-1192.52),
     (-282.32,-1194.67)]
EDGE=[(-297.78,-1235.42),(-300.37,-1238.5),(-301.94,-1242.61),
      (-297.17,-1250.48),(-289.04,-1252.8),(-287.06,-1246.22),
      (-290.33,-1240.655),(-289.84,-1237.37),(-291.69,-1231.92)]
def karst(W,axis,center):
 k=Ridge(BED,-268.45-1200.61j,187.236,-4.95,6.111,6488,.169)
 local=((k.dx+1j*k.dz)-center)/axis
 t=local.real;j=local.imag
 dome=2.776-.081*k.x-.104*k.z
 dome+=.384*np.sin(k.x*.642+k.z*.119)+.172*np.sin(k.z*1.373)
 dome+=.488*np.cos(.36*k.x-.379*k.z)
 dome-=ss(-6.,10.,k.x)*.274
 k.form(dome,-4.449,.318,.911)
 # The masonry abuts the upslope face. The lowermost irregular spur
 # continues past its end. Leave a walkway beside the store.
 rim=np.minimum(5.02-j,22.85-t)
 k.vol[:]=np.maximum(k.vol,rim+.036*k.y)
 faults(k,[(-7.43-5.12j,.437,.776,.894,.112,10.739),
           (-4.49+4.76j,.917,.699,-.529,.237,8.792),
           (1.091+1.j,-.912,.642,.468,-.321,7.733),
           (-12.57-1.727j,-.793,.569,1.436,-.211,9.55),
           (-12.1-2.2j,.29,.573,1.744,-.082,6.142)])
 k.weather(.309)
 k.block(-9.63,5.39,-3.76,4.195,4.01,3.277,.192,True,yaw=-.319)
 k.block(-8.27,4.349,-.783,3.102,3.419,3.74,.12,True,yaw=-.312)
 k.block(-5.38,4.28,1.314,5.676,3.833,1.067,.132,True,yaw=.689)
 k.block(-5.38,4.486,.163,5.697,3.61,1.106,.133,True,yaw=.689)
 k.block(-2.52,4.041,7.121,4.007,4.641,3.051,.181,True,yaw=.197)
 k.block(-2.39,4.127,9.117,1.488,5.491,1.649,.107,True,yaw=.197)
 k.submit(W,1)
 del k
 k=Ridge(EDGE,-294.62-1242.127j,189.234,-4.29,5.67,854967,.147)
 cap=3.048-.197*k.x-.043*k.z+.426*np.sin(k.z*.819+k.x*.39)+.357*np.cos(1.19*k.x)
 k.form(cap,-3.967,.292,.716)
 faults(k,[(.324+3.87j,.441,.577,.137,-.101,7.711),(-2.446-.71j,-.63,.92,.176,.166,5.41)])
 k.weather(.29)
 k.block(-1.71,4.73,1.517,4.81,4.264,3.836,.205,True,yaw=.542)
 k.block(-1.741,4.22,3.862,2.347,4.978,1.994,.181,True,yaw=.547)
 k.submit(W)
 W.log('Low outcrops above the basin')
