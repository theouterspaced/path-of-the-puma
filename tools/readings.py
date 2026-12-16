"""Curated key to the evidence cited in the field notes.
Code, short title in both languages, reference, use and optional URLs.
The numbers after N2 identify entries in the dissertation's site gazetteer.
"""
import json
from pathlib import Path
OUT=Path('game/data')
src={}
def add(key,title,es_title,entry,en,es,*links):
    assert key not in src and all(s.startswith('https://') for s in links)
    src[key]=dict(key=key,title=[title,es_title],entry=entry,body=[en,es],links=links)
add('P1','A colonial account','Un relato colonial',
    'Pedro Sarmiento de Gamboa, History of the Incas (1572), ch. XXX, XXXI and LIII. Clements Markham, trans. Project Gutenberg 20218.',
    'Rebuilding the city, the temple and the ridge. Sarmiento wrote more than a century after the date of the walk. In chapter LIII the “lion city” has a tail at the confluence and a head yet to be made.',
    'La renovación de la ciudad, el templo y la loma. Sarmiento escribió más de un siglo después de la fecha del paseo. En el capítulo LIII, la ciudad tiene la cola en la confluencia y aún le falta la cabeza.',
    'https://www.gutenberg.org/ebooks/20218')
add('P2','The ushnu','El ushnu',
    'Luis R. Monteverde Sotil (2011). La configuración arquitectónica de los ushnus como espacios de libaciones y ofrendas líquidas durante el Tahuantinsuyo. Bulletin de l’IFEA 40(1), pp. 35–42, 75–76.',
    'Betanzos gives half an estado for the basin, an anonymous account one for the stone. We used about 84 cm and 1.67 m. The location, paving and extent of the gold are guesses. Neither account dates this to 1450.',
    'Betanzos da medio estado para la pila y un anónimo da uno para la piedra. Usamos unos 84 cm y 1,67 m. La ubicación, el enlosado y cuánto oro la cubría son conjeturas. Ningún relato lo fecha en 1450.',
    'https://doi.org/10.4000/bifea.1635')
add('P3','Beneath the square','Bajo la plaza',
    'N. Masini et al. (2020). Towards Urban Archaeo-Geophysics in Peru. The Case Study of Plaza de Armas in Cusco. Sensors 20(10), 2869.',
    'Ground-penetrating radar below today’s plaza gives a partial view of earlier layers. Subsurface anomalies alone cannot date the features proposed for this game.',
    'El georradar bajo la plaza actual ofrece una vista parcial de niveles anteriores. Las anomalías detectadas por sí solas no permiten fechar los elementos propuestos en el juego.',
    'https://doi.org/10.3390/s20102869')
add('P4','Sacred plazas','Las explanadas sagradas',
    'Germán Zecenarro Benavente (2017). Awkaypata. Las explanadas sagradas del Cusco incaico. Anuario de Espacios Urbanos, Historia, Cultura y Diseño.',
    'A study of the spaces around the great plaza and their ritual use. The discussion of Qasana and Qoraqora informed the long hall and the small pool in its grounds. The building sequence is uncertain.',
    'Estudio del entorno de la gran plaza y de sus usos rituales. El análisis de Qasana y Qoraqora orientó el diseño del gran salón y la pequeña poza de su recinto. La secuencia de construcción es incierta.',
    'https://doi.org/10.24275/XQEN7048')
add('P5','Reading the horizon','La lectura del horizonte',
    'Inca Garcilaso de la Vega [1609]. Comentarios reales, II, cap. XXII. B. Cobo [1653], Ch-8:7 y Cu-13:3, en J. H. Rowe (1981). Una relación de los adoratorios del antiguo Cuzco. Histórica 5(2).',
    'Garcilaso describes groups of four towers for observing the solstices. He was unsure where the observer stood. Cobo mentions pairs of markers for sowing. We leave the positions of the markers open.',
    'Garcilaso describe grupos de cuatro torres para observar los solsticios. Dudaba de dónde se situaba el observador. Cobo menciona pares de mojones para la siembra. Dejamos abierta su ubicación.',
    'https://archive.org/details/loscomentariosre01vega','https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271')
add('C1','Names and neighbourhoods','Nombres y barrios',
    'El Qosqo de los Inkas. Qosqo.com, guía de la ciudad del Cusco.',
    'A modern synthesis used for place names, neighbourhoods and palace traditions. Attributions to individual rulers and the limits of the estates require caution.',
    'Síntesis moderna usada para topónimos, barrios y tradiciones sobre palacios. Las atribuciones a cada gobernante y los límites de los recintos requieren cautela.',
    'https://www.qosqo.com/qosqoes/qosqo.shtml')
add('C2','The surviving city','La ciudad conservada',
    'UNESCO World Heritage Centre. City of Cuzco, World Heritage List 273. Qhapaq Ñan, Andean Road System, 1459.',
    'The street pattern, masonry and wider road system help locate the historic centre within a connected Andean landscape. The surviving city contains many later layers.',
    'La trama vial, los muros y la red de caminos ayudan a situar el centro en un paisaje andino interconectado. En la ciudad actual se superponen muchas épocas.',
    'https://whc.unesco.org/en/list/273/','https://whc.unesco.org/en/list/1459/')
add('C3','Shaping stone','El trabajo de la piedra',
    'Jean-Pierre Protzen (1983). Inca Quarrying and Stonecutting. Ñawpa Pacha 21, 183–214. University of California, Berkeley digital collection.',
    'Field observations and practical experiments informed the treatment of irregular joints, unfinished edges and the relationship between neighbouring stones.',
    'Las observaciones de campo y los ensayos prácticos orientaron la representación de juntas irregulares, bordes sin acabar y contactos entre piedras contiguas.',
    'https://digitalassets.lib.berkeley.edu/anthpubs/ucb/text/nap021-006.pdf')
add('C4','Walls and openings','Muros y vanos',
    'S. Agurto Calvo (D4), Hatun Rumiyoc, foto tras la p. 98. WMrapids, Twelve angle stone, 2021 (CC0). Trever (Q6), pp. 11–12, 30–31. Arquitectura inkásica, Qosqo.com. Piedra de los doce ángulos, Wikipedia.',
    'Agurto shows the high walls along the climb. We traced the twelve corners and several rounded projections from a photograph. Dimensions and the rest of the street are approximate. Trever discusses possible uses for the projections.',
    'Agurto muestra los altos muros de la cuesta. Trazamos los doce ángulos y varios salientes redondeados a partir de una foto. Las medidas y el resto de la calle son aproximados. Trever examina los posibles usos de los salientes.',
    'https://commons.wikimedia.org/wiki/File:Twelve_angle_stone,_2021.jpg','https://hdl.handle.net/20.500.14076/1180','https://www.qosqo.com/qosqoes/arquitectura.shtml','https://es.wikipedia.org/wiki/Piedra_de_los_doce_%C3%A1ngulos')
add('C5','The high terrace','La terraza alta',
    'Beltrán-Caballero (C7), pp. 165–167, figs. 3.54–3.56. Inca Garcilaso de la Vega [1609], VII, cap. VIII. Colcampata, Wikipedia en español.',
    'We used the dimensions of the terrace, its eleven recessed bays and the published plan as guides. The fields and roofed hall follow later testimony. Their exact layout and the age of the masonry are open questions.',
    'Las dimensiones del andén, sus once hornacinas y el plano publicado orientan la propuesta. La chacra y el galpón siguen testimonios posteriores. La distribución y la fecha de los muros son inciertas.',
    'https://upcommons.upc.edu/handle/2117/95148','https://archive.org/details/loscomentariosre02vega/page/253/mode/2up','https://es.wikipedia.org/wiki/Colcampata')
add('C6','A street name','El nombre de una calle',
    'Beltrán-Caballero (C7), pp. 165, 178. Inca Garcilaso de la Vega [1609], VII, cap. VIII. Calle Pumacurco, Wikipedia en español.',
    'A street climbs from the eastern compounds towards the ridge. One interpretation gives it the role of a puma’s backbone. Garcilaso records a different explanation of the name.',
    'Una calle sube desde los recintos del este hacia la loma. Según una interpretación sería la columna vertebral de un puma. Garcilaso recoge otra explicación del nombre.',
    'https://upcommons.upc.edu/handle/2117/95148','https://archive.org/details/loscomentariosre02vega/page/254/mode/2up','https://es.wikipedia.org/wiki/Calle_Pumacurco')
add('C7','Streets and water','Calles y agua',
    'José Alejandro Beltrán-Caballero (2013). Agua y forma urbana en la América precolombina. El caso del Cusco como centro del poder inca. Tesis doctoral, UPC, caps. 3–4.',
    'Measurements, remains and proposed reconstructions inform the main streets, the courtyards near the temple, the eastern compound and the river channels. The arrangement of the rooms is a hypothesis.',
    'Las medidas, los vestigios y las propuestas de restitución orientan el trazado de las calles, los patios junto al templo, el recinto oriental y los cauces. La distribución de los edificios es una hipótesis.',
    'https://upcommons.upc.edu/handle/2117/95148')
add('C8','Names in the archives','Nombres en los archivos',
    'Lorena Tord Velasco (2024). Los barrios incas en el Cusco del siglo XVI y el Inca Garcilaso de la Vega. Un estudio de toponimia. Histórica, 48(2).',
    'A comparison of place names in Garcilaso with early colonial records. Some names continued in parish and property documents. Their use in the sixteenth century does not fix the boundaries of earlier districts.',
    'La autora coteja los topónimos de Garcilaso con documentos coloniales tempranos. Varios nombres perduraron en parroquias y escrituras. Su uso en el siglo XVI no define los límites de los barrios más antiguos.',
    'https://doi.org/10.18800/historica.202402.001')
add('C9','The route east','La ruta oriental',
    'Rodrigo Torres Huaman (2023). Nuevas evidencias y alcances del camino al antisuyo, sub tramo Abra Ccorao-Pisaq-Paucartambo. El Antoniano 9 (2), pp. 22–24.',
    'Torres cites Hyslop on widths of 3 to 5 m along the road leaving Cusco (p. 22). On p. 23 he discusses Amado’s proposal to place Michosamaro at the church and square of San Blas.',
    'Torres cita a Hyslop sobre anchos de 3 a 5 m en tramos a la salida del Cusco (p. 22). En la p. 23 recoge la propuesta de Amado de ubicar Michosamaro en la iglesia y plazoleta de San Blas.',
    'https://revistas.unsaac.edu.pe/index.php/anto/article/download/1578/1821')
add('C10','A walk around Cusco','Una vuelta por el Cusco',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, libro VII, caps. VIII y XI. Notas de H. H. Urteaga, Lima, 1919, tomo II, pp. 253–255, 263.',
    'Garcilaso walks his readers around the districts, recalling the flowers at Cantutpata and two buried watercourses near Chaquillchaca. Writing in Spain, he combines memories of his youth with accounts of an earlier city.',
    'Garcilaso recorre los barrios y recuerda las flores de Cantutpata y los dos caños de Chaquillchaca. Escribió en España y combinó memorias de su juventud con lo que le contaron del Cusco más antiguo.',
    'https://archive.org/details/loscomentariosre02vega')
add('C13','Paired halls','Salas en parejas',
    'Beltrán-Caballero (C7), pp. 128–132, figs. 3.20–3.23. R. Pilco (2004), plano en Y. M. Valdez Quispe (2023), Caracterización de cerámica colonial del sitio arqueológico Kusikancha, UNSAAC, fig. 8. Romeritos 402, foto actual.',
    'Pilco distinguishes Inka walls from later work in reused stone. We followed a proposed layout of paired rooms. A double-jamb door survives on Romeritos near the temple. Its dimensions and distance from the corner are estimates.',
    'Pilco distingue los muros inkas de obras posteriores con piedras reutilizadas. Seguimos una propuesta de salas en parejas. En Romeritos, cerca del templo, queda una portada de doble jamba. Estimamos sus medidas y su distancia a la esquina.',
    'https://upcommons.upc.edu/handle/2117/95148','https://hdl.handle.net/20.500.12918/7809','https://unaytambocusco.com/galeria/')
add('C14','A narrow passage','Una calleja angosta',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, IV, caps. I–II. Lima, 1919, tomo II, pp. 3–6. Beltrán-Caballero (C7), pp. 150, 154–156, 192.',
    'Garcilaso says porters brought supplies as far as the second door. He recalls workshops along a passage wide enough for two people. We chose its course, width and position within Hatun Kancha. The account is later than 1450.',
    'Según Garcilaso, los porteros llevaban provisiones hasta la segunda puerta. Recuerda talleres a ambos lados de una calleja para dos personas. Propusimos su trazo, anchura y ubicación en Hatun Kancha. El relato es posterior a 1450.',
    'https://archive.org/details/loscomentariosre02vega/page/5/mode/2up','https://upcommons.upc.edu/handle/2117/95148')
add('C15','The doorway on Loreto','La portada de Loreto',
    'José Alejandro Beltrán-Caballero (2013), C7, pp. 150–157, 192 n. 35, figs. 3.40, 3.47–48. Calle Loreto, Cusco.',
    'The plan places the door about 64 m from the Maruri corner. We used the photographs to estimate the courses of stone and the taper of the opening. Its dimensions, its use in 1450 and the layout beyond the wall remain uncertain.',
    'El plano sitúa la portada a unos 64 m de la esquina de Maruri. Las fotos orientan la altura de las hiladas y el estrechamiento del vano. Son inciertos sus medidas, su uso en 1450 y el trazado tras el muro.',
    'https://upcommons.upc.edu/handle/2117/95148')
add('D1','Cloth and daily work','Tejidos y vida diaria',
    'Mark Cartwright. Daily Life in the Inca Empire (2016) and Inca Textiles (2015). World History Encyclopedia.',
    'Broad context for clothing, weaving, food and exchange. The people and activities in each courtyard are imagined. Their numbers are a design choice.',
    'Contexto general de la indumentaria, los tejidos, los alimentos y el intercambio. Se han imaginado las personas y actividades de cada patio. La cantidad responde al diseño.',
    'https://www.worldhistory.org/article/953/daily-life-in-the-inca-empire/','https://www.worldhistory.org/article/791/inca-textiles/')
add('D5','Cloth and dress','Paños y prendas',
    'Elena Phipps (2004). Garments and Identity in the Colonial Andes, pp. 18–23, fig. 22. The Metropolitan Museum of Art, Tunic with Diamond Band, 1982.365.',
    'Guaman Poma drew an upright loom around 1615. To make a tunic, a weaver turned the cloth a quarter turn and folded it at the shoulders. The example dates to 1460–1540. The motifs and gestures are our own.',
    'Guaman Poma dibujó un telar vertical hacia 1615. Para hacer una túnica se daba un cuarto de vuelta al paño y se doblaba por los hombros. La pieza data de 1460–1540. Los diseños y gestos son nuestros.',
    'https://www.metmuseum.org/met-publications/the-colonial-andes-tapestries-and-silverwork-1530-1830','https://www.metmuseum.org/art/collection/search/314528')
add('D6','Hair and headwear','Cabello y tocados',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, VII, cap. IX, y VIII, cap. XIII. Lima, 1919, tomo II, pp. 256–257, 348.',
    'Garcilaso describes long, loose hair, narrow bands and regional styles of headwear. We varied these details. We lack evidence to link a particular pattern to a community here in 1450.',
    'Garcilaso describe el cabello largo y suelto, las cintas estrechas y los tocados regionales. Variamos estos detalles. Faltan datos para asociar un diseño a un grupo local en 1450.',
    'https://archive.org/details/loscomentariosre02vega/page/348/mode/2up')
add('D7','Inside the house','Dentro de la casa',
    'Bernabé Cobo (1653). Historia del Nuevo Mundo, libro XIV, caps. III–IV. Obras, ed. F. Mateos, tomo II, Madrid, 1956, pp. 242–244.',
    'Cobo describes highland families sleeping on a thick wool blanket called a chusi. They folded half of it back over their feet. He also mentions cane door screens and large storage jars. His account dates from two centuries later.',
    'Cobo describe a familias serranas que dormían sobre una manta gruesa de lana llamada chusi. Doblaban la mitad sobre los pies para cubrirse. También menciona cañizos para cerrar las puertas y grandes tinajas. Escribió dos siglos después.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653')
add('D9','Killke pottery','Cerámica Killke',
    'B. S. Bauer & C. Stanish (1990). Killke and Killke-Related Pottery from Cuzco, Peru. Fieldiana, Anthropology 15, figs. 1, 4, 5, 9, 10. Covey et al. (P9), p. 495.',
    'An Inca community at Ak’awillay still used earlier pottery styles. We drew five shapes to the catalogue heights. The paint, the small features of the face and the use of these vessels in Cusco in 1450 are conjectural.',
    'Una comunidad inca de Ak’awillay seguía usando cerámica de estilos anteriores. Modelamos cinco formas con las alturas del catálogo. La pintura, los rasgos del rostro y el uso de estas vasijas en el Cusco de 1450 son conjeturas.',
    'https://doi.org/10.5962/bhl.title.5262','https://archive.org/details/killkekillkerela15baue','https://doi.org/10.15184/aqy.2024.236')
add('D2','The kancha','La kancha',
    'J. Huarcaya & M. Cornejo (2026). Evaluando el edificio kancha y la población del sitio inka de Pueblo Viejo de Cumias (Yauyos, Perú). Arqueología 32(1), 16744.',
    'A comparative study from outside Cusco. Its discussion of courtyard forms cites Vargas (2007) on Kusikancha. Neither the number of rooms nor household size can be transferred directly to the capital.',
    'Estudio comparativo fuera de Cusco. Su discusión de los patios cita a Vargas (2007) sobre Kusikancha. Ni el número de recintos ni el tamaño de los hogares pueden trasladarse directamente a la capital.',
    'https://doi.org/10.34096/arqueologia.t32.n1.16744')
add('D3','Cultivation','El cultivo',
    'M. Cartwright. Inca Food & Agriculture. Qosqo.com. Agricultura. V. Apaza et al. (2013). Catálogo de variedades comerciales de quinua en el Perú, FAO & INIA, pp. 46–51.',
    'We placed maize, potatoes and quinoa in these fields. A modern Peruvian catalogue informed the shape of the quinoa plants. The varieties grown here in 1450 and the boundaries of the plots are uncertain.',
    'En estas chacras sembramos maíz, papa y quinua. Un catálogo peruano moderno orientó la forma de la quinua. Se desconocen las variedades cultivadas aquí en 1450 y los límites exactos de las parcelas.',
    'https://www.worldhistory.org/article/792/inca-food--agriculture/','https://www.qosqo.com/qosqoes/agricultura.shtml','https://www.fao.org/4/as890s/as890s.pdf')
add('D4','Court and street sizes','Medidas de patios y calles',
    'Santiago Agurto Calvo (1980). Cusco. La traza urbana de la ciudad inca, pp. 94–98, 134–135, 143–144.',
    'Agurto recorded streets 1.6 to 5.6 m wide, nine enclosures at Kusikancha and agricultural terraces around the centre. He traces a route to Calca via Sapantiana and Chinkana Grande.',
    'Agurto documentó calles de 1,6 a 5,6 m de ancho, nueve recintos en Kusikancha y andenes agrícolas alrededor del centro. Traza una ruta a Calca por Sapantiana y Chinkana Grande.',
    'https://hdl.handle.net/20.500.14076/1180')
add('D8','Young and old','Edades y oficios',
    'Felipe Guaman Poma de Ayala (c. 1615). Nueva corónica y buen gobierno, pp. 198–211, 219–232. GKS 2232 4º, Det Kgl. Bibliotek.',
    'Guaman Poma grouped people by age and work. He drew children at play and described older women weaving cloth for the community. We imagined the ages and activities of the people here, some 165 years before he wrote.',
    'Guaman Poma agrupó a las personas por edad y oficio. Dibujó a niños que jugaban y contó que las mujeres mayores tejían para la comunidad. Imaginamos las edades y tareas de los habitantes de esta ciudad unos 165 años antes.',
    'https://poma.kb.dk/permalink/2006/poma/219/en/text/','https://poma.kb.dk/permalink/2006/poma/228/en/text/','https://poma.kb.dk/permalink/2006/poma/210/en/text/','https://poma.kb.dk/permalink/2006/poma/229/en/text/')
add('Q1','A temple plan','Una planta del templo',
    'Maxwell Rudy Montes Zuñiga (2023). Los adoratorios en el camino principal al qollasuyu en el tramo Cusco – La Raya. El Antoniano 9(2), pp. 61–62, figs. 2–4.',
    'The room areas in the text differ from those on the plan by Gasparini and Margolies. We used the drawing’s scale for the doors, niches and western curve, and checked it against the plan in C7.',
    'Las áreas del texto difieren de las del plano de Gasparini y Margolies. Para las puertas, los nichos y la curva occidental usamos la escala del dibujo y la cotejamos con el plano de C7.',
    'https://doi.org/10.51343/anto.v9i2.1581')
add('Q2','Within the precinct','Dentro del recinto',
    'Qorikancha. Qosqo.com, guía de la ciudad del Cusco.',
    'The guide describes three windows on one axis, a double jamb between two halls and three rain outlets. We estimated the lintel and drain sizes. The names given to the rooms are later interpretations.',
    'La guía describe tres ventanas en un eje, una portada de doble jamba entre dos salas y tres desagües. Estimamos las medidas del dintel y los canales. Los nombres de las salas son interpretaciones posteriores.',
    'https://www.qosqo.com/qosqoes/qorikancha.shtml')
add('Q3','Images and offerings','Imágenes y ofrendas',
    'Mark Cartwright (2014). Coricancha. World History Encyclopedia.',
    'Secondary account of dedications, the solar image and the garden. The amount, appearance and placement of metalwork in the game are proposals.',
    'Fuente secundaria sobre las dedicaciones, la imagen solar y el jardín. La cantidad, apariencia y distribución de las piezas metálicas del juego son propuestas.',
    'https://www.worldhistory.org/Coricancha/')
add('Q4','The western curve','La curva occidental',
    'Lizardo Tavera Vega. Qosqo. Arqueología del Perú.',
    'The temple diagram provides another reading of the curve and enclosure. The number and role of the rooms in published plans can differ.',
    'El plano del templo ofrece otra lectura de la curva y del recinto. La cantidad y la función de las salas varían según los planos publicados.',
    'https://arqueologiadelperu.com.ar/qosqo.htm')
add('Q5','Places of worship','Lugares de culto',
    'Bernabé Cobo (1653). Historia del Nuevo Mundo, libro XIII, caps. VII, XIII y XVI. Obras, ed. F. Mateos, tomo II, Madrid, 1956, pp. 160, 169–170, 183–185.',
    'Cobo lists sacred places along ceques, lines extending out from the solar temple. He describes the stone of Michosamaro, the ten stones at Tincalla and a spring called Cayaopuquiu. Their exact positions remain uncertain.',
    'Cobo enumera lugares sagrados a lo largo de ceques, líneas que partían del templo solar. Describe la piedra de Michosamaro, las diez de Tincalla y una fuente llamada Cayaopuquiu. Su ubicación exacta sigue en duda.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653')
add('Q6','Paint and metal','Pintura y metal',
    'Lisa Senchyshyn Trever (2005). Slithering Serpents and the Afterlives of Stones. University of Maryland, pp. 15, 29, fig. 14. J. H. Rowe (1943), pp. 30–32, in Trever, n. 37.',
    'Rowe reported gray paint and a black band beneath later whitewash. Holes by the large niches may have held metal sheets. We chose the extent of these finishes. Their date is uncertain.',
    'Rowe documentó pintura gris y una franja negra bajo un encalado posterior. Los orificios junto a los nichos grandes pudieron sujetar láminas de metal. Imaginamos la extensión de los acabados. Su fecha es incierta.',
    'https://hdl.handle.net/1903/3108')
add('Q7','The silver face','El rostro de plata',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, III, XX–XXII. Lima, 1918, I, pp. 216–222. The Met, Female Figurine, 1979.206.336.',
    'Garcilaso describes a woman’s face in silver, stars overhead and a rainbow on gold. We drew the eyes and hair from a small Inka figure. The images, their locations and their presence by 1450 are conjectural.',
    'Garcilaso menciona un rostro de mujer en plata, estrellas en el techo y un arcoíris sobre oro. Los ojos y el cabello se inspiran en una figurilla inka. Las imágenes, su ubicación y su fecha son conjeturas.',
    'https://archive.org/details/loscomentariosre01vega/page/218/mode/2up','https://www.metmuseum.org/art/collection/search/312558')
add('Q8','A stone in the bend','Una piedra en la curva',
    'Bernabé Cobo [1653], XIII, 16, Cu-1:1. J. H. Rowe, “Una relación de los adoratorios del antiguo Cuzco”, Histórica 5(2), 1981, p. 239. Trever (Q6), pp. 11–12, 30–31.',
    'Cobo places Sabaraura at the Santo Domingo lookout. In one tradition, stones like it came to the aid of the Inka. Trever suggests this niche. The stone’s form, the date and the arrangement of the projections are conjectural.',
    'Cobo sitúa a Sabaraura en el mirador de Santo Domingo. Según una tradición, piedras como esta acudieron en ayuda del Inka. Trever propone este nicho. La forma de la piedra, la fecha y la disposición de los salientes son conjeturas.',
    'https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271','https://hdl.handle.net/1903/3108')
add('Q9','Gold cups for the Sun','Vasos de oro para el Sol',
    'Inca Garcilaso de la Vega [1609], VI, XXI, XXIII (H3), pp. 185–186, 191–192. The Met, Inca keros, 1996.225, 1979.206.1074, 2004.212.',
    'Garcilaso describes the Inka offering gold cups in the temple. We used the dimensions of three surviving wooden cups, 11.7 to 21.6 cm tall. The five pairs, their ornament and the display are imagined.',
    'Garcilaso cuenta que el Inka ofrecía vasos de oro en el templo. Tomamos las medidas de tres vasos de madera de entre 11,7 y 21,6 cm de alto. Imaginamos los cinco pares, sus adornos y su disposición.',
    'https://archive.org/details/loscomentariosre02vega/page/186/mode/2up','https://www.metmuseum.org/art/collection/search/317791')
add('N1','Building the ridge','La construcción en la loma',
    'R. Mar & J. A. Beltrán-Caballero (2014). El conjunto arqueológico de Saqsaywaman (Cusco). Una aproximación a su arquitectura. Revista Española de Antropología Americana 44(1), 9–38.',
    'The summit plan, three zigzag walls, hillside terraces and two routes up from the city follow figures 1–4. Stair heights and the extent of work in 1450 are estimates. P1 suggests a later start.',
    'La cima, los tres muros en zigzag, los andenes y dos caminos desde la ciudad siguen las figuras 1–4. La altura de las gradas y el avance de la obra en 1450 son estimaciones. P1 sugiere un inicio posterior.',
    'https://doi.org/10.5209/rev_REAA.2014.v44.n1.47633')
add('N2','The survey of the outcrops','El registro de las rocas',
    'Justin A. Anspach (2016). The Essence of the Inka. An Interdisciplinary Investigation of the Saqsawaman Landscape. PhD dissertation, Columbia University.',
    'Numbers after N2 are survey entries. Rock profiles and passages are approximate. Anspach saw site 12-15 from the road. We placed a conjectural courtyard 36 m southwest of the recorded point.',
    'Los números tras N2 indican fichas del registro. Las formas de las rocas y pasajes son aproximadas. Anspach vio el sitio 12-15 desde el camino. Proponemos un patio 36 m al suroeste del punto registrado.',
    'https://doi.org/10.7916/D8NV9RZM')
add('N3','A landscape of stone','Paisaje de piedra',
    'Saqsaywaman. Qosqo.com, guía de la ciudad del Cusco.',
    'Descriptions of the ridge, Suchuna, Chinkana and Q’enqo help connect the features. Interpretations of the carvings and their use vary widely.',
    'Las descripciones de la loma, Suchuna, Chinkana y Q’enqo ayudan a relacionar los elementos. Hay distintas lecturas de las tallas y sus usos.',
    'https://www.qosqo.com/qosqoes/saqsaywaman.shtml')
add('G1','Location references','Referencias de ubicación',
    '© OpenStreetMap contributors. Geofabrik Peru extract, ODbL 1.0. www.openstreetmap.org/copyright',
    'The comparison map shows streets and some buildings on 12 December 2026. Gaps reflect incomplete mapping. The position of standing remains helped locate the reconstructed streets and buildings.',
    'El mapa comparativo muestra calles y algunos edificios del 12 de diciembre de 2026. Faltan datos en ciertas zonas. Los restos conservados sirvieron de referencia para ubicar las calles y edificios reconstruidos.',
    'https://www.openstreetmap.org/copyright','https://download.geofabrik.de/south-america/peru.html')
add('G2','Valley relief','El relieve del valle',
    'SRTM, courtesy USGS. NASA / NGA. Mapzen Terrain Tiles, Skadi S14W072, S14W073. Ausangate, Beltrán-Caballero (C7), pp. 16, 18–19, fig. 1.',
    'Modern elevations give the ridges their shape. Within the city, streets, terraces and canals modify the ground. The view of Ausangate accounts for Earth’s curvature. Snow and haze are estimates.',
    'Las crestas siguen un modelo de elevación moderno. Calles, andenes y canales modifican el terreno. La vista del Ausangate tiene en cuenta la curvatura terrestre. La nieve y la bruma son estimaciones.',
    'https://registry.opendata.aws/terrain-tiles/','https://github.com/tilezen/joerd/blob/master/docs/attribution.md')
add('G3','Andean alder','El aliso andino',
    'A. J. Chepstow-Lusty et al. (2009). Putting the rise of the Inca Empire within a climatic and land management context. Climate of the Past 5, 375–388, §4.4.',
    'At Marcacocha, north of Ollantaytambo, the concentration of alder pollen peaks around 1450. We used this regional evidence to imagine stands of alder near streams and fields. The location of each tree is a design choice.',
    'En Marcacocha, al norte de Ollantaytambo, la concentración de polen de aliso alcanza su máximo hacia 1450. Este dato regional inspiró los alisos junto a ríos y chacras. La ubicación de cada árbol es una propuesta.',
    'https://doi.org/10.5194/cp-5-375-2009')
add('G4','The farming year','El año agrícola',
    'Felipe Guaman Poma de Ayala (c. 1615). Nueva corónica y buen gobierno, cap. 37, pp. 1140–1178. GKS 2232 4º, Det Kgl. Bibliotek.',
    'April brings ripe maize, May the maize harvest and September the sowing. This early colonial account informs the four seasonal views. The timing of farm work differs from valley to valley and from year to year.',
    'El maíz madura en abril, se cosecha en mayo y se siembra en septiembre. Este relato colonial orienta las cuatro vistas estacionales. Las fechas de las labores agrícolas cambian de un valle a otro y de un año a otro.',
    'https://poma.kb.dk/permalink/2006/poma/1140/en/text/')
add('G5','Visitors to the kantuta','Visitas a la kantuta',
    'Wilian N. Cárdenas Enríquez, Distribución potencial de la familia Trochilidae en la cuenca del río Huatanay (UNSAAC, 2014), p. 83, foto 19. Cornell Lab of Ornithology, eBird via GBIF, 6833609172.',
    'A field photograph from upper Lucre shows a giant hummingbird feeding on kantuta at about 3,800 m. A 2025 sighting comes from the slopes of Cusco. Visits to these particular flowers in 1450 are imagined.',
    'Una foto de la parte alta de Lucre muestra a un picaflor gigante libando en una kantuta a unos 3800 m. Hay un registro de 2025 en las laderas del Cusco. Imaginamos las visitas a estas flores en 1450.',
    'https://hdl.handle.net/20.500.12918/962',
    'https://www.gbif.org/occurrence/6833609172')
add('G6','Measuring a giant','Las medidas de un gigante',
    'Jessie L. Williamson et al., “Extreme elevational migration spurred cryptic speciation in giant hummingbirds”, PNAS 121 (2024), e2313599121, supporting information, table S4 and fig. S11.',
    'The model follows the northern sample, with a 39 mm bill, an 80 mm tail and 129 mm from wrist to wingtip. Two closely related forms occur in Peru. The plumage and paths through the bushes are interpretations.',
    'El modelo sigue la muestra del norte. El pico mide 39 mm, la cola 80 mm y el ala 129 mm desde el carpo. En Perú viven dos formas muy próximas. El plumaje y el recorrido entre las matas son interpretaciones.',
    'https://doi.org/10.1073/pnas.2313599121')
add('C11','Learning at court','Aprender en la corte',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, IV, cap. XIX, VI, cap. VIII y VII, cap. X. Lima, 1919, tomo II, pp. 42, 152–153, 260–261.',
    'Garcilaso puts teachers and poets south of Huacapuncu, behind two palaces. He had forgotten the name of the district. Elsewhere he explains learning by knots and how they record numbers.',
    'Garcilaso sitúa a maestros y poetas al sur de Huacapuncu, detrás de dos palacios. Había olvidado el nombre del barrio. En otros pasajes cuenta cómo se aprendía y se anotaban cantidades con nudos.',
    'https://archive.org/details/loscomentariosre02vega/page/260/mode/2up')
add('C12','Palace walls','Muros de palacio',
    'Beltrán-Caballero (C7), p. 150. Trever (Q6), pp. 15, 27. Pedro Sancho [1534], n. 35. Niles & Batson, Quispeguanca, n. 39.',
    'Rows of niches survive on Maruri. Sancho saw painted stonework in Cusco. We borrowed pale walls with red niches from a reconstruction of the later estate at Quispeguanca. The spacing is our estimate.',
    'En Maruri se conservan hileras de nichos. Sancho vio muros pintados en Cusco. Los muros claros con nichos rojos se inspiran en una restitución de la finca posterior de Quispeguanca. Estimamos el espaciado.',
    'https://upcommons.upc.edu/handle/2117/95148','https://hdl.handle.net/1903/3108')
add('W1','Reading knots','Leer los nudos',
    'Ashok Khosla et al. Khipu Field Guide. Guidebook, Introduction and Khipu Signs & Schematics.',
    'In a numerical khipu, a figure eight can mark one unit. The turns of a long knot count two to nine units. Positions higher on a cord can hold tens and hundreds. We chose our own numbers.',
    'En un khipu numérico, un nudo en ocho puede indicar una unidad. Las vueltas de un nudo largo marcan de dos a nueve. Más arriba se anotan decenas y centenas. Elegimos las cantidades del ejemplo.',
    'https://www.khipufieldguide.com/guidebook/Introduction.html','https://www.khipufieldguide.com/guidebook/KhipuSigns.html')
add('W2','A pointed base','Una base en punta',
    'The Metropolitan Museum of Art. Urpu (jar), Peru, 1400–1535 CE. Ceramic, slip. 1979.206.1094.',
    'This 18.4 cm offering is a small version of a much larger jar. The catalogue describes how ropes passed through the handles and around a lug so a porter could carry a full-sized vessel.',
    'Esta ofrenda de 18,4 cm es una versión pequeña de una vasija mucho mayor. Según el catálogo, para cargar una grande a la espalda se pasaban sogas por las asas y alrededor de un saliente.',
    'https://www.metmuseum.org/art/collection/search/313287')
add('W3','Fibre and colour','Fibra y color',
    'Julia McHugh (2020). Andean Textiles. Heilbrunn Timeline of Art History, The Metropolitan Museum of Art. Inca Garcilaso de la Vega [1609], IV, cap. XIII.',
    'McHugh discusses cotton, camelid fibre, dyes and the social value of cloth. Garcilaso describes a cane spindle, a whorl and a short distaff held in the left hand.',
    'McHugh analiza el algodón, la fibra de camélido, los tintes y el valor social del tejido. Garcilaso describe el huso de caña, el tortero y la rueca corta que se llevaba en la mano izquierda.',
    'https://www.metmuseum.org/essays/andean-textiles','https://archive.org/details/loscomentariosre02vega/page/27/mode/2up')
add('W4','Alpacas','Alpacas',
    'Smithsonian’s National Zoo and Conservation Biology Institute. Alpaca. Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, VIII, cap. XVI.',
    'A modern account of coat colours, grazing and herd behaviour helped us animate the alpacas. Garcilaso describes herders and pack trains. Some of his examples come from colonial journeys.',
    'Una descripción actual de los colores del vellón, el pastoreo y la conducta de la manada orientó la animación. Garcilaso habla de pastores y recuas. Algunos viajes que relata son de época colonial.',
    'https://nationalzoo.si.edu/animals/alpaca','https://archive.org/details/loscomentariosre02vega/page/355/mode/2up')
add('W5','Preparing maize','Preparar el maíz',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, VIII, cap. IX. Lima, 1919, tomo II, pp. 338–339.',
    'Garcilaso recalls a heavy stone like a half moon moving over a slab. One hand draws the meal back for another pass. He also distinguishes boiled maize from toasted grain and flour.',
    'Garcilaso recuerda una piedra pesada como una media luna que se mecía sobre una laja. Una mano recogía lo molido para darle otra pasada. También distingue el maíz cocido del tostado y de la harina.',
    'https://archive.org/details/loscomentariosre02vega/page/338/mode/2up')
add('W6','Lashing the roof','Amarrar la cubierta',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, VI, cap. IV. Lima, 1919, tomo II, pp. 142–143.',
    'Garcilaso remembers large halls still standing in his childhood. He describes a frame held together with grass ropes and a very thick layer of thatch. We chose the scaffolding and the spacing of the poles.',
    'Garcilaso recuerda grandes salones que seguían en pie en su niñez. Describe maderos unidos con sogas de paja y una gruesa cubierta vegetal. El andamio y la separación de los palos son propuestas nuestras.',
    'https://archive.org/details/loscomentariosre02vega/page/142/mode/2up')
add('W7','Clay stoves','Fogones de barro',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, IV, cap. XIV. Lima, 1919, tomo II, p. 29. Bernabé Cobo (1653), Historia del Nuevo Mundo, XIV, cap. IV. Ed. F. Mateos, 1956, tomo II, p. 243.',
    'Garcilaso describes an enclosed stove with one, two or three openings on top for pots. Cobo places it just inside the door. Both explain how little firewood it used. The shapes and sizes here are estimates.',
    'Garcilaso describe un hornillo con uno, dos o tres agujeros arriba para asentar las ollas. Cobo lo sitúa detrás de la puerta. Ambos explican el ahorro de leña. Las formas y medidas son aproximadas.',
    'https://archive.org/details/loscomentariosre02vega/page/29/mode/2up','https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653')
add('H1','Walls, roofs and doors','Muros, techos y puertas',
    'Bernabé Cobo (1653). Historia del Nuevo Mundo, XIV, cap. III. Obras, ed. F. Mateos, Madrid, 1956, tomo II, pp. 241–242.',
    'Cobo describes separate rooms, low doorways, removable cane panels and pitched roofs with ichu laid over a framework tied with cord. His descriptions cover several regions and were written two centuries later.',
    'Cobo describe cuartos separados, entradas bajas, cañizos móviles y techos a dos aguas con ichu sobre un entramado atado con cuerdas. Habla de varias regiones y escribió dos siglos después.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653')
add('H2','Guinea pigs indoors','Cuyes en casa',
    'Bernabé Cobo (1653). Historia del Nuevo Mundo, IX, cap. XLVI. Ed. F. Mateos, 1956, tomo I, p. 359. Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, VI, cap. VI. Lima, 1919, tomo II, p. 149.',
    'Cobo counts four claws on each front paw and three on each hind paw. He describes white, black, brown, grey and reddish coats, some with patches. Both authors mention people raising these animals in their living quarters.',
    'Cobo cuenta cuatro uñas en cada pata delantera y tres en cada trasera. Describe pelajes blancos, negros, pardos, cenicientos y rojizos, algunos con manchas. Ambos autores mencionan la crianza de estos animales en casa.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-1-1653','https://archive.org/details/loscomentariosre02vega/page/149/mode/2up')
add('H3','Cups in pairs','Vasos hermanados',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, VI, cap. XXIII. Lima, 1919, tomo II, pp. 191–192.',
    'Garcilaso describes two vessels of the same size, shape and material. The host brought one in each hand and offered one to a guest. The two drank together. He mentions wood, silver and gold.',
    'Garcilaso describe dos vasos del mismo tamaño, forma y material. Quien convidaba llevaba uno en cada mano y ofrecía uno a su invitado. Los dos bebían a la par. Menciona vasos de madera, plata y oro.',
    'https://archive.org/details/loscomentariosre02vega/page/191/mode/2up')
add('H4','A wooden kero','Un kero de madera',
    'The Metropolitan Museum of Art, New York. Kero. Inca, Peru, 15th–early 16th century. Wood, 14.6 cm. 1994.35.11.',
    'The flared profile and fine incisions informed our cups. We designed several patterns and placed pairs on benches and mats. The museum records Peru as the origin. The placement in this room is our interpretation.',
    'El perfil ensanchado y las incisiones finas orientaron el modelo. Diseñamos varios motivos y colocamos pares en bancos y esteras. La ficha del museo indica que el vaso procede del Perú. Su ubicación en este cuarto es una propuesta.',
    'https://www.metmuseum.org/art/collection/search/316839')
add('H5','A ceramic dish','Un plato de cerámica',
    'The Metropolitan Museum of Art, New York. Dish with Bird Head. Inca, Peru, 15th–16th century. Ceramic, pigment, 4.4 × 16.5 cm. 1979.206.1009.',
    'A small bird’s head rises from the rim of this dish. Its dimensions and profile helped us model the serving ware. The Met dates it to the 15th or 16th century. We varied the painted designs.',
    'Una cabeza de ave asoma del borde de este plato. Sus medidas y perfil nos sirvieron para modelar la vajilla. El museo lo fecha en el siglo XV o XVI. En el juego variamos los diseños pintados.',
    'https://www.metmuseum.org/art/collection/search/313206')
add('H6','Fixed bins for maize','Depósitos fijos de maíz',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, V, cap. V. Lima, 1919, tomo II, pp. 66–67.',
    'Garcilaso recalls seeing tall square bins in the former house of the chosen women. He describes rows along the walls and down the middle. The six openings, earthen plugs, sizes and contents shown here are our choices.',
    'Garcilaso recuerda depósitos altos y cuadrados en la antigua casa de las escogidas. Describe hileras junto a los muros y por el centro. Las seis aberturas, los tapones de barro, las medidas y el contenido son propuestas nuestras.',
    'https://archive.org/details/loscomentariosre02vega/page/66/mode/2up')
add('H7','Dogs in Cusco','Perros en el Cusco',
    'Bernabé Cobo (1653). Historia del Nuevo Mundo. Ed. F. Mateos, 1956, tomo I, IX, cap. XLV, p. 358, y tomo II, XIII, cap. XXIX, p. 217.',
    'Cobo says that people took dogs out of Cusco for the Situa festival. He describes small dogs of many colours, with short legs and alert ears. Where they lived and how they reacted to a puma are guesses.',
    'Según Cobo, para la fiesta de la Situa sacaban a los perros del Cusco. Describe perros pequeños de varios colores, de patas cortas y orejas erguidas. Imaginamos dónde vivían y cómo reaccionaban al ver a un puma.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653','https://archive.org/details/historia-del-nuevo-mundo-vol-1-1653')
add('H8','Height at the shoulder','Altura a la cruz',
    'Lucio González Venanzi et al. (2022). Perros prehispánicos (Canis lupus familiaris) del Pucará de Tilcara (provincia de Jujuy, Argentina). Chungara 54 (1), 71–90, tablas 1, 2 y 7.',
    'A dog from the acropolis at Tilcara in Argentina stood about 41 cm at the shoulder. We used its size for comparison. A bone from a separate deposit at the same site dates to 1383–1424. The size of dogs in Cusco is uncertain.',
    'Un perro de la acrópolis de Tilcara, en Argentina, medía unos 41 cm a la cruz. Usamos su talla como referencia. Un hueso de otro depósito del mismo sitio se fechó entre 1383 y 1424. La talla de los perros del Cusco es incierta.',
    'https://www.scielo.cl/scielo.php?script=sci_arttext&pid=S0717-73562022000100071')
add('P6','The ceques','Los ceques',
    'Bernabé Cobo [1653], XIII, 13. J. H. Rowe (1981). Una relación de los adoratorios del antiguo Cuzco. Histórica 5(2), pp. 218, 223–228. Ch-2:2, Ch-3:1–3, Ch-4:2 y 4, Ch-5:2–3, Ch-6:3–4 y 7, Ch-7:3.',
    'Cobo groups sacred places along lines called ceques extending from the Temple of the Sun. Families cared for them. We selected places on several lines. The list gives neither a map nor a date for each site.',
    'Cobo agrupa lugares sagrados en líneas llamadas ceques que partían del Templo del Sol. Las familias los cuidaban. Elegimos lugares de varios ceques. La lista no da un plano ni fecha cada sitio.',
    'https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271')
add('P7','Two lists of shrines','Dos listas de adoratorios',
    'Cristóbal de Albornoz y Bernabé Cobo, en J. H. Rowe (1981). Una relación de los adoratorios del antiguo Cuzco. Histórica 5(2), pp. 253–257, núms. 7–8, 25 y 30.',
    'Albornoz mentions one rock at Maratambo and round stones at Cachacuchu. Rowe compares the two lists, identifies a queuña and suggests reading one damaged passage as a brazier that always burned.',
    'Albornoz menciona una peña en Maratambo y piedras redondas en Cachacuchu. Rowe compara ambas listas, identifica una queuña y propone leer un pasaje confuso como referencia a un brasero que siempre ardía.',
    'https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271')
add('P8','Leaving the plaza','La salida de la plaza',
    'Miguel Angel Landa Sierra (2023). Propuesta metodológica para la recuperación del Qhapaq Ñan en zonas de crecimiento urbano. Caso la vía troncal del Chinchaysuyu en la región Cusco. UNSAAC, p. 68, fig. 17.',
    'Landa names Plateros, Conquista and the arch at Tica Tica on the way north. Garcilaso places the royal road in Qarmenqa. We infer how it crossed the Saphi and climbed the western slope.',
    'Landa señala Plateros, Conquista y el arco de Tica Tica en la ruta al norte. Garcilaso sitúa el camino real en Qarmenqa. Proponemos cómo cruzaba el Saphi y subía por la ladera occidental.',
    'https://hdl.handle.net/20.500.12918/8175')
add('G8','At the temple boundary','El límite del templo',
    'Inca Garcilaso de la Vega [1609]. Los comentarios reales de los Incas, III, XXIII. Lima, 1918, tomo I, pp. 223–224. Qorikancha (Q2).',
    'Garcilaso describes removing sandals on the approach and five fountains with gold spouts. He saw just one himself. We imagined the boundary, a stone basin in the court and a fountain below the curved wall.',
    'Garcilaso habla de descalzarse al acercarse al templo y de cinco fuentes con caños de oro. Solo conoció una. Imaginamos el límite, una pila de piedra en el patio y una fuente al pie del muro curvo.',
    'https://archive.org/details/loscomentariosre01vega/page/224/mode/2up','https://www.qosqo.com/qosqoes/qorikancha.shtml')
add('G7','The queuña','La queuña',
    'T. E. Boza Espinoza & M. Kessler (2022). A monograph of the genus Polylepis (Rosaceae). PhytoKeys 203, pp. 13–15, 221–227, figs. 106–107. Kessler 390, 392.',
    'We drew on Polylepis incana for the twisted branches, peeling bark and three leaflets. Specimens from K’enko and the Plaza de Armas were collected in 1989. The identity of the ancient tree remains uncertain.',
    'Usamos Polylepis incana como modelo de las ramas retorcidas, la corteza en capas y los tres folíolos. Los ejemplares de K’enko y la Plaza de Armas se recogieron en 1989. No hay certeza sobre la especie antigua.',
    'https://doi.org/10.3897/phytokeys.203.83529')
add('W8','Turning the earth','El barbecho',
    'Inca Garcilaso de la Vega [1609], V, cap. II, ed. Lima (1919), pp. 60–61. Bernabé Cobo [1653], XIV, cap. VIII, pp. 252–253. Guaman Poma (G4), pp. 1162–1163.',
    'Garcilaso gives the refrain as Haylli. Cobo describes the left foot driving a taclla as the opposite row turns the sod. Guaman Poma draws the work in August. We chose the plot and season and composed the tune.',
    'Garcilaso recoge el estribillo Haylli. Según Cobo, el pie izquierdo hunde la taclla y la fila de enfrente voltea los terrones. Guaman Poma lo dibuja en agosto. Elegimos la parcela y la estación y compusimos la melodía.',
    'https://archive.org/details/loscomentariosre02vega/page/60/mode/2up','https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653','https://poma.kb.dk/permalink/2006/poma/1163/en/text/')
add('C16','Sandals for a steep street','Sandalias para la cuesta',
    'Bernabé Cobo [1653], Historia del Nuevo Mundo, XIV, cap. II, ed. Madrid (1956), t. II, p. 238. Inca Garcilaso de la Vega [1609], VI, cap. XXV, ed. Lima (1919), t. II, p. 197.',
    'Cobo says short hide soles left the toes free to grip a slope. People took them off in the rain. Garcilaso also mentions soles of plant fibre. Cobo describes colored wool cords. We chose how to tie them.',
    'Según Cobo, las suelas cortas de cuero dejaban los dedos libres para subir cuestas. Se quitaban con la lluvia. Garcilaso también cita suelas de fibra vegetal. Cobo describe cordones de lana de colores. Imaginamos los nudos.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653','https://archive.org/details/loscomentariosre02vega/page/197/mode/2up')
add('S1','The Red Quarter','El barrio colorado',
    'Pedro de Cieza de León, Segunda parte de la Crónica del Perú, cap. L, ed. M. Jiménez de la Espada (1880). Inca Garcilaso de la Vega [1609], VII, cap. IX.',
    'Cieza places the walled enclosures of Pukamarka, Hatun Kancha and Qasana under Inka Yupanqui. Garcilaso connects the Red Quarter to Tupaq Inka Yupanqui. A precinct may be older than a particular residence.',
    'Cieza atribuye a Inca Yupanqui los cercados de Pukamarka, Hatun Kancha y Qasana. Garcilaso vincula el barrio colorado con Túpac Inca Yupanqui. El recinto pudo existir antes que la residencia real.',
    'https://www.gutenberg.org/ebooks/25255','https://archive.org/details/loscomentariosre02vega')
add('S2','The Maruri frontage','El frente de Maruri',
    'Carlos Williams León. El Capac Raymi, la gran pascua del sol y del Huarachico, p. 134. Beltrán-Caballero (C7), pp. 148–156, figs. 3.39–41. Rowe (P6), Ch-5:2 y Ch-6:2.',
    'Williams places the temple of thunder on Maruri. We used that proposal and the surviving walls. Rowe questions a second identification of Pukamarka in the list of shrines.',
    'Williams sitúa el templo del trueno en Maruri. Seguimos esa propuesta y los muros conservados. Rowe cuestiona una segunda identificación de Pukamarka en la relación de adoratorios.',
    'https://revistahistorica.academiahistoria.org.pe/index.php/revista-historica/article/download/5463/1179','https://upcommons.upc.edu/handle/2117/95148')
add('S3','Figures of cloth','Figuras de tejido',
    'Bernabé Cobo [1653], Historia del Nuevo Mundo, XIII, caps. V, VII y XIII, ed. Madrid (1956), t. II, pp. 157, 160. Rowe (P6), pp. 226, 255. The Met, 1987.394.417.',
    'Cobo names Chucuylla at Pukamarka. The three cloth figures of thunder he describes were in the Temple of the Sun. The hands near the chest follow a small silver figure. Colour, size and dress are conjectural.',
    'Cobo nombra a Chucuylla en Pukamarka. Las tres imágenes de tela del trueno que describe estaban en el Templo del Sol. La postura de las manos se inspira en una figura de plata. Color, tamaño y atuendo son hipótesis.',
    'https://archive.org/details/historia-del-nuevo-mundo-vol-2-1653','https://www.metmuseum.org/art/collection/search/315492')
add('S4','Pururaucas','Pururaucas',
    'Bernabé Cobo [1653], XIII, caps. VIII y XIII. J. H. Rowe (1981), Una relación de los adoratorios del antiguo Cuzco, pp. 218, 226, Ch-5:3–4.',
    'Rowe compares stories of stones turning into fighters during the war with the Chankas. Accounts differ over which Inka they helped. The list places Cuzcocalla between Pukamarka and the plaza.',
    'Rowe compara relatos de piedras que se volvieron guerreros en la guerra contra los chancas. Las versiones difieren sobre el inka a quien ayudaron. La lista sitúa a Cuzcocalla entre Pukamarka y la plaza.',
    'https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271')
add('S5','A pit near the gate','Un hoyo junto a la puerta',
    'Cristóbal de Albornoz, Guairaguaca. Bernabé Cobo [1653], Guayra. En J. H. Rowe (1981), pp. 227, 256, Ch-6:4–5, núm. 26. Beltrán-Caballero (C7), pp. 159–162.',
    'We follow Cobo for the pit and show it beside a possible early gate. The palace of Wayna Qhapaq is later. Albornoz describes an opening at the fortress where the wind was said to come from.',
    'Seguimos a Cobo para el hoyo y lo situamos junto a una posible portada temprana. El palacio de Huayna Cápac es posterior. Albornoz describe una abertura en la fortaleza de donde se decía que salía el viento.',
    'https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271','https://upcommons.upc.edu/handle/2117/95148')
add('S6','The Andasaya stone','La piedra de Andasaya',
    'Bernabé Cobo [1653], en J. H. Rowe (1981), pp. 225–226, Ch-4:4. Beltrán-Caballero (C7), pp. 165–167, figs. 3.54–56.',
    'Cobo credits Pachakuti with ordering the stone to be honoured. He locates it at the house of Paullu Inka, who lived a century later. The source says nothing about its shape, markings or size.',
    'Según Cobo, Pachacútec mandó venerar la piedra. La sitúa en casa de Paullu Inka, quien vivió un siglo después. La fuente no precisa su forma, marcas ni tamaño.',
    'https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271','https://upcommons.upc.edu/handle/2117/95148')
add('S7','The northern terraces','Los andenes del norte',
    'Franklin Sánchez Pari y Gonzalo Pérez Gil (2026). Estado del arte sobre sacrificios y ofrendas a las huacas del sistema de Ceques del Cusco Inca… UNSAAC, pp. 100–119, 155–156. Planos 04 y 06.',
    'We aligned the courts and storehouse with mapped remains. Turning sheet 06 clockwise 90° fits Puqro and Molloqocha. Quispe found side channels and a basin. The link to the small pool and both bridges are proposals.',
    'Alineamos los patios y el depósito con restos cartografiados. Giramos el plano 06 en sentido horario 90° para ajustarlo a Puqro y Molloqocha. Quispe halló canales secundarios y una poza. Proponemos la conexión con la poza menor y los dos puentes.',
    'https://hdl.handle.net/20.500.12918/13820')
add('S8','Where was Guamancancha?','¿Dónde estuvo Guamancancha?',
    'Sánchez Pari y Pérez Gil (S7), pp. 104–105, 113–114, anexos 03 y 04. Zegarra (2007) y Esenarro (2010). Rowe (P6), pp. 225–226, Ch-4:5.',
    'Cobo describes two small buildings inside an enclosure on a hill by the fortress. Zegarra points to the area near Suchuna. Esenarro favours Wakas II. We reconstructed the terraces from the plans.',
    'Cobo describe dos edificios pequeños en un cercado sobre un cerro junto a la fortaleza. Zegarra señala el área de Suchuna. Esenarro propone Wakas II. Reconstruimos los andenes a partir de los planos.',
    'https://hdl.handle.net/20.500.12918/13820','https://revistas.pucp.edu.pe/index.php/historica/article/download/7981/8271')
add('N4','Above the Suchuna basin','Encima de la laguna de Suchuna',
    'Sánchez Pari y Pérez Gil (S7), pp. 110–114, anexos 03 y 04. Socualaya (2006), Chincana Grande, sub sector 4. Esenarro (2010).',
    'Socualaya describes a long rectangular qollqa southwest of the rock. We used the plans for the alignment of the building and the channel. The roof, threshold heights and channel covers are conjectural.',
    'Socualaya describe una qollqa rectangular y alargada al suroeste de la roca. Los planos orientan el trazado del edificio y del canal. La cubierta, la altura de los umbrales y las losas del canal son hipótesis.',
    'https://hdl.handle.net/20.500.12918/13820')
add('N5','Four small figures','Cuatro figuras pequeñas',
    'Luis Guevara Carazas (2006), p. 102, en Sánchez Pari y Pérez Gil (S7), pp. 117–118, 298–299, tabla 41, figs. 52 y 54. Huallatapampa, S1 W3, D80, capa II.',
    'The figures lay 85 cm deep by the water. The two carvings are of Spondylus shell. We estimated sizes from the photographs. Guevara describes the stone table in a separate area. The date of burial is uncertain.',
    'Las figuras estaban a 85 cm de profundidad junto al agua. Las dos tallas son de concha de Spondylus. Estimamos su tamaño a partir de las fotos. Guevara describe la mesa de piedra en otro sector. La fecha del entierro es incierta.',
    'https://hdl.handle.net/20.500.12918/13820')
add('N6','Calispuquio','Calispuquio',
    'Torres (2006), Guevara (2006) y Marisa Quispe (2008), en Sánchez Pari y Pérez Gil (S7), pp. 114–119, anexo 06. Quispe, p. 53.',
    'Quispe found pottery, metal, stone and camelid bones in sediment carried by rain. Some may have been offerings to water. Material washed downstream cannot pinpoint the shrine. Puqro is a later name for the area.',
    'Quispe halló cerámica, metal, piedra y huesos de camélido en material de arrastre pluvial. Tal vez hubo ofrendas al agua. El arrastre impide localizar con precisión la huaca. Puqro es un nombre posterior de la zona.',
    'https://hdl.handle.net/20.500.12918/13820')
add('N7','Reading the plan','Lectura del plano',
    'Sánchez Pari y Pérez Gil (S7), pp. 116–119, anexo 06. Huallatapampa – Puqro. Planos de las excavaciones de Torres y Guevara (2006). G1. Anspach (N2), 12-2.',
    'We turned the sheet a quarter turn to fit the stream, road junctions and long walls. This puts the large basin southwest of the outcrop. The drawing does not establish wall heights or the extent of construction by 1450.',
    'Giramos la lámina un cuarto de vuelta para ajustar el cauce, los cruces y los muros largos. Así la laguna grande queda al suroeste de la roca. El plano no determina la altura de los muros ni lo construido hasta 1450.',
    'https://hdl.handle.net/20.500.12918/13820')
add('P9','Why 1450?','¿Por qué 1450?',
    'R. L. Burger et al. (2021). New AMS dates for Machu Picchu. Antiquity 95, pp. 1265–1279. R. A. Covey et al. (2025). Settlement discontinuity at Ak’awillay. Antiquity 99, pp. 482–483.',
    'A traditional chronology puts Pachakuti’s accession in 1438. Radiocarbon dates suggest people lived at Machu Picchu by about 1420. Neither date tells us how far work on the plaza had come in 1450.',
    'Una cronología tradicional sitúa el inicio del reinado de Pachakuti en 1438. Las fechas de radiocarbono sugieren que Machu Picchu ya se habitaba hacia 1420. Se desconoce cuánto se había construido en la plaza en 1450.',
    'https://doi.org/10.15184/aqy.2021.99','https://doi.org/10.15184/aqy.2024.236')
add('N8','Who began the work?','¿Quién inició la obra?',
    'Pedro de Cieza de León. Segunda parte de la Crónica del Perú, caps. L y LI, ed. M. Jiménez de la Espada (1880). Cf. Sarmiento (P1), cap. LIII.',
    'Cieza credits Inka Yupanqui with a second House of the Sun on the ridge. Workers came in shifts and lodged in groups near the site. Sarmiento gives the project to the next ruler, Tupa Inka Yupanqui.',
    'Cieza atribuye a Inka Yupanqui una segunda Casa del Sol en la loma. Los trabajadores acudían por turnos y se alojaban en grupos junto a la obra. Sarmiento la atribuye al siguiente soberano, Tupa Inka Yupanqui.',
    'https://www.gutenberg.org/ebooks/25255','https://www.gutenberg.org/ebooks/20218')
add('N9','Beneath the ridge','Bajo la loma',
    'S. Quispe. Informes de investigación en Saqsaywaman, sector Muyuqmarka (2006, 2008), en Sánchez Pari y Pérez Gil (S7), pp. 93–95.',
    'Quispe found rough walls under Inka masonry and suggested that people reused older Killke terraces. Excavations also turned up pottery of both styles in disturbed soil. A mixed deposit makes the sequence hard to date.',
    'Quispe halló muros rústicos bajo la mampostería inka y propuso que se reutilizaron andenes killke. También aparecieron fragmentos de cerámica de ambos estilos en tierra removida. La mezcla dificulta fechar las obras.',
    'https://hdl.handle.net/20.500.12918/13820')
add('W9','Dressing limestone','La talla de la caliza',
    'Jean-Pierre Protzen (1983). Inca Quarrying and Stonecutting. Ñawpa Pacha 21, pp. 183–214, esp. 188–190, figs. 13–20.',
    'Protzen recorded 68 tools in the Llama Pit at Rumiqolqa, an andesite quarry. He also observed pale pits on limestone, finer near the joints. We drew on both observations to imagine a finishing crew. They do not date the work on this ridge.',
    'Protzen registró 68 herramientas en la Fosa de la Llama de Rumiqolqa, una cantera de andesita. También observó marcas claras en la caliza, más finas junto a las juntas. Ambos indicios inspiran la escena del acabado, pero no permiten fechar las obras de esta loma.',
    'https://doi.org/10.1179/naw.1983.21.1.005','https://digitalassets.lib.berkeley.edu/anthpubs/ucb/text/nap021-006.pdf')
if __name__=="__main__":
    notes=json.loads((OUT/'guide.json').read_text())
    labels={id for v in notes for id in v['refs'].split(" · ") if not id[0].isdigit()}
    assert labels==src.keys()
    for k in src:src[k]['examples']=[i for i,v in enumerate(notes) if k in v['refs'].split(' · ')]
    (OUT/'readings.json').write_text(json.dumps(src,ensure_ascii=False,separators=(',',':')))
    print(len(src), 'source keys for',len(notes),'places')
