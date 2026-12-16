"""Bilingual field guide and safe arrival positions. An entry is a viewing
position near a place, not a surveyed centroid. The evidence code applies to
the feature discussed, never to a precise reconstruction date."""
from city import *
from plan import city_at as G,sun_at as T
def info():
 stops=[]
 def add(key,name,en,es,kind,basis,p,q,radius,note,nota,refs,pitch=.17):
  code={'stone':0,'chronicle':1,'hypothesis':2,'land':3}[basis]
  labels=name if isinstance(name,tuple) else [name,name]
  yaw=atan2(-(q-p).real,-(q-p).imag)
  stops.append(dict(id=key,names=labels,group=len(stops)//8,kind=kind,evidence=code,caption=[en,es],pos=[round(p.real,3),round(p.imag,3)],radius=radius,yaw=round(yaw,6),pitch=pitch,body=[note,nota],refs=refs))
 # 1. Plaza and civic buildings
 import libations
 add('hawkay','Hawkaypata','The ceremonial square','La plaza ceremonial','plaza','chronicle',libations.at(2.462,22.7),libations.at(2.462,0.),48,
  'The great plaza of Inka Cusco spanned the stream. Accounts describe sand spread over the square. Face west and compare where the Sun sets behind the hills in June and December.',
  'La plaza del Cusco inka se extendía a ambos lados del río. Los relatos hablan de la arena que la cubría. Mira al oeste y compara dónde se oculta el Sol en junio y en diciembre.',
  'P1 · P3 · P4 · P5 · P9',.108)
 add('ushnu','Ushnu','Offerings of liquid','Ofrendas líquidas','shrine','chronicle',libations.at(1.49,6.16),libations.CENTRE,8,
  'Walk around the basin. Betanzos puts the pointed stone with its gold band in the middle. Pedro Pizarro describes pouring chicha onto the stone. The drink collected around its base and flowed underground.',
  'Rodea la pila. Betanzos sitúa en el centro la piedra puntiaguda con su faja de oro. Según Pedro Pizarro, se vertía chicha sobre la piedra. La bebida se juntaba al pie y salía por conductos subterráneos.',
  'P2 · P3',.122)
 add('saphi','Saphi','A river through the square','Un río en la plaza','water','land',-73.36+66j,-36+120j,21,
  'The Saphi flows down from the northwest. Early accounts describe bridges and a covered channel. We have left the water visible between crossings. How much was already covered around 1450 is uncertain.',
  'El Saphi baja desde el noroeste. Los relatos tempranos describen puentes y un cauce cubierto. Dejamos el agua a la vista entre los pasos. No se sabe qué parte estaba ya cubierta hacia 1450.',
  'P4 · C7 · C10')
 add('kusi','Kusipata','Across the Saphi','Al otro lado del Saphi','plaza','chronicle',-135+121j,-94+54j,40,
  'Turn west and look for a small dog at the edge of the square. Later accounts associate this side of the river with gathering and exchange. We imagined a day here among the people and their animals.',
  'Mira al oeste y busca un perro pequeño en el borde de la plaza. Relatos posteriores vinculan este lado del río con las reuniones y el intercambio. Imaginamos un día entre la gente y sus animales.',
  'C1 · D1 · D6 · H7 · H8')
 add('qasana','Qasana','The earlier court','El patio temprano','hall','hypothesis',north_at(42.9,-19.3),north_at(40.31,10.67),27,
  'Several accounts link the famous hall to the later ruler Wayna Qhapaq. A smaller hall stands here in 1450 as a guess. Follow the lane uphill to the pool inspired by accounts of Teqsiqocha.',
  'Varios relatos vinculan el famoso salón con Wayna Qhapaq, un gobernante posterior. Para 1450 proponemos un salón menor. Sube por el callejón hasta la poza que evoca la laguna de Teqsiqocha.',
  'P4 · C7 · P9',.084)
 add('qora','Qoraqora','Beyond the northern corner','Más allá de la esquina norte','hall','chronicle',north_at(80.28,53.1),north_at(84.231,98.41),24.,
  'This narrow passage may lie on the line of today’s Calle Procuradores. On the right is Qoraqora. Chroniclers disagree about its owner. Springs once flowed in this part of Cusco.',
  'Este paso estrecho pudo seguir el trazo de la actual calle Procuradores. A la derecha queda Qoraqora. Los cronistas discrepan sobre su dueño. Antes brotaban manantiales en esta zona del Cusco.',
  'P4 · C7',.077)
 add('kiswar','Kiswarkancha','The halls of Wiraqocha','Los salones de Wiraqocha','hall','chronicle',G(21.58,-326.7),G(44.18,-325.65),30,
  'A record from 1534 places a great hall on a terrace above the plaza. Garcilaso recalls a hall used for festivities in the rain and links it to Inka Wiraqocha. The position of the front wall is inferred.',
  'Un acta de 1534 sitúa un gran galpón sobre un andén frente a la plaza. Garcilaso recuerda que allí se celebraban fiestas cuando llovía y lo vincula al inka Wiracocha. La posición de la fachada es una hipótesis.',
  'C1 · C7 · P4',.089)
 add('suntur','Sunturwasi','A circular hall','Un salón circular','round','chronicle',G(54.26,-277.7),SUNTUR,14,
  'Some traditions place a circular hall near today’s El Triunfo church. The location, date and purpose are disputed. Look up from inside. The timber gallery, posts and steep thatch suggest one possible design.',
  'Una tradición sitúa un recinto circular junto a la actual iglesia de El Triunfo. Se discuten su ubicación, su fecha y su función. Entra y mira hacia arriba. La galería de madera, los postes y la cubierta de paja son una posible reconstrucción.',
  'C1 · P4',.099)
 # 2. Compounds, streets and the eastern bank
 add('hatun','Hatun Kancha','Behind a street wall','Tras el muro de la calle','court','chronicle',G(10,-245),G(10,-222),22,
  'Enter from the square. Four halls enclose a shared courtyard. This grouping is called a kancha. Look for rows of tapered niches inside the halls. Later streets cut through this large enclosure.',
  'Entra desde la plaza. Cuatro salas rodean un patio común. Esta agrupación se llama kancha. Busca las hileras de nichos trapezoidales dentro de las salas. Más tarde se abrieron calles a través del recinto.',
  'C12 · C7 · D2',.111)
 add('roca','Hatunrumiyoq','Twelve corners','Doce ángulos','stone','stone',256.4-23.73j,258-20.2j,12,
  'Trace the outline of the great stone. It turns twelve times, with a neighbour fitted to each bend. Just above it, look for a pair of small knobs. Why the masons left them is still debated.',
  'Sigue el contorno de la gran piedra. Cambia de dirección doce veces y en cada ángulo encaja otra piedra. Justo encima, busca dos salientes redondeados. Aún se debate por qué los dejaron los canteros.',
  'C1 · C3 · C4',.107)
 add('aqlla','Aqllawasi','Cloth and ceremony','Tejido y ceremonia','court','chronicle',G(21.92,-94.06),G(23.,-99.5),24,
  'The aqllakuna were women chosen for state and ritual service. They wove fine cloth and brewed chicha. Behind you on the right is the narrow passage Garcilaso recalls, with workshops on both sides.',
  'Las aqllakuna eran mujeres escogidas para el servicio estatal y ritual. Tejían telas finas y preparaban chicha. A tu espalda, a la derecha, busca la calleja que recuerda Garcilaso, con talleres a ambos lados.',
  'C14 · C7 · D1 · D5 · D6',.115)
 add('qolqa','Qolqanpata','The royal field','La chacra real','stone','stone',q_at(43.,-10.14),q_at(55.,4.68),31,
  'Some double jambs in this wall may postdate 1450. Garcilaso says only men and women of the royal line worked this field. In the dry season, climb two flights of steps. Turn right to hear their song.',
  'Algunas dobles jambas de este muro podrían ser posteriores a 1450. Garcilaso cuenta que solo incas y pallas labraban la chacra. En la estación seca, sube dos tramos de escaleras y gira a la derecha para oír su canto.',
  'C5 · C7 · C8 · W8',.069)
 add('pumakurku','Pumakurku','The puma’s back','El lomo del puma','road','land',110-256j,23-411j,24,
  'Some see the puma’s spine in this climb. Garcilaso translates Pumacurcu as “beam of lions.” Sarmiento calls the plaza and its houses the body. Whether anyone planned a city in this shape is debated.',
  'Algunos ven en esta cuesta el lomo del puma. Garcilaso traduce Pumacurcu como «viga de leones». Para Sarmiento, la plaza y sus casas eran el cuerpo. Se debate si se planeó una ciudad con esa forma.',
  'P1 · C6 · C8',.098)
 add('sapantiana','Sapantiana','Stone beside the water','Piedra junto al agua','shrine','stone',64-456.3j,60-473j,18,
  'Above the short flight of steps is a pitted outcrop. Surveyors recorded marks of masonry against the natural rock. The path past the rock leads up to Chinkana Grande. We inferred its steps and turns.',
  'Sobre los tramos cortos de gradas hay un afloramiento lleno de cavidades. En la roca natural se registraron huellas de muros. El camino que pasa junto a la roca sube a Chinkana Grande. Proponemos las gradas y curvas.',
  'N2 · 12-1 · D4',.104)
 add('tullu','Tullumayu','The eastern channel','El cauce oriental','water','land',336.69-66.3j,304-120j,21,
  'Follow the Tullumayu from its ravine to the eastern edge of the old centre. Look for alder trees near the water. Pollen from Marcacocha suggests they grew in the region. The channel bends and bridge spans are estimates.',
  'Sigue el Tullumayu desde la quebrada hasta el borde este del centro antiguo. Busca alisos junto al agua. El polen de Marcacocha indica su presencia en la región. Las curvas del canal y el largo de los puentes son estimaciones.',
  'P1 · C1 · G1 · G3',.226)
 add('toqokachi','T’oqokachi','The eastern hillside','La ladera oriental','house','hypothesis',477-172j,340-67j,18,
  'Look downhill toward the valley. Garcilaso names a large quarter here, in what is now San Blas. On the way to the river, look for older farm walls beneath lighter stonework. The dates of these changes are uncertain.',
  'Mira hacia el valle. Garcilaso menciona un gran barrio aquí, en el actual San Blas. Al bajar al río, busca antiguos muros agrícolas bajo hiladas de piedra más clara. Las fechas de estos cambios son inciertas.',
  'C7 · C8 · D4 · C10',.165)
 # 3. The solar precinct
 add('intiway','Intik’ijllu','A street toward the sun','Una calle hacia el Sol','road','stone',167.0747+235.7277j,168.2467+236.1827j,23,
  'Notice the two frames around the doorway on your left. Higher up the wall, the courses of stone grow thinner. The gate survives on Calle Loreto. Opposite are imagined work yards predating Amaru Kancha.',
  'A la izquierda hay una portada de doble jamba. Las hiladas de piedra son cada vez más bajas. La portada se conserva en la calle Loreto. Enfrente imaginamos patios de trabajo anteriores al Amaru Kancha.',
  'C15 · C7 · C1 · C2',.026)
 add('kusikancha','Kusikancha','Courtyards by the temple','Patios junto al templo','court','stone',G(87.,49.71),G(87.,100.),30,
  'Walk 25 metres toward the temple and turn left through the gate. Look for pairs of buildings facing the patio. Agurto traced nine enclosures here. Excavations reveal only part of the plan.',
  'Camina 25 metros hacia el templo y entra por la portada de la izquierda. Busca las parejas de edificios que dan al patio. Agurto identificó aquí nueve recintos. Las excavaciones revelan solo parte de la planta.',
  'C13 · D4 · D2 · C7')
 add('intipampa','Intipampa','The temple forecourt','La explanada del templo','plaza','chronicle',T(40,-9.6),T(51,7),20,
  'The road to Qollasuyu passed this square. Face the entrance to Qorikancha. Garcilaso says visitors took off their sandals well before reaching the gate. Inside, look for water falling from a gold spout.',
  'Por aquí pasaba el camino al Qollasuyu. Mira hacia la entrada del Qorikancha. Garcilaso dice que se quitaban las sandalias mucho antes de llegar a la puerta. Dentro, busca el agua que cae de un caño de oro.',
  'Q1 · Q2 · G8',.077)
 add('drum','Qorikancha', 'The western curve','La curva occidental','stone','stone',T(6.417,31.75),T(16.3,16.2),22,
  'Part of this curve survives under Santo Domingo. The gold band recalls early accounts. Look inside the bend for a single niche. It may once have held a sacred stone called Sabaraura.',
  'Parte de esta curva se conserva bajo Santo Domingo. La franja de oro evoca las crónicas. Busca un nicho en la cara interior de la curva. Tal vez albergó una piedra sagrada llamada Sabaraura.',
  'Q1 · Q2 · Q4 · Q8',.023)
 add('sun','Intiwasi','The solar hall','El recinto solar','shrine','chronicle',T(31.2,11.38),T(43.5,11.07),10,
  'Accounts of the solar image differ. The face with rays follows one tradition recorded by Garcilaso. Look below it for pairs of gold cups like those he says the Inka offered to the Sun.',
  'Las versiones sobre la imagen solar difieren. El rostro con rayos sigue una tradición recogida por Garcilaso. Busca debajo los pares de vasos de oro como los que el Inka ofrecía al Sol según su relato.',
  'Q2 · Q3 · Q7 · Q9',.012)
 add('court','Ch’aska','Rooms for the stars','Recintos para las estrellas','court','stone',T(66.87,40.7),T(49.44,40.97),17,
  'Step through either door. Count 25 small niches and a larger recess between the entrances. Across the court, the rooms have three doors each. Look along the side walls to see how three narrow windows line up.',
  'Entra por una de las dos puertas. Cuenta 25 nichos pequeños y otro mayor entre las entradas. Al otro lado del patio, cada sala tiene tres puertas. Mira cómo se alinean tres ventanas en las paredes laterales.',
  'Q1 · Q2 · Q6 · Q7 · G8',.095)
 add('garden',('Solar garden','Jardín solar'),'Maize in metal','Maíz de metal','garden','chronicle',T(66.4,79.5),T(57.7,74.35),21,
  'Walk among the raised beds, then follow the stairs downhill. Accounts describe plants of gold and silver in the garden. The arrangement of metal maize beside living plants is imagined.',
  'Pasa entre los bancales y luego baja por las escaleras. Los relatos describen plantas de oro y plata en el jardín. La disposición del maíz de metal junto a las plantas vivas es imaginada.',
  'Q2 · Q3',.179)
 add('rimaq','Rimaqpampa','Steps to the river','Gradas al río','plaza','stone',533.24+358.42j,545.9+354.1j,23,
  'Cross the stone bridge and turn downstream. In today’s Limacpampa Grande, excavators found a channel wall, steps and the corner of a platform. Its full size, use and date are uncertain. It may have been a place of offerings.',
  'Cruza el puente de piedra y sigue el río corriente abajo. En la actual Limacpampa Grande se hallaron un muro del canal, gradas y la esquina de una plataforma. Se desconocen su extensión, función y fecha exactas. Quizá se hacían ofrendas aquí.',
  'C7 · P4 · P2',.102)
 # 4. Northern ridge
 add('pukamuqu','Pukamuqu','A view toward the valley','Una vista al valle','view','land',79-725j,58+93j,51,
  'Find the main square to the south. On a clear afternoon, look left for Ausangate, about 87 km away. In photo mode, set the bearing to 111° and tilt to +1.5°. Raise the camera to 3 m and zoom in.',
  'Busca la plaza al sur. En una tarde despejada, mira a la izquierda para ver el Ausangate, a unos 87 km. En modo foto, fija el rumbo en 111° y la inclinación en +1,5°. Sube la cámara a 3 m y acerca la vista.',
  'G1 · G2 · C7',.19)
 add('saqsay','Saqsaywaman','A ridge under construction','La cresta en obras','stone','stone',-315.74-889j,-308.2-873.6j,31,
  'Look along the three zigzag terraces. Cieza places the start of work a generation earlier than Sarmiento does. We follow the earlier account and leave stretches unfinished. Even these walls may be too early for 1450.',
  'Observa los tres andenes en zigzag. Cieza sitúa el inicio de la obra una generación antes que Sarmiento. Seguimos la versión más temprana y dejamos tramos sin acabar. Quizás en 1450 aún no se alzaban estos muros.',
  'N8 · P1 · N1 · N3 · N9',.075)
 add('muyu','Muyuqmarka','Concentric foundations','Cimientos concéntricos','round','stone',-424.61-821.751j,-435.54-807.45j,20,
  'Look for walls set like rings beside the rectangular foundations. Their plan draws on archaeological surveys of the summit. Accounts of what stood above the rings differ, so the model leaves them low.',
  'Observa los anillos de piedra junto a los cimientos rectangulares. Su planta se basa en estudios arqueológicos de la cumbre. Los relatos sobre lo que se alzaba aquí difieren y el modelo deja los muros bajos.',
  'N1 · N9',.229)
 add('chuki','Chukipampa','Working the stone','El trabajo de la piedra','plaza','hypothesis',-414-908j,-433-877j,40,
  'Look for pale marks on the limestone. At Rumiqolqa, Protzen found river cobbles among the stone chips. His experiments left pits in andesite. The work parties here, their ropes and timber supports are conjectural.',
  'Busca las marcas claras en la caliza. En Rumiqolqa, Protzen halló cantos de río entre las lascas. En sus pruebas dejó huellas en la andesita. Imaginamos las cuadrillas, las sogas y los apoyos de madera que ves aquí.',
  'W9 · P1 · N1 · C3 · N8',.072)
 add('stairs',('Carved steps','Gradas talladas'),'South of Suchuna','Al sur de Suchuna','shrine','stone',-355.65-989.3j,-357-1003.7j,24,
  'Here the steps are cut from the rock itself. The name “Throne of the Inka” is familiar today. Its use as a seat or a place for observing ceremonies remains an interpretation.',
  'Aquí las gradas se labraron en la propia roca. Hoy se conoce como el «Trono del Inka». Su uso como asiento o como lugar para observar ceremonias sigue siendo una interpretación.',
  'N3 · G1',.083)
 add('suchuna','Suchuna','Natural grooves','Surcos naturales','stone','land',-345-1036.9j,-343-1062j,30,
  'Light falling across the grooves shows the shape of this outcrop. Rock formations, terraces and waterworks share the ridge. The model gives the natural ridges a different surface from the cut steps to the south.',
  'La luz lateral revela los surcos del afloramiento. En la cresta confluyen formaciones rocosas, terrazas y obras de agua. El modelo distingue las ondulaciones naturales de las gradas talladas al sur.',
  'N3 · G1',.073)
 add('qocha','Qhapaq Qocha','Water above the city','Agua sobre la ciudad','water','stone',-278.772-1083.569j,-275.36-1142.13j,32,
  'The surviving wall arcs trace a circle nearly 80 metres across. Walk down to the rim, then turn left for the steps into the water. The steps and shallow pool are conjectural. The date and use of the basin remain open questions.',
  'Los muros curvos conservados trazan un círculo de casi 80 metros de diámetro. Baja hasta el borde y gira a la izquierda para entrar al agua. Las gradas y el agua poco profunda son hipótesis. Aún se discuten la fecha y el uso de la poza.',
  'N2 · N3 · G1 · S7',.137)
 add('chinkana','Chinkana Chica','A passage in the limestone','Un pasaje en la caliza','cave','stone',-206.258-1141.54j,-206.534-1148.037j,18,
  'The dark opening leads through a winding gap. At the real site a natural passage bears traces of carving. The height and turns here were modelled for exploration. Use the other entrance to return.',
  'La abertura oscura conduce a una grieta sinuosa. En el sitio real hay huellas de talla en un pasadizo natural. Su altura y sus curvas se modelaron para la exploración. Puedes volver por la otra entrada.',
  'N3 · G1 · S7',.09)
 # 5. Eastern outcrops
 add('qenqochico','Q’enqo Chico','The raised enclosure','El recinto elevado','stone','stone',765.3-700.389j,766.74-682.9j,33,
  'Cross the short timber deck to reach the carved rocks. A great fitted wall and a ditch bound this raised place. The gate and removable wooden crossing are one proposed way onto the platform.',
  'Cruza el puente corto de madera para llegar a las rocas talladas. Un gran muro de piedras encajadas y un foso rodean el lugar. La portada y el puente desmontable proponen una forma de entrar.',
  'N2 · 11-8',.141)
 add('qenqo','Q’enqo Grande','The curved court','La plaza curva','shrine','stone',903.3-820.5j,892.83-826.4j,28,
  'Follow the curved wall and count its nineteen recesses. An upright rock stands apart on a low base. Its original shape is hard to recover. The model leaves its outline open to interpretation.',
  'Sigue el muro curvo y cuenta las diecinueve hornacinas. Una roca se alza sobre una base baja. Es difícil recuperar su forma original. El modelo deja su silueta abierta a la interpretación.',
  'N2 · 11-41 · N3',.122)
 add('passage',('Q’enqo passage','Pasaje de Q’enqo'),'Daylight through a cleft','Luz por una grieta','cave','stone',864.199-809.78j,878-806.51j,15,
  'Follow the band of paving into the rock. A shelf and a recess appear to the left. Natural cracks and human carving overlap at this site. The exact form of the chamber is reconstructed.',
  'Sigue la franja de piedra hacia el interior de la roca. A la izquierda hay una repisa y una hornacina. Aquí se superponen las grietas naturales y la talla humana. La forma exacta de la cámara es una reconstrucción.',
  'N2 · 11-41 · N3',.098)
 add('qochaeast','Qochapata','Between two outcrops','Entre dos afloramientos','cave','stone',794.29-1001.92j,833-996.26j,36,
  'The path enters a space between parallel rocks. A survey records hollows, walls and passages here. Move from one opening to the next to see how the view of the hillside changes.',
  'El sendero entra en un espacio entre rocas paralelas. Una investigación registró aquí cavidades, muros y pasadizos. Avanza de un vano al siguiente para ver cómo cambia la vista de la ladera.',
  'N2 · 11-31',.119)
 add('silla','Sillarumiyoq','Seats on the plateau','Asientos en la meseta','stone','stone',1040.6-1139.33j,1048.77-1130.8j,28,
  'All three rocks face northwest. Look for three tiers on the largest rock and a single seat on the one to its south. Stone and mortar partly fill a fissure. The spacing and size of the rocks are estimates.',
  'Las tres rocas miran al noroeste. Busca tres gradas en la mayor y un solo asiento en la del sur. Piedras y mortero rellenan parte de una grieta. Estimamos el tamaño y la separación de las rocas.',
  'N2 · 12-6 · G1',.089)
 add('hanan','Hanan Hurin Pacha','Steps on several sides','Gradas en varias caras','shrine','stone',1201-1242j,1188-1248j,25,
  'Two projections rise from the northeast face, the larger one a little higher. Their use is uncertain. The survey mentions irregular terraces around the rock. We imagined the field boundaries and crops.',
  'Busca dos salientes en la cara noreste. El mayor está un poco más arriba. Se desconoce su función. El registro menciona andenes irregulares alrededor de la roca. Imaginamos los linderos y los cultivos.',
  'N2 · 12-7',.103)
 add('pata','Pata Llaqta','Inside the carved fissure','Dentro de la grieta tallada','cave','stone',1140.7-397.5j,1126-410j,24,
  'Enter the fissure toward the northwest. A survey describes seats on one side, niches on the other and a wider chamber at the back. The stone lintels suggest how part of the entrance might have been covered.',
  'Entra en la grieta hacia el noroeste. El registro describe asientos en un lado, hornacinas en el otro y una cámara más amplia al fondo. Los dinteles sugieren cómo pudo cubrirse parte de la entrada.',
  'N2 · 12-27',.118)
 add('ledges',('Southern niches','Hornacinas del sur'),'Above the eastern road','Sobre el camino oriental','stone','stone',1190-361j,1191-373j,22,
  'Stand with your back to the road. Some of the large niches have smaller recesses cut into their back walls. The stepped ledges on the other side of the rock face northeast. The number of niches is a guess.',
  'Ponte de espaldas al camino. Al fondo de algunas hornacinas grandes hay otras más pequeñas. Al otro lado de la roca, las gradas miran al noreste. El número de hornacinas es una suposición.',
  'N2 · 11-36',.093)
 # 6. Approaches, settlements and food
 add('chincha','Chinchaysuyu','The northwest road','El camino al noroeste','road','hypothesis',-489.51-338.954j,-521-321.85j,36,
  'The road to the northern Andes ran through Qarmenqa. We placed these steps near today’s Calle Conquista. We estimated their width of 3.4 m by comparison with the road to Antisuyu.',
  'Por Qarmenqa se iba a los Andes del norte. Imaginamos estas gradas junto a la actual calle Conquista. Estimamos su ancho de 3,4 m por comparación con el camino al Antisuyu.',
  'P8 · C10 · C9 · C16',-.108)
 add('qarmenqa','Qarmenqa','A western quarter','Un barrio occidental','house','hypothesis',-547-432j,-376-255j,47,
  'Look back toward the centre from the west bank. Historical descriptions name Qarmenqa near present-day Santa Ana. Here groups of homes share open yards. Their size and spacing are estimates.',
  'Desde la ribera occidental, mira hacia el centro. Las descripciones históricas sitúan Qarmenqa cerca de la actual Santa Ana. Aquí las casas comparten patios abiertos. Su tamaño y separación son estimaciones.',
  'C7 · C8 · D4')
 add('kunti','Kuntisuyu','The southwest road','El camino al suroeste','road','hypothesis',-594+525.47j,-404+408.44j,51,
  'Follow the terraces toward the plaza. Part of this route survives along Santa Clara. Accounts place cultivated land here between the Saphi and Chunchulmayo rivers. The steps and planting beds are our interpretation.',
  'Sigue los andenes hacia la plaza. Parte de esta ruta sigue la actual calle Santa Clara. Las crónicas sitúan cultivos entre los ríos Saphi y Chunchulmayo. Los escalones y las parcelas son una interpretación.',
  'C1 · C7 · D4')
 add('chakill','Cayaucachi','The southern settlements','Los asentamientos del sur','house','hypothesis',-257+915.88j,-158+756j,55,
  'Garcilaso describes Cayaucachi as a separate settlement. Later parish records link it to Belén. One reconstruction puts Ch’akillchaka here instead. The smaller homes and garden plots offer a possible scene.',
  'Garcilaso describe Cayaucachi como un pueblo aparte. Los registros parroquiales posteriores lo vinculan con Belén. Otra propuesta sitúa aquí a Ch’akillchaka. Las casas pequeñas y los huertos evocan una escena posible.',
  'C7 · C8')
 add('fields',('Valley fields','Campos del valle'),'Crops at different heights','Cultivos a distintas alturas','garden','hypothesis',-598+705j,-773+578j,68,
  'Follow the rows of maize, potato and quinoa up the terraces. Compare the ripe ears of April with the stubble of July and the first shoots of October. We based this cycle in part on a calendar that Guaman Poma recorded much later.',
  'Sigue los surcos de maíz, papa y quinua por los andenes. Compara las mazorcas maduras de abril con el rastrojo de julio y los brotes de octubre. El ciclo se basa en parte en el calendario que Guamán Poma recogió mucho después.',
  'P1 · D3 · D4 · G4')
 add('anti','Antisuyu','Toward the eastern slopes','Hacia las laderas orientales','road','hypothesis',780-364j,876-469j,53,
  'The road continues toward the eastern highlands and the forests beyond. Look for travellers carrying bundles and llamas bearing goods. Their movements evoke exchange along a network that reached far outside the valley.',
  'El camino sigue hacia las alturas orientales y los bosques más allá. Busca viajeros con bultos y llamas cargadas. Sus recorridos evocan los intercambios por una red que llegaba mucho más allá del valle.',
  'C1 · C9 · D1 · N2')
 add('qolla','Qollasuyu','The southeast road','El camino al sureste','road','land',783+411j,699+400j,50,
  'Follow this road back past Rimaqpampa and Intipampa to the great plaza. Archaeologists have studied how shrines and resting places marked the longer journey southeast toward Lake Titicaca.',
  'Vuelve por este camino hasta la gran plaza pasando por Rimaqpampa e Intipampa. Se ha estudiado cómo los santuarios y lugares de descanso marcaban el recorrido hacia el sureste, en dirección al lago Titicaca.',
  'Q1 · C1')
 add('tail','Pumaqchupan','Where two rivers meet','El encuentro de dos ríos','water','land',671.78+962.5j,684+984j,30,
  'The Saphi and the Tullumayu meet here and flow on as the Huatanay. In a story recorded by Sarmiento in 1572, this confluence was the tail of a puma. Turn around to look back along its body.',
  'Aquí se juntan el Saphi y el Tullumayu y siguen como el Huatanay. En un relato recogido por Sarmiento en 1572, esta confluencia era la cola de un puma. Date la vuelta para mirar a lo largo de su cuerpo.',
  'P1 · C1 · G1',.167)
 # 7. Water and stone
 from plan import TEQSI
 from waterworks import A,CENTRE
 from garden_profile import row
 from sacredwater import S
 from eastern import B,L
 add('teqsi','Teqsiqocha','A pool inside Qasana','Una laguna en Qasana','water','chronicle',TEQSI+10.188j,TEQSI,15,
  'Bernabé Cobo describes a pool where offerings were made inside the palace of Wayna Qhapaq. The palace belongs to a later reign. We imagine the pool here before the great hall took shape.',
  'Bernabé Cobo habla de una laguna donde se hacían ofrendas en el palacio de Wayna Qhapaq. El palacio corresponde a un reinado posterior. Imaginamos aquí la laguna antes de la construcción del gran salón.',
  'P4 · C7',.232)
 add('mutu','Mut’uchaka','Steps down to the Saphi','Escaleras al Saphi','water','stone',A(CENTRE,12.64),A(CENTRE,5.01),16,
  'Go down to the water and look to either side. Work near today’s Avenida El Sol uncovered steps and fountains beside the channel. They were covered again in 2014. The paired design here is a proposal.',
  'Baja al agua y mira a los lados. Unas obras cerca de la actual avenida El Sol sacaron a la luz escalinatas y fuentes junto al cauce. Se volvieron a cubrir en 2014. La disposición en pareja es una propuesta.',
  'P4',.316)
 add('reservoir',('Garden reservoir','Reservorio del huerto'),'Water for the terraces','Agua para los andenes','water','stone',row(111.23,25.9),row(111.23,15.754),14,
  'A dig along Pampa del Castillo revealed the remains of a reservoir. It is a clue that these terraces facing the Saphi once held crops. The size of the tank and the way water enters it are inferred.',
  'Una excavación en Pampa del Castillo reveló vestigios de un reservorio. El hallazgo indica que hubo cultivos en estos andenes frente al Saphi. Las dimensiones del depósito y su entrada de agua son hipotéticas.',
  'C7 · D4',.199)
 add('cascade',('Temple fountain','Fuente del templo'),'Water below the curve','Agua bajo la curva','water','hypothesis',S(-4.51,25.361),S(0.,20.391),10,
  'Look uphill from the lower basin and follow the channel back to the curved wall. Parts of a water system survive in the temple gardens. We propose one route the water might have taken across two levels.',
  'Desde la pila inferior, sigue el canal cuesta arriba hasta el muro curvo. En los jardines del templo se conservan partes de un sistema hidráulico. Proponemos un posible recorrido del agua entre dos niveles.',
  'C7 · Q2 · G8',.121)
 add('cabra','Cabracancha','Green stone at the corners','Piedra verde en las esquinas','stone','stone',B[6]+2.195*U(B[6]-L[6]),L[6],13,
  'Pause at the foot of the street. The large blocks at the corners are green diorite. Follow their joints until they meet the smaller limestone blocks. This change in stone may have marked an entrance to the sacred city.',
  'Detente al pie de la calle. Los grandes bloques de las esquinas son de diorita verde. Sigue sus juntas hasta las piedras calizas más pequeñas. Este cambio de piedra pudo marcar una entrada a la ciudad sagrada.',
  'C7',.059)
 add('mesa','Mesa Redonda','Three carved outcrops','Tres afloramientos tallados','stone','stone',975.11-305.964j,974.71-315.19j,20,
  'Climb between the rocks. The rounded outcrop on your left has a flat top cut with shallow steps. On the right, broad seats face toward the northern path. We can only guess what once stood on the ledges.',
  'Sube entre las rocas. A tu izquierda, el peñón redondeado tiene una cima plana con cortes escalonados. A la derecha, unos asientos anchos miran al camino del norte. Se desconoce qué hubo sobre las repisas.',
  'N2 · 12-38 · D4',.044)
 import mollo
 add('fissures','Molloqocha','Four fissures by the pool','Cuatro grietas junto al agua','cave','stone',
  mollo.LAND,mollo.LOOK,22,
  'Follow the cleft under the arch to the water. Two diagonal fissures cross two others running east to west. The pool wall has been rebuilt. The steps, water level and route of the channels are our proposal.',
  'Sigue la grieta bajo el arco hasta el agua. Dos grietas diagonales cruzan otras dos de este a oeste. El muro de la poza fue reconstruido. Las gradas, el nivel del agua y el trazado de los canales son propuestas.',
  'N2 · 12-2 · N5 · N7',.098)
 source=-1194-1198j
 add('headwater',('Upper Saphi spring','Manantial del Saphi'),'Water above the valley','Agua sobre el valle','water','land',source+U(1+.76j)*(2.27+7.419j),source,13,
  'Listen for the spring beside the trail. A survey in 2012 records a basin here, still used then by people and livestock. The masonry has no secure date. We imagined a stone lip for the falling water.',
  'Escucha el manantial junto al camino. En 2012 se registró aquí una poza que aún usaban los vecinos y su ganado. Se desconoce la fecha de los muros. Imaginamos un surtidor de piedra para la caída del agua.',
  'N2 · 12-59 · G1',.157)
 # 8. A clockwise walk around some of the districts in Garcilaso VII.8.
 from cantua import inside as verge
 from tococachi import B,bank
 from cayao import TOWN,PLOT,PA,SOURCE,SA
 from outlets import A as spout
 from relief import river_at
 add('kantuta','Kantutpata','The flowering terrace','El andén en flor','garden','chronicle',verge(32.381,-2.279),39.55-395.25j,22,
  'Stand still near the hanging flowers to watch for a giant hummingbird. Garcilaso recalled tall kantuta shrubs between Qolqanpata and Pumakurku. We chose this slope for his Cantutpata.',
  'Detente cerca de las flores colgantes para ver al picaflor gigante. Garcilaso recordaba grandes matas de kantuta entre Qolqanpata y Pumakurku. Elegimos esta ladera para su Cantutpata.',
  'C10 · C8 · G5 · G6',.137)
 add('diorite',('Terrace walls','Muros de andén'),'Two layers of stone','Dos capas de piedra','stone','stone',bank(34.7,19.6),bank(40.7,14.22),15,
  'Look below the cap of lighter stone. In San Blas, Agurto saw later walls crossing older terraces of green diorite. In places the builders set their new courses directly on the earlier ones.',
  'Mira bajo la hilada de piedra más clara. En San Blas, Agurto observó que los muros más tardíos cruzaban andenes de diorita verde. En ciertos tramos las nuevas hiladas descansaban sobre las antiguas.',
  'D4',.149)
 add('michosamaro','Michosamaro','A story in stone','Una historia en piedra','shrine','hypothesis',B(-6.76,6.71),B(3.58,3.93),12,
  'Cobo tells of a companion of Manco Qhapaq who turned to stone at the foot of this hill. He also places a house of thunder in this district. We brought the two stories together in one courtyard.',
  'Cobo cuenta que un compañero de Manco Qhapaq se convirtió en piedra al pie de este cerro. También sitúa una casa del trueno en el barrio. Reunimos las dos historias en un mismo patio.',
  'Q5 · C9',.087)
 p,u,w,d=TOWN[1]
 add('qoripata','Qoripata','Beyond the river','Más allá del río','house','stone',p+u*complex(-1.288,d*.5+5.877),p,16,
  'Pass through the stone doorway and look back. Excavations at Qoripata revealed rough masonry and rows of rectangular blocks. Here we tried a frontage of fitted blocks with simpler walls around the yard.',
  'Cruza la portada y mira atrás. En Qoripata se hallaron muros rústicos e hiladas de bloques rectangulares. Aquí ensayamos una fachada de bloques labrados y muros más sencillos en torno al patio.',
  'D4 · C7',.11)
 add('cayao','Cayaopuquiu','Opposite Cayaucachi','Frente a Cayaucachi','water','chronicle',SOURCE+SA*6.54j,SOURCE,14,
  'Listen to the water falling into the basin. Cobo describes a spring facing the settlement, on a slope by the river. We imagined this outlet and the path that leads down to the water.',
  'Escucha el agua que cae a la poza. Cobo describe un manantial frente al poblado, en la ladera junto al río. Imaginamos el surtidor y la senda que baja hasta el agua.',
  'Q5 · C8',.155)
 add('tincalla','Tincalla','Ten stones','Diez piedras','stone','chronicle',PLOT+PA*complex(-1.87,4.392),PLOT+PA*(-.04-1.6j),13,
  'Circle the stones and count them. Cobo names ten stones at Cayaucachi among the sacred places along the ritual lines called ceques. The number comes from his list. Their shapes and spacing are our own.',
  'Rodea las piedras y cuéntalas. Cobo menciona diez piedras en Cayaucachi entre los lugares sagrados de las líneas rituales llamadas ceques. El número procede de su lista. La forma y la disposición son nuestras.',
  'Q5 · C7 · C8',.204)
 add('chaquillchaca','Chaquillchaca','Two silver snakes','Dos culebras de plata','water','chronicle',spout(1.52,11.29),spout(.0,1.34),17,
  'Garcilaso calls two buried channels along the Kuntisuyu road Collquemachachuay for their snaking course. Cobo gives a similar name to a spring by Puquin. They may describe different places.',
  'Garcilaso llama Collquemachachuay a dos caños que serpenteaban bajo tierra junto al camino al Kuntisuyu. Cobo da un nombre similar a una fuente al pie de Puquin. Quizá sean lugares distintos.',
  'C10 · Q5 · C8',.127)
 def approach(z,x):
  p,_,_,u=river_at(SAPHI,z)
  return p-u*x*1j
 add('huacapuncu','Huacapuncu','Gate of the sanctuary','La puerta del santuario','road','chronicle',approach(-312.7,8.912),approach(-297.,2.12),23,
  'Follow the wide street and the Saphi down to the great square. Garcilaso called their entrance to the city the gate of the sanctuary. A house sale in 1619 still names this district as Guacapongo.',
  'Sigue la calle ancha y el Saphi hasta la plaza mayor. Garcilaso llamó puerta del santuario a la entrada de ambos a la ciudad. Una venta de casas de 1619 aún registra el barrio como Guacapongo.',
  'C10 · C8 · C7',.134)
 # 9. People's work. The settings of these activities are interpretive.
 add('yachay','Yachaywasi','A lesson in knots','Una lección con nudos','knots','chronicle',-141.122-77.592j,-145.461-76.301j,12,
  'Garcilaso places teachers behind the palaces. We imagine a lesson here. On this sample khipu every fifth cord adds up the previous four. The first group gives 126 + 85 + 52 + 38 = 301.',
  'Garcilaso sitúa a los maestros detrás de los palacios. Aquí imaginamos una lección. En este khipu de ejemplo, cada quinta cuerda suma las cuatro anteriores. El primer grupo da 126 + 85 + 52 + 38 = 301.',
  'C11 · W1 · C7',0.23)
 add('frame',('Roof frame','Armazón del techo'),'Thatching at Qasana','Un techo de paja en Qasana','rafters','hypothesis',-97.652-13.354j,-91.135-6.228j,14,
  'Look up at the bare rafters, then at the thick eaves next door. Garcilaso describes timbers lashed together with grass ropes. We have imagined this stage of work on an earlier hall at Qasana.',
  'Mira las vigas al descubierto y luego el grueso alero de al lado. Garcilaso describe maderos atados con sogas de paja. Imaginamos esta etapa de la obra en un salón temprano de Qasana.',
  'W6 · P4 · C7',-0.124)
 add('herd',('Alpaca pasture','Pastizal de alpacas'),'Fleece in many colours','Vellones de muchos colores','alpaca','hypothesis',274.867+593.693j,272.190+600.290j,19,
  'Approach slowly in daylight. Watch the ears turn and heads rise. Guaman Poma wrote of young herders tending flocks and learning to spin. We imagined the girl watching these alpacas by the river.',
  'Acércate despacio de día. Observa cómo giran las orejas y se alzan las cabezas. Guaman Poma cuenta que las jóvenes cuidaban los rebaños y aprendían a hilar. Imaginamos a esta pastora con sus alpacas junto al río.',
  'W4 · W3 · D8',0.239)
 add('spindle',('Drop spindle','Huso'),'Drawing out a thread','De la fibra a la hebra','spindle','hypothesis',726.353+110.167j,722.192+109.940j,13,
  'Keep a little distance to see the spindle drop and turn. A small weight called a whorl keeps it spinning. Garcilaso remembered seeing women work as they walked from one neighbourhood to another.',
  'Guarda cierta distancia para ver cómo baja y gira el huso. Un pequeño peso llamado tortero lo mantiene en movimiento. Garcilaso recordaba a mujeres que hilaban al caminar de un barrio a otro.',
  'W3 · D1 · D8',0.2159)
 add('loom',('Upright loom','Telar vertical'),'Across the warp','A través de la urdimbre','weft','hypothesis',155.478+402.041j,152.481+405.019j,13,
  'Follow one taut thread down from the crossbar. It disappears into the cloth where coloured yarn crosses the warp. Guaman Poma described older women weaving for the community. We chose the upright frame and pattern.',
  'Sigue un hilo tenso desde el travesaño. Desaparece en el tejido donde la trama de color cruza la urdimbre. Guaman Poma cuenta que las mujeres mayores tejían para la comunidad. Elegimos el telar vertical y el diseño.',
  'W3 · D1 · D5 · D8',0.1465)
 add('batan','Batán','The rocking stone','El vaivén de la piedra','mill','hypothesis',-259.586+158.114j,-262.003+161.785j,13,
  'Watch from the edge of the patio in daylight. The miller rocks a curved stone, pauses and draws the maize back under it. Garcilaso describes this gesture from memory. The kitchen is imagined.',
  'Observa de día desde el borde del patio. La mujer mueve una piedra curva de lado a lado, hace una pausa y vuelve a reunir el maíz debajo. Garcilaso recuerda este gesto. La cocina es imaginada.',
  'W5 · D1',0.2638)
 add('stove',('Hearth','Fogón'),'Maize over the fire','Maíz al fuego','pot','hypothesis',335.191-339.916j,336.150-343.477j,8,
  'Look for the two sticks at the mouth of the stove. Cobo describes pushing them in as they burn. Garcilaso calls boiled maize mote. We imagined a pot of it simmering here by the door.',
  'Fíjate en los dos palitos en la boca del fogón. Cobo cuenta que se empujaban hacia dentro a medida que ardían. Garcilaso llama mote al maíz cocido. Imaginamos una olla de mote hirviendo junto a la puerta.',
  'W7 · D7 · W5 · D9',0.271)
 add('urpu','Urpu','A jar for aqha','Una vasija para la aqha','jar','hypothesis',G(100.686,-29.244),G(105.01,-29.365),11,
  'Find the two handles and the little head on the shoulder. Large jars for aqha, a maize beer, had pointed bases that could sit in the earth. The painted patterns here are our own.',
  'Busca las dos asas y la cabecita en el hombro de la vasija. Los grandes urpus para la aqha, una chicha de maíz, tenían una base en punta que se podía hincar en el suelo. Los diseños pintados son nuestros.',
  'W2 · D1',0.2435)
 # 10. Under the eaves. Each example is a proposal for a particular room.
 add('threshold',('One room','Un solo ambiente'),'A house beside the fields','Una casa junto a los cultivos','cottage','hypothesis',-818.367+150.037j,-818.070+155.234j,10,
  'Walk in through the low doorway. The whole house fits in one room. Cobo describes separate buildings with small entrances. Here we have set the earth walls on a stone base.',
  'Entra por el vano bajo. Toda la casa cabe en una habitación. Cobo describe construcciones separadas con entradas pequeñas. Aquí levantamos los muros de tierra sobre un zócalo de piedra.',
  'H1 · D7 · D9',0.057)
 add('thatch',('Grass roof','Techo de ichu'),'Look up at the ridge','La cumbrera desde dentro','tie','chronicle',-208.117+379.465j,-211.299+375.685j,8,
  'Follow a sloping pole up to the peak. Cobo describes a lattice of cane or twigs tied to the roof timbers. It supported a deep cover of ichu grass. We chose the spacing of these poles.',
  'Sigue con la vista un palo inclinado hasta la cumbrera. Cobo describe un entramado de cañas o ramas atado a las vigas. Sostenía una capa gruesa de ichu. La separación de los palos es una propuesta.',
  'H1 · W6',-0.103)
 add('door',('Cane screen','Cañizo'),'A door you could lift','Una puerta que se podía alzar','canes','chronicle',507.384-54.600j,511.486-54.738j,7,
  'The cane panel leans against the wall, ready to cover the doorway. Cobo says people propped stones against it when they left a house empty. We have placed it to one side so you can enter.',
  'El cañizo descansa contra el muro, listo para tapar el vano. Cobo cuenta que al dejar la casa sola se apoyaban piedras contra el cañizo. Aquí lo dejamos a un lado para que puedas entrar.',
  'H1 · D7',0.19)
 add('chusi','Chusi','Half bed, half cover','Una manta para dos usos','fold','chronicle',-77.579+267.367j,-75.841+271.054j,7,
  'Look for the fold in the thick wool blanket. Cobo says people in the highlands slept on one half and drew the other over them from the foot of the bed. Sometimes a family shared a single chusi.',
  'Busca el doblez de la manta gruesa de lana. Según Cobo, en la sierra se dormía sobre una mitad y se doblaba la otra desde los pies para cubrirse. A veces toda la familia compartía un solo chusi.',
  'D7',0.278)
 add('cuy','Cuy','A rustle by the door','Un ruido junto a la puerta','cavy','hypothesis',-514.244+112.391j,-510.121+112.924j,6,
  'Approach the screen slowly. Garcilaso and Cobo mention guinea pigs raised indoors. Cobo noticed their soft coats and quiet calls. We imagined where these two would shelter when a puma came in.',
  'Acércate despacio al cañizo. Garcilaso y Cobo mencionan la crianza de cuyes dentro de las casas. Cobo se fijó en el pelo suave y la voz tenue. Imaginamos dónde se refugiarían estos dos al entrar un puma.',
  'H2 · H1',0.278)
 add('kero','Kero','Two cups for a toast','Dos vasos para brindar','twins','hypothesis',98.852-106.130j,97.811-102.748j,7,
  'Find two wooden cups on a stone bench. Garcilaso says a host brought a matched pair so both could drink equal measures. On one bench we put a little jar with a face, in the older Killke style.',
  'Busca dos vasos de madera. Garcilaso cuenta que quien convidaba llevaba dos vasos iguales para que ambos bebieran la misma cantidad. En un banco pusimos una vasija con rostro del antiguo estilo Killke.',
  'H3 · H4 · D9',0.241)
 add('dish',('Bird dish','Plato con ave'),'A bird at the rim','Una cabeza en el borde','rim','hypothesis',-329.158+279.127j,-330.620+276.996j,6,
  'Look down at the cloth by the jars. A tiny bird’s head projects from the edge of a shallow dish. A painted ceramic example from Peru measures 16.5 cm across. We imagined this gathering in the courtyard.',
  'Mira el tejido junto a las vasijas. Del borde de un plato poco profundo asoma una cabecita de ave. Un ejemplar peruano de cerámica pintada mide 16,5 cm de ancho. Imaginamos esta reunión en el patio.',
  'H5',0.374)
 add('pirua','Pirua','Measuring the maize','La cuenta del maíz','orones','chronicle',190.093+250.966j,191.614+254.076j,6,
  'Follow the aisle to the square holes in the bins. They showed how much maize remained. Garcilaso saw bins of earth and straw in the former Aqllawasi. We chose this room and the spacing of the holes.',
  'Avanza por el pasillo hasta las aberturas cuadradas. Indicaban cuánto maíz quedaba. Garcilaso vio depósitos de barro y paja en el antiguo Aqllawasi. La sala y la distancia entre las aberturas son propuestas nuestras.',
  'H6 · C7',0.137)
 # 11. A selection across several ceques. Neither the order of these
 # visits nor the lines between them purport to trace a ceremonial route.
 import ceques as H
 def stop(code,name,en,es,kind,start,radius,note,nota,refs):
  p,u,x,target,pitch=start
  add(code,name,en,es,kind,'chronicle',p+u*x,p+u*target,radius,note,nota,refs,pitch)
 stop('nina','Nina','A fire beside the temple','Fuego junto al templo','brazier',
  (H.FIRE,SUN_U,-2.416-2.215j,.602-.639j,.23),8,
  'Nina means fire. Cobo says the fire for offerings came from a brazier made of a single stone beside the Temple of the Sun. We have imagined its shape and its place along this wall.',
  'Nina significa fuego. Según Cobo, el fuego para las ofrendas se tomaba de un brasero de una sola piedra junto al Templo del Sol. Imaginamos su forma y su lugar junto a este muro.',
  'P6 · P7')
 stop('racramirpay','Racramirpay','An ally in the air','Un aliado en el aire','aperture',
  (H.WINDOW,H.ALONG,-.391-1.977j,.204-.226j,.101),6,
  'Look at the stone in the window. In a story recorded by Cobo, a man appeared in the air to help Inka Yupanqui in battle. Back in Cusco he sat in a window and turned to stone. We chose this wall.',
  'Mira la piedra en la ventana. En un relato recogido por Cobo, un hombre apareció en el aire para ayudar al inka Yupanqui en una batalla. Al volver al Cusco se sentó en una ventana y se convirtió en piedra. Elegimos este muro.',
  'P6 · C7')
 stop('canchapacha','Canchapacha','Water in the lane','Agua en el callejón','spring',
  (H.LANE,1j*MAIN_U,-1.597+3.168j,.061+.722j,.226),6,
  'Listen for water spilling into the basin. Cobo places this spring in the street of Diego Maldonado, a name from colonial Cusco. We chose this passage near Hatun Kancha and imagined the stone channel.',
  'Escucha el agua que cae en la pila. Cobo sitúa esta fuente en la calle de Diego Maldonado, un nombre del Cusco colonial. Elegimos este paso junto a Hatun Kancha e imaginamos el canal de piedra.',
  'P6 · C7 · C8')
 stop('ticicocha','Ticicocha','The spring of Mama Ocllo','La fuente de Mama Ocllo','basins',
  (H.COURT,MAIN_U,-2.687+7.336j,-.112+2.543j,.206),8,
  'Follow the water up to the second pool. Cobo links a spring inside the later house of Maldonado to Mama Ocllo. People came to ask her for help. The two pools and their stonework are our proposal.',
  'Remonta el agua hasta la segunda poza. Cobo vincula con Mama Ocllo una fuente dentro de la casa que más tarde fue de Maldonado. La gente acudía a pedirle ayuda. Proponemos dos pozas y un canal de piedra.',
  'P6 · C7 · C8')
 stop('punui','Puñui','A prayer for sleep','Un ruego por el sueño','sleep',
  (H.FLAT,MAIN_U,1.718+4.149j,-4.18-6.622j,.147),6,
  'A little patch of level ground could be sacred. Cobo says people came here to pray for those who could not sleep, and to ask that they might wake again. We placed it near the two springs.',
  'Un llano pequeño podía ser sagrado. Según Cobo, aquí se rogaba por quienes no podían dormir y se pedía no morir durante el sueño. Lo situamos cerca de las dos fuentes.',
  'P6 · C7')
 stop('nan','Ñan','For those who travelled','Por los caminantes','wayout',
  (H.ROAD,H.BANK_U,-2.18-1.076j,24.-1.96j,.108),13,
  'Face northwest. Cobo mentions a sacred place in the plaza where people took the road to Chinchaysuyu. They made offerings for travellers and for the road itself, so it would hold firm.',
  'Mira al noroeste. Cobo sitúa un lugar sagrado en la plaza donde se tomaba el camino al Chinchaysuyu. Se hacían ofrendas por los caminantes y por el camino mismo, para que no se derrumbara.',
  'P6 · P8 · C10')
 stop('root','Çapi','A root for Cusco','La raíz del Cusco','root',
  (H.ROOT,H.BANK_U,-3.181-2.927j,-1.328-.46j,.079),9,
  'Follow the great root of the queuña. Cobo records a belief that Cusco grew from such a root and depended on it for survival. Rowe identifies the tree. We chose this spot beside the Saphi.',
  'Sigue la gran raíz de la queuña. Cobo recoge la creencia de que de una raíz así nació el Cusco y que gracias a ella se conservaba. Rowe identifica el árbol. Elegimos esta orilla del Saphi.',
  'P6 · P7 · G7')
 stop('marcatampu','Marcatampu','Round stones on the hill','Piedras redondas en el cerro','pebbles',
  (H.STONES,H.HILL_U,-1.967-3.83j,.06-.531j,.145),9,
  'Cobo places a group of round stones at Qarmenqa, near today’s Santa Ana. He says Inka Yupanqui chose them as a shrine. Albornoz describes the site differently. We chose three stones for this terrace.',
  'Cobo sitúa unas piedras redondas en Qarmenqa, cerca de la actual Santa Ana. Según él, el inka Yupanqui las escogió como adoratorio. Albornoz da otra versión. Aquí imaginamos tres piedras.',
  'P7 · P6 · C10')
 # 12. Two of these places have been proposed for the same named
 # shrine. Describe the actual finds and let a visitor compare them.
 import wind,rodadero,waka,saykuska
 add('pukamarka','Pukamarka','A pair of courts','Dos patios vecinos','paired','stone',
  G(64.576,-18.153),G(72.354,-11.114),10,
  'Four buildings face this courtyard. Go through the gate and look for a second group of four along the lane. Surviving walls suggest the pattern. The rooms, doorways and roofs are our reconstruction.',
  'Cuatro edificios dan a este patio. Cruza la portada y busca en el callejón otro grupo de cuatro. Los muros conservados sugieren este patrón. Proponemos la distribución de cuartos, puertas y techos.',
  'S1 · S2 · C7',.149)
 add('chucuylla','Chucuylla','An image of thunder','Una imagen del trueno','thunder','chronicle',
  G(100.26,-11.952),G(100.26,-7.877),7,
  'Cobo names an image of thunder at Pukamarka. What was it made of? At another temple he describes cloth woven so tightly that figures stood upright. That detail inspired the figure on this stone ledge.',
  'Cobo nombra una imagen del trueno en Pukamarka. ¿De qué estaba hecha? En otro templo describe figuras de tejido tan apretado que se tenían en pie. Ese detalle inspiró la figura sobre esta repisa de piedra.',
  'S3 · S2 · P6',.046)
 add('cuzcocalla','Cuzcocalla','The stones that came to life','Piedras que cobraron vida','company','chronicle',
  wind.entry(-3.831,-9.379),wind.STREET,7,
  'In one story, stones came to life to help defend Cusco. Cobo lists a group of these pururaucas in a street leading to the plaza. We chose this entrance and imagined the number and shape of the stones.',
  'En un relato, unas piedras cobraron vida para ayudar a defender el Cusco. Cobo sitúa un grupo de estos pururaucas en una calle que sale a la plaza. Elegimos esta entrada e imaginamos el número y la forma de las piedras.',
  'S4 · P6 · C7',.211)
 add('guayra','Guayra','Offerings to the wind','Ofrendas al viento','windpit','chronicle',
  north_at(21.65,27.566),wind.PIT,6,
  'Look beside the gate. Cobo says people buried offerings in a pit at Qasana so the wind would do no harm. Albornoz places a wind shrine at the fortress. The two may have been different places.',
  'Mira junto a la portada. Según Cobo se enterraban ofrendas en un hoyo de Qasana para que el viento no hiciera daño. Albornoz sitúa un adoratorio del viento en la fortaleza. Tal vez fueran dos lugares distintos.',
  'S5 · P6 · C7',.327)
 add('andasaya','Andasaya','A lord turned to stone','Un señor hecho piedra','lord','chronicle',
  q_at(53.194,81.242),wind.LORD,8,
  'At Qolqanpata the Andasaya community honoured a stone. Cobo records a story that a lord had turned into it. He gives a later house as a landmark. We imagined this block in the upper courtyard.',
  'En Qolqanpata el ayllu de Andasaya veneraba una piedra. Cobo recoge el relato de un señor que se convirtió en ella. Da como referencia una casa posterior. Imaginamos este bloque en el patio alto.',
  'S6 · P6 · C7',.164)
 add('tianas','Tianas','Two seats in the rock','Dos asientos en la roca','seats','stone',
  rodadero.pt1(-11.292,6.21),rodadero.pt1(-6.836,2.07),10,
  'Two rectangular seats were cut into the rock above these terraces. Nearby, excavators found ash and camelid bones in a well or basin. Zegarra thought the shrine of Guamancancha might be close by.',
  'Se tallaron dos asientos rectangulares en la roca sobre estos andenes. Cerca se hallaron ceniza y huesos de camélidos en un pozo o fuente. Zegarra propuso que el adoratorio de Guamancancha pudo estar por aquí.',
  'S8 · S7 · G1',.147)
 add('wakas','Wakas II','An offering among the rocks','Una ofrenda entre las rocas','gift','stone',
  waka.EK-waka.EN*1.213j,waka.P,9,
  'Look for quartz, silver beads and shell near the rock. Excavators found them with ash and charcoal in disturbed soil. Esenarro proposed this enclosure as Guamancancha. Compare it with the two seats on Suchuna.',
  'Busca cuarzo, cuentas de plata y concha junto a la roca. Se hallaron con ceniza y carbón en un contexto alterado. Esenarro propuso este recinto como Guamancancha. Compáralo con los dos asientos de Suchuna.',
  'S7 · S8 · G1',.162)
 add('grande','Chinkana Grande','Below the limestone','Bajo la caliza','hollow','stone',
  saykuska.O+saykuska.R*(15.732+.68j),saykuska.O+saykuska.R*(1.+.68j),13,
  'Follow the opening under the rock. Excavators drained a chamber on the northeast side. Its shape here is conjectural. A story tells of a tunnel all the way to Qorikancha. No such passage has been confirmed.',
  'Entra por la abertura bajo la roca. Al noreste se desaguó una cámara. Su forma aquí es hipotética. Un relato habla de un túnel que llegaba hasta Qorikancha. No se ha confirmado ese pasadizo.',
  'S7 · G1 · D4',.127)
 # 13. From the higher basin to the Puqro terraces.
 import suchuna,mollo,huallata,puqro_plan
 add('slabs',('Suchuna channel','Canal de Suchuna'),'Water under the path','Agua bajo el camino','lids','hypothesis',
  -297.729-1195.944j,-300.434-1193.315j,7,
  'Follow the dry channel with your eye. It disappears under a row of stone slabs and resumes on the other side of the path. Our channel follows a line on the plan. We chose where the path crosses it and how to cover it.',
  'Sigue con la mirada el canal seco. Desaparece bajo una hilera de losas y continúa al otro lado del camino. Seguimos la línea del plano. Elegimos el punto de cruce y la forma de cubrirlo.',
  'N4 · S7 · G1',.272)
 add('qollqa',('Suchuna storehouse','Qollqa de Suchuna'),'Two ways in','Dos entradas','warehouse','stone',
  suchuna.STORE+suchuna.ALONG*(-4.394+4.726j),suchuna.STORE+suchuna.ALONG*(-4.394-.873j),9,
  'Go in one door and come out the other. Excavators found the remains of a long, narrow storehouse near the basin. We imagined the two entrances and the goods inside. Can you find the maize?',
  'Entra por una puerta y sal por la otra. Junto a la laguna se hallaron restos de un depósito largo y estrecho. Imaginamos las dos entradas y los productos guardados. ¿Encuentras el maíz?',
  'N4 · S7 · D3 · D9',.151)
 add('mullu','Huallatapampa','Three llamas and a man','Tres llamas y un hombre','figurine','stone',
  mollo.shrine(-1.073,-.115),mollo.shrine(1.483,-.041),6,
  'The gold and silver llamas lay 22 cm apart. A third llama and a man were carved from shell. Excavators found all four buried by the rock. We imagine them on a cloth on a nearby stone table before burial.',
  'Las llamas de oro y plata estaban a 22 cm entre sí. La otra llama y el hombre se tallaron en concha. Las cuatro figuras se hallaron enterradas junto a la roca. Las imaginamos antes sobre una manta en una mesa de piedra cercana.',
  'N5 · N2 · 12-2',.103)
 add('branch',('The little pool','La poza pequeña'),'A turn in the water','Una curva en el canal','feed','hypothesis',
  huallata.at(1.436,4.284),huallata.E,7,
  'Walk upstream from the spout. The channel turns sharply before meeting the main stream. Excavations recorded a pool and side channels. We linked them by following a pair of lines on the plan.',
  'Desde el surtidor, remonta el canal. Hace un giro brusco antes de llegar al riachuelo. Las excavaciones registraron una poza y canales secundarios. Los unimos siguiendo dos líneas del plano.',
  'N6 · N7',.215)
 add('puqro','Puqro','A stream or a spring?','¿Riachuelo o manantial?','crossing','stone',
  puqro_plan.FIRST[0],puqro_plan.FIRST[1],10,
  'Look upstream from the bridge. Some researchers place the shrine of Calispuquio in this channel. Others point to the water by the rock at Huallatapampa. The stone banks survive. The bridge here is a proposal.',
  'Desde el puente mira aguas arriba. Hay quienes sitúan el adoratorio de Calispuquio en este cauce. Otros señalan la fuente junto a la roca de Huallatapampa. Quedan muros en las orillas. El puente es una propuesta.',
  'N6 · N5 · N7',.199)
 add('westbank',('West bank','Margen oeste'),'A path through the walls','Un camino entre muros','furrows','stone',
  -102.358-962.759j,-107.734-965.917j,8,
  'Climb the steps and turn right. The path bends towards the stream through a series of gaps. We followed the mapped lines of the retaining walls, then chose where to leave openings and how to reach each level.',
  'Sube las gradas y gira a la derecha. El camino baja al riachuelo por una serie de aberturas. Seguimos el plano de los muros de contención y elegimos dónde dejar pasos y cómo subir de un nivel a otro.',
  'N7 · G1',.212)
 add('panojas',('Quinoa','Quinua'),'Colour on the terraces','Color en los andenes','panicle','hypothesis',
  47.337-958.342j,41.81-959.649j,9,
  'Compare these rows in April and July. In April the grain weighs down the heads of quinoa. By July only short stalks remain. We know the shape of some terraces. What grew in each plot is an open question.',
  'Compara estas hileras en abril y julio. En abril el peso del grano inclina las panojas de quinua. En julio solo queda el rastrojo. Conocemos la forma de algunos andenes. No sabemos qué se cultivaba en cada parcela.',
  'D3 · G4 · N7',.126)
 add('turning',('Pukamuqu terraces','Andenes de Pukamuqu'),'The end of a wall','El extremo de un muro','landing','stone',
  70.197-979.953j,72.603-985.271j,10,
  'Climb the short flight beside the enclosure. A narrow landing looks across the fields. The plan preserves the turn of the wall here. We left the space open to the sky because we cannot tell if it had a roof.',
  'Sube la escalera corta junto al recinto. Desde el descanso estrecho se ven las chacras. El plano conserva el quiebre del muro. Dejamos el espacio a cielo abierto porque se desconoce si tuvo techo.',
  'N7 · G1',.227)
 assert len(stops)==104
 assert len({item['id'] for item in stops})==len(stops)
 return stops

def build(W=None):
 stops=info()
 Path('game/data/guide.json').write_text(json.dumps(stops,ensure_ascii=False,separators=(',',':')))
 if W:
  for item in stops:
   W.record_site(item['id'],pt(item['pos']),-1j*angle(-item['yaw']))
  W.log(str(len(stops))+' stops')
if __name__=='__main__':build()
