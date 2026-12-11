# -*- coding: utf-8 -*-
"""
Mapa de noticias de granos y ganadería

- Busca noticias en Google News (RSS) y se queda solo con las de los medios de la lista FUENTES.
- Descarta las que no tratan de agro, ganadería, energía, logística de granos, economía de mercados
  o conflictos bélicos con impacto en el mercado (nada de fútbol, música, Malvinas, policiales menores, etc.).
- Sin noticias repetidas (también entre idiomas).
- Filtros por producto o tema (granos, ganadería, energía, mercados, etc.).
- Traduce los títulos de CUALQUIER idioma al español (gratis, sin clave, con deep-translator).
- Al pasar el mouse sobre cada título se ve un mini resumen de la nota.
- Genera un archivo index.html listo para publicar en GitHub Pages.

Requiere: pip install feedparser plotly pandas langdetect deep-translator googlenewsdecoder
(Opcional: TRADUCTOR=deepl y DEEPL_API_KEY para volver a usar DeepL.)
"""

# %% 1. Configuración
QUERIES_BASE = [
    "mercado de granos", "precio soja", "precio trigo", "precio maíz",
    "grain market", "soybean prices", "wheat prices", "corn prices", "barley prices",
    "malting", "grain taxes", "exportaciones soja", "cosecha gruesa", "aranceles granos",
    "cebada", "barley", "beer market", "biocombustibles", "grain prices", "grain",
    "harvest", "cosecha", "siembra", "Agriculture", "Breweries", "Beer Industry",
    "Agriculture sector", "crop", "war", "guerra", "conflicto armado", "Sunflower seed",
    "Sunflower oil", "Sunflower pellets", "Sunflower prices", "milling", "soybean meal",
    "aceite de palma", "palma", "palm oil", "tariffs",
    "ganadería", "precio hacienda", "precio novillo", "precio carne vacuna", "cattle prices", "beef prices",
    "hog prices", "pork prices", "milk prices", "dairy prices", "poultry prices", "livestock",
    "precio petróleo", "oil prices", "gas natural", "natural gas prices",
    "sorgo", "sorghum", "arroz", "rice prices","elecciones presidenciales", "Cotización del dólar", "Cotización del Yuan", "biofuels"
]
DIAS = 2                  # noticias de los últimos N días
MAX_POR_PAIS = 30         # máximo de noticias que se MUESTRAN por país
MAX_GUARDAR = 40          # noticias que se guardan por país para poder filtrar
MAX_ALERTAS = 15          # máximo de alertas que se MUESTRAN en el panel superior
MAX_ALERTAS_GUARDAR = 60  # alertas guardadas para poder filtrarlas
ARCHIVO_SALIDA = "index.html"
IDIOMAS = [("es-419", "AR", "AR:es-419"), ("en-US", "US", "US:en")]  # (hl, gl, ceid)
ED_ES = IDIOMAS[0]
ED_EN = IDIOMAS[1]
ED_PT = ("pt-BR", "BR", "BR:pt-419")
ED_DE = ("de", "DE", "DE:de")

SOLO_FUENTES_CONFIABLES = True     # False = acepta cualquier medio (no recomendado)
FUENTES = [
    # Agro y granos
    ("Agri-Pulse", "agri-pulse.com", "agro"),
    ("AgWeb", "agweb.com", "agro"),
    ("Successful Farming", "agriculture.com", "agro"),
    ("DTN Agriculture", "dtn.com", "agro"),
    ("Fastmarkets", "fastmarkets.com", "mercados"),
    ("Grain Journal", "grainjournal.com", "agro"),
    ("Global Agriculture", "global-agriculture.com", "agro"),
    ("The Western Producer", "producer.com", "agro"),
    ("Grain Central", "graincentral.com", "agro"),
    ("Reuters", "reuters.com", "noticias"),
    ("Associated Press", "apnews.com", "noticias"),
    ("Brownfield Ag News", "brownfieldagnews.com", "agro"),
    ("DTN Agriculture", "dtnpf.com", "mercados"),
    ("Farm Progress", "farmprogress.com", "agro"),
    ("Pro Farmer", "profarmer.com", "mercados"),
    ("USDA", "usda.gov", "oficial"),
    ("USDA Foreign Agricultural Service", "fas.usda.gov", "comercio exterior"),
    ("USDA Agricultural Marketing Service", "ams.usda.gov", "mercados"),
    ("USDA National Agricultural Statistics Service", "nass.usda.gov", "estadisticas"),
    ("USDA Economic Research Service", "ers.usda.gov", "estadisticas"),
    ("U.S. Wheat Associates", "uswheat.org", "agro"),
    ("U.S. Grains Council", "grains.org", "agro"),
    ("National Corn Growers Association", "ncga.com", "agro"),
    ("American Soybean Association", "soygrowers.com", "agro"),
    ("U.S. International Trade Commission", "usitc.gov", "comercio exterior"),
    ("CME Group", "cmegroup.com", "mercados"),
    ("Interfax", "interfax.com", "noticias"),
    ("TASS", "tass.com", "noticias"),
    ("IKAR - Institute for Agricultural Market Studies", "ikar.ru", "mercados"),
    ("Agroinvestor", "agroinvestor.ru", "agro"),
    ("AgroXXI", "agroxxi.ru", "agro"),
    ("Ministerio de Agricultura de Rusia", "mcx.gov.ru", "oficial"),
    ("Servicio Federal de Estadísticas de Rusia (Rosstat)", "rosstat.gov.ru", "estadisticas"),
    ("Servicio Federal de Supervisión Veterinaria y Fitosanitaria", "fsvps.gov.ru", "oficial"),
    ("The Hindu BusinessLine", "thehindubusinessline.com", "economia"),
    ("The Economic Times", "economictimes.indiatimes.com", "economia"),
    ("Agriwatch", "agriwatch.com", "mercados"),
    ("Krishi Jagran", "krishijagran.com", "agro"),
    ("Agriculture Today", "agriculturetoday.in", "agro"),
    ("AGMARKNET", "agmarknet.gov.in", "mercados"),
    ("Ministerio de Agricultura y Bienestar de los Agricultores", "agricoop.nic.in", "oficial"),
    ("Agricultural and Processed Food Products Export Development Authority (APEDA)", "apeda.gov.in", "comercio exterior"),
    ("Directorate General of Foreign Trade", "dgft.gov.in", "comercio exterior"),
    ("Ministerio de Comercio e Industria de India", "commerce.gov.in", "oficial"),
    ("Ministerio de Estadística e Implementación de Programas", "mospi.gov.in", "estadisticas"),
    ("India Meteorological Department", "mausam.imd.gov.in", "clima"),
    ("Terre-net", "terre-net.fr", "agro"),
    ("La France Agricole", "lafranceagricole.fr", "agro"),
    ("Réussir", "reussir.fr", "agro"),
    ("Agra Presse", "agra.fr", "agro"),
    ("FranceAgriMer", "franceagrimer.fr", "mercados"),
    ("Ministerio de Agricultura de Francia", "agriculture.gouv.fr", "oficial"),
    ("Arvalis", "arvalis.fr", "agro"),
    ("Les Échos", "lesechos.fr", "economia"),
    ("Franceinfo", "franceinfo.fr", "noticias"),
    ("Agra Europe", "agra-europe.com", "agro"),
    ("Euractiv", "euractiv.com", "politica comercial"),
    ("Politico Europe", "politico.eu", "noticias"),
    ("Comisión Europea - Agricultura y Desarrollo Rural", "agriculture.ec.europa.eu", "oficial"),
    ("Eurostat", "ec.europa.eu", "estadisticas"),
    ("Comisión Europea - Comercio", "policy.trade.ec.europa.eu", "comercio exterior"),
    ("Copa-Cogeca", "copa-cogeca.eu", "agro"),
    ("Parlamento Europeo", "europarl.europa.eu", "oficial"),
    ("Consejo de la Unión Europea", "consilium.europa.eu", "oficial"),
    ("Autoridad Europea de Seguridad Alimentaria (EFSA)", "efsa.europa.eu", "oficial"),
    ("European CAP Network", "eu-cap-network.ec.europa.eu", "agro"),
    ("Latifundist", "latifundist.com", "agro"),
    ("AgroPortal.ua", "agroportal.ua", "agro"),
    ("APK-Inform", "apk-inform.com", "mercados"),
    ("Ukrinform", "ukrinform.net", "noticias"),
    ("UkrAgroConsult", "ukragroconsult.com", "mercados"),
    ("Ukrainian Grain Association", "uga.ua", "agro"),
    ("Ministerio de Política Agraria y Alimentación de Ucrania", "minagro.gov.ua", "oficial"),
    ("Servicio Estatal de Estadística de Ucrania", "ukrstat.gov.ua", "estadisticas"),
    ("AgroTimes", "agrotimes.ua", "agro"),
    ("RealAgriculture", "realagriculture.com", "agro"),
    ("Grain News", "grainnews.ca", "agro"),
    ("Farms.com", "farms.com", "agro"),
    ("Agriculture and Agri-Food Canada", "agriculture.canada.ca", "oficial"),
    ("Statistics Canada", "statcan.gc.ca", "estadisticas"),
    ("Canadian Grain Commission", "grainscanada.gc.ca", "oficial"),
    ("Canadian International Grains Institute", "cigi.ca", "agro"),
    ("Canola Council of Canada", "canolacouncil.org", "agro"),
    ("Canadian Canola Growers Association", "canolagrowers.com", "agro"),
    ("Canadian Broadcasting Corporation (CBC)", "cbc.ca", "noticias"),
    ("Xinhua", "english.news.cn", "noticias"),
    ("China Daily", "chinadaily.com.cn", "noticias"),
    ("China News Service", "ecns.cn", "noticias"),
    ("CGTN", "cgtn.com", "noticias"),
    ("Global Times", "globaltimes.cn", "noticias"),
    ("Caixin Global", "caixinglobal.com", "economia"),
    ("Yicai Global", "yicaiglobal.com", "economia"),
    ("South China Morning Post", "scmp.com", "economia"),
    ("China Economic Net", "en.ce.cn", "economia"),
    ("China.org.cn", "china.org.cn", "noticias"),
    ("China Briefing", "china-briefing.com", "comercio exterior"),
    ("China Agricultural Information Network", "agri.cn", "agro"),
    ("Ministry of Agriculture and Rural Affairs of China", "english.moa.gov.cn", "oficial"),
    ("National Bureau of Statistics of China", "stats.gov.cn", "estadisticas"),
    ("General Administration of Customs of China", "customs.gov.cn", "comercio exterior"),
    ("Ministry of Commerce of China", "mofcom.gov.cn", "comercio exterior"),
    ("MOFCOM Agricultural Trade Statistics", "wms.mofcom.gov.cn", "estadisticas"),
    ("National Grain Trade Center", "grainmarket.com.cn", "mercados"),
    ("Dalian Commodity Exchange", "dce.com.cn", "mercados"),
    ("Zhengzhou Commodity Exchange", "czce.com.cn", "mercados"),
    ("Farmers Weekly", "fwi.co.uk", "agro"),
    ("Agrarheute", "agrarheute.com", "agro"),
    ("AF News", "afnews.com.br", "agro"),
    ("Canal Rural", "canalrural.com.br", "agro"),
    ("Rural News", "ruralnews.agr.br", "agro"),
    ("Agrolink", "agrolink.com.br", "agro"),
    ("Globo Rural", "globorural.globo.com", "agro"),
    ("Globo Rural", "globoplay.globo.com", "agro"),
    ("Fertilizer International", "fertilizerinternational.com", "agro"),
    ("FeedNavigator", "feednavigator.com", "agro"),
    ("AgriBusiness Global", "agribusinessglobal.com", "agro"),
    # Ganadería, carne y lácteos
    ("Mercado Agroganadero", "mercadoagroganadero.com.ar", "agro"),
    ("Valor Carne", "valorcarne.com.ar", "agro"),
    ("Rosgan", "rosgan.com.ar", "agro"),
    ("IPCVA", "ipcva.com.ar", "agro"),
    ("Beef Central", "beefcentral.com", "agro"),
    ("Drovers", "drovers.com", "agro"),
    ("Beef Magazine", "beefmagazine.com", "agro"),
    ("Cattle Network", "cattlenetwork.com", "agro"),
    ("National Cattlemen's Beef Association", "ncba.org", "agro"),
    ("Meat & Livestock Australia", "mla.com.au", "agro"),
    ("Pig Progress", "pigprogress.net", "agro"),
    ("The Pig Site", "thepigsite.com", "agro"),
    ("WATTAgNet", "wattagnet.com", "agro"),
    ("Global Meat News", "globalmeatnews.com", "agro"),
    ("Meat+Poultry", "meatpoultry.com", "agro"),
    ("Dairy Reporter", "dairyreporter.com", "agro"),
    ("Hoard's Dairyman", "hoards.com", "agro"),
    ("Global Dairy Trade", "globaldairytrade.info", "mercados"),
    ("Scot Consultoria", "scotconsultoria.com.br", "agro"),
    ("Portal DBO", "portaldbo.com.br", "agro"),
    ("Notícias Agrícolas", "noticiasagricolas.com.br", "agro"),
    # Mercados de commodities y energía
    ("Argus Media", "argusmedia.com", "mercados"),
    ("ICIS", "icis.com", "mercados"),
    ("CRU Group", "crugroup.com", "mercados"),
    # Prensa internacional
    ("AFP", "afp.com", "general"),
    ("BBC News", "bbc.com", "general"),
    ("BBC News", "bbc.co.uk", "general"),
    ("CNBC", "cnbc.com", "general"),
    ("The Wall Street Journal", "wsj.com", "general"),
    ("The Economist", "economist.com", "general"),
    ("Nikkei Asia", "asia.nikkei.com", "general"),
    ("Al Jazeera", "aljazeera.com", "general"),
    ("The Guardian", "theguardian.com", "general"),
    # Argentina
    ("Agrofy News", "news.agrofy.com.ar", "agro"),
    ("Infocampo", "infocampo.com.ar", "agro"),
    ("Bichos de Campo", "bichosdecampo.com", "agro"),
    ("Agrositio", "agrositio.com.ar", "agro"),
    ("Ruralnet", "ruralnet.com.ar", "agro"),
    ("Agritotal", "agritotal.com", "agro"),
    ("Agroempresario", "agroempresario.com", "agro"),
    ("Clarín Rural", "clarin.com", "economia"),             # generalista: se busca con palabras clave y filtro estricto
    ("La Nación Campo", "lanacion.com.ar", "economia"),     # generalista
    ("Revista Chacra", "revistachacra.com.ar", "agro"),
    ("Agrovoz", "lavoz.com.ar", "economia"),                # generalista
    ("Agencia Tierra Viva", "agenciatierraviva.com.ar", "agro"),
    ("Infobae", "infobae.com", "economia"),
    ("Ámbito", "ambito.com", "economia"),
    ("El Cronista", "cronista.com", "economia"),
    ("Noticias Argentinas", "noticiasargentinas.com", "noticias"),
    ("La Nueva", "lanueva.com", "regional"),
    ("La Brújula 24", "labrujula24.com", "regional"),
    ("DataPortuaria", "dataportuaria.com", "logistica"),
    ("Bolsa de Comercio de Rosario", "bcr.com.ar", "mercados"),
    ("Bolsa de Cereales de Buenos Aires", "bolsadecereales.com", "agro"),
    ("Secretaría de Agricultura, Ganadería y Pesca", "argentina.gob.ar", "oficial"),
    ("Instituto Nacional de Tecnología Agropecuaria (INTA)", "inta.gob.ar", "oficial"),
    ("Instituto Nacional de Estadística y Censos (INDEC)", "indec.gob.ar", "estadisticas"),
    ("CIARA-CEC", "ciaracec.com.ar", "agro"),
    ("Consorcio de Gestión del Puerto de Bahía Blanca", "puertobahiablanca.com", "logistica"),
    # Logística y transporte marítimo
    ("The Maritime Executive", "maritime-executive.com", "logistica"),
    ("gCaptain", "gcaptain.com", "logistica"),
    ("Splash", "splash247.com", "logistica"),
    ("TradeWinds", "tradewindsnews.com", "logistica"),
    ("Lloyd's List", "lloydslist.com", "logistica"),
    ("Port Technology International", "porttechnology.org", "logistica"),
]
# Para los medios que publican de todo, la búsqueda por sitio se limita a estos temas (en inglés y español)
KW_SITE = ('(grain OR wheat OR corn OR soybeans OR "crude oil" OR "natural gas" OR fertilizer OR "Black Sea" OR "bulk carrier" OR cattle OR beef OR hogs OR dairy'
           ' OR soja OR trigo OR maíz OR cebada OR granos OR petróleo OR "gas natural" OR fertilizantes OR retenciones OR exportaciones OR hacienda OR novillo OR ganadería OR "carne vacuna" OR leche'
           ' OR war OR guerra OR Ukraine OR Ucrania OR Russia OR Rusia OR Iran OR Irán OR Israel OR Gaza OR Hormuz)')

# Búsquedas dedicadas a los grandes conflictos bélicos (se buscan en español e inglés)
QUERIES_GUERRA = """
Russia Ukraine war
Ukraine war latest
Russian attack Ukraine
Ukraine peace talks
Ukraine ceasefire
Black Sea attack
Iran Israel war
Israel Iran United States war
Iran United States strikes
Israel attack Iran
Iran attack Israel
Strait of Hormuz
Gaza war
Gaza ceasefire
Hezbollah Israel
Houthi Red Sea attack
Middle East war oil
guerra Rusia Ucrania
guerra Irán Israel
guerra Irán Israel Estados Unidos
ataque Israel Irán
ataque Estados Unidos Irán
guerra en Gaza
alto el fuego Gaza
conflicto Medio Oriente petróleo
estrecho de Ormuz
ataque con misiles Ucrania
ataque con drones Rusia
""".strip().splitlines()

# Búsquedas de ganadería: precios y producción (carne vacuna, cerdo, aves, lácteos)
QUERIES_GAN = """
precio de la hacienda en Liniers
precio del novillo
precio del ternero
precio de la vaca conserva
Mercado Agroganadero de Cañuelas
faena bovina en Argentina
producción de carne vacuna argentina
exportaciones de carne vacuna argentina
exportaciones de carne a China
precio de la carne vacuna
existencias bovinas argentinas
invernada y engorde a corral
relación maíz novillo
cuota Hilton
precio de la leche al productor
producción de leche en Argentina
exportaciones de lácteos argentinos
precio internacional de la leche en polvo
Global Dairy Trade licitación
producción porcina argentina
precio del cerdo
producción avícola argentina
precio del pollo
exportaciones de carne aviar
precio de los huevos
sanidad animal y exportaciones de carne
fiebre aftosa
gripe aviar exportaciones
exportaciones de carne de Brasil
ganadería del sudoeste bonaerense
""".strip().splitlines()

QUERIES_GAN_EN = """
global beef market outlook
global cattle prices
live cattle futures
feeder cattle futures
lean hog futures
US cattle inventory
US beef prices
US beef exports
Brazil beef exports
Australia beef exports
Argentina beef exports
China beef imports
China beef safeguard measures
global pork prices
China pork imports
US hog prices
global poultry market
Brazil chicken exports
avian influenza poultry exports
US egg prices
global dairy prices
Global Dairy Trade auction
milk powder prices
New Zealand dairy exports
global milk production
foot-and-mouth disease outbreak
African swine fever
New World screwworm cattle
USDA cattle on feed
FAO meat price index
""".strip().splitlines()

QUERIES_ES = """
oferta y demanda mundial de granos
balance mundial de trigo
balance mundial de maíz
balance mundial de soja
stocks mundiales de cereales
estimaciones USDA de granos
informe WASDE
exportaciones agropecuarias argentinas
exportaciones argentinas de trigo
exportaciones argentinas de maíz
exportaciones argentinas de soja
exportaciones argentinas de cebada
embarques de granos argentinos
embarques de granos en Bahía Blanca
embarques de granos en Quequén
volumen de exportación de cereales
ventas externas de productos agroindustriales
competitividad exportadora de granos
participación argentina en el comercio mundial de granos
principales exportadores mundiales de trigo
principales exportadores mundiales de maíz
principales exportadores mundiales de soja
compras de granos por China
demanda china de soja
importaciones chinas de cereales
importaciones de trigo de Brasil
demanda internacional de cebada cervecera
comercio internacional de malta
precios internacionales de commodities agrícolas
cotizaciones de futuros agrícolas
futuros de trigo CBOT
futuros de maíz CBOT
futuros de soja CBOT
mercado de trigo de Chicago
mercado de maíz de Chicago
mercado de soja de Chicago
precios FOB de granos argentinos
precios FAS de granos argentinos
cotización de trigo argentino
cotización de maíz argentino
cotización de soja argentina
prima de exportación de trigo
prima de exportación de soja
márgenes de exportación de granos
relación entre precios FOB y FAS
arbitrajes internacionales de granos
diferenciales de precios entre mercados agrícolas
volatilidad de futuros agrícolas
posicionamiento de fondos en commodities agrícolas
liquidación de posiciones en futuros agrícolas
derechos de exportación agropecuarios
modificaciones de retenciones a los granos
reglamentación de exportaciones agropecuarias
Declaraciones Juradas de Ventas al Exterior
cambios regulatorios en el comercio de granos
aranceles a las importaciones de productos agrícolas
aranceles estadounidenses a productos agropecuarios
restricciones comerciales a las exportaciones agrícolas
acuerdos comerciales sobre productos agropecuarios
acuerdos comerciales entre Argentina y China
acuerdos comerciales entre Mercosur y Unión Europea
barreras fitosanitarias al comercio agrícola
restricciones sanitarias a las exportaciones de granos
investigaciones antidumping sobre productos agropecuarios
impacto de sanciones internacionales en el comercio de granos
restricciones rusas a las exportaciones de trigo
exportaciones agrícolas de Ucrania
interrupciones de exportaciones en el Mar Negro
impacto de la guerra en los mercados agrícolas
conflictos geopolíticos y precios de los cereales
bloqueos de rutas marítimas comerciales
riesgos geopolíticos para el comercio agroindustrial
fletes marítimos para granos
costos de transporte de cereales
tarifas de transporte ferroviario de granos
costos logísticos de exportación agropecuaria
capacidad de carga de los puertos cerealeros
restricciones operativas en terminales portuarias
paros en puertos cerealeros argentinos
conflictos gremiales en terminales portuarias
demoras en embarques de cereales
calado del puerto de Bahía Blanca
infraestructura portuaria para exportación de granos
interrupciones del transporte de granos
obras de infraestructura logística agropecuaria
estimaciones de producción agrícola argentina
proyecciones de cosecha de trigo argentino
proyecciones de cosecha de maíz argentino
proyecciones de cosecha de soja argentina
estimaciones de rendimiento de cultivos argentinos
avance de siembra de cultivos argentinos
avance de cosecha de cereales argentinos
impacto de la sequía en los rendimientos agrícolas
impacto de las lluvias en la cosecha argentina
pronósticos climáticos para la región pampeana
balance hídrico de los cultivos
condición de los cultivos en el sudoeste bonaerense
producción agrícola del sudoeste bonaerense
estimaciones de cosecha de Bahía Blanca y su zona de influencia
superficie sembrada con trigo en Buenos Aires
superficie sembrada con cebada en Buenos Aires
rendimientos agrícolas del sudoeste bonaerense
disponibilidad hídrica para trigo y cebada
emergencias agropecuarias por sequía o inundación
precios internacionales de fertilizantes
precio internacional de la urea granulada
mercado internacional de fertilizantes nitrogenados
mercado internacional de fertilizantes fosfatados
exportaciones de fertilizantes de China
importaciones argentinas de fertilizantes
disponibilidad de fertilizantes para la campaña agrícola
relación insumo producto en trigo y maíz
costos de producción de trigo y cebada
costos de producción de maíz y soja
impacto del precio del gas en los fertilizantes
precios internacionales de combustibles y costos agrícolas
precio del petróleo y costos de transporte marítimo
mercado internacional de aceites vegetales
balance mundial de aceite de soja
balance mundial de aceite de girasol
precios internacionales del aceite de girasol
exportaciones argentinas de aceite de girasol
mercado mundial de pellets de girasol
molienda de soja en Argentina
molienda de girasol en Argentina
producción argentina de harina de soja
exportaciones argentinas de subproductos oleaginosos
capacidad de crushing de oleaginosas
mercado internacional de biodiésel
regulaciones comerciales sobre biocombustibles
mercado internacional de malta y cebada cervecera
exportaciones argentinas de malta
mercado internacional de cebada forrajera
política cambiaria y competitividad exportadora agropecuaria
tipo de cambio real y rentabilidad agrícola
tasas de interés y financiamiento agropecuario
crédito bancario para productores agropecuarios
financiamiento de la campaña agrícola argentina
política fiscal y sector agropecuario argentino
medidas económicas con impacto en las exportaciones agropecuarias
cambios impositivos para productores agropecuarios
liquidación de divisas del complejo cerealero oleaginoso
ingreso de divisas por exportaciones agroindustriales
costos de producción agropecuaria en Argentina
rentabilidad de los cultivos agrícolas argentinos
perspectivas económicas del sector agroindustrial argentino
actividad económica vinculada al complejo portuario de Bahía Blanca
conflictos laborales con impacto en la actividad portuaria
nuevas inversiones en terminales cerealeras argentinas
ampliaciones de capacidad de almacenamiento de granos
obras ferroviarias vinculadas al transporte de cereales
proyectos de inversión en infraestructura agroindustrial
""".strip().splitlines()

QUERIES_EN = """
global grain market outlook
global grain supply and demand
world grain stocks
global cereal production forecast
global agricultural commodity prices
international grain trade
global grain exports
world wheat production forecast
world corn production forecast
world soybean production forecast
world barley production forecast
global oilseed production
global vegetable oil market
international grain price movements
global grain futures market
CBOT wheat futures prices
CBOT corn futures prices
CBOT soybean futures prices
Euronext wheat futures
global agricultural commodity outlook
USDA WASDE report
USDA global grain production estimates
USDA export sales report
USDA crop progress report
USDA quarterly grain stocks
International Grains Council grain forecast
FAO cereal price index
FAO global cereal supply outlook
OECD-FAO Agricultural Outlook
global wheat export competition
global corn export competition
global soybean export competition
global barley export market
international malting barley trade
global feed grain demand
global soybean meal trade
global sunflower oil trade
global sunflower meal exports
global palm oil prices
global canola production
global rapeseed prices
global rice export restrictions
international agricultural trade flows
China soybean import demand
China grain import policies
Chinese purchases of US soybeans
China agricultural import tariffs
Brazil soybean export forecast
Brazil corn export forecast
Brazil soybean harvest progress
Brazil safrinha corn crop
Brazil agricultural export competitiveness
US corn export sales
US soybean export sales
US winter wheat crop conditions
US grain export inspections
Canadian wheat production forecast
Canadian canola export outlook
Australian wheat export forecast
Australian barley export restrictions
European Union grain production forecast
European wheat export outlook
Black Sea grain export volumes
Russian wheat export quota
Russian grain export tax
Ukraine grain export corridor
Ukraine agricultural export restrictions
Black Sea shipping disruptions
global grain export disruptions
international grain shipment delays
global agricultural trade restrictions
US agricultural tariff policy
US tariffs on agricultural imports
China tariffs on agricultural products
US-China agricultural trade tensions
retaliatory tariffs on agricultural goods
new tariffs affecting grain exports
international agricultural trade agreements
EU-Mercosur agricultural trade agreement
Mercosur agricultural export access
EU agricultural import regulations
EU agricultural trade barriers
EU deforestation regulation agricultural commodities
EUDR compliance for soybean exports
international phytosanitary trade restrictions
agricultural export quotas
grain export bans
agricultural export licensing requirements
international sanctions affecting grain exports
sanctions on Russian agricultural trade
impact of geopolitical tensions on grain prices
geopolitical risks to agricultural commodity markets
Red Sea shipping disruptions grain trade
Black Sea freight rates grain exports
international bulk carrier freight rates
Panamax freight rates grain trade
global port congestion grain shipments
international grain shipping costs
global fertilizer price outlook
international urea prices
global nitrogen fertilizer market
international phosphate fertilizer prices
global potash supply and demand
China fertilizer export restrictions
natural gas prices and fertilizer production
global fertilizer trade disruptions
international biofuel blending mandates
US biofuel policy soybean oil demand
US renewable fuel standard soybean oil
EU biodiesel import regulations
global ethanol production corn demand
global biodiesel feedstock demand
international vegetable oil stocks
global crush margins soybean processing
international soybean meal prices
global oilseed crushing capacity
international agricultural input costs
global crop yield forecasts
El Niño impact on global crop production
La Niña impact on global grain production
global drought impact on wheat production
extreme weather impact on grain supply
US Midwest drought crop conditions
Brazil drought impact on soybean production
Argentine drought impact on grain exports
Australian drought wheat production
European heatwave crop yields
global agricultural production disruptions
international food security and cereal supply
global food commodity price index
agricultural commodity fund positioning
managed money positions in grain futures
speculative trading in agricultural commodities
US dollar impact on grain export competitiveness
exchange rate movements and agricultural exports
interest rates and agricultural commodity markets
global economic growth and grain demand
China economic growth and commodity demand
international trade policy affecting agricultural exports
global trade tensions and commodity prices
international grain market volatility
global supply chain disruptions agricultural commodities
major grain exporter production revisions
international grain import demand
global grain import tenders
international wheat import tenders
international corn import tenders
international soybean import tenders
Egypt wheat import tender
Algeria wheat import tender
Saudi Arabia grain import tender
China soybean import purchases
global barley import demand
international grain procurement tenders
Argentina grain export competitiveness
Argentine wheat export prices international market
Argentine corn export competitiveness
Argentine soybean export premiums
Argentina global grain market share
South American grain export competition
Brazil Argentina grain export competition
global grain trade flows from South America
international demand for Argentine agricultural products
""".strip().splitlines()

UMBRAL_ORIGINAL = 0.60    # se compara el título tal cual vino de Google News
UMBRAL_TRADUCIDO = 0.50   # se compara de nuevo ya traducido

COL = dict(
    fondo="#ffffff",
    panel="#ffffff",
    panel2="#f4f8f4",
    borde="#dfe6e0",
    tierra="#e3ede4",
    paises="#e3ede4",
    costa="#c9dacb",
    marcador="#2a8a43",
    alerta="#B3261E",
    verde="#94C24A",
    turquesa="#1CAB9E",
    titulo="#1E612C",
    texto="#1f2a22",
    suave="#5b6b60",
    link="#1E612C",
)
FUENTE = "Franklin Gothic Medium, Libre Franklin, Arial Narrow, Arial, sans-serif"
FUENTE_T = "Franklin Gothic Heavy, Libre Franklin, Arial Black, sans-serif"
GOOGLE_FONTS = "Libre+Franklin:wght@400;500;900"
FONDO_IMAGEN = ""
VELO_FONDO = "rgba(255,255,255,0.92)"

# %% 2. Búsqueda de noticias (Google News RSS)
import re, json, urllib.parse, os, base64, mimetypes, unicodedata
import feedparser
import pandas as pd
from datetime import datetime, timedelta, timezone
from time import mktime
import time
from concurrent.futures import ThreadPoolExecutor
ART = timezone(timedelta(hours=-3))   # hora de Argentina

_STOP = set("""de la el los las y en a un una unos unas que por con para del al se su sus es son lo le les
 the of and in to for on at as by from with is are an its it this that after amid over new more than
 un una ante sobre entre como mas más pero sin tras desde hasta hacia segun según""".split())


def _singular(w):
    if len(w) > 4 and w.endswith("es"):
        return w[:-2]
    if len(w) > 3 and w.endswith("s"):
        return w[:-1]
    return w


def tokens(titulo):
    t = re.sub(r"\s+[-–|]\s+[^-–|]{2,40}$", "", titulo)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return frozenset(_singular(w) for w in re.findall(r"[a-z0-9]+", t) if len(w) > 2 and w not in _STOP)


def quitar_repetidas(df, col, umbral):
    if not len(df):
        return df
    df = df.sort_values("fecha", ascending=False)
    vistos, keep = [], []
    for idx, t in zip(df.index, df[col]):
        tk = tokens(t)
        if tk and any(v and len(tk & v) / len(tk | v) >= umbral for v in vistos):
            continue
        vistos.append(tk)
        keep.append(idx)
    return df.loc[keep]


def _host(url):
    m = re.match(r"https?://([^/\s]+)", url or "")
    h = (m.group(1) if m else "").lower()
    return h[4:] if h.startswith("www.") else h


_norm_nombre = lambda n: re.sub(r"[^a-z0-9]+", "", (n or "").lower())
_POR_NOMBRE = {_norm_nombre(n): (n, c) for n, d, c in FUENTES}


def fuente_valida(href, nombre):
    h = _host(href)
    for n, d, c in FUENTES:
        if h == d or h.endswith("." + d):
            return n, c
    return _POR_NOMBRE.get(_norm_nombre(nombre))


def _trabajos():
    vistos, out = set(), []

    def add(q, ed):
        if (q, ed) not in vistos:
            vistos.add((q, ed)); out.append((q, ed))
    for q in QUERIES_BASE:
        for ed in IDIOMAS:
            add(q, ed)
    for q in QUERIES_ES:
        add(q, ED_ES)
    for q in QUERIES_EN:
        add(q, ED_EN)
    for q in QUERIES_GUERRA:
        add(q, ED_ES)
        add(q, ED_EN)
    for q in QUERIES_GAN:
        add(q, ED_ES)
    for q in QUERIES_GAN_EN:
        add(q, ED_EN)
    for n, d, c in FUENTES:
        ed = ED_PT if (d.endswith(".br") or "globo.com" in d) else ED_DE if d == "agrarheute.com" else ED_EN
        add(f"site:{d}" if c == "agro" else f"site:{d} {KW_SITE}", ed)
    return out


def _pedir(trabajo):
    q, (hl, gl, ceid) = trabajo
    url = (f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}+when:{DIAS}d"
           f"&hl={hl}&gl={gl}&ceid={ceid}")
    for intento in range(2):
        try:
            ent = feedparser.parse(url).entries
            if ent:
                return ent
        except Exception:
            pass
        time.sleep(1)
    return []


def buscar_noticias(dias):
    desde = datetime.now(timezone.utc) - timedelta(days=dias)
    trabajos = _trabajos()
    print(f"{len(trabajos)} búsquedas en Google News (puede tardar unos minutos)...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        resultados = list(ex.map(_pedir, trabajos))
    filas, fuera_de_lista = [], 0
    for ents in resultados:
        for e in ents:
            if not getattr(e, "published_parsed", None):
                continue
            fecha = datetime.fromtimestamp(mktime(e.published_parsed), tz=timezone.utc)
            if fecha < desde:
                continue
            src = getattr(e, "source", None) or {}
            valida = fuente_valida(src.get("href", ""), src.get("title", ""))
            if valida is None:
                if SOLO_FUENTES_CONFIABLES:
                    fuera_de_lista += 1
                    continue
                valida = (src.get("title", ""), "otra")
            filas.append({"titulo": " ".join(e.title.split()), "link": e.link, "fecha": fecha,
                          "fuente": valida[0], "cat": valida[1]})
    print(f"{fuera_de_lista} noticias descartadas por no ser de las fuentes de la lista")
    if not filas:
        return pd.DataFrame(columns=["titulo", "link", "fecha", "fuente", "cat"])
    df = pd.DataFrame(filas).sort_values("fecha", ascending=False).drop_duplicates("link")
    df = quitar_repetidas(df, "titulo", UMBRAL_ORIGINAL)
    return df.sort_values("fecha", ascending=False).reset_index(drop=True)


noticias = buscar_noticias(DIAS)
print(f"{len(noticias)} noticias distintas encontradas")

# %% 3. Detección de países
PAISES = {
    "Argentina": (-34.6, -64.0, ["argentina", "argentino", "argentinos", "argentinas", "rosario",
                                 "bolsa de cereales", "buenos aires", "bahía blanca", "bahia blanca"]),
    "Brasil": (-14.2, -51.9, ["brasil", "brazil", "brasileño", "brasileña", "mato grosso", "paranaguá", "conab"]),
    "Estados Unidos": (39.8, -98.6, ["estados unidos", "ee.uu", "eeuu", "united states", "usda", "chicago",
                                     "cbot", "iowa", "illinois", "midwest", "washington", "trump",
                                     "casa blanca", "white house", "=US", "=USA", "=U.S.", "=U.S.A."]),
    "Canadá": (56.1, -106.3, ["canadá", "canada", "canadian", "canadiense"]),
    "Australia": (-25.3, 133.8, ["australia", "australian", "australiano"]),
    "Rusia": (61.5, 105.3, ["rusia", "russia", "russian", "ruso", "rusa", "kremlin", "moscú", "moscow", "putin"]),
    "Ucrania": (48.4, 31.2, ["ucrania", "ukraine", "ukrainian", "ucraniano", "odesa", "odessa", "kiev",
                             "kyiv", "zelensky", "zelenski"]),
    "Unión Europea": (50.0, 10.0, ["unión europea", "european union", "europa", "europe", "euronext",
                                   "bruselas", "brussels", "=EU", "=UE"]),
    "Indonesia": (-0.8, 113.9, ["indonesia", "indonesian"]),
    "Malasia": (4.2, 102.0, ["malasia", "malaysia", "malaysian"]),
    "China": (35.9, 104.2, ["china", "chino", "china's", "chinese", "beijing", "pekín", "dalian", "xi jinping"]),
    "India": (20.6, 79.0, ["india", "indian"]),
    "Egipto": (26.8, 30.8, ["egipto", "egypt", "egyptian"]),
    "Arabia Saudita": (23.9, 45.1, ["arabia saudita", "saudi", "riad", "riyadh"]),
    "Irán": (32.4, 53.7, ["irán", "iran", "iranian", "teherán", "tehran", "ormuz", "hormuz"]),
    "Israel": (31.0, 34.9, ["israel", "israeli", "israelí", "gaza", "hamás", "hamas", "tel aviv"]),
}


def _compilar(aliases, flags):
    if not aliases:
        return None
    return re.compile(r"(?<![\w$])(" + "|".join(re.escape(a) for a in aliases) + r")(?![\w$])", flags)


patrones = {}
for _p, (_, _, _al) in PAISES.items():
    _cs = [a[1:] for a in _al if a.startswith("=")]
    _ci = [a for a in _al if not a.startswith("=")]
    patrones[_p] = (_compilar(_ci, re.I), _compilar(_cs, 0))


def detectar_pais(texto):
    mejor, pos = None, 10**9
    for p, rxs in patrones.items():
        for rx in rxs:
            m = rx.search(texto) if rx else None
            if m and m.start() < pos:
                mejor, pos = p, m.start()
    return mejor

# %% 3b. Detección de alertas
_rx = lambda p: re.compile(p, re.I)
_ini, _fin = r"(?<!\w)(?:", r")(?!\w)"

# "Hacienda" ganadera (evita confundirla con el Ministerio de Hacienda)
_HAC = r"(?<!ministerio de )(?<!ministro de )(?<!ministra de )(?<!secretar[ií]a de )hacienda"

RX_ACTIVOS = {
    "Granos": _rx(_ini + r"soja|soya|trigo|ma[ií]z|cebada|girasol|aceite de palma|granos?|soybeans?|wheat|corn|barley|grains?|sunflower|palm oil|oilseeds?" + _fin),
    "Petróleo": _rx(_ini + r"petr[oó]leo|crudo|brent|wti|crude|barril(?:es)?|barrels?" + _fin
                    + r"|(?<!sunflower )(?<!palm )(?<!soybean )(?<!vegetable )(?<!olive )(?<!\w)oil prices?(?!\w)"),
    "Gas natural": _rx(_ini + r"gas natural|natural gas|gnl|lng" + _fin),
    "Ganadería": _rx(_ini + _HAC + r"|novill\w*|terner\w*|cattle|beef(?!\s+up)|hogs?|pork|cerdo|porcin\w*|poultry|pollo|milk|leche|dairy|carne vacuna" + _fin),
}
RX_SUBA = _rx(r"(?<!\w)(?:alz\w*|aument\w*|repunt\w*|sub[eií]\w*|suba|subas|rall?y|surge|surges|surging|soar\w*|jump\w*|rise|rises|rising|rose|climb\w*|gain\w*|higher|hike\w*)(?!\w)")
RX_BAJA = _rx(r"(?<!\w)(?:baj[aóe]\w*|cae|caen|caer|ca[ií]d\w*|cay[oó]\w*|desplom\w*|retroced\w*|derrump\w*|falls?|fell|falling|drop\w*|plung\w*|slump\w*|declin\w*|lower|tumbl\w*|slid\w*|sink\w*|sank)(?!\w)")
RX_CTX = _rx(_ini + r"grains?|granos?|cereal\w*|agr[ií]\w*|agro\w*|farm\w*|crops?|cultivos?|oilseeds?|oleaginos\w*|commodit\w*|fertiliz\w*|harina|molienda|crush\w*|silos?|food (?:security|prices?)|seguridad alimentaria|black sea|mar negro|red sea|mar rojo|hormuz|ormuz|shipping|vessels?|tankers?|bulk|freight|fletes?|oil|petr[oó]leo|crudo|crude|gas|energ\w*|lng|gnl|puertos?|ports?" + _fin)

RX_MIL = _rx(_ini + r"ataque\w*|atac[oó]\w*|atacan|bombarde\w*|misil\w*|dron(?:es)?|ofensiva|invasi[oó]n|attacks?|attacked|attacking|airstrikes?|air strikes?|missiles?|drones?|bombing|bombed|shelling|invasion|offensive" + _fin)
RX_CONFLICTO = _rx(_ini + r"guerra|war|militar\w*|military|army|ej[eé]rcito|troops|tropas|armed forces|fuerzas armadas|ucrania|ukraine|ukrainian|rusia|russia|russian|israel|gaza|ir[aá]n|iran|hamas|hamás|hezbol\w*|hezbollah|houthis?|hut[ií]es?|yemen|mar rojo|red sea|mar negro|black sea|hormuz|ormuz|odesa|odessa|crimea|kherson|jers[oó]n|siria|syria|l[ií]bano|lebanon|cisjordania|west bank" + _fin)
RX_NO_BELICO = _rx(_ini + r"f[uú]tbol|football|soccer|partido|match|nba|nfl|ciberataque\w*|cyber\w*|hackers?|ransomware|ataque card[ií]aco|heart attack|panic attack|ataque de p[aá]nico|tibur[oó]n|shark|polic[ií]a|police|robo|asalto|ataque de (?:asma|ansiedad)|asthma attack|anxiety attack" + _fin)
RX_GUERRA_COMERCIAL = _rx(r"trade wars?|guerras? comercial\w*|price wars?|guerras? de precios|currency wars?|guerra cambiaria")


def clasificar(titulo):
    out = []
    sube, baja = bool(RX_SUBA.search(titulo)), bool(RX_BAJA.search(titulo))
    if sube or baja:
        flecha = "▲" if (sube and not baja) else "▼" if (baja and not sube) else "▲▼"
        for nombre, rx in RX_ACTIVOS.items():
            if rx.search(titulo):
                out.append(f"{nombre} {flecha}")
    t = RX_GUERRA_COMERCIAL.sub(" ", titulo)
    if RX_MIL.search(t) and RX_CONFLICTO.search(t) and not RX_NO_BELICO.search(t):
        out.append("Ataque bélico")
    return out

# %% 3c. Productos y temas para el filtro
PRODUCTOS = {
    "trigo": ("Trigo", r"trigo|wheat"),
    "maiz": ("Maíz", r"ma[ií]z|corn"),
    "soja": ("Soja", r"soja|soya|soybeans?|soy meal|soy oil|soymeal|soybean"),
    "cebada": ("Cebada y malta", r"cebada|barley|malta|malting|malt|cerveza|beer|brewer\w*|cervecer\w*"),
    "girasol": ("Girasol", r"girasol|sunflower"),
    "sorgo": ("Sorgo", r"sorgo|sorghum"),
    "arroz": ("Arroz", r"arroz|rice"),
    "palma": ("Aceite de palma", r"aceite de palma|palm oil"),
    "petroleo": ("Petróleo", r"petr[oó]leo|crudo|brent|wti|crude|barril(?:es)?|barrels?"
                             r"|(?<!sunflower )(?<!palm )(?<!soybean )(?<!vegetable )(?<!olive )oil prices?"),
    "gas": ("Gas natural", r"gas natural|natural gas|gnl|lng"),
    "fertil": ("Fertilizantes", r"fertilizantes?|fertilizers?|urea|potasa|potash|fosfatad\w*|phosphates?|nitrogenad\w*"),
    "futuros": ("Futuros y commodities", r"cbot|matba|euronext|chicago board|(?:grain|wheat|corn|soybean|agricultural|crop|oilseed) futures"
                                          r"|futuros (?:de )?(?:granos|trigo|ma[ií]z|soja|agr[ií]colas)|agricultural commodit\w+|commodities agr\w+|crush margins?|m[aá]rgenes? de molienda"),
    "bio": ("Biocombustibles", r"biocombustibles?|biodi[eé]sel|bioetanol|etanol|ethanol|biofuels?"),
    # --- Ganadería ---
    "ganaderia": ("Ganadería (general)", r"ganader\w*|livestock|rodeos?|faena|slaughter\w*|meat (?:prices?|exports?|market)|(?:exportaciones|precios?|mercado) de (?:la )?carne"
                                         r"|frigor[ií]fic\w*|abigeato|aftosa|foot-and-mouth|african swine fever|peste porcina|screwworm|gusano barrenador"),
    "vacuno": ("Hacienda y carne vacuna", _HAC + r"|novill\w*|vacas?(?!\s+muerta)|vacunos?|terner\w*|invernada|feedlot|engorde a corral|cattle|beef(?!\s+up)|steers|cows?|calves"
                                          r"|liniers|agroganadero|ca[ñn]uelas|bovin\w*|carne vacuna|cuota hilton"),
    "porcino": ("Cerdo", r"cerdos?|porcin\w*|hogs?|pork|swine|pigs?(?!\s+iron)"),
    "aviar": ("Aves y huevos", r"pollos?|av[ií]cola\w*|avicultur\w*|aviar\w*|poultry|chickens?|broilers?|huevos?|eggs?|gripe aviar|bird flu|avian influenza"),
    "lacteos": ("Lácteos", r"leche|l[aá]cteos?|milk|dairy|queso|cheese|manteca|butter|milk powder|global dairy trade"),
    # --- Resto de temas ---
    "cosecha": ("Cosecha y siembra", r"cosecha\w*|harvest\w*|siembra|planting|sowing|crop progress|crop conditions?|crop yields?|production forecasts?|estimaciones de producci[oó]n"),
    "clima": ("Clima", r"sequ[ií]as?|droughts?|el ni[nñ]o|la ni[nñ]a|inundaci\w*|floods?|heat ?waves?|ola de calor|lluvias?|rainfall|heladas?|frost|clima|weather|balance h[ií]drico"),
    "export": ("Exportaciones", r"exportaci\w*|exports?|exportad\w*|exporters?|export sales"),
    "import": ("Importaciones y licitaciones", r"licitaci\w+|tenders?|importaciones?|imports?|import demand|importadores?|importers?"),
    "fletes": ("Fletes y puertos", r"fletes? mar[ií]timos?|bulk carriers?|dry bulk|panamax|capesize|handysize|supramax|bulkers?|puertos? cerealer\w*"
                                   r"|grain (?:ports?|terminals?|shipments?|vessels?)|embarques?|calado|canal de panam\w*|red sea|mar rojo|ormuz|hormuz|black sea|mar negro"
                                   r"|bah[ií]a blanca port|puerto de bah[ií]a blanca|quequ[eé]n|hidrov[ií]a|paran[aá] river"),
    "aranceles": ("Aranceles e impuestos", r"aranceles?|tariffs?|retenciones|derechos de exportaci[oó]n|export (?:tax|taxes|duty|duties)|impuestos?"),
    "acuerdos": ("Acuerdos y sanciones", r"acuerdos? comercial\w*|trade (?:agreements?|deals?|talks)|mercosur|sanciones|sanctions?|cuotas?|quotas?"
                                         r"|prohibici[oó]n de exportaci\w+|export bans?|restricciones comercial\w*|trade restrictions?|antidumping|fitosanitari\w*|phytosanitary"),
    "guerra": ("Guerra y conflictos", r"guerras?|wars?|conflicto armado|armed conflicts?|militar\w*|military|invasi[oó]n|invasion|misil\w*|missiles?"
                                      r"|bombard\w*|airstrikes?|air strikes?|ofensiva|offensive|alto el fuego|ceasefire|hostilidades|hostilities"),
}
NUCLEO = {"trigo", "maiz", "soja", "cebada", "girasol", "sorgo", "arroz", "palma", "petroleo", "gas",
          "fertil", "futuros", "bio", "cosecha", "ganaderia", "vacuno", "porcino", "aviar", "lacteos"}

# Cómo se agrupan los filtros en la pantalla
GRUPOS_FILTRO = [
    ("Granos y oleaginosas", ["trigo", "maiz", "soja", "cebada", "girasol", "sorgo", "arroz", "palma"]),
    ("Ganadería", ["ganaderia", "vacuno", "porcino", "aviar", "lacteos"]),
    ("Energía e insumos", ["petroleo", "gas", "fertil", "bio"]),
    ("Mercados y comercio", ["futuros", "export", "import", "aranceles", "acuerdos"]),
    ("Campo y logística", ["cosecha", "clima", "fletes"]),
    ("Geopolítica", ["guerra"]),
]
RX_PRODUCTOS = {k: _rx(_ini + v[1] + _fin) for k, v in PRODUCTOS.items()}


def etiquetar(texto):
    texto = RX_GUERRA_COMERCIAL.sub(" ", texto)
    return [k for k, rx in RX_PRODUCTOS.items() if rx.search(texto)]


# ---------- FILTRO ESTRICTO DE RELEVANCIA ----------
# Temas que NUNCA queremos (deportes, espectáculos, cocina, turismo, Malvinas)
RX_EXCL_DURO = _rx(_ini + (
    r"f[uú]tbol|football|soccer|messi|boca juniors|river plate|selecci[oó]n argentina|copa libertadores|"
    r"champions league|premier league|la liga|mundial de clubes|copa del mundo|world cup|nba|nfl|mlb|nhl|"
    r"f[oó]rmula 1|formula 1|f1|tenis|tennis|rugby|b[aá]squet|basketball|boxeo|boxing|ufc|golf|"
    r"olimp\w*|olympic\w*|m[uú]sica|music|concierto\w*|concert\w*|recital\w*|cantante\w*|singer|"
    r"[aá]lbum|album|festival(?:es)?|grammy|oscar\w*|netflix|pel[ií]cula\w*|movie\w*|far[aá]ndula|"
    r"celebrit\w*|famos[oa]s?|hor[oó]scopo|horoscope|influencer|tiktok|"
    r"malvinas|falklands?|"
    r"recetas?|recipes?|chef\w*|gastronom\w*|restaurant\w*|turismo|tourism") + _fin)

# Policiales / accidentes menores: se descartan salvo que el título trate de un producto central
RX_EXCL_SUAVE = _rx(_ini + (
    r"polic[ií]a\w*|police|detenid\w*|arrest\w*|asesin\w*|homicidi\w*|murder\w*|crimen\w*|crime|"
    r"robos?|asalto\w*|robbery|secuestr\w*|narco\w*|tiroteo\w*|shooting|accidente\w*|accident|"
    r"choque|incendio\w*|femicidi\w*|estafa\w*|fraud\w*|condena\w*|sentenced|prisi[oó]n|jail|prison") + _fin)

# Contexto agro general (para medios especializados)
RX_AGRO = _rx(_ini + r"agr[ií]\w*|agro\w*|farm\w*|crops?|cultivos?|grains?|granos?|cereal\w*|oilseeds?|oleaginos\w*|livestock|ganader\w*|cattle|beef|dairy" + _fin)

# Economía / mercados que aparecen en las queries (dólar, yuan, aranceles, tasas...)
RX_MACRO = _rx(_ini + (
    r"cotizaci[oó]n del (?:d[oó]lar|yuan)|d[oó]lar (?:blue|oficial|mayorista|futuro|ccl|mep)|precio del d[oó]lar|"
    r"yuan|renminbi|tipo de cambio|exchange rates?|dollar index|aranceles?|tariffs?|trade wars?|"
    r"guerras? comercial\w*|retenciones|tasas? de inter[eé]s|interest rates?") + _fin)
RX_ELEC = _rx(_ini + r"elecciones presidenciales|presidential elections?" + _fin)
FUENTES_ECO = {"economia", "mercados", "comercio exterior", "politica comercial",
               "logistica", "estadisticas", "oficial"}


# Grandes conflictos bélicos: Rusia-Ucrania, Irán-Israel-EE.UU., Gaza, Líbano, Yemen, Mar Rojo, Ormuz...
RX_GUERRA_ACTORES = _rx(_ini + (
    r"ucrania|ukraine|ukrainian|ucraniano\w*|rusia|russia|russian|ruso\w*|kremlin|putin|zelensky|zelenski|"
    r"kiev|kyiv|odesa|odessa|crimea|donbas|donbass|"
    r"israel|israeli|israel[ií]\w*|gaza|hamas|ham[aá]s|hezbol\w*|hezbollah|l[ií]bano|lebanon|"
    r"ir[aá]n|iranian|iran[ií]\w*|teher[aá]n|tehran|hut[ií]es?|houthis?|yemen|"
    r"hormuz|ormuz|red sea|mar rojo|black sea|mar negro|siria|syria|otan|nato|"
    r"pent[aá]gono|pentagon") + _fin)
RX_GUERRA_ACCION = _rx(_ini + (
    r"guerra|war|conflict\w*|ataque\w*|atac[oó]\w*|attack\w*|strikes?|struck|airstrikes?|bombard\w*|bombing|bombed|"
    r"misil\w*|missiles?|dron(?:es)?|drones?|invasi[oó]n|invasion|ofensiva|offensive|alto el fuego|ceasefire|"
    r"tregua|truce|negociaciones de paz|peace (?:talks|deal|plan)|escalada|escalat\w*|militar\w*|military|"
    r"tropas|troops|nuclear\w*|sanciones|sanctions|hostilidades|hostilities|blockade|bloqueo") + _fin)


def es_guerra_importante(texto):
    return bool(RX_GUERRA_ACTORES.search(texto) and RX_GUERRA_ACCION.search(texto)
                and not RX_NO_BELICO.search(texto))


def es_relevante(texto, tipo):
    """True solo si la noticia trata de agro, ganadería, energía, logística, mercados/economía
    vinculada a las queries, o de un gran conflicto bélico."""
    if RX_EXCL_DURO.search(texto):
        return False
    if es_guerra_importante(texto):        # antes del filtro de policiales: "crímenes de guerra", etc.
        return True
    tags = set(etiquetar(texto))
    nucleo = bool(tags & NUCLEO)
    if RX_EXCL_SUAVE.search(texto) and not nucleo:
        return False
    if nucleo:
        return True
    ctx = bool(RX_CTX.search(texto))
    if tags and ctx:
        return True
    if tipo == "agro" and (tags or RX_AGRO.search(texto)):
        return True
    if RX_MACRO.search(texto) and (ctx or tipo in FUENTES_ECO):
        return True
    if RX_ELEC.search(texto) and ctx:
        return True
    return bool(clasificar(texto))      # alertas de precio o ataque bélico con impacto en mercados


# Idioma rápido, para no descartar de entrada títulos en portugués, francés, alemán, ruso, etc.
from langdetect import detect as _detect, DetectorFactory as _DF
_DF.seed = 0


def _lang(t):
    t = re.sub(r"\s+[-–|]\s+[^-–|]{2,40}$", "", t)
    try:
        return _detect(t)
    except Exception:
        return "auto"


def relevante_previa(titulo, tipo):
    """Primera pasada (antes de traducir). Si el título no está en español/inglés,
    no se descarta todavía: se decide después de traducirlo."""
    if RX_EXCL_DURO.search(titulo):
        return False
    if es_relevante(titulo, tipo):
        return True
    return _lang(titulo) not in ("es", "en")

# %% 4. Candidatas, traducción y segunda pasada contra repetidas
_n0 = len(noticias)
_ok = pd.Series([relevante_previa(t, c) for t, c in zip(noticias["titulo"], noticias["cat"])],
                index=noticias.index, dtype=bool)
noticias = noticias[_ok].reset_index(drop=True)
print(f"{_n0 - len(noticias)} noticias descartadas por no tratar de agro, ganadería, energía o logística")

noticias["pais"] = [detectar_pais(t) for t in noticias["titulo"]]
noticias["alertas"] = [clasificar(t) for t in noticias["titulo"]]
print(f"{noticias['pais'].notna().sum()} de {len(noticias)} noticias mencionan algún país del mapa")

_idx = set()
for _p, _g in noticias[noticias["pais"].notna()].groupby("pais"):
    _idx |= set(_g.head(MAX_GUARDAR + 20).index)
_idx |= set(noticias[noticias["alertas"].map(bool)].head(MAX_ALERTAS_GUARDAR + 30).index)
cand = noticias.loc[sorted(_idx)].copy()

# ---------- TRADUCCIÓN DE CUALQUIER IDIOMA A ESPAÑOL (gratis, sin DeepL) ----------
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0

errores_trad = []
traduccion_bloqueada = False   # True si el servicio no responde en todo un lote
_MAP_IDIOMA = {"zh-cn": "zh-CN", "zh-tw": "zh-TW"}

# "google" = gratis y sin clave (deep-translator) | "deepl" = requiere DEEPL_API_KEY | "ninguno"
TRADUCTOR = os.environ.get("TRADUCTOR", "google").strip().lower()
GoogleTranslator = None
_deepl_tr = None
if TRADUCTOR == "google":
    try:
        from deep_translator import GoogleTranslator
    except ImportError:
        print("Aviso: falta 'pip install deep-translator'; se muestran los títulos sin traducir.")
elif TRADUCTOR == "deepl":
    import deepl
    _k = os.environ.get("DEEPL_API_KEY", "").strip()
    _deepl_tr = deepl.Translator(_k) if _k else None
print(f"Motor de traducción: {TRADUCTOR}")

# Caché: cada título se traduce una sola vez y se reutiliza en las corridas siguientes
CACHE_TRAD = "cache_traducciones.json"
MAX_CACHE = 6000
try:
    with open(CACHE_TRAD, encoding="utf-8") as fh:
        _cache = json.load(fh)
except Exception:
    _cache = {}
print(f"Caché de traducciones: {len(_cache)} títulos")


def _guardar_cache():
    global _cache
    if len(_cache) > MAX_CACHE:                      # descarta los más viejos
        _cache = dict(list(_cache.items())[-MAX_CACHE:])
    try:
        with open(CACHE_TRAD, "w", encoding="utf-8") as fh:
            json.dump(_cache, fh, ensure_ascii=False)
    except Exception as e:
        errores_trad.append(repr(e)[:200])


def idioma(titulo):
    """Idioma del título (sin la fuente del final). 'auto' si no se puede detectar."""
    t = re.sub(r"\s+[-–|]\s+[^-–|]{2,40}$", "", titulo)
    try:
        cod = detect(t)
        return _MAP_IDIOMA.get(cod, cod)
    except Exception:
        return "auto"


def _google_uno(t):
    err = ""
    for intento in range(3):
        try:
            r = GoogleTranslator(source="auto", target="es").translate(t)
            if r:
                return r
        except Exception as e:
            err = repr(e)[:200]
        time.sleep(1.5 * (intento + 1))
    errores_trad.append(err or "respuesta vacía")
    return None


def traducir_lote(textos, origen):
    """Traduce títulos al español usando la caché; si el motor falla, devuelve los originales."""
    global traduccion_bloqueada
    salida, nuevos = {}, []
    for t in textos:
        if t in _cache:
            salida[t] = _cache[t]
        else:
            nuevos.append(t)
    if nuevos and not traduccion_bloqueada:
        if TRADUCTOR == "google" and GoogleTranslator is not None:
            with ThreadPoolExecutor(max_workers=4) as ex:
                res = list(ex.map(_google_uno, nuevos))
            fallos = 0
            for t, r in zip(nuevos, res):
                if r:
                    salida[t] = r
                    _cache[t] = r
                else:
                    fallos += 1
            if fallos == len(nuevos) and len(nuevos) >= 5:
                traduccion_bloqueada = True
                print("Aviso: el traductor no respondió (¿bloqueo temporal?); se muestran los originales.")
            _guardar_cache()
        elif TRADUCTOR == "deepl" and _deepl_tr is not None:
            try:
                res = _deepl_tr.translate_text(nuevos, target_lang="ES")
                for t, r in zip(nuevos, res):
                    salida[t] = r.text
                    _cache[t] = r.text
                _guardar_cache()
            except Exception as e:
                traduccion_bloqueada = True
                errores_trad.append(repr(e)[:200])
                print(f"Aviso: DeepL rechazó el pedido ({type(e).__name__}); se muestran los originales.")
    return [salida.get(t, t) for t in textos]


originales = list(dict.fromkeys(cand["titulo"]))
por_idioma = {}
for t in originales:
    por_idioma.setdefault(idioma(t), []).append(t)
print("Idiomas detectados:", {k: len(v) for k, v in sorted(por_idioma.items(), key=lambda x: -len(x[1]))})

traducciones = {}
for lang, titulos in por_idioma.items():
    if lang == "es":
        for t in titulos:
            traducciones[t] = t
        continue
    for i in range(0, len(titulos), 40):          # lotes de 40 títulos
        g = titulos[i:i + 40]
        for t_orig, t_es in zip(g, traducir_lote(g, lang)):
            traducciones[t_orig] = t_es

cand["es"] = [traducciones.get(t, t) for t in cand["titulo"]]

# Segunda pasada de relevancia, ya con el título traducido (para títulos en otros idiomas)
_n1 = len(cand)
cand = cand[[es_relevante(f"{o} {e}", c) for o, e, c in zip(cand["titulo"], cand["es"], cand["cat"])]].copy()
print(f"{_n1 - len(cand)} noticias descartadas tras traducir por no ser relevantes")

print(f"{len(originales)} títulos · {sum(1 for t in originales if traducciones.get(t, t).strip() != t.strip())} traducidos")
if errores_trad:
    print(f"Aviso: {len(errores_trad)} errores de traducción. Primero: {errores_trad[0]}")
# ---------- FIN TRADUCCIÓN ----------

_antes = len(cand)
cand = quitar_repetidas(cand, "es", UMBRAL_TRADUCIDO)
print(f"{_antes - len(cand)} repetidas más descartadas tras traducir")


def _item(r):
    return {
        "t": r["es"],
        "o": r["titulo"],
        "l": r["link"],
        "f": r["fuente"],
        "d": r["fecha"].astimezone(ART).strftime("%d/%m %H:%M"),
        "a": r["alertas"],
        "p": etiquetar(r["titulo"] + " " + r["es"]),
    }


conteo = {}
for _, r in cand[cand["pais"].notna()].iterrows():
    lista = conteo.setdefault(r["pais"], [])
    if len(lista) < MAX_GUARDAR:
        lista.append(_item(r))

alertas_lista = [_item(r) for _, r in cand[cand["alertas"].map(bool)].head(MAX_ALERTAS_GUARDAR).iterrows()]
print(f"{len(alertas_lista)} alertas")

paises_ord = sorted(conteo, key=lambda p: len(conteo[p]), reverse=True)
vis = {p: conteo[p][:MAX_POR_PAIS] for p in paises_ord}
total_mostradas = sum(len(v) for v in vis.values())

# %% 4b. Mini resumen de cada noticia (se ve al pasar el mouse sobre el título)
# Se baja la descripción que publica cada nota (og:description / meta description), se traduce al español
# y se guarda en caché. Si el medio bloquea el acceso (paywall, etc.), la noticia queda sin resumen
# y el título funciona igual.
# Requiere: pip install googlenewsdecoder   (los links de Google News son redirecciones y hay que decodificarlos)
import html as _html
import urllib.request
try:
    from googlenewsdecoder import gnewsdecoder
except ImportError:
    gnewsdecoder = None
    print("AVISO: falta 'pip install googlenewsdecoder'; NO se generan resúmenes. "
          "Agregalo al paso pip install del workflow.")

RESUMENES = True            # False = sin resúmenes (corrida más rápida)
RESUMEN_MAX_NUEVOS = 200    # máximo de notas nuevas a resumir por corrida (el resto queda para la próxima)
RESUMEN_MAX_CHARS = 300     # largo máximo del resumen
CACHE_RES = "cache_resumenes_v2.json"
MAX_CACHE_RES = 4000
# Primero como un navegador; si no hay descripción, como el rastreador de Facebook
# (muchos medios con paywall le muestran la descripción a ese bot).
_UAS = ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)"]

try:
    with open(CACHE_RES, encoding="utf-8") as fh:
        _cache_res = json.load(fh)
except Exception:
    _cache_res = {}
_res_temp = {}              # resúmenes que no se pudieron traducir: se muestran hoy pero no se guardan
print(f"Caché de resúmenes: {len(_cache_res)} notas")


def _url_real(link):
    """Los links de Google News son redirecciones: hay que decodificarlos para llegar a la nota.
    Devuelve (url, mensaje_de_error)."""
    if "news.google.com" not in link:
        return link, ""
    if gnewsdecoder is None:
        return None, "librería googlenewsdecoder no instalada"
    try:
        r = gnewsdecoder(link, interval=1)
    except Exception as e:
        return None, repr(e)[:150]
    # las versiones nuevas devuelven "success"; las viejas, "status"
    if isinstance(r, dict) and (r.get("success") or r.get("status")) and r.get("decoded_url"):
        return r["decoded_url"], ""
    return None, str((r or {}).get("message", "respuesta vacía"))[:150]


_RX_META = re.compile(r"<meta\s[^>]*>", re.I)
_RX_ATTR = re.compile(r'([\w:-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')


def _meta_desc(txt):
    cand = {}
    for tag in _RX_META.findall(txt):
        at = {k.lower(): (v1 or v2) for k, v1, v2 in _RX_ATTR.findall(tag)}
        clave = (at.get("property") or at.get("name") or "").lower()
        if clave in ("og:description", "twitter:description", "description") and at.get("content"):
            cand.setdefault(clave, at["content"])
    for k in ("og:description", "twitter:description", "description"):
        if k in cand:
            d = " ".join(_html.unescape(cand[k]).split())
            if len(d) > 40:
                return d
    return ""


def _descripcion(url):
    """Devuelve la descripción de la nota, '' si no tiene, o None si no se pudo acceder."""
    accedio = False
    for ua in _UAS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Language": "es,en;q=0.8"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                cs = resp.headers.get_content_charset() or "utf-8"
                txt = resp.read(300000).decode(cs, errors="replace")
        except Exception:
            continue
        accedio = True
        d = _meta_desc(txt)
        if d:
            return d
    return "" if accedio else None


def _resumir_uno(link):
    u, msg = _url_real(link)
    if not u:
        return ("decod", msg)
    d = _descripcion(u)
    if d is None:
        return ("acceso", u)
    return ("ok", d)


def _recortar(t):
    t = " ".join(t.split())
    if len(t) <= RESUMEN_MAX_CHARS:
        return t
    return t[:RESUMEN_MAX_CHARS].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"


def agregar_resumenes(prioridad, todos):
    global _cache_res
    if not RESUMENES or gnewsdecoder is None:
        return
    titulos = {it["l"]: it["o"] for it in todos}
    pend = []
    for it in prioridad:
        if it["l"] not in _cache_res and it["l"] not in pend:
            pend.append(it["l"])
    pend = pend[:RESUMEN_MAX_NUEVOS]
    if not pend:
        return
    print(f"Resumiendo {len(pend)} notas nuevas (puede tardar unos minutos)...")
    with ThreadPoolExecutor(max_workers=4) as ex:
        crudos = list(ex.map(_resumir_uno, pend))
    listos, a_traducir = {}, []
    n_dec = n_acc = n_sin = 0
    ej_dec = ej_acc = ""
    for l, (estado, d) in zip(pend, crudos):
        if estado == "decod":               # no se pudo decodificar el link: se reintenta en la próxima corrida
            n_dec += 1
            ej_dec = ej_dec or d
            continue
        if estado == "acceso":              # el medio no dejó entrar: se reintenta en la próxima corrida
            n_acc += 1
            ej_acc = ej_acc or d
            continue
        if not d:
            n_sin += 1
            listos[l] = ""
            continue
        tk_d, tk_t = tokens(d), tokens(titulos.get(l, ""))
        if tk_d and tk_t and len(tk_d & tk_t) / len(tk_d | tk_t) >= 0.8:
            listos[l] = ""                  # la descripción repite el título: no aporta
        elif idioma(d) == "es":
            listos[l] = d
        else:
            a_traducir.append((l, d))
    if a_traducir:
        trad = traducir_lote([d for _, d in a_traducir], "auto")
        for (l, d), t in zip(a_traducir, trad):
            if t.strip() == d.strip():      # no se tradujo: se muestra hoy, se reintenta después
                _res_temp[l] = _recortar(d)
            else:
                listos[l] = t
    print(f"Resúmenes: {len(pend) - n_dec - n_acc - n_sin} con texto · {n_sin} sin descripción · "
          f"{n_dec} links que no se pudieron decodificar · {n_acc} notas sin acceso")
    if ej_dec:
        print("  Ejemplo de error al decodificar:", ej_dec)
    if ej_acc:
        print("  Ejemplo de nota sin acceso:", ej_acc)
    for l, t in listos.items():
        _cache_res[l] = _recortar(t) if t else ""
    if len(_cache_res) > MAX_CACHE_RES:
        _cache_res = dict(list(_cache_res.items())[-MAX_CACHE_RES:])
    try:
        with open(CACHE_RES, "w", encoding="utf-8") as fh:
            json.dump(_cache_res, fh, ensure_ascii=False)
    except Exception as e:
        print("Aviso: no se pudo guardar la caché de resúmenes:", repr(e)[:100])


_todos = [it for v in conteo.values() for it in v] + alertas_lista
_prio = alertas_lista[:MAX_ALERTAS] + [it for v in vis.values() for it in v] + _todos
agregar_resumenes(_prio, _todos)
for it in _todos:
    it["r"] = _cache_res.get(it["l"]) or _res_temp.get(it["l"], "")
print(f"{sum(1 for it in _todos if it['r'])} de {len(_todos)} notas con resumen")

# %% 5. Mapa
import plotly.graph_objects as go

lats = [PAISES[p][0] for p in paises_ord]
lons = [PAISES[p][1] for p in paises_ord]
cant = [len(vis[p]) for p in paises_ord]
n_alert = [sum(1 for x in vis[p] if x["a"]) for p in paises_ord]
colores = [COL["alerta"] if k else COL["marcador"] for k in n_alert]
bordes = ["#ffffff"] * len(n_alert)
tams = [min(12 + 2 * n, 50) for n in cant]
hover = [f"<b>{p}</b> · {n} noticias"
         + (f" · <span style='color:{COL['alerta']}'>{k} Alertas de Precios</span>" if k else "")
         + "<br><i>Clic para fijar las noticias en el panel</i>"
         for p, n, k in zip(paises_ord, cant, n_alert)]

fig = go.Figure()

for escala, op in [(1.7, 0.14)]:
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons, mode="markers", hoverinfo="skip", showlegend=False,
        marker=dict(size=[t * escala for t in tams], color=colores, opacity=op, line=dict(width=0)),
    ))

fig.add_trace(go.Scattergeo(
    lat=lats, lon=lons, mode="markers+text", showlegend=False,
    customdata=paises_ord,
    text=paises_ord,
    textposition="top center", textfont=dict(color=COL["titulo"], size=11, family=FUENTE),
    hovertext=hover, hoverinfo="text",
    hoverlabel=dict(bgcolor="#ffffff", bordercolor=COL["marcador"], font=dict(color=COL["texto"], size=12, family=FUENTE)),
    marker=dict(size=tams, color=colores, opacity=0.95, line=dict(width=2, color=bordes)),
))

fig.update_geos(
    projection_type="natural earth",
    showland=True, landcolor=COL["tierra"],
    showocean=False,
    showcountries=True, countrycolor="#ffffff", countrywidth=0.8,
    showcoastlines=True, coastlinecolor="#ffffff", coastlinewidth=0.8,
    showframe=False, bgcolor="rgba(0,0,0,0)", lataxis_range=[-58, 80],
)
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family=FUENTE),
    margin=dict(l=10, r=10, t=10, b=10),
)

POST_SCRIPT = """
var gd = document.getElementById('{plot_id}');
var DATA = __DATA__;
var ALERTAS = __ALERTAS__;
var panel = document.getElementById('lista');
var listaAl = document.getElementById('lista-alertas');
var titulo = document.getElementById('titulo-panel');
var hint = document.getElementById('hint');
var fijado = null;
var actual = null;
var TOUCH = window.matchMedia('(hover: none)').matches;
var MQ = window.matchMedia('(max-width: 800px) and (orientation: portrait)');
var ESC = MQ.matches ? 0.62 : 1;
function vistaInicial() {
  try {
    if (MQ.matches) Plotly.relayout(gd, {'geo.projection.scale': 1.5, 'geo.center.lon': 12});
    else Plotly.relayout(gd, {'geo.projection.scale': 1, 'geo.center.lon': null, 'geo.center.lat': null});
  } catch (e) {}
}

/* ---------- Tooltip con mini resumen ---------- */
var tip = document.createElement('div'); tip.id = 'tip'; document.body.appendChild(tip);
function ponerTip(ev) {
  var x = ev.clientX + 14, y = ev.clientY + 18, w = tip.offsetWidth, h = tip.offsetHeight;
  if (x + w > window.innerWidth - 8) x = Math.max(8, ev.clientX - w - 14);
  if (y + h > window.innerHeight - 8) y = Math.max(8, ev.clientY - h - 12);
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
function abrirTip(ev, n) {
  tip.innerHTML = '';
  var cab = document.createElement('b');
  cab.textContent = (n.f ? n.f + ' · ' : '') + n.d;
  tip.appendChild(cab);
  var cuerpo = document.createElement('span');
  if (n.r) { cuerpo.textContent = n.r; }
  else { cuerpo.textContent = 'Resumen no disponible para esta nota.'; cuerpo.className = 'sin'; }
  tip.appendChild(cuerpo);
  if (n.o && n.o !== n.t) {
    var org = document.createElement('em');
    org.textContent = 'Original: ' + n.o;
    tip.appendChild(org);
  }
  tip.style.display = 'block';
  ponerTip(ev);
}
function cerrarTip() { tip.style.display = 'none'; }

function crearItem(n) {
  var li = document.createElement('li');
  if (n.a && n.a.length) li.className = 'alerta';
  var a = document.createElement('a');
  a.href = n.l; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = n.t;
  if (!TOUCH) {
    a.addEventListener('mouseenter', function (ev) { abrirTip(ev, n); });
    a.addEventListener('mousemove', ponerTip);
    a.addEventListener('mouseleave', cerrarTip);
  }
  var s = document.createElement('small');
  s.textContent = (n.f ? n.f + ' · ' : '') + n.d;
  li.appendChild(a); li.appendChild(s);
  (n.a || []).forEach(function (t) {
    var b = document.createElement('span');
    b.className = 'badge' + (t.indexOf('bélico') >= 0 ? ' bel' : '');
    b.textContent = t;
    li.appendChild(b);
  });
  return li;
}
function mostrar(pais) {
  if (pais === actual) return;
  actual = pais;
  cerrarTip();
  var items = visibles(pais);
  titulo.textContent = pais + ' · ' + items.length + ' noticias';
  panel.innerHTML = '';
  items.forEach(function (n) { panel.appendChild(crearItem(n)); });
  if (!items.length) panel.innerHTML = '<li>Sin noticias para este filtro.</li>';
  panel.scrollTop = 0;
}
var MAXP = __MAXP__, MAXA = __MAXA__;
var COL_AL = '__COL_AL__', COL_OK = '__COL_OK__';
var PAISES = __PAISES__;
var GRUPOS = __TAGS__;
var sel = {}, soloAl = false, modoY = false;
function pasa(n) {
  if (soloAl && !(n.a && n.a.length)) return false;
  var ks = Object.keys(sel);
  if (!ks.length) return true;
  var tg = n.p || [];
  if (modoY) return ks.every(function (k) { return tg.indexOf(k) >= 0; });
  return tg.some(function (t) { return sel[t]; });
}
function visibles(pais) { return (DATA[pais] || []).filter(pasa).slice(0, MAXP); }
function renderAlertas() {
  cerrarTip();
  var it = ALERTAS.filter(pasa).slice(0, MAXA);
  document.getElementById('cuenta-alertas').textContent = it.length;
  listaAl.innerHTML = '';
  if (!it.length) { listaAl.innerHTML = '<li>Sin alertas para este filtro.</li>'; return; }
  it.forEach(function (n) { listaAl.appendChild(crearItem(n)); });
}
function aplicarFiltro() {
  var sizes = [], cols = [], txt = [], hov = [], total = 0;
  PAISES.forEach(function (p) {
    var it = visibles(p), n = it.length;
    var k = it.filter(function (x) { return x.a && x.a.length; }).length;
    total += n;
    sizes.push(n ? Math.min(12 + 2 * n, 50) * ESC : 0);
    cols.push(k ? COL_AL : COL_OK);
    txt.push(n ? p : '');
    hov.push(n ? '<b>' + p + '</b> · ' + n + ' noticias'
      + (k ? " · <span style='color:" + COL_AL + "'>" + k + ' Alertas de Precios</span>' : '')
      + '<br><i>Clic para fijar las noticias en el panel</i>' : '');
  });
  var glow = function (f) { return sizes.map(function (x) { return x * f; }); };
  Plotly.restyle(gd, {'marker.size': [glow(1.7)], 'marker.color': [cols]}, [0]);
  Plotly.restyle(gd, {'marker.size': [sizes], 'marker.color': [cols], 'text': [txt], 'hovertext': [hov]}, [1]);
  var nt = document.getElementById('n-total'); if (nt) nt.textContent = total;
}
function refrescarPanel() { var p = fijado || actual; actual = null; if (p) mostrar(p); }

/* ---------- Filtros agrupados ---------- */
var barra = document.getElementById('filtros');
var cuenta = {};
Object.keys(DATA).forEach(function (p) {
  DATA[p].forEach(function (n) { (n.p || []).forEach(function (t) { cuenta[t] = (cuenta[t] || 0) + 1; }); });
});
function chip(txt, cls, fn, padre) {
  var b = document.createElement('button');
  b.type = 'button'; b.className = 'chip ' + cls; b.textContent = txt;
  b.addEventListener('click', fn); padre.appendChild(b); return b;
}
var fTop = document.createElement('div'); fTop.className = 'f-top'; barra.appendChild(fTop);
var fCuerpo = document.createElement('div'); fCuerpo.className = 'f-grupos'; barra.appendChild(fCuerpo);
var btnTodos = chip('Todos', '', function () { sel = {}; soloAl = false; cambiar(); }, fTop);
var btnAl = chip('Solo alertas', 'al', function () { soloAl = !soloAl; cambiar(); }, fTop);
var fModo = document.createElement('div'); fModo.className = 'f-modo'; fTop.appendChild(fModo);
var fModoT = document.createElement('span'); fModoT.textContent = 'Combinar filtros'; fModo.appendChild(fModoT);
var fModoB = document.createElement('div'); fModoB.className = 'f-modo-btns'; fModo.appendChild(fModoB);
var btnO = chip('Alguno', '', function () { modoY = false; cambiar(); }, fModoB);
var btnY = chip('Todos a la vez', '', function () { modoY = true; cambiar(); }, fModoB);
var fModoAyuda = document.createElement('small'); fModo.appendChild(fModoAyuda);
var btnVer = chip('Filtros', 'ver', function () {
  barra.classList.toggle('cerrado'); rotuloVer();
  setTimeout(function () { Plotly.Plots.resize(gd); }, 50);
}, fTop);
var btnPanel = document.getElementById('btn-filtros');
var appEl = document.getElementById('app');
function rotuloPanel() {
  if (!btnPanel) return;
  var oculto = appEl.classList.contains('sin-filtros');
  var n = Object.keys(sel).length + (soloAl ? 1 : 0);
  btnPanel.textContent = (oculto ? '› Mostrar filtros' : '‹ Ocultar filtros') + (oculto && n ? ' (' + n + ')' : '');
  btnPanel.setAttribute('aria-expanded', oculto ? 'false' : 'true');
}
if (btnPanel) btnPanel.addEventListener('click', function () {
  appEl.classList.toggle('sin-filtros');
  rotuloPanel();
  setTimeout(function () { Plotly.Plots.resize(gd); }, 260);
});
var chips = {};
var infoGrupos = [];
GRUPOS.forEach(function (g) {
  var fila = document.createElement('div'); fila.className = 'f-grupo';
  var nom = document.createElement('div'); nom.className = 'f-nombre';
  nom.setAttribute('role', 'button'); nom.tabIndex = 0; nom.setAttribute('aria-expanded', 'true');
  var nomT = document.createElement('span'); nomT.textContent = g[0]; nom.appendChild(nomT);
  var nomC = document.createElement('span'); nomC.className = 'f-cnt'; nom.appendChild(nomC);
  var alternar = function () {
    var p = fila.classList.toggle('plegado');
    nom.setAttribute('aria-expanded', p ? 'false' : 'true');
  };
  nom.addEventListener('click', alternar);
  nom.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); alternar(); }
  });
  var cont = document.createElement('div'); cont.className = 'f-chips';
  var claves = [];
  infoGrupos.push({ claves: claves, cnt: nomC });
  g[1].forEach(function (t) {
    var k = t[0];
    claves.push(k);
    chips[k] = chip(t[1] + (cuenta[k] ? ' (' + cuenta[k] + ')' : ''), cuenta[k] ? '' : 'vacio', function () {
      if (sel[k]) { delete sel[k]; } else { sel[k] = true; }
      cambiar();
    }, cont);
  });
  fila.appendChild(nom); fila.appendChild(cont); fCuerpo.appendChild(fila);
});
if (MQ.matches) barra.classList.add('cerrado');
var eraMovil = MQ.matches;
function rotuloVer() {
  var n = Object.keys(sel).length;
  btnVer.textContent = 'Filtros' + (n ? ' (' + n + ')' : '') + (barra.classList.contains('cerrado') ? ' ▾' : ' ▴');
}
function cambiar() {
  btnTodos.classList.toggle('on', !Object.keys(sel).length && !soloAl);
  Object.keys(chips).forEach(function (k) { chips[k].classList.toggle('on', !!sel[k]); });
  infoGrupos.forEach(function (g) {
    var n = g.claves.filter(function (k) { return sel[k]; }).length;
    g.cnt.textContent = n || '';
    g.cnt.classList.toggle('si', n > 0);
  });
  btnAl.classList.toggle('on', soloAl);
  btnO.classList.toggle('on', !modoY);
  btnY.classList.toggle('on', modoY);
  fModoAyuda.textContent = modoY
    ? 'Solo noticias que mencionen TODOS los temas marcados (ej.: girasol y soja juntos).'
    : 'Noticias que mencionen ALGUNO de los temas marcados (ej.: girasol o soja).';
  rotuloVer(); rotuloPanel();
  aplicarFiltro(); renderAlertas(); refrescarPanel();
}
cambiar();
function actualizarHint() {
  hint.textContent = fijado
    ? (TOUCH ? 'Mostrando las noticias de ' + fijado + '. Tocá otro círculo para cambiar.'
             : 'Fijado: ' + fijado + '. Clic en el mismo círculo para soltar, o en otro para cambiar.')
    : (TOUCH ? 'Tocá un círculo del mapa para ver sus noticias. Rojo = tiene alertas de precios.'
             : 'Pasá el mouse sobre un círculo para ver sus noticias. Clic para fijarlas. Rojo = tiene alertas de precios.');
}
gd.on('plotly_hover', function (e) {
  var p = e.points[0];
  if (!p.customdata || fijado) return;
  mostrar(p.customdata);
});
function abrirLink(ev) {
  var a = ev.target.closest('a');
  if (!a) return;
  ev.preventDefault();
  var w = window.open(a.href, '_blank');
  if (w) { w.opener = null; } else { window.location.href = a.href; }
}
panel.addEventListener('click', abrirLink);
listaAl.addEventListener('click', abrirLink);
gd.on('plotly_click', function (e) {
  var p = e.points[0];
  if (!p.customdata) return;
  if (!TOUCH && fijado === p.customdata) {
    fijado = null;
  } else {
    fijado = p.customdata;
    mostrar(p.customdata);
  }
  actualizarHint();
});
actualizarHint();
function ajustar() {
  var m = MQ.matches;
  if (m !== eraMovil) { eraMovil = m; barra.classList.toggle('cerrado', m); rotuloVer(); vistaInicial(); }
  var esc = m ? 0.62 : 1;
  if (esc !== ESC) { ESC = esc; aplicarFiltro(); }
  Plotly.relayout(gd, {'margin.l': m ? 4 : 10, 'margin.r': m ? 4 : 10, 'margin.t': m ? 4 : 10, 'margin.b': m ? 4 : 10});
  Plotly.restyle(gd, {'textfont.size': m ? 10 : 11}, [1]);
  Plotly.Plots.resize(gd);
}

/* ---------- Botones de zoom para pantallas táctiles ---------- */
(function () {
  var cont = document.getElementById('mapcont');
  if (!cont) return;
  var zb = document.createElement('div'); zb.id = 'zoom';
  function escalaActual() {
    var g = gd._fullLayout && gd._fullLayout.geo;
    return (g && g.projection && g.projection.scale) || 1;
  }
  function zoomar(f) {
    try { Plotly.relayout(gd, {'geo.projection.scale': Math.max(1, Math.min(8, escalaActual() * f))}); } catch (e) {}
  }
  function boton(txt, etiqueta, fn) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = txt; b.setAttribute('aria-label', etiqueta);
    b.addEventListener('click', fn); zb.appendChild(b);
  }
  boton('+', 'Acercar el mapa', function () { zoomar(1.6); });
  boton('\u2212', 'Alejar el mapa', function () { zoomar(1 / 1.6); });
  boton('\u27F2', 'Restablecer el mapa', vistaInicial);
  cont.appendChild(zb);
})();
ajustar();
vistaInicial();
setTimeout(ajustar, 150);
window.addEventListener('resize', ajustar);
"""
_js = lambda obj: json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
post_script = (POST_SCRIPT
               .replace("__DATA__", _js(conteo))
               .replace("__ALERTAS__", _js(alertas_lista))
               .replace("__PAISES__", _js(paises_ord))
               .replace("__TAGS__", _js([[g, [[k, PRODUCTOS[k][0]] for k in ks]] for g, ks in GRUPOS_FILTRO]))
               .replace("__MAXP__", str(MAX_POR_PAIS)).replace("__MAXA__", str(MAX_ALERTAS))
               .replace("__COL_AL__", COL["alerta"]).replace("__COL_OK__", COL["marcador"]))

plot_html = fig.to_html(
    full_html=False, include_plotlyjs="cdn", div_id="mapa",
    default_height="100%", default_width="100%",
    config={"responsive": True, "displaylogo": False},
    post_script=post_script,
)


def src_imagen(ruta):
    if not ruta:
        return ""
    if ruta.startswith("http"):
        return ruta
    if os.path.exists(ruta):
        mime = mimetypes.guess_type(ruta)[0] or "image/png"
        with open(ruta, "rb") as fh:
            return f"data:{mime};base64," + base64.b64encode(fh.read()).decode()
    print(f"Aviso: no encontré la imagen '{ruta}', se omite.")
    return ""


fondo_src = src_imagen(FONDO_IMAGEN)
css_root = ":root{" + ";".join(f"--{k}:{v}" for k, v in COL.items()) + f";--fuente:{FUENTE};--fuente-t:{FUENTE_T}" + "}"
css_fondo = (f"background-image:linear-gradient({VELO_FONDO},{VELO_FONDO}),url('{fondo_src}');"
             "background-size:cover;background-position:center;background-repeat:no-repeat;"
             if fondo_src else "")
ahora = datetime.now(ART).strftime("%d/%m/%Y %H:%M")
cab_html = ('<div id="cab">'
            + '<button type="button" id="btn-filtros" class="chip" aria-expanded="true">‹ Ocultar filtros</button>'
            + '<div><h1>Noticias de granos</h1>'
            + f'<p><span id="n-total">{total_mostradas}</span> noticias &nbsp;·&nbsp; últimos {DIAS} días &nbsp;·&nbsp; actualizado {ahora}</p></div></div>')

PAGINA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Noticias de granos</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=__GFONTS__&display=swap" rel="stylesheet">
<style>
  __ROOT__
  html { -webkit-text-size-adjust:100%; }
  html, body { margin:0; height:100%; overflow:hidden; background:var(--fondo); font-family:var(--fuente); color:var(--texto); }
  body { __FONDO__ }
  #app { display:flex; height:100%; width:100%; }
  #mapwrap { display:flex; flex-direction:column; flex:1 1 0; min-width:0; height:100%; overflow:hidden; }
  #mapcont { position:relative; flex:1 1 0; min-height:0; }
  #mapcont .plotly-graph-div { width:100% !important; height:100% !important; }
  #cab { display:flex; align-items:center; gap:18px; padding:16px 24px 12px; border-bottom:3px solid var(--titulo); background:var(--panel); }
  #cab h1 { margin:0; font-family:var(--fuente-t); font-size:30px; line-height:1.12; font-weight:900; color:var(--titulo); }
  #cab p { margin:5px 0 0; font-size:13px; color:var(--suave); }
  #filtros { flex:0 0 230px; width:230px; box-sizing:border-box; padding:14px 12px; background:var(--panel2); border-right:1px solid var(--borde); overflow-y:auto; overscroll-behavior:contain; }
  .f-top { display:flex; flex-direction:column; gap:6px; margin-bottom:14px; }
  .f-top .chip { width:100%; text-align:left; }
  .f-top .chip.ver { display:none; }
  #filtros.cerrado .f-grupos { display:none; }
  .f-modo { display:flex; flex-direction:column; gap:5px; padding:8px; border:1px solid var(--borde); border-radius:10px; background:#ffffff; }
  .f-modo > span { font-size:11px; letter-spacing:.05em; text-transform:uppercase; color:var(--suave); }
  .f-modo small { font-size:11px; line-height:1.3; color:var(--suave); }
  .f-modo-btns { display:flex; gap:4px; }
  .f-grupos { display:flex; flex-direction:column; gap:14px; }
  .f-grupo { display:block; }
  .f-nombre { display:flex; align-items:center; gap:6px; cursor:pointer; user-select:none; margin-bottom:5px; padding-bottom:3px; border-bottom:2px solid var(--costa); font-family:var(--fuente-t); font-size:11px; letter-spacing:.06em; text-transform:uppercase; color:var(--titulo); }
  .f-nombre::after { content:'▾'; margin-left:auto; font-size:12px; color:var(--suave); }
  .f-nombre:hover { color:#154a22; }
  .f-nombre:focus-visible { outline:2px solid var(--marcador); outline-offset:2px; }
  .f-grupo.plegado .f-nombre::after { content:'▸'; }
  .f-grupo.plegado .f-chips { display:none; }
  .f-grupo.plegado .f-nombre { margin-bottom:0; }
  .f-cnt { display:none; min-width:16px; padding:0 5px; border-radius:999px; background:var(--titulo); color:#fff; font-family:var(--fuente); font-size:11px; letter-spacing:0; line-height:16px; text-align:center; }
  .f-cnt.si { display:inline-block; }
  .f-modo-btns .chip { width:auto; flex:1 1 0; text-align:center; padding:4px 6px; }
  .f-chips { display:flex; flex-direction:column; gap:2px; }
  .f-chips .chip { width:100%; text-align:left; border-color:transparent; background:transparent; }
  .f-chips .chip:hover { background:#e8f0e9; }
  .f-chips .chip { border-radius:8px; }
  .f-chips .chip.on { background:var(--titulo); border-color:var(--titulo); color:#fff; }
  .chip { font:inherit; font-size:13px; cursor:pointer; padding:4px 12px; border-radius:999px; border:1px solid #b9cdbc; background:#fff; color:var(--texto); }
  .chip:hover { border-color:var(--titulo); color:var(--titulo); }
  .chip.on { background:var(--titulo); border-color:var(--titulo); color:#fff; }
  .chip.al { border-color:#e0a7a3; color:var(--alerta); }
  .chip.al:hover { border-color:var(--alerta); }
  .chip.al.on { background:var(--alerta); border-color:var(--alerta); color:#fff; }
  .chip.vacio { opacity:.45; }
  #panel { flex:0 0 380px; width:380px; max-width:45vw; min-width:0; background:var(--panel); border-left:1px solid var(--borde); display:flex; flex-direction:column; }
  #panel h2 { margin:0; padding:16px 16px 4px; font-family:var(--fuente-t); font-weight:900; font-size:17px; color:var(--titulo); }
  #hint { padding:0 16px 10px; font-size:12px; color:var(--suave); }
  #alertas { margin:12px 8px 0; border:1px solid #efc9c6; border-left:4px solid var(--alerta); border-radius:0 10px 10px 0; background:#fdf6f5; }
  #alertas summary { cursor:pointer; padding:8px 10px; font-family:var(--fuente-t); font-weight:900; font-size:14px; color:var(--titulo); }
  #lista-alertas { list-style:none; margin:0; padding:0 6px 6px; max-height:210px; overflow-y:auto; overscroll-behavior:contain; }
  #lista { list-style:none; margin:0; padding:0 8px 16px; overflow-y:auto; flex:1; }
  #lista li, #lista-alertas li { padding:10px 8px; border-bottom:1px solid var(--borde); }
  #lista li.alerta { border-left:3px solid var(--alerta); }
  #lista a, #lista-alertas a { color:var(--link); text-decoration:none; font-size:14px; line-height:1.35; font-weight:500; }
  #lista a:hover, #lista-alertas a:hover { text-decoration:underline; }
  #lista small, #lista-alertas small { display:block; margin-top:3px; color:var(--suave); font-size:12px; }
  #tip { position:fixed; z-index:9999; display:none; max-width:340px; padding:10px 12px; background:#fff; color:var(--texto); border:1px solid var(--borde); border-left:3px solid var(--marcador); border-radius:10px; box-shadow:0 4px 14px rgba(31,92,46,.15); font-size:13px; line-height:1.4; pointer-events:none; }
  #tip b { display:block; margin-bottom:4px; font-size:11px; color:var(--suave); font-weight:500; }
  #tip .sin { color:var(--suave); font-style:italic; }
  #tip em { display:block; margin-top:6px; padding-top:6px; border-top:1px solid var(--borde); font-size:11px; color:var(--suave); }
  .badge { display:inline-block; margin:4px 4px 0 0; padding:1px 8px; border-radius:999px; font-size:11px; background:#fbeaea; color:#8a1c16; border:1px solid #efc9c6; font-weight:600; }
  .badge.bel { background:#f6d5d3; color:#7a1712; }
  #app { height:100%; height:100dvh; }
  #lista { overscroll-behavior:contain; -webkit-overflow-scrolling:touch; }
  #filtros.cerrado .f-modo { display:none; }
  #filtros { transition:flex-basis .2s ease, width .2s ease, padding .2s ease; }
  #btn-filtros { white-space:nowrap; flex:0 0 auto; }
  @media not all and (max-width: 800px) and (orientation: portrait) {
    #app.sin-filtros #filtros { flex:0 0 0; width:0; padding-left:0; padding-right:0; border-right:0; overflow:hidden; visibility:hidden; }
  }
  #zoom { position:absolute; right:8px; bottom:8px; z-index:5; display:none; flex-direction:column; gap:6px; }
  #zoom button { width:40px; height:40px; padding:0; border-radius:50%; border:1px solid var(--costa); background:#fff; color:var(--titulo); font-size:22px; line-height:1; cursor:pointer; box-shadow:0 2px 6px rgba(31,92,46,.18); -webkit-tap-highlight-color:transparent; }
  #zoom button:active { background:#e8f0e9; }
  @media (hover: none) {
    #zoom { display:flex; }
    .modebar-container { display:none !important; }
  }
  @media (orientation: landscape) and (max-height: 520px) {
    #filtros { flex-basis:150px; width:150px; padding:8px; }
    #panel { flex-basis:270px; width:270px; }
    #cab { padding:8px 14px; }
    #cab h1 { font-size:20px; }
    #cab p { font-size:11px; margin-top:3px; }
    .chip { font-size:12px; padding:4px 9px; }
    .f-modo small { display:none; }
    #panel h2 { font-size:15px; padding:8px 12px 2px; }
    #hint { padding:0 12px 6px; }
  }
  @media (max-width: 800px) and (orientation: portrait) {
    #app { flex-direction:column; }
    #mapwrap { display:contents; }
    #btn-filtros { display:none; }
    #cab { order:0; gap:10px; padding:calc(8px + env(safe-area-inset-top)) 14px 8px; }
    #cab h1 { font-size:20px; }
    #cab p { font-size:11px; margin-top:3px; }
    #filtros { order:1; flex:0 0 auto; width:auto; padding:8px 12px; border-right:0; border-bottom:1px solid var(--borde); overflow-y:visible; }
    #mapcont { order:2; flex:0 0 auto; height:100vw; min-height:260px; max-height:58vh; max-height:58dvh; }
    #panel { order:3; flex:1 1 0; width:auto; max-width:none; min-height:0; border-left:0; border-top:1px solid var(--borde); }
    .f-top { flex-direction:row; flex-wrap:wrap; gap:6px; margin-bottom:0; }
    .f-top .chip { width:auto; }
    .f-top .chip.ver { display:inline-block; margin-left:auto; }
    .f-modo { flex:1 1 100%; box-sizing:border-box; }
    .f-modo-btns .chip { padding:8px 6px; }
    .f-grupos { margin-top:8px; max-height:38vh; overflow-y:auto; }
    .f-chips { flex-direction:row; flex-wrap:wrap; gap:6px; }
    .f-chips .chip { width:auto; border-color:#b9cdbc; background:#fff; border-radius:999px; }
    .f-chips .chip.on { background:var(--titulo); border-color:var(--titulo); }
    .chip { white-space:nowrap; flex:0 0 auto; font-size:14px; padding:7px 13px; min-height:36px; }
    #panel h2 { font-size:16px; padding:10px 14px 2px; }
    #hint { padding:0 14px 6px; font-size:12px; }
    #alertas summary { padding:10px; }
    #lista-alertas { max-height:90px; }
    #lista { padding-bottom:calc(16px + env(safe-area-inset-bottom)); }
    #lista li, #lista-alertas li { padding:12px 8px; }
    #lista a, #lista-alertas a { font-size:15px; }
    #lista small, #lista-alertas small { font-size:12px; }
  }
</style>
</head>
<body>
<div id="app">
  <aside id="filtros"></aside>
  <div id="mapwrap">__CAB__<div id="mapcont">__PLOT__</div></div>
  <aside id="panel">
    <details id="alertas" open>
      <summary>Alertas (<span id="cuenta-alertas">0</span>)</summary>
      <ul id="lista-alertas"></ul>
    </details>
    <h2 id="titulo-panel">Noticias</h2>
    <div id="hint"></div>
    <ul id="lista"><li>Pasá el mouse sobre un círculo del mapa.</li></ul>
  </aside>
</div>
</body>
</html>
"""

html_final = (PAGINA.replace("__ROOT__", css_root)
                    .replace("__GFONTS__", GOOGLE_FONTS)
                    .replace("__FONDO__", css_fondo)
                    .replace("__CAB__", cab_html)
                    .replace("__PLOT__", plot_html))
with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
    f.write(html_final)
print(f"Listo: se generó {ARCHIVO_SALIDA}")
