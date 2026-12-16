"""Shared movement for an adult and child facing one another.
These are imagined games, not a reconstruction of specific rules.
+z faces the other person. One player's right appears on the other's
left, so the turns are reflected and the reply comes a little later."""
from actor_mesh import *

# The atlas also holds all bird, llama and alpaca motions. Share the
# samples with the rest of the people, leaving the earlier clips in place.
PAIRS=[('story','answer',9.64,136),('point','wings',9.23,169),('lead','copy',8.16,147)]
EXCHANGES={name for pair in PAIRS for name in pair[:2]}

def window(x,a,b,c,d):
 return ss(a,b,x)*(1.-ss(c,d,x))

def beat(x,c,r):
 return ss(1.,0.,abs(x-c)/r)

def signs(t):
 # Vary the delay. On the first pass the child watches for a while.
 # On the repeat they have learned the gesture and almost anticipate.
 first=window(t,.064,.162,.208,.279)
 second=window(t,.227,.297,.352,.423)
 open_hands=window(t,.368,.436,.49,.583)
 repeat=window(t,.581,.645,.699,.78)
 last=window(t,.645,.729,.797,.863)
 return first,second,open_hands,repeat,last

def posture(label,t):
 a=t*tau
 h,c=sin(a),cos(a)
 child=label in ('answer','wings','copy')
 # The shoulders tilt before the head, then the gaze settles.
 nod=(-.269 if child else .237)+.024*sin(3.*a-.23)
 roll=.017*sin(2.*a+.5)
 turn=.038*sin(2.*a)
 look=.034*sin(4.*a-.73)
 lean=(.021 if child else .062)+.016*sin(3.*a+.424)
 x=.028*sin(a-.48)
 down=.013+.007*c
 if label=='story':
  attend=window(t,.05,.176,.472,.601)
  consider=window(t,.254,.315,.385,.457)
  notice=window(t,.812,.858,.896,.948)
  turn+=.12*attend-.243*consider-.083*notice
  look-=.437*consider
  nod+=-.087*attend+.068*sin(6.*a)*attend+.102*notice
  lean+=.059*attend-.054*consider+.038*notice
  roll+=.053*attend-.041*notice
 elif label=='answer':
  consider=window(t,.309,.369,.447,.512)
  speak=window(t,.525,.61,.791,.885)
  nod+=.132*consider+.086*sin(5.*a-.32)*speak-.063*beat(t,.774,.056)
  look+=.396*consider-.094*speak
  turn+=.154*consider+.091*speak*sin(3.*a)
  lean+=.023*consider+.029*speak
  roll+=.064*beat(t,.21,.104)-.075*speak
  down+=.032*beat(t,.747,.061)+.018*beat(t,.626,.056)
 elif label=='point':
  show=window(t,.067,.175,.413,.577)
  glance=window(t,.039,.126,.292,.394)
  turn+=.293*show
  look+=.541*glance-.075*show
  nod-=.592*glance
  lean-=.118*glance
  nod+=.103*beat(t,.681,.067)+.078*beat(t,.777,.055)
  roll+=.039*show-.053*beat(t,.764,.193)
 elif label=='wings':
  sky=window(t,.152,.254,.379,.492)
  soar=window(t,.332,.448,.746,.843)
  bank=sin(2.3*a-.536)*soar
  turn+=-.282*sky+.191*bank
  look+=-.571*sky+.107*bank
  roll+=.167*bank
  nod+=-.193*sky+.124*soar-.176*beat(t,.786,.099)
  lean+=-.061*sky+.096*soar
  x-=.045*bank
  down+=.071*beat(t,.381,.073)+soar*(.016+.014*sin(5.*a))+.049*beat(t,.808,.069)
 else:
  lag=(.081-.057*ss(.26,.579,t)) if child else 0.
  l,r,o,l2,r2=signs(t-lag)
  hand=(l+l2-r-r2)*(-1. if child else 1.)
  roll+=.062*hand
  turn-=.104*hand
  look+=.152*hand
  lean+=.049*o
  if child:
   nod+=.039*sin(5.*a)+.063*o
   down+=.052*o+.039*beat(t,.866,.067)
  else:
   nod+=.131*beat(t,.891,.078)-.052*(l+r)
 return arr(x,-down,0.),lean,turn,roll,nod,look

def wrist(label,t,side):
 a=t*tau
 h=sin(a)
 c=cos(a)
 # Offsets inside the moving rib cage's frame.
 rest=arr(side*(.259-.021*h),.859+.016*c,.125+.053*side*sin(2.*a))
 pole=arr(.417*side,-.811,-1.)
 turn=-.064
 fingers=.217+.074*h
 if label=='story':
  talk=window(t,.047,.137,.43,.54) if side>0 else window(t,.243,.311,.515,.606)
  mark=beat(t,.167 if side>0 else .384,.072)
  hand=arr(side*(.232+.068*cos(3.*a)),1.113+.048*cos(4.*a)+mark*.141,.378-.039*sin(3.*a))
  turn+=.241*talk
  fingers-=.131*talk
 elif label=='answer':
  talk=window(t,.517,.634,.758,.814) if side>0 else window(t,.601,.707,.829,.905)
  hand=arr(side*(.247+.075*sin(3.*a)),1.273-.076*side*sin(4.*a),.355+.036*cos(5.*a))
  turn+=.152*talk
  fingers-=.114*talk
 elif label=='point':
  if side>0:
   talk=window(t,.093,.202,.366,.531)
   arc=window(t,.16,.274,.331,.496)
   hand=arr(.465-.077*arc,1.494+.058*arc,.345+.069*arc)
   pole=arr(.653,-.95,-.674)
   turn+=.016*talk
  else:
   talk=window(t,.582,.674,.73,.844)
   hand=arr(-.261,1.071+.073*sin(3.*a),.329)
  fingers-=.18*talk
 elif label=='wings':
  talk=window(t,.328,.443,.732,.865)
  beat0=cos(4.*a-.532)
  bend=.114*sin(2.*a+side*.449)
  hand=arr(side*(.657-.019*beat0),1.351+.112*beat0+side*.068,.135+bend)
  pole=arr(.613*side,-.531,-1.)
  fingers-=.184*talk
  turn+=.089*talk*beat0
 else:
  lag=(.081-.057*ss(.26,.579,t)) if label=='copy' else 0.
  l,r,o,l2,r2=signs(t-lag)
  v=side*(1. if label=='lead' else -1.)
  single=l+l2 if v>0 else r+r2
  talk=1.-(1.-o)*(1.-single)
  # The leader draws a short arc. Their partner tries it, then both
  # palms come up together in front of the chest.
  hand=arr(side*(.294+.078*sin(5.*a-5.*tau*lag)),1.277+.062*cos(3.*a)-.128*o,.356+.051*o)
  pole=arr(.721*side,-.47,-1.)
  turn+=.143*talk
  fingers+=.142*talk
 return mix(rest,hand,talk),pole,turn,fingers
