"""Curated metric plan for Qosqo. X east, Z south. Modern orientation from
© OpenStreetMap contributors. The proposed 15th-century fabric is interpretive."""
from math import *
from shapely.geometry import Polygon, LineString, Point
import numpy as np
# Site elevations approximate the undisturbed ground, not the height of current roofs.
# Each river station is (east, south, bank height, width). The upper ravines are natural.
SAPHI=[(-1450,-1370,110.74,4.6),(-1300,-1205,93.54,4.7),(-1158,-1084,71.12,4.3),(-1040,-1007,48.36,4.4),(-975,-929,46.65,4.6),(-908,-824,41.96,4.6),(-834,-746,38,5.2),(-720,-647,32,5.3),(-647,-569,28,5.6),(-535,-448,22,5.7),(-393,-309,15.5,5.7),(-305,-207,10.8,5.8),(-209,-106,6.2,5.9),(-104,22,1.54,6.1),(-65,78,.76,6.21),(-35,121,.14,6.3),(-13,154,-.49,6.42),(25,199,-2.2,6.6),(154,348,-13.48,6.65),(248,460,-18.99,6.7),(355,592,-24.81,6.8),(478,747,-30.58,7.0),(573,862,-39.28,7.3),(684,984,-47.15,7.4)]
TULLU=[(106,-1490,211.38,3.2),(100.29,-1355,184.29,3.25),(95,-1230,161.42,3.3),(57.97,-1163,160.87,3.4),(18.74,-1092,158.73,3.51),(-10,-1040,154.71,3.6),(-117,-882,145,3.7),(-106,-788,134,3.5),(-65,-690,113,3.6),(-25,-607,87,3.4),(39,-555,64,3.8),(95,-445,44,4.0),(170,-324,28.0,4.5),(221,-240,17.8,4.7),(285,-146,9.3,4.6),(336,-66,3.25,4.6),(399,35,-2.6,4.8),(474,153,-8.3,4.7),(535.12,330,-15.4,4.12),(545.,382,-17.562,4.18),(562,419,-19.1,5.2),(589,533,-23,5.2),(613,660,-27,5.45),(649,817,-34.91,5.8),(684,984,-47.15,6.4)]
HUATANAY=[(684,984,-47.15,10),(760,1090,-52.65,10),(859,1144,-54.44,11),(998,1195,-55.06,11.6),(1224,1306,-59.11,12.3),(1560,1500,-68.47,12)]
# Western drainage. Chunchulmayo marks the southern side of the cultivated
# reserve. Ayahuayco is a smaller seasonal course running in from the north.
# Locations are fitted to the valley form and survey accounts. Depths, width,
# flow, masonry faces and bends between recorded traces are interpretive.
CHUNCHUL=[(-1482,608,35.4,3.3),(-1281,625,30.4,3.46),(-1105,637,20.916,3.66),
 (-961,655,15.78,3.85),(-894,674,14.28,4.25),(-822,694,10.42,4.25),
 (-718,720,5.1,4.27),(-555,761,-2.6,4.31),(-421,797,-7.81,4.36),
 (-288,834,-13.61,4.41),(-142,874,-18.2,4.54),(-21,905,-21.9,4.63),
 (125,945,-29.11,4.68),(258,982,-32.27,4.8),(405,1028,-41.17,4.84),
 (538,1067,-43.1,4.9),(658,1112,-47.72,4.96),(762,1175,-52.97,4.98),
 (854,1216,-54.81,5.14),(1011,1298,-58.34,5.3),(1388,1500,-62.4,5.52)]
AYAHUAYCO=[(-1396,-968,163.91,1.57),(-1349.35,-850,155.18,1.63),(-1311,-753,140.73,1.71),(-1218,-619,133.16,1.87),
 (-1131,-482,103.24,2.16),(-1037,-343,87.67,2.13),(-981,-193,69.8,2.3),
 (-955,-80,55.3,2.42),(-947,6,46.9,2.51),(-915,121,40.36,2.56),
 (-898,232,35.63,2.63),(-902,335,31.84,2.69),(-913,422,28.49,2.71),
 (-918,526,23.1,2.86),(-937,598,19.4,2.99),(-961,655,15.78,3.12)]
# A narrow course east of Tullumayu. The ravine descends from behind the
# Q'enqo outcrops through the Mesa Redonda and Retiro area.
QENQOMAYO=[(1134,-1420,256.11,1.53),(1111.29,-1312,238.83,1.58),(1100.36,-1260,234.31,1.61),(1089,-1206,232.41,1.64),(1063.7,-1148,229.67,1.71),(1046.25,-1108,228.85,1.76),(1024,-1057,224.11,1.82),
 (1038,-956,207.42,1.95),(1054,-838,177.43,2.05),(1025,-755,163.78,2.22),
 (981,-669,146.33,2.34),(897,-566,127.37,2.64),(908,-497,111.62,2.65),
 (949,-416,79.56,2.75),(954,-333,48.29,2.83),(966,-262,27.19,2.91),
 (1018,-117,9.73,2.98),(1036,21,-5.48,3.1),(1048,91,-10.64,3.16),
 (1066,219,-19.78,3.23),(1082,321,-26.28,3.34),(1104,457,-31.41,3.38),
 (1124,618,-33.56,3.44),(1140,767,-36.93,3.48),(1167,933,-44.12,3.53),
 (1186,1062,-49.617,3.57),(1209,1207,-54.79,3.62),(1224,1306,-59.11,3.78)]
RIVERS=[SAPHI,TULLU,HUATANAY,CHUNCHUL,AYAHUAYCO,QENQOMAYO]
# Setbacks for houses and for standing activity respectively.
RIVER_RESERVE=[8.4,7.,10.4,6.53,5.75,6.11]
RIVER_ACTIVITY=[5.5,4.6,7.9,4.71,3.64,4.22]
# (z station, deck width, treatment) aligned to the ancient route intersections.
# stone slabs where the water crosses the plaza, capped stone with timber elsewhere
BRIDGES=[
 [(-1000,4,1),(-852,6.33,1),(-721,4.5,1),(-515,5.02,1),(-308,5.6,1),(-137,6,1),(-83.5,6.6,0),(27,12,0),(66,8,0),(122,11.1,0),(154,10.8,0),(249,5,1),(337,6.,0),(404,5,1),(446.39118,5.5,0),(631,6,1),(755,5.5,1),(958,6.25,1)],
 [(-1200,4.1,1),(-1022,4.3,1),(-732,4.5,1),(-454,5.1,1),(-376,4.8,1),(-300,5.1,1),(-175,4.8,1),(-116,4.4,1),(-66,6.6,0),(58,5.5,0),(154,5.2,1),(344,7.12,0),(535,5,1),(660,5.6,1),(872,5,1),(952,5.4,1)],
 [(1027,6,1),(1136,6,1)],[],[],[]]
HAWKAY=[(-102,22),(-10,-64),(87,83),(-15,145)]
KUSI=[(-101,17),(-12,142),(-119,207),(-207,55)]
PLAZA=[(-207,55),(-105,17),(-10,-64),(87,83),(-119,207)]
INTI=[(280,412),(361,374),(414,369),(393,401),(308,437)]
# Zecenarro 2017 pp.157–159 fig. 20 places the greater open space
# on the left bank. Its extent toward Amauta and along Arcopunco,
# the valley road, is hypothetical. The precise 1450 edge is unknown.
RIMAQ=[(535,331),(575,321),(609,331),(641,459),(581,479),(557,413),(541,374)]
LIMAQ_SMALL=[(450,370),(472,349),(501,333),(519,345),(479,369),(453,378)]
ABRA_RESERVE=[(454,333),(550,306),(598,376),(485,411)]
QORI=[(305,424),(376,390),(413,472),(376,496),(340,486),(320,464),(303,444)]
HILL=[(-529,-930),(-454,-965),(-246,-931),(-175,-903),(-165,-866),(-326,-868),(-501,-894)]
# Streets link the principal sites at plausible pre-Hispanic widths. No imported modern road graph.
# type 0 trail, 1 packed earth, 2 paved, 3 fine paved + drain
# Orthogonal reference used in the lower city. Correct for the angle
# of Loreto relative to San Agustín and the taper at Pampa del Castillo.
# Measurements checked against the Maruri intersection, the bend of
# the monumental corner and Beltrán-Caballero (2013), pp. 114–160.
# Axis parallel to the stone front now behind the Portal de Panes.
# x increases toward Harinas and z rises toward Teqsiqocha.
PANES=-87+14j
NORTH_U=(53.-54j)/abs(53.-54j)
def north_at(x,z):return PANES+NORTH_U*complex(x,-z)
def north_xy(x,z):
 p=north_at(x,z)
 return round(p.real,4),round(p.imag,4)
PROCURA=north_xy(86.93,129.276)
TEQSI=north_at(62.82,102.92)
TEQSI_RADIUS=7.647
MAIN_ORIGIN=202+294j
MAIN_U=(160-84j)/abs(160-84j)
def city_at(x,z):return MAIN_ORIGIN+complex(x,z)*MAIN_U
def site(x,z):
 p=city_at(x,z)
 return (round(p.real,3),round(p.imag,3))
ROADS=[]
# Qolqanpata. Two crossing axes on the slope of San Cristóbal.
# Scale and extents after Beltrán-Caballero (2013), fig. 3.54. Georeferenced
# to the present block edge, the church footprint and adjacent street traces.
# This is a compromise between three slightly different alignments.
Q_START=-176.2-326.7j
Q_AXIS=(107-44j)/abs(107-44j)
Q_AXIS_GATE=55.
Q_STAGES=[(0.,3.51),(4.59,3.434),(24.,3.32),(51.,3.46),(68.,3.39),(98.,4.02),(110.,3.58),(123.,3.31)]
Q_GROUND=60.34
def q_at(s,t):
 return Q_START+Q_AXIS*(s-1j*t)
def qxy(s,t):
 p=q_at(s,t)
 return round(p.real,4),round(p.imag,4)
# A continuous hillside lane running behind the eastern compounds.
# Ladrillos, Siete Culebras, Hatunrumiyoq, Santa Mónica, Cabra Kancha
# and Siete Borreguitos are the approximate historic transverse axes.
# Below this street the shape and use of each plot are conjectures.
E_HER=[(18,-422),(110,-256),(180,-126),(238,-14),(278,59),(310,114),(362,210),(449,375)]
E_LANE=[(62.211,-441.253),(158.769,-286.381),(240.338,-162.203),(308,-51),
        site(257.8,-174.),site(259.6,-109.),(436.919,173.305),site(258.,51.),site(249.,104.),site(235.,162.)]
E_BANK=[(80,-449),(171,-294),(255,-171),(325,-60),site(279.61,-172.86),
        (403.6085,64.3624),(460,162),site(283.,62.),site(277.3,111.),(522,323)]
# Approximate bank and upper walking elevations for the eastern terraces.
# Reconcile the radar surface with the open river and stair access.
E_LEV=[49.14,27.69,14.62,6.18,2.87,.11,-4.13,-5.86,-7.29,-12.63]
E_BASE=[45.69,25.43,12.27,3.78,-.14,-2.96,-7.35,-9.64,-11.28,-14.35]
E_DIST=np.cumsum([0.]+[abs(complex(*a)-complex(*b)) for a,b in zip(E_LANE,E_LANE[1:])])

def road(name,w,s,*pts):
 ROADS.append((name,w,s,list(pts)))
# West-facing terrace under the present cathedral forecourt. The older
# edge is set back towards the axis of Ataúd, where that line meets the
# pre-Hispanic corner on Triunfo. Zecenarro (2017), pp. 147–150.
KIS_ORIGIN=18-1j
KIS_U=(65+79j)/abs(65+79j)
def kis_at(s,d):return KIS_ORIGIN+KIS_U*complex(s,-d)
KIS_HILL=site(102.114,-380.14)
KIS_END=site(102.114,-257.019)
KIS_FRINGE=[(73,84),site(14.8,-252.51),site(38.581,-258.922),site(83.,-257.817),KIS_END,site(130.584,-255.906),site(145.2,-255.36),(238,-14)]
SUNTUR=city_at(71.412,-278.127)
SUNTUR_FACE=-MAIN_U
# The slope to T’oqokachi. Continue above the bridge along Cuesta
# de San Blas, then bend east along Suyt’u Qhatu. Torres Huamán 2023,
# pp. 22–24. The footpaths on either side of the ascent are conjectural.
SB_ORIGIN=483.-151.j
SB_AXIS=complex(29.,-24.)/hypot(29.,24.)
def tococachi(x,z):
 p=SB_ORIGIN+SB_AXIS*complex(x,z)
 return p.real,p.imag
road('Antisuyu',4.3,3,(50,94),*KIS_FRINGE,(308,-51),(336,-66),(433,-141),(477,-172),(494.3,-181.5),(540,-193.4),(645.3,-223.3),(689,-261),(780,-364),(876,-469),(992,-599),(1071,-744),(1234,-849),(1420,-975))
road('Kuntisuyu',5.6,2,(50,94),(18,127),(-13,154),(-110,224),(-218,289),(-319,354),(-472,452),(-595,526),(-795,654),(-822,694),(-860,833),(-951,1052),(-1185,1279),(-1304,1410))
road('Chinchaysuyu',4.78,2,(-78,25),(-87,14),(-171,-79),(-198,-108),(-289,-207),(-380,-308),(-472,-430),(-570,-526),(-686,-629),(-904,-836),(-910,-848),(-919,-856),(-933,-848),(-949,-848),(-1038,-916),(-1145,-995),(-1260,-1108),(-1410,-1210))
# Align to the approach between the two plazas and across the channel
# just upstream of the excavated corner in Beltrán-Caballero (fig. 3.24).
# Rotation and scale anchored on the surviving junctions at either end of
# Calle Abracitos. The site plan and modern surveys disagree by metres.
road('Collasuyu',3.86,3,(73,86),(82,98),(202,294),site(26,151),(297.9,419.5),(327,405),(365,388),(397,393),(449,375),(519.05,349.29),(526.12,346.215),(551.48,341.397),(558.3,344.7),(565.53,351.12),(581.62,377.89),(599.7,385.1),(630.5,389.9),(727.4,407),(783,411),(971,488),(1136,535),(1340,625))
road('Kusikancha west',3.16,3,site(42,0),site(42,151))
road('Kusikancha',3.22,3,site(87,0),site(87,151))
road('Kusikancha north',3.37,3,site(8.56,49.71),site(180,49.71))
road('Palace lane',3.38,2,E_HER[5],E_LANE[5],E_BANK[5],(413.619,58.),(422.067,52.631),(441,43),(561,9),(728,57))
road('Eastern alley',3.23,2,*E_LANE)
road('End of Pampa',3.12,2,E_HER[7],E_LANE[9],E_BANK[9])
road('Maruri',3.82,3,(144.47651,337),(155.96,328.415),(202,294),(319,233),(362,210),E_LANE[6],E_BANK[6],(481,151),(592,90),(711,63))
# The south triangle loses width between the two channelled streams.
# The first crossing, at the temple, is oblique. The later lanes are
# almost perpendicular to Awacpinta. Each transverse passage is public.
SUN_ORIGIN=302+430j
SUN_U=(67-31j)/abs(67-31j)
def sun_at(x,z):return SUN_ORIGIN+SUN_U*complex(x,z)
def sp(x,z):
 p=sun_at(x,z)
 return (round(p.real,3),round(p.imag,3))
SUN_ROWS=[17.,60.,105.,150.,198.,246.,295.,341.]
# distance along the solar axis, the lane behind it and the eastern limit
# of service plots which steps back to leave space for the river path.
AWAX=[96.91,96.80,97.,97.25,96.96,96.,95.54,95.12]
SVCX=[155.5,154.6,154.,153.36,152.,149.,147.,144.]
BANKX=[227.,229.,220.,209.,201.,190.,180.,169.]
road('Awacpinta',3.26,3,sp(97.17,4.),*[sp(x,z) for x,z in zip(AWAX,SUN_ROWS)],(546,741),(614,842),(648,907))
road('Solar service',2.94,2,(449,375),*[sp(x,z) for x,z in zip(SVCX,SUN_ROWS)])
for j,label in [(1,'First descent'),(2,'Second descent'),(3,'Intikhawarina'),(5,'Lower descent'),(6,'Pantipata')]:
 z=SUN_ROWS[j]
 a=[sp(8.35 if j==5 else 20.24,z),sp(30.,z)] if j>=5 else []
 road(label,3.16,3,*a,sp(AWAX[j],z),sp(SVCX[j],z),sp(BANKX[j],z))
road('Pumaqchupan',3.56,2,(519.05,349.29),*[sp(x,z) for x,z in zip(BANKX[1:],SUN_ROWS[1:])],(639,869),(666,948))
road('East ford',3.47,2,sp(22.23,216),sp(27.24,198),sp(AWAX[4],198),sp(SVCX[4],198),sp(BANKX[4],198),(577.9,536.9),(584,536),(589.38,535),(596,533.8),(735,539),(843,588),(1044,621))
road('Tail fields',4.2,1,(332,821),(425,790),(484,756),sp(AWAX[7],341),sp(SVCX[7],341),sp(BANKX[7],341),(613,660),(795,669),(951,732),(1064,835),(1277,955))
road('Lower track',4.5,1,(436,1032),(565,1010),(661,959),(669,954),(677,952),(686,950),(699,943),(707,875),(803,793),(1207,804))
road('Bend above Ruinas',3.36,2,E_HER[4],E_LANE[4])
road('Kiswar north',3.43,2,(-10,-64),(18,-1),(35,-15),(61,-63),KIS_HILL,(180,-126),E_LANE[2],E_BANK[2],(268,-175),(358,-232),(487,-351),(601,-403))
road('Ataud',3.58,3,(61,-63),(-9,-193),(-41,-275),(-62,-353),qxy(121.,-7.6),(-37,-382),(-22,-424),(-40,-555))
road('Kuntur',3.8,2,(-9,-193),(-78,-169),PROCURA,(-148,-126),(-170,-103),(-206,-70),(-283,-19),(-435,-19),(-562,76))
road('Saqsay road',3.99,2,(-6,-55),(-10,-64),(-87,-150),(-188,-238),(-241,-309),qxy(-10,-7.6),qxy(-10,64),qxy(-10,144))
road('Qolqanpata rise',3.9,2,(-78,-169),(-117,-238),(-132,-289),qxy(40.,-29.),qxy(55.,-7.6))
road('High cross',3.85,2,qxy(-10,-7.6),qxy(55.,-7.6),qxy(121.,-7.6),(-37,-382),(23,-411))
# Two ascents after Mar & Beltrán-Caballero, 2014, fig. 1 & p. 15.
# Horizontal turns and the intervening levels on the slope are modelled.
HILL_ROUTE=[qxy(-10,144),(-287,-509),(-356,-553),(-411,-593),(-447,-636),(-487,-686),(-510,-719),(-534,-763),(-553,-804),(-565,-889)]
road('High traverse',3.68,2,*HILL_ROUTE)
road('Hill gardens',3.46,1,qxy(-10,144),(-135,-506),(-40,-555))
road('East garden',3.8,1,qxy(121.,-7.6),qxy(121.,54),qxy(121.,126),(-58,-503),(-40,-555))
# The colonial cut through these compounds (Purgatorio) is removed.
# Hypothetical passages follow Beltrán-Caballero, figs. 3.40 and 3.49.
# The cross-lane above Huaynapata remains a separate section.
road('Upper spur',3.5,2,(53,-227),(29,-310))
HIGH_X=[40.446,86.172,130.584,175.133]
HIGH_Z=[-529.86,-475.668,-426.534,-381.086,-341.682,-297.357,-256.22]
for j in [1,2]:
 x=HIGH_X[j]
 y=HIGH_Z[-1] if j==2 else -380.484
 road('Ataud court '+str(j),2.928,2,site(x,-529.824),site(x,y))
 z=HIGH_Z[j]
 road('Huaynapata court '+str(j),3.135,3,site(40.446,z),site(175.133,z))
 z=HIGH_Z[j+3]
 road('Palacio court '+str(j),2.927,2,site(102.114,z),site(175.133,z))
road('Qolqa lane',3.84,2,(-117,-238),(-41,-275),(29,-310),(73.18,-321.6))
road('Upper Tullumayu crossing',3.21,1,(126.3,-370.13),(159,-386),(213,-413))
road('Ridge lane',4.1,2,(-132,-289),(-65,-313),(-41,-327),(43.58,-374.4))
road('Puma east',3.91,2,(-9,-193),(53,-227),(110,-256),E_LANE[1],E_BANK[1],(185,-300),(262,-361),(326,-379))
road('Pumakurku',3.82,3,(238,-14),(193,-100),(180,-126),(168,-148),(110,-256),(23,-411),(18,-422),(-10,-477),(-40,-555))
road('Tullumayu',3.9,2,*E_BANK,(526.12,346.215))
road('Chakan',3.7,1,(192,-301),(205,-289),(315,-302),(417,-317),(430,-321.4),(445.72,-312.92))
road('Tococachi',4,1,(459,-158),tococachi(-16.1,-9.),tococachi(-16.43,8.),tococachi(-17.14,33.),(524,-69),(608,37),(681,127),(767,228),(922,338),(1173,409))
road('Muyu',3.3,1,(304,-302),(437,-201),(459,-158))
road('Quarries',4.2,1,(459,-158),(601,-403),(716,-546),(777,-589),(835,-645),(866,-682),(954,-739),(978,-797),(1002,-836),(1113,-925),(1389,-1052))
road('Outcrop',3.8,0,(98,-458),(171,-558),(230,-622),(326,-690),(461,-734),(480,-708),(503,-656),(594,-642),(669,-621),(720,-590),(777,-589),(860,-609),(957,-652))
road('Qenqo climb',3.53,0,(461,-734),(557,-768),(640,-741),(721,-750),(762,-742),(824,-777),(854,-794),(860,-828),(874,-860),(942,-872),(978,-797))
road('Qochapata',3.56,0,(754,-744),(759,-811),(763,-905),(775,-952),(776,-1002),(814,-1117),(914,-1190),(1082,-1233))
road('Qenqo approach',3.3,0,(762,-742),(766,-721),(765,-702))
road('Qenqo side',3.5,0,(835,-645),(836,-708),(824,-777))
road('High fields',3.7,0,(854,-892),(939,-870),(1002,-836),(982,-998),(977,-1088),(930,-1180))
road('Suchuna',3.4,0,(-350,-900),(-363,-954),(-382,-986),(-397,-1032),(-391,-1074),(-362,-1098),(-323,-1125),(-311,-1172),(-261,-1201),(-204,-1190),(-187,-1166),(-166,-1121),(-132,-978))
road('Qocha east',3.35,0,(-323,-1125),(-297,-1093),(-261,-1090),(-232,-1099),(-197,-1128),(-187,-1166))
road('Pata Llaqta',3.6,0,(777,-589),(845,-579),(950,-510),(1027,-459),(1095,-408),(1140,-380),(1184,-343),(1242,-316),(1336,-251))
road('Pukamuqu',4.3,0,(-40,-555),(-29,-595),(-70,-662),(-93,-729),(-83,-732),(-73,-736),(-40,-777),(85,-801),(140,-894),(259,-1015))
road('Hill ring',4.1,0,(-318,-729),(-248,-758),(-180,-760),(-145,-773),(-122,-761),(-93,-729))
road('Wall path',4.3,1,(-93,-729),(-134,-865),(-183,-894),(-350,-900),(-423,-907.9),(-455,-913.9),(-482,-919.31),(-501,-918.7),(-519,-916),(-668,-982),(-782,-1090))
road('Saqsay west',4,1,(-241,-309),(-316,-347),(-416,-494),(-560,-591),(-645,-664),(-625,-744),(-576,-838),(-565,-889),(-551,-906),(-519,-916))
road('Saqsay join',4.2,1,(-570,-526),(-606.79,-510.851),(-665.45,-497.08),(-774,-499),(-842,-521))
road('Crossing north',3,0,(-200,-882),(-132,-978),(-31,-1028),(-22,-1022),(-13,-1016),(59,-1076),(88,-1195),(78,-1200),(69,-1205),(65,-1288))
road('Wakapunku',4.5,1,(-462,-429),(-392,-328),(-385,-315),(-400,-302),(-531,-188),(-685,-90))
road('Qarmenqa',5.2,1,(-111,29),(-218,-96),(-364,-239),(-439,-310),(-547,-432),(-605,-491),(-624.37826,-506.72199),(-711,-577),(-841,-719),(-921,-815),(-1063,-985),(-1260,-1090))
road('Qarmenqa rise',3.9,1,(-162,44),(-282,-59),(-410,-160),(-548,-232),(-700,-286),(-868,-356),(-981,-505),(-1121,-565))
road('Qarmenqa upper',4.1,1,(-257,-147),(-392,-87),(-559,-51),(-780,-81),(-923,-239),(-1014,-219),(-1134,-247))
road('Kusi west',4.3,1,(-198,61),(-317,71),(-436,102),(-601,142),(-758,175),(-908,161),(-1060,127))
road('Tail west',3.7,1,(-47,127),(-33,169),(12,215),(120,339),(176,406),(252,515),(337,623),(427,728),(513,850),(651,970),(743,1098),(830,1161),(867,1197),(944,1222),(1041,1272))
road('Water stair',4,1,(-104,204),(-25,288),(66,383),(170,477),(263,553),(335,596),(379,637),sp(.728,216.),sp(22.23,216))
road('Upper crossing',4.1,2,(-342,4),(-272,188),(-219,289),(-112,224),(-193,43),(-249,-129),(-230,-146),(-161,-187))
road('South gardens',4.25,1,(-309,314),(-276,427),(-151,492),(31,608),(203,720),(327,824),(425,944),(504,1119))
road('Pottery road',3.7,1,(-499,468),(-438,531),(-261,596),(-66,680),(130,746),(257,772),(421,772))
road('Cayaucachi',4.8,1,(-402,1060),(-244,903),(-157,756),(-59,550),(23,410),(105,359),(136,344),(144.47651,337))
road('Fields',3.8,1,(-728,612),(-598,705),(-410,773),(-194,828),(-21,845),(200,901),(380,970),(491,1020),(706,1034),(726,1020),(834,1053))
road('Hanan trail',3.4,0,(-914,-816),(-1029,-680),(-953,-370),(-865,-199),(-826,45),(-796,226),(-762,387),(-729,613))
road('Qoripata',3.8,1,(53,400),(-19,550),(157,716),(315,869),(242,1052),(182,1235),(156,1367))
road('Qencha',3.8,1,(514,253),(714,228),(849,218),(997,239),(1165,189),(1385,14))
road('Musqa',4.5,1,(698,-314),(854,-202),(1053,-95),(1125,90),(1244,330))
road('Fields east',3.4,1,(831,1157),(955,973),(1067,829),(1089,685),(1092,580),(1101,524))
road('Hatun rise',3.32,3,KIS_END,KIS_HILL)
road('Upper river road',3.52,2,(13,162),(60,227),(155.96,328.415),site(-30.,151),sp(-51.37,4.55),sp(-9.71,169.28),sp(.728,216.),sp(8.35,246),sp(20.24,295),sp(35.28,369.08))
# Proposed cross street from Intipampa. See the stepped western profile
# in Beltrán-Caballero (2013), pp. 128–129 and fig. 3.16.
road('Qori crossing',3.67,2,(215,468),(228.9,452.84),(236.57831,446.39118),(240.45,443.13),site(-30.,151),site(26,151))

road('Hatun farmers',3.5,1,(293,-110),(312,-121),(397,-164),(442,-198))
road('Herrajes',3.72,3,(238,-14),(278,59),(310,114),(362,210),(449,375))
road('Kusi end',3.48,3,site(26,151),site(180,151),(449,375))
road('Kusikancha south',3.18,3,site(17.2,100),site(180,100))
road('Romeritos',3.72,3,(319,233),site(132,151),(397,393))
# A narrow precolonial passage on the line of today's Procuradores
# remains hypothetical (Beltrán-Caballero, p.161, fig.3.52).
road('Qasana lane',2.981,2,(-34,-40),PROCURA)
road('Qasana courts',2.737,2,north_xy(4.77,78.18),north_xy(82.49,78.18))
road('Behind Qasana',3.43,2,(-171,-79),north_xy(49.47,132.181),PROCURA,(-87,-150),(-78,-169))
road('Siete Borreguitos',3.52,3,(-22,-424),(18,-422),E_LANE[0],E_BANK[0],(91,-454),(100,-459),(120,-451),(338,-380))
# Central precincts. Boundaries are schematic and leave the historic lanes open.
# Halls face inward and each compound has a portal to a real path.
BLOCKS={
 'qasana':[(-87,14),(-171,-79),north_xy(49.47,132.181),PROCURA,(-34,-40)],
 'qoraqora':[(-34,-40),PROCURA,(-87,-150),(-10,-64)],
 'uppercourt':[(-10,-64),(-87,-150),(-78,-169),(-9,-193),(61,-63),(35,-15),(18,-1)],
 'kiswar':[(18,-1),(35,-15),(61,-63),KIS_HILL,KIS_END,KIS_FRINGE[3],KIS_FRINGE[2],KIS_FRINGE[1],(83,78)],
 'nazarenas':[KIS_END,KIS_HILL,(180,-126),(193,-100),(238,-14)],
 'hatun':[(82,98),site(36.83,-238.11),*KIS_FRINGE[2:],(278,59),(310,114),(362,210),(202,294)],
 'roca':[E_HER[3],E_LANE[3],E_LANE[4],E_HER[4]],
 'aqlla':[site(-7,-160),site(54,-160),site(54,-14),site(0,-14)],
 'kusi':[site(0,0),site(180,0),site(180,151),site(26,151)],
 'east':[E_HER[4],E_LANE[4],E_LANE[5],E_HER[5]],
 'lower_east':[E_HER[5],E_LANE[5],E_LANE[6],E_HER[6]],
 'council':[E_HER[6],*E_LANE[6:],E_HER[7]],
 'rivercourt':[(12,153),(78,91),(82,98),(202,294),(156,329)],

 'puma1':[(-9,-193),(53,-227),(110,-256),(168,-148),(180,-126),KIS_HILL,(61,-63)],
 'puma3':[E_HER[1],E_LANE[1],E_LANE[2],E_HER[2],(168,-148)],
 'puma4':[E_HER[2],E_LANE[2],E_LANE[3],E_HER[3],(193,-100)],
 'puma5':[(-41,-275),(29,-310),(53,-227),(-9,-193)],
 'puma6':[(-117,-238),(-41,-275),(-9,-193),(-78,-169)],
 'qollqa':[qxy(s,t) for s,t in [(0,0),(112,0),(112,112),(76,114),(48,119),(8,136),(0,131)]],
}
# Named hamlets outside the core. Terrain and river margins determine individual houses.
# Secondary routes. The trace on the west side of the plaza follows the
# edges of the large terraces rather than subdividing land into housing.
road('Terrace lanes',3.81,1,(-518,479),(-597,354),(-683,226),(-768,130),(-815,68),(-932,3),(-1096,43),(-1290,123))
road('High terrace',3.58,1,(-194,39),(-288,93),(-445,196),(-599,299),(-787,409),(-927,467),(-1076,453),(-1230,504))
road('Second terrace',3.18,1,(-165,128),(-271,190),(-417,274),(-547,360),(-737,475),(-884,553))
road('West cross',3.29,1,(-240,-111),(-340,-19),(-405,42),(-355,151),(-274,189),(-217,289),(-132,436),(-22,550))
road('Beyond Picchu',3.77,1,(-757,628),(-865,609),(-969,596),(-1088,565),(-1275,552))
road('West ford',3.59,0,(-998,37),(-1059,148),(-1124,259),(-1134,458),(-1114,542),(-1086,658),(-1021,752),(-860,833))
road('South slope',3.79,1,(-860,833),(-730,818),(-579,804),(-371,914),(-249,914),(-64,1007),(182,1235))
road('Garden descent',3.4,1,(-320,354),(-211,500),(-308,619),(-357,668),(-263,717),(-120,786),(83,882),(160,931),(105,1081),(44,1225))
road('South terrace',3.7,1,(-590,524),(-471,687),(-504,849),(-563,1026),(-703,1191))
road('Tete ascent',3.76,1,(615,-136),(788,-198),(902,-260),(984,-290),(1126,-262),(1253,-179),(1340,-145))
road('Lower ravine',3.89,1,(412,43),(586,54),(801,72),(1028,89),(1060,95),(1246,146),(1325,109))
# Low, discontinuous paths along the shoulder. A reasonable connection
# between the hill terraces. Their early dates and alignments are unknown.
road('Kantupata',3.13,1,(98,-458),(159,-435),(213,-413),(275,-397),(326,-379),(389,-322),(428,-277),(494.3,-181.5),(514.4,-156.5),(543,-144),(579,-139),(615,-136))
road('Lower T’oqokachi',3.4,1,(524,-69),(570,-41),(637,14))
# One way toward the route into Antisuyu. We follow the general
# direction of Q’olla Calle to the east ravine, not its later frontage.
# Beltrán-Caballero 2013 p.124, Zecenarro 2017 fig.20.
road('Munaysenqa',3.73,2,(558.3,344.7),(588.8,255.3),(614.41,181.29),(637.42,113.28),(655.6,59.83))
# All new river crossings turn normal to the flow at the abutments to keep
# people, caravans and the playable puma safely on the deck through each bend.
# Footpaths south of the Chunchulmayo. The hills and the settlements
# are documented, their narrow internal lanes are a proposed solution.
road('Coripata rise',3.13,1,(225.60656,1102),(252,1125.62),(266.84,1135.85),(273.14,1154.31),(274.71,1175.68))
road('Coripata ridge',3.33,1,(201.67213,1175),(237.48,1173.43),(274.71,1175.68),(315.33,1173.84),(349.43,1160.85),(375,1140.55),(396,1126.72))
road('Cayau spring',2.84,0,(-129,974.32432),(-110,945.86),(-101.71,923.03),(-98.15,908.81))
road('Cayau plots',3.06,1,(-345.62,1003.98),(-350.2,1012.26),(-338.1,1025.63),(-318.72,1027.11),(-293.24,1028.45),(-279.18,1040.56),(-281.26,1061.55))
def riverside_crossings():
 for i in (3,4,5):
  waterway=RIVERS[i]
  line=LineString([station[:2] for station in waterway])
  for name,width,style,path in ROADS:
   trace=LineString(path)
   crossing=line.intersection(trace)
   if crossing.is_empty:continue
   assert crossing.geom_type=='Point',name
   x,z=crossing.x,crossing.y
   for a,b in zip(waterway,waterway[1:]):
    if z<=b[1]:
     t=(z-a[1])/(b[1]-a[1])
     u=complex(b[0]-a[0],b[1]-a[1])
     across=1j*u/abs(u)
     wide=a[3]+t*(b[3]-a[3])
     break
   dist=trace.project(crossing)
   span=wide*.5+5.36
   side=complex(*trace.interpolate(min(trace.length,dist+span)).coords[0])-complex(x,z)
   if (side/across).real<0:across=-across
   deck=max(width+.88,4.14)
   if name=='Kuntisuyu':deck=6.71
   BRIDGES[i].append((z,deck,int(style<2)))
   # Keep bends at a distance from the narrow bridge mouth.
   points=[(x+sign*span*across.real,z+sign*span*across.imag) for sign in (-1,0,1)]
   old=[(trace.project(Point(q)),q) for q in path]
   path[:]=[q for d,q in old if d<dist-span-6.76]+points+[q for d,q in old if d>dist+span+6.76]
  BRIDGES[i].sort()
riverside_crossings()

# Reference across the Saphi. S follows the southwest road, T downhill to
# the southeast. The general alignment draws on the terraces observed near
# Santa Clara. Individual step heights and intervening paths are inferred.
WEST=-13+154j
WEST_U=(-782+500j)/abs(-782+500j)
def west_at(s,t):return WEST+WEST_U*complex(s,-t)
def west_local(p):
 q=(p-WEST)/WEST_U
 return q.real,-q.imag
# Count each major revetment once even where roads divide it into sections.
# s0 s1 t0 t1 retained height
BENCHES=[
 (321,776,-289,-304,2.08),(248,864,-206,-202,1.86),(306,839,-153,-163,1.83),
 (249,814,-98,-113,2.31),(248,817,-51,-58,1.66),(248,875,-3.,-6.44,2.42),
 (140,850,53,68,1.43),(102,793,107,109,1.51),(44,758,179,203,2.24),
 (22,638,238,310,1.74),(34,544,312,397,1.79),(12,462,388,496,2.09),
 (4,340,480,595,1.54),(8,267,579,706,1.36),(2,213,672,773,1.27)]
WARDS=[(-272,-82,126,102,43,17),(-470,-186,116,150,42,23),(-770,-340,148,123,19,18),(-634,5,158,108,20,18),(-360,168,163,146,-29,31),(-111,349,157,113,49,21),(-477,544,160,142,19,18),(-300,1021,163,163,11,15),(65,590,127,124,51,15),(305,820,104,73,37,9),(565,1095,71,121,39,7),(466,-153,136,124,-34,22),(676,-16,190,138,-21,18),(860,241,182,104,9,18),(831,598,170,93,12,11),(679,-351,151,83,-20,12),(63,-330,96,65,-25,10),(-218,-239,104,55,42,13),(490,69,112,88,-26,12),(-884,245,161,172,-19,12),(784,948,80,76,-17,6),(-505,-369,75,60,43,6),(-95,1106,93,96,18,9),(-818,581,130,83,5,6),(1076,-186,96,109,-13,7),(993,864,115,104,0,7)]

# Resolve the measured course after the broad terrain and settlement
# passes. Only the compiler needs the coarse drainage used by the base
# elevation mesh. All map, navigation and diagnostic tools read the
# fitted position by default.
import puqro_plan
_PUQRO_COARSE=(list(TULLU[1:7]),list(BRIDGES[1][:2]),list(next(way for k,w,t,way in ROADS if k=='Crossing north')))
def channel_layout(detail=True):
 stations,bridges,path=(puqro_plan.PROFILE,puqro_plan.SPANS,puqro_plan.trace()) if detail else _PUQRO_COARSE
 end=next(j for j,row in enumerate(TULLU)if row[1]==-882)
 TULLU[1:end+1]=stations
 BRIDGES[1][:2]=bridges
 line=next(way for k,w,t,way in ROADS if k=='Crossing north')
 line[:]=path
channel_layout()
