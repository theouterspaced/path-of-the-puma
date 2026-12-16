"""Five small original movements. The modal scale, tuning, melodies and
the orchestration are for this work. No claim is made to reproduce Inka music.
"""
from orchestra import *
import sys
def air_over_stone():
 s=Score(71,112,291.483,3.21)
 # The menu. A rising fifth and answering descent. The long held tone is
 # joined halfway through by a second player and a soft processional beat.
 for t,d0,d1,n in [(0,-10,-7,16),(15.5,-12,-7,15),(31,-10,-8,17),
                    (47,-12,-5,16),(63,-10,-7,16),(79,-13,-10,15),(93,-10,-7,16)]:
  s.chord(t,d0,n,.142,-.13);s.chord(t+1,d1,n-.31,.078,.33)
  s.chord(t+5,d1+5,n-5,.039,-.49)
 for t in [1,6,11,16.3,23,31,95,104]:s.pulse(t,.266)
 s.phrase(1.65,'0/2.65 3/1.15 5/3.11 4/.6 3/1.4 2/.6 1/1 0/3.31',amp=.331)
 s.phrase(9.5,'-5/2 -3/1 -2/2.5 -4/2.2',voice='bass',pan=.477,amp=.151)
 s.phrase(17,'3/1.32 4/.616 5/2 _/.5 5/.47 7/2.58 6/1.346 5/.671 3/1.34 2/.618 1/2.5',amp=.347)
 s.phrase(23,'0/.6 3/.6 4/.6 3/1.6',voice='pan',pan=.34,amp=.118)
 for n in range(8,23):
  t=n*4.
  s.pulse(t,.391 if n%2==0 else .291)
  if n>=10:
   s.pulse(t+1.48,.16,True)
   s.pulse(t+2.5,.204 if n%2 else .087)
   if n%3==2:s.pulse(t+3.25,.118,True)
  if 12<=n<=20:
   for off in range(4):
    s.shaker(t+.51+off,.072 if off%2 else .044)
    if off%2:s.knock(t+off,.094)
 s.phrase(33,'0/2 -2/1 0/1 1/.5 2/.5 3/2.25 _/.74 2 1 0/.5 -2/1.5 _/.5 -1/.5 0/2','pair',amp=.253)
 s.phrase(47.5,'5/.5 6 5/.5 3/1.5 2/.5 1/.5 0/1.5 _/.5 -2 0/2.5 3/2 4/.65 3/1.35','pair',amp=.236)
 s.phrase(51.03,'0/3.5 _ 1 0/.5 -2/2.5 -4/1.5 -5/2','bass',pan=-.2,amp=.111)
 s.phrase(62.63,'7/.49 8/2.87 7/.64 6/1.4 5/1.3 _/.7 5 7/.51 6/.5 5 3/2 4 3/2.7',amp=.367,pan=.138)
 s.phrase(65,'0 1 2 3 4/2 _/2 0/.56 2/.441 3/1.51 1/.5 0/1.7','pair',pan=-.28,amp=.167)
 s.phrase(79,'2/.71 3/.47 5/1.65 _/.5 4 3/.63 2 1/1.5 3/.5 0/2.65',amp=.34)
 s.phrase(86.5,'0/.71 -2/.73 -5/3.1','bass',pan=.35,amp=.163)
 s.phrase(95,'0/2.51 3/1.5 5/3 4/.66 3/1.34 1 0/4.5','reed',amp=.28)
 s.phrase(100,'0/1 -2/1.5 -5/4.6','bass',pan=.459,amp=.102)
 s.mix('light')
def roads():
 s=Score(91.713,164,259.55,2.66,1.08)
 # A cycle of three pairs crossing two groups of three.
 for j in range(13):
  offset=12*j
  low=[-10,-10,-12,-11,-13,-12,-10,-11,-13,-11,-10,-12,-10][j]
  s.chord(offset,low,11.8,.108,.17)
  s.chord(offset,low+3,10.8,.05,-.491)
  accent=.94 if 2<=j<10 else .713
  for o,pitch in enumerate([0.,3.,6.,9.]):
   t=offset+pitch
   if j in [0,5,9] and o==2:continue
   s.pulse(t,[.361,.15,.283,.122][o]*accent)
   if j>0 and j<12:
    s.shaker(t,.126*accent)
    s.shaker(t+1,.082*accent)
    s.shaker(t+2,.046*accent)
   if j>2 and j<10:
    s.knock(t+.99,.161,1.047)
    if o%2==0:s.pulse(t+1.5,.141,True)
    s.pulse(t+2.48,.122 if o%2==0 else .15,True)
   if j%3==0 and o==3:s.knock(t+2,.137,.871)
 s.phrase(1.,'0 1 2 3/2 4 3 2 0/1.8 _/.87 0/.5 1/.5 3/2 2 3 1/1 0/3','pair',amp=.235)
 s.phrase(17.,'-5 -4 -2 -5/2 -7 -5/2.5','bass',pan=.248,amp=.124)
 s.phrase(24.,'5/1.58 7/.57 6/.93 5/2.21 3/.618 2 3 5 2/2.5 _/.5 3 4 5 7/1.5 6/.46 5/1.5 1/.5 2 3 1/2.31',amp=.314)
 s.phrase(26,'0/3 2/1 1 0 -2 0 3/2 1/2 0/1 -2 2 1/1.5 -2/.5 0/2','pan',pan=.487,amp=.135)
 s.phrase(48.,'0 0/.5 2/.5 3/1 5/2 3 2 1 3 2/.5 1/.5 0/2 _ 0 2 3/1.47 4/.53 5/2 4 5 3/2','pair',amp=.265)
 s.phrase(58.,'0/3 -2/1 -3/2 -2/2 _/2 0/2 -5/2.5','bass',pan=-.39,amp=.14)
 s.phrase(71.83,'7/3 _/.57 5/.441 6/1.5 5/.5 3/.5 2/.5 3 5/2.35 _ 8/1.58 7/.536 5/2 4 3/.5 2/.5 3 2/2 0/2.4',amp=.34,pan=-.134)
 s.phrase(74.,'3 2 0 3 2 0 3 4 5 1/2.5 _/.5 3 2 0 -2/2 0 1 0/2.75','pair',amp=.138)
 s.phrase(95.72,'0/2 2/.5 3/.5 5 3 2 0 5 7 4/2 3/1 1 2 3/2 _ 0/.5 2/.5 3/2 1 0/2','pair',amp=.257)
 s.phrase(112.,'-2/3 -4/2 -5/2 _/3 -2/2 0/3 -2/2','bass',amp=.179)
 s.phrase(119.58,'5 7 8/3 7 6 5 3/2.5 _ 2/.65 1/.49 0/2.41 1 2/.5 3/.5 5/3 _ 1 3 2 0/2 -2 -1 0/3.81',amp=.32)
 s.phrase(144.,'0 1 2 3/2 4 3 2 0/3.71','pan',pan=.374,amp=.139)
 s.chord(153.,-10,8.1,.15)
 s.pulse(154.,.418)
 s.mix('roads')
def stone_and_sky():
 s=Score(59.1,104,220.75,4.47,.913)
 # Flute and a lower answer in the hills. A long horizon of breath and
 # small, irregular stones against the low drum.
 s.pitches=[0,2,5,7,9]
 for n,base in enumerate([-8,-10,-11,-10,-12,-10]):
  t=16*n
  s.chord(t,base,16.47,.172,-.421)
  s.chord(t+1.,base+3,13.71,.133,.42)
  s.chord(t+4.,base+5,10.79,.074,-.118)
  s.pulse(t+1,.257)
  s.pulse(t+1.73,.114)
  if n>=1:
   s.pulse(t+5,.181,True)
   s.pulse(t+8.51,.326)
   s.pulse(t+10.47,.174)
   s.pulse(t+12.13,.158,True)
  if n in (2,4):
   for j in range(6):
    s.knock(t+j*2+.6,.091 if j%2==0 else .073)
    s.knock(t+j*2+1.23,.049,.94)
    if j%3!=1:s.shaker(t+j*2+1.92,.049)
 s.phrase(3.,'3/3 4/1.5 5/2.5 _ 3/1.5 2/.65 0/4.1','bass',amp=.191,pan=.18)
 s.phrase(8.,'5/2.5 7/.5 8/3.5 _ 7/1 5 4/1.5 3/4.1','reed',amp=.294,pan=-.326)
 s.phrase(21.,'3/2.5 0/1.5 -2/2.74 0/1.36 1/2.5 0/2.5','pan',amp=.184,pan=.39)
 s.phrase(28.31,'0/3.1 2 3/1.5 5/1.5 4 3/.5 4/2.1 _/1.95 6 5/1.51 4/.5 3/2 2/.5 1/1.58 0/2.6','reed',amp=.258)
 s.phrase(34.67,'-2/3 _ 0/4 _/2 0/2 -1/2 -2/2.46','bass',amp=.141,pan=.54)
 s.phrase(48.58,'3/2.4 2 1/.66 0/2.79 _/2.74 0/1.5 1/.5 3/2.73 1 0/2.8','pan',amp=.224,pan=-.192)
 s.phrase(54.27,'5/2 8/3.11 7/1.51 6/.5 5/3.58 _/1.42 3/1.78 5/1.53 6 8/2.4 _/.5 6 7/.5 5/3.4','reed',amp=.329,pan=.064)
 s.phrase(66.,'3/.5 1/1.5 0 _ 3 4 5/2 3 2 0/2','pair',amp=.137)
 s.phrase(79.,'3/1.5 4/.5 5/2.14 _/1.7 3/2.51 2/.84 0/3.51','bass',amp=.216)
 s.phrase(83.,'7/2.5 5/1.5 4/2.3 3/.7 5/1.4 2/1.6 3/3.81','vessel',amp=.147,pan=.425)
 s.pulse(91,.33)
 s.chord(92,-10,10,.133)
 s.chord(92.75,-7,8.3,.091)
 s.mix('highland')
def river_stones():
 s=Score(83.4,137,310.45,3.28,.95)
 # A seven-beat trickle against a four-beat gait.
 for k in range(16):
  t=k*8.
  base=[-10,-12,-12,-11,-10,-9,-12,-10][k%8]
  s.chord(t,base,9.43,.128)
  s.chord(t,base+3,9.07,.063,.281)
  if 2<=k<=14:
   s.pulse(t,.271)
   s.pulse(t+3.51,.113,True)
   s.pulse(t+4,.152)
   if k%3:
    s.pulse(t+5.5,.127)
    s.pulse(t+6.91,.164,True)
   if 5<=k<12:
    for j in [0,1.5,3.,4.,5.,5.5,7.]:
     s.shaker(t+j,rand(.047,.106))
 for k in range(17):
  for b,p in [(0,1.),(3.5,1.28),(5.,1.041),(6.,.91)]:
   if k%5==0 and b>3:continue
   s.knock(k*7.+b+2.,rand(.052,.108),p)
 s.phrase(1.2,'5/.65 3/.71 2/.59 3/1.57 0/2.5 _/1.69 1 2 3/2 1 0/2.27','vessel',amp=.193,pan=.19)
 s.phrase(8.72,'-2/1.5 -3/.5 -5 -3 -2/2 -4/1.5 -5/2.33','pan',amp=.147,pan=-.39)
 s.phrase(16.5,'0/.5 1 3 5/2.5 _ 7/.5 6 5 3/.5 1/.5 2/1.5 0/2.65 _/1.5 0 1/.5 2/.5 3/.5 2/.5 3 0/2','pair',amp=.244)
 s.phrase(31.,'5/2 3 4/.6 5/1.4 _/.5 5/.5 3 2/.5 3/.5 0/2.5 -2/1.2 0/2.5',amp=.29)
 s.phrase(39.8,'0 1/.5 2/.5 3/2 _ 0 -1 -2/2.66 -5/3.6','bass',amp=.134,pan=.291)
 s.phrase(47.82,'1 3/.5 5/.5 7/2 6/2 5 3/1.54 2/.5 0/2 _ 2/.5 3/.5 5 7/.5 5/.5 3/2 1/1.5 0/2.54','pair',amp=.238)
 s.phrase(57.51,'5/2 7 6/1.5 5/.5 3 2 3/3 _/1.5 0/2.45','vessel',amp=.144)
 s.phrase(68.5,'5 3 5 7/3.54 8 7/1.43 5/1.55 6 5 3/2.41 _/2 1 3/.5 2/.5 0/2.53',amp=.312,pan=-.169)
 s.phrase(73.54,'3 1 2 0/2 1 2 3/2 -2 0/3.4','pan',amp=.133,pan=.43)
 s.phrase(85.83,'0/1.52 3 5/1.5 _ 4 5 3/1.3 1/.67 0/2.54 3 1/.5 0/.5 -2 0/3.1','pair',amp=.248)
 s.phrase(98.61,'7 6/.5 5/.5 3/1.53 2/.5 3/2.37 _ 0 1/.5 2/.5 5 3 4/.5 3/.5 1/2.56 0/3.44',amp=.288)
 s.phrase(109.8,'-3 -4 -5/3 _/1.5 -2/1.5 0/3.1','bass',amp=.113,pan=.57)
 s.phrase(119.2,'5/.65 3/.71 2/.59 3/1.57 0/3.3 _/1.69 1 0/3.53','vessel',amp=.16,pan=.19)
 s.chord(124.,-10,10.3,.118)
 s.mix('watercourse')
def dark_river():
 s=Score(55.69,100,245.61,4.294,.915)
 # Night sounds. A spacious response, with no pulse to obscure the insects.
 for t,base,length in [(0,-10,17),(11,-12,16),(23,-10,12),(32,-13,18),(47,-12,14),(56,-10,15),(69,-11,13),(80,-10,16)]:
  s.chord(t,base,length,.162,-.279)
  s.chord(t+1.523,base+3,length-2.,.102,.142)
  s.chord(t+2.341,base+5,length-1.,.059,.62)
 s.phrase(3.16,'-5/3.41 -2/2.63 -1/1.56 -2/1.5 -5/3.7','bass',amp=.149,pan=-.26)
 s.phrase(9.33,'5/2.842 4/1.5 3/3.651 _/1.678 2 1/2.13 0/3.385','vessel',amp=.15,pan=.391)
 s.phrase(18.27,'-2/2.603 0/3.817 _/2.4 -3/2.35 -2/3.21','pan',amp=.176)
 s.phrase(28.86,'0/1.713 1/1.9 3/4.4 _/2.41 4/1.75 5 3/1.16 2/3.77','reed',amp=.215,pan=-.31)
 s.phrase(36.1,'-5/2.37 -4/1.85 -2/3.96 _/2 -5/3.71','bass',amp=.141,pan=.452)
 s.phrase(47.5,'3/3.165 4/1.35 2/1.63 3/3.17 _/2.42 5/2 7/1.773 6/1.2 5/3.32','vessel',amp=.143)
 s.phrase(54.4,'-2/2.19 0/2.53 _/1.64 1/2.56 0/2.42 -2/4.24','pan',amp=.167,pan=.29)
 s.phrase(67.2,'0/2.48 3/1.67 5/3.71 _/2.319 4/1.57 3/1.714 2/.74 1/1.41 0/4.15','reed',amp=.236)
 s.phrase(73.67,'-5/3.1 -2/3.2 -3 -5/4.42','bass',amp=.117,pan=-.41)
 s.phrase(84.89,'3/2.512 2/2.1 1/1.16 0/4.161','vessel',amp=.126,pan=.291)
 s.mix('milkyway')
if __name__=='__main__':
 jobs=[air_over_stone,roads,stone_and_sky,river_stones,dark_river]
 for i,func in enumerate(jobs):
  if len(sys.argv)<2 or func.__name__ in sys.argv[1:]:
   start(2564+i);func()
