"""Centrale configuratie voor het LVO-dashboard (kleuren, paden, KI-kolommen)."""

from pathlib import Path  # Pad-object voor platformonafhankelijke paden

# ---------------------------------------------------------------- soort beoordeling
# "sterren": 1 tot 5 sterren (grenzen in GRENZEN_STERREN hieronder) en checks (✓/✗, zie KI_CHECKS)
# "3_klassen": oude indeling matig / gemiddeld / goed (wordt door de nieuwe scripts niet meer gebruikt)
BEOORDELING = "sterren"

# ---------------------------------------------------------------- paden
BASIS_MAP = Path(__file__).resolve().parent  # Map waarin dit bestand staat
DATA_MAP = BASIS_MAP / "data"  # Map met de ruwe shapefiles
VERWERKT_MAP = DATA_MAP / "processed"  # Map voor de voorbewerkte parquet-bestanden

# Ruwe bronbestanden
SHP_BRES = DATA_MAP / "resultaten_bres.shp"  # Scenario's per breslocatie
KANSEN_PRIMAIR_2019 = DATA_MAP / "overstromingskansen_actueel_2019_faalkans_primair.gpkg"  # Primaire trajecten (download via WFS)
KANSEN_PRIMAIR_LIMBURG = DATA_MAP / "overstromingskansen_actueel_2025_faalkans_primair_limburg.gpkg"  # Limburg (download via WFS)
KANSEN_NIET_PRIMAIR = DATA_MAP / "overstromingskansen_actueel_faalkans_niet_primair.gpkg"  # Regionale keringen (download via WFS)

# Invoer van het kwaliteitsscript (scripts/00_kwaliteit_per_scenario.py)
# Verplichte metadatavelden voor de KI metadata (stap 01c): het % ingevulde velden bepaalt de sterren
# (overgenomen uit metadata_info.xlsx)
VERPLICHTE_VELDEN = [  # Altijd verplicht
    "Scenario Identificatie", "Scenarionaam", "Type overstroming", "Variant beschrijving", "Scenariodatum",
    "Projectnaam", "Eigenaar overstromingsinformatie", "Beschrijving scenario", "Berekeningsmethode",
    "x-coordinaten doorbraaklocatie", "y-coordinaten doorbraaklocatie", "Naam buitenwater", "Naam doorbraaklocatie",
    "Gebiedsnaam", "Rivierknoop", "Buitenwatertype", "Maximale buitenwaterstand",
    "Waterstand randvoorwaarden(rvw) locatie", "Overschrijdingsfrequentie", "Bodemhoogte model", "Duur",
    "Modelleersoftware", "Modelresolutie", "Regionale keringen of hoge lijnelementen standzeker",
]
# Bresvelden: alleen verplicht als het scenario met een 2d model is berekend (anders tellen ze niet mee)
VERPLICHTE_VELDEN_BRES = [
    "Materiaal kering", "Bresdiepte", "Duur bresgroei in verticale richting", "Initiele bresbreedte", "Methode bresgroei",
    "Startmoment bresgroei", "Maximale bresbreedte", "Kritieke stroomsnelheid (Uc)", "bresgroeifactor 1 (f1)",
    "bresgroeifactor 2 (f2)", "Initial Crest [m+NAP]", "Lowest crest", "Maximaal bresdebiet", "Maximale instroom",
]
METHODE_MET_BRES = "2d model"  # Bij deze berekeningsmethode horen de bresvelden erbij
# Opvulwaarden in de LIWO-metadata die als "leeg" tellen bij de KI metadata (naast echt lege cellen)
METADATA_LEEG_TEKST = ["", "-"]  # Tekst (na weghalen van spaties); alleen spaties telt dus ook als leeg
METADATA_LEEG_GETAL = [-999, -9999]  # Codes voor "geen waarde"

# Download van de overstromingskansen via de WFS van LIWO (scripts/00a_download_overstromingskansen.py)
WFS_BASIS = "https://basisinformatie-overstromingen.nl/geoserver/LIWO_Basis/wfs"  # WFS-adres
WFS_KANSEN = {  # WFS-laagnaam -> lokaal GeoPackage-bestand
    "LIWO_Basis:overstromingskansen_actueel_2019_faalkans_primair": KANSEN_PRIMAIR_2019,  # Primair 2019
    "LIWO_Basis:overstromingskansen_actueel_faalkans_niet_primair": KANSEN_NIET_PRIMAIR,  # Niet-primair
}

# Voorbewerkte uitvoerbestanden
SCENARIOS_BESTAND = VERWERKT_MAP / "scenarios.parquet"  # Tabel met alle scenario's
BRESLOCATIES_BESTAND = VERWERKT_MAP / "breslocaties.parquet"  # Unieke breslocaties (punten)
TRAJECTEN_BESTAND = VERWERKT_MAP / "trajecten_primair.parquet"  # Primaire trajecten (lijnen)
KERINGEN_BESTAND = VERWERKT_MAP / "keringen_niet_primair.parquet"  # Niet-primaire keringen (lijnen)

# Kopieën om zelf te controleren (in Excel te openen); worden bij elke run overschreven
CONTROLE_MAP = BASIS_MAP / "temp"
SCENARIOS_EXCEL = CONTROLE_MAP / "scenarios.xlsx"  # Zelfde inhoud als SCENARIOS_BESTAND

# ---------------------------------------------------------------- coördinaten
CRS_RD = "EPSG:28992"  # Rijksdriehoekstelsel (bronbestanden)
CRS_WGS84 = "EPSG:4326"  # WGS84 (folium/leaflet)

# ---------------------------------------------------------------- RWS-kleuren
KLEUREN = {
    "lintblauw": "#154273",  # Header
    "donkerblauw": "#01689B",  # Accenten en knoppen
    "hemelblauw": "#007BC7",  # Links en hover
    "geel": "#F9E11E",  # Sterren en mock-badge
    "lichtgrijs": "#F3F3F3",  # Achtergrond van panelen
    "tekst": "#000000",  # Hoofdtekst
    "tekst_grijs": "#535353",  # Secundaire tekst
}

# ---------------------------------------------------------------- sterren (KI = kwaliteitsindicator)
MAX_STERREN = 5  # Maximaal aantal sterren

# KI's die per scenario bepaald worden (stap 01c); 02b, 03a en 04 vatten deze samen. Spreiding herhalingstijd komt per breslocatie (02b)
KI_SCENARIO = ["KI_metadata", "KI_leeftijd", "KI_resolutie", "KI_software", "KI_onderscheidend", "KI_water"]

# Per KI: kolomnaam en het label in het dashboard (stap 06), in deze volgorde; alle tellen mee in de totaalscore
KI_KOLOMMEN = {
    "KI_metadata": "Metadata",
    "KI_leeftijd": "Leeftijd scenario",
    "KI_resolutie": "Resolutie",
    "KI_software": "Berekeningsmethode",
    "KI_onderscheidend": "Onderscheidendheid",
    "KI_water": "Buitenwater goed afgeknipt",
    "KI_bressen": "Eén breslocatie per traject(deel)",
    "KI_frequentie": "Spreiding herhalingstijd",
}
# Niet tonen per scenario: deze is voor alle scenario's op een breslocatie gelijk (alleen in het overzicht)
KI_NIET_IN_OVERZICHTTABEL = ["KI_frequentie"]
# KI's die alleen bij lijnen horen (niet tonen bij breslocaties en scenario's)
KI_ALLEEN_LIJNEN = ["KI_bressen"]
# KI's die een check zijn (✓ goed / ✗ niet goed) in plaats van sterren; in het gemiddelde telt ✓ als CHECK_GOED en ✗ als CHECK_FOUT
KI_CHECKS = ["KI_onderscheidend", "KI_water", "KI_bressen"]
CHECK_GOED, CHECK_FOUT = 5, 1

# ---------------------------------------------------------------- kolomnamen bres-shapefile
# Mapping van de afgekapte shapefile-namen naar leesbare namen
BRES_KOLOMMEN = {
    "Scenario": "scenario_id",  # Uniek scenario-ID
    "Scenarioda": "scenario_datum",  # Datum van het scenario
    "Naam buite": "buitenwater",  # Naam buitenwater
    "Naam doorb": "naam",  # Naam doorbraaklocatie
    "Gebiedsnaa": "gebied",  # Dijkring/gebied
    "Duur": "duur",  # Duur van de berekening
    "Bodemhoogt": "bodemhoogte",  # Gebruikt bodemhoogtemodel
    "Modelleers": "software",  # Gebruikte software
    "X (RD_new)": "x_rd",  # X-coördinaat in RD
    "Y (RD_new)": "y_rd",  # Y-coördinaat in RD
    "KI_metadat": "ki_metadata",  # Sterren metadata
    "aantal_ban": "aantal_banden",  # Aantal rasterbanden (geen score)
    "Leeftijd": "leeftijd",  # Leeftijd scenario in jaren
    "KI_leeftij": "ki_leeftijd",  # Sterren leeftijd
    "KI_bodemho": "ki_bodemhoogte",  # Sterren bodemhoogte
    "KI_softwar": "ki_software",  # Sterren software
    "KI_resolut": "ki_resolutie",  # Sterren resolutie
    "KI_frequen": "ki_frequentie",  # Sterren herhalingstijd
    "Factor_her": "factor_herhalingstijd",  # Hoogste / laagste herhalingstijd op de breslocatie
}

# ---------------------------------------------------------------- vereenvoudiging (meters, in RD)
SIMPLIFY_TRAJECTEN = 5  # Tolerantie primaire trajecten
SIMPLIFY_KERINGEN = 10  # Tolerantie niet-primaire keringen (12k lijnen)

# ---------------------------------------------------------------- kaartlagen
# Per laag het label in het dashboard (stap 06), in deze volgorde in het paneel
LAGEN = {
    "breslocaties": {"label": "Breslocaties"},
    "trajectdelen": {"label": "Primaire trajectdelen"},
    "trajecten": {"label": "Primaire dijktrajecten"},
    "keringen": {"label": "Niet-primaire keringen"},
    "waterschappen": {"label": "Waterschappen"},
}

# ---------------------------------------------------------------- achtergrondkaarten
PDOK_URL = "https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/{laag}/EPSG:3857/{{z}}/{{x}}/{{y}}.png"  # WMTS-sjabloon PDOK
ACHTERGRONDEN = {  # Naam -> adres van de kaarttegels en bronvermelding; de eerste is de standaard
    # PDOK BRT-achtergrondkaart (zoals in LIWO; alleen Nederland)
    "PDOK grijs": {"url": PDOK_URL.format(laag="grijs"), "bron": "Kaartgegevens &copy; Kadaster / PDOK"},
    "PDOK standaard": {"url": PDOK_URL.format(laag="standaard"), "bron": "Kaartgegevens &copy; Kadaster / PDOK"},
    "PDOK pastel": {"url": PDOK_URL.format(laag="pastel"), "bron": "Kaartgegevens &copy; Kadaster / PDOK"},
    # Esri-kaarten met ook het buitenland (werken zonder API-sleutel, ook als los bestand geopend)
    "Licht grijs (Europa, Esri)": {"url": "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
                                   "bron": "Esri, HERE, Garmin, &copy; OpenStreetMap-bijdragers"},
    "Topografisch (Europa, Esri)": {"url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
                                    "bron": "Esri, HERE, Garmin, &copy; OpenStreetMap-bijdragers"},
}
KAART_CENTRUM = (52.15, 5.3)  # Midden van Nederland
KAART_ZOOM = 8  # Startzoom

# ---------------------------------------------------------------- scoreklassen (rood = laag, groen = hoog)
# Ondergrens telt mee in de klasse; bij de laatste klasse telt ook de bovengrens mee
SCORE_KLASSEN_STERREN = [  # Warm palet van rood via oranje en goudgeel naar groen (past bij de gele sterren, geen blauw)
    {"van": 0, "tot": 1, "label": "Laagste score", "kleur": "#C8452C"},  # Warm rood
    {"van": 1, "tot": 2, "label": "Onder gemiddeld", "kleur": "#E8823A"},  # Oranje
    {"van": 2, "tot": 3, "label": "Gemiddeld", "kleur": "#EFC14A"},  # Goudgeel
    {"van": 3, "tot": 4, "label": "Boven gemiddeld", "kleur": "#9DB84A"},  # Olijfgroen
    {"van": 4, "tot": 5, "label": "Hoogste score", "kleur": "#4E8A3E"},  # Groen
]
# Bij 3 klassen wordt een gemiddelde afgerond: onder 1,5 = matig, vanaf 2,5 = goed
SCORE_KLASSEN_3 = [
    {"van": 0, "tot": 1.5, "label": "Matig", "kleur": "#EE9A8A"},  # Zacht rood
    {"van": 1.5, "tot": 2.5, "label": "Gemiddeld", "kleur": "#F6DC85"},  # Zacht geel
    {"van": 2.5, "tot": 3, "label": "Goed", "kleur": "#93CC98"},  # Zacht groen
]
SCORE_KLASSEN = SCORE_KLASSEN_3 if BEOORDELING == "3_klassen" else SCORE_KLASSEN_STERREN

# ---------------------------------------------------------------- prestaties
COORD_PRECISIE = 1e-5  # Afronden van coördinaten in graden (~1 m)
ZOOM_LAGEN_PAS_VANAF = {"keringen": 11}  # Laag pas getekend vanaf dit zoomniveau, en dan alleen wat in beeld is

# ---------------------------------------------------------------- waterdiepte-kaartje (WMS van LIWO)
XLSX_METADATA = DATA_MAP / "metadata_LIWO.xlsx"  # Bevat per scenario de werkruimte (hulp) en de kaartuitsnede (RD)
WMS_BASIS = "https://basisinformatie-overstromingen.nl/geoserver"  # {werkruimte}/scenario_{id}/wms

# ---------------------------------------------------------------- uitleg per indicator (i-knop in het dashboard)
# LET OP: deze teksten zijn afgeleid uit de data van resultaten_bres.shp en dus nog niet bevestigd.
# Controleer ze en pas ze aan; zet daarna INDICATOR_INFO_CONCEPT op False om de concept-melding te verbergen.
INDICATOR_INFO_CONCEPT = False  # Toon "concept" bij de uitleg zolang de teksten niet bevestigd zijn

# Uitleg bij 3 klassen. Getal = klasse: 3 = goed, 2 = gemiddeld, 1 = matig, 0 = onbekend
INDICATOR_INFO_3 = {
    "KI_metadata": {
        "wat": ("Welk deel van de verplichte metadatavelden in LIWO is ingevuld. "
                "Opvulwaarden (alleen een spatie, '-', -999 of -9999) tellen als leeg."),
        "schaal": [
            ("3", "85% of meer van de verplichte velden ingevuld"),
            ("2", "55 tot 85%"),
            ("1", "Minder dan 55%"),
        ],
    },
    "KI_leeftijd": {
        "wat": "De leeftijd van het scenario: het aantal jaren sinds de scenariodatum.",
        "schaal": [
            ("3", "Maximaal 10 jaar oud"),
            ("2", "11 tot en met 20 jaar"),
            ("1", "Ouder dan 20 jaar"),
            ("0", "Leeftijd onbekend"),
        ],
    },
    "KI_resolutie": {
        "wat": ("De rekenresolutie van het model (grootte van een rekencel), uit de LIWO-metadata. "
                "Let op: deze waarde klopt niet altijd met het gepubliceerde raster."),
        "schaal": [
            ("3", "10 meter of fijner"),
            ("2", "Fijner dan of gelijk aan 25 meter"),
            ("1", "Grover dan 25 meter"),
            ("0", "Resolutie onbekend"),
        ],
    },
    "KI_frequentie": {
        "wat": ("Spreiding van de herhalingstijden op deze breslocatie: de hoogste herhalingstijd gedeeld door "
                "de laagste (bijv. 10.000 en 100 jaar = factor 100). Meer spreiding is beter. "
                "Alle scenario's op dezelfde breslocatie krijgen dezelfde beoordeling."),
        "schaal": [
            ("3", "Factor 100 of meer"),
            ("2", "Factor 30 tot 100"),
            ("1", "Factor kleiner dan 30"),
            ("0", "Onbekend: maar één herhalingstijd op deze breslocatie"),
        ],
    },
    "KI_software": {
        "wat": "De berekeningsmethode van het scenario (kolom Berekeningsmethode in de LIWO-metadata).",
        "schaal": [
            ("3", "2d model"),
            ("2", "Bakjesmodel, integraal model of koppelingsmodel"),
            ("1", "Waterstand gelijk aan waterstand systeem"),
            ("0", "Methode onbekend"),
        ],
    },
    "KI_onderscheidend": {
        "wat": ("Hoe onderscheidend het scenario is ten opzichte van het meest gelijkende scenario in de buurt "
                "(zelfde type en herhalingstijd): de overlap van het overstroomde gebied en het verschil in schade "
                "en slachtoffers. Een hoge overlap of een groot verschil is slecht; de slechtste van de twee telt. "
                "Grenzen zijn een eerste voorstel."),
        "schaal": [("0", "Onbekend: geen vergelijkbaar scenario of geen overstromingskaart")],
    },
    "KI_water": {
        "wat": ("Het aantal cellen van 25 x 25 m dat in het scenario overstroomt maar volgens de Top10NL "
                "al water is (meer, plas, zee of waterloop van 50 m of breder). Meer dan een paar cellen is onvoldoende. . "
                ),
        "schaal": [("0", "Onbekend: geen overstromingskaart")],
    },
}

# Uitleg bij sterren (grenzen uit Grenzen_5.csv)
# Uitleg bij sterren en checks (grenzen in GRENZEN_STERREN en CHECK_..., verderop in dit bestand)
INDICATOR_INFO_STERREN = {
    "KI_metadata": {
        "wat": ("Welk deel van de verplichte metadatavelden in LIWO is ingevuld. Opvulwaarden (alleen een spatie, '-', "
                "-999 of -9999) tellen als leeg. De velden over de bres (bresgroei e.d.) tellen alleen mee bij een 2d model. "
                "Grenzen: 20%-groepen van alle scenario's."),
        "schaal": [
            ("5", "79,17% of meer ingevuld"),
            ("4", "73,68 tot 79,17%"),
            ("3", "71,05 tot 73,68%"),
            ("2", "68,42 tot 71,05%"),
            ("1", "Minder dan 68,42%"),
        ],
    },
    "KI_leeftijd": {
        "wat": "De leeftijd van het scenario: het aantal jaren sinds de scenariodatum.",
        "schaal": [
            ("5", "Hoogstens 3 jaar oud"),
            ("4", "4 jaar"),
            ("3", "5 jaar"),
            ("2", "6 tot en met 10 jaar"),
            ("1", "Ouder dan 10 jaar"),
            ("0", "Leeftijd onbekend"),
        ],
    },
    "KI_resolutie": {
        "wat": ("De rekenresolutie van het model (grootte van een rekencel), uit de LIWO-metadata. "
                "Let op: deze waarde klopt niet altijd met het gepubliceerde raster. Grenzen: 20%-groepen."),
        "schaal": [
            ("5", "2 meter of fijner"),
            ("4", "Grover dan 2, tot en met 5 meter"),
            ("2", "Grover dan 5, tot en met 40 meter"),
            ("1", "Grover dan 40 meter"),
            ("0", "Resolutie onbekend"),
        ],
    },
    "KI_software": {
        "wat": "De berekeningsmethode van het scenario (kolom Berekeningsmethode in de LIWO-metadata).",
        "schaal": [
            ("5", "2d model"),
            ("4", "Integraal model"),
            ("3", "Koppelingsmodel"),
            ("2", "Bakjesmodel"),
            ("1", "Waterstand gelijk aan waterstand systeem"),
            ("0", "Methode onbekend"),
        ],
    },
    "KI_onderscheidend": {
        "wat": ("Check: is het scenario voldoende onderscheidend ten opzichte van het meest gelijkende scenario in de buurt "
                "(zelfde type en herhalingstijd)? Altijd goed als de overlap van het overstroomde gebied minder dan 90% is; "
                "bij meer overlap alleen goed als schade én slachtoffers meer dan 50% verschillen. In het gemiddelde telt goed als 5 en niet goed als 1 ster."),
        "schaal": [],
    },
    "KI_water": {
        "wat": ("Check: is het buitenwater goed afgeknipt? Goed als hoogstens 100 cellen van 25 x 25 m van het overstroomde gebied "
                "volgens de Top10NL water zijn (buiten een strook langs de oever ter breedte van de modelresolutie). "
                "Geldt niet voor buitendijkse scenario's (type A). In het gemiddelde telt goed als 5 en niet goed als 1 ster."),
        "schaal": [],
    },
    "KI_bressen": {
        "wat": ("Check: ligt er precies één breslocatie op dit trajectdeel (of traject)? Meerdere breslocaties is niet goed; "
                "zonder breslocatie is er geen beoordeling. In het gemiddelde telt goed als 5 en niet goed als 1 ster."),
        "schaal": [],
    },
    "KI_frequentie": {
        "wat": ("Spreiding van de herhalingstijden op deze breslocatie: de hoogste herhalingstijd gedeeld door de laagste "
                "(bijv. 10.000 en 100 jaar = factor 100). Meer spreiding is beter. Alle scenario's op dezelfde breslocatie "
                "krijgen dezelfde beoordeling. Grenzen: 20%-groepen van de breslocaties."),
        "schaal": [
            ("5", "Factor 300 of meer"),
            ("4", "Factor 100 tot 300"),
            ("2", "Factor 10 tot 100"),
            ("1", "Factor kleiner dan 10"),
            ("0", "Onbekend: maar één herhalingstijd op deze breslocatie"),
        ],
    },
}
INDICATOR_INFO = INDICATOR_INFO_3 if BEOORDELING == "3_klassen" else INDICATOR_INFO_STERREN

# ---------------------------------------------------------------- filter op overstromingstype en gemiddelden
# Overstromingstype uit de metadata (kolom 'Type overstroming'); valt samen met de LIWO-werkruimte
OVERSTROMINGSTYPEN = {
    "A": "A - Buitendijks",  # LIWO_Buitendijks
    "B": "B - Primaire keringen",  # LIWO_Primair
    "C": "C - Regionale keringen",  # LIWO_Regionaal
    "D": "D - Regionaal systeem",  # LIWO_RegionaalSysteem
    "G": "G - Bovenregionale stresstest",  # LIWO_BovenRegionaleStresstest
}
KOPPEL_AFSTAND_M = 500  # Een breslocatie telt mee voor de dichtstbijzijnde lijn binnen deze afstand (m)
# Welke typen scenario's tellen mee bij de gemiddelden van een kaartlaag met lijnen
KOPPEL_TYPEN = {"primair": ["B"], "niet-primair": ["C"]}

# ---------------------------------------------------------------- stap 00a: metadata voorbewerken
METADATA_BRON = DATA_MAP / "metadata_LIWO_0212.xlsx"  # Invoer van stap 00a (LIWO-metadata, versie 2 december)
# Per overstromingstype het begin van de CID (coverage-ID) van de WCS; CID = begin + scenarionummer
CID_BEGIN_PER_TYPE = {
    "A": "LIWO_Buitendijks__scenario_",  # Buitendijks
    "B": "LIWO_Primair__scenario_",  # Primaire keringen
    "C": "LIWO_Regionaal__scenario_",  # Regionale keringen
    "D": "LIWO_RegionaalSysteem__scenario_",  # Regionaal systeem
    "BRS": "LIWO_BovenRegionaleStresstest__scenario_",  # Bovenregionale stresstest (zo genoemd in complete_scenariolist.csv)
    "G": "LIWO_BovenRegionaleStresstest__scenario_",  # Bovenregionale stresstest (zo genoemd in metadata_LIWO_0212.xlsx)
}
METADATA_00A = DATA_MAP / "00a_metadata_LIWO.parquet"  # Uitvoer van stap 00a

# ---------------------------------------------------------------- stap 00b: download overstromingsrasters
WCS_URL = "https://geodata.basisinformatie-overstromingen.nl/geoserver/wcs"  # WCS van LIWO
# Vast grid voor heel Nederland (RD, EPSG:28992); ook gebruikt door stap 00c
GRID_CEL = 25  # Celgrootte in meter
GRID_X0 = -10000  # X-coördinaat linkerrand van het grid
GRID_Y0 = 650000  # Y-coördinaat bovenrand van het grid
GRID_KOLOMMEN = 12800  # Aantal kolommen van het grid
MIN_NAT_PCT = 50  # Een cel telt alleen mee als meer dan dit % van de cel nat is
VERKLEIN_ALS_FIJNER_DAN = 25  # Rasters met een echte resolutie fijner dan dit (m) worden door de WCS verkleind naar 25 m (sneller, maar minder nauwkeurig)
DIEPTE_MAP = DATA_MAP / "00b_diepte"  # Uitvoer van stap 00b: één parquet per scenario
AANTAL_PARALLEL = 8  # Aantal downloads dat tegelijk loopt (te hoog kan de server of je geheugen overbelasten)

# ---------------------------------------------------------------- stap 00c: download water van PDOK
PDOK_WATER_URL = "https://api.pdok.nl/kadaster/brt-top10nl/ogc/v1/collections/waterdeel_vlak/items"  # Waterpolygonen BRT Top10NL
WATER_TYPEN = ("meer, plas", "zee")  # Deze watertypes gaan mee (PDOK kan hier niet op filteren, dat doen we zelf)
WATER_MEER_MIN_HA = 50  # Meren en plassen kleiner dan dit (ha) gaan er niet in: kleine meren maken voor de check buitenwater niet uit
RIVIER_BREEDTES = ("50 - 125 meter", "> 125 meter")  # Van het type 'waterloop' gaan alleen de waterlopen van 50 m of breder mee
WATER_BLOK = 5  # Water wordt eerst op blokjes van 5 m getekend, zodat we per 25 m-cel het % water kunnen tellen
NL_GRENZEN = (-7000, 289000, 300000, 629000)  # Nederland in RD: xmin, ymin, xmax, ymax
WATER_TEGEL = 25000  # Grootte van een tegel in meter (het gebied wordt in tegels opgehaald)
TESTGEBIED = (118000, 483000, 126000, 489000)  # Stuk Amsterdam, voor een snelle test
WATER_MAP = DATA_MAP / "00c_water"  # Uitvoer van stap 00c

# ---------------------------------------------------------------- stap 00d: download overig (trajecten, keringen, breslocaties)
OVERIG_MAP = DATA_MAP / "00d_overig"  # Uitvoer van stap 00d (parquet)
BRESLOCATIES_GPKG = DATA_MAP / "breslocaties_LIWO.gpkg"  # Gedownloade breslocaties (alle vijf de lagen samen)
WFS_BRESLOCATIES = {  # WFS-laagnaam -> overstromingstype (zelfde letters als in de metadata)
    "LIWO_Basis:gebiedsindeling_doorbraaklocaties_buitendijks": "A",  # Buitendijks
    "LIWO_Basis:gebiedsindeling_doorbraaklocaties_primair": "B",  # Primaire keringen
    "LIWO_Basis:gebiedsindeling_doorbraaklocaties_regionaal": "C",  # Regionale keringen
    "LIWO_Basis:gebiedsindeling_doorbraaklocaties_regionaalwatersysteem": "D",  # Regionaal systeem
    "LIWO_Basis:gebiedsindeling_doorbraaklocaties_bovenregiostress": "G",  # Bovenregionale stresstest (G, zoals in metadata_LIWO_0212.xlsx)
}
WATERSCHAPPEN_LAAG = "LIWO_Basis:administratieve_grenzen_waterschappen"  # WFS-laag met de omlijning van de waterschappen
# Map met de bestanden die het dashboard (stap 06) gebruikt; de scripts schrijven daar direct naartoe
DASHBOARD_DATA_MAP = BASIS_MAP / "output" / "dashboard_data"
WATERSCHAPPEN_PARQUET = DASHBOARD_DATA_MAP / "waterschappen.parquet"  # Waterschappen (vlakken, in RD); voor stap 05 en het dashboard
KOL_WATERSCHAP = "waterschap"  # Naam van het waterschap (kolom in de LIWO-laag)

# ---------------------------------------------------------------- kolomnamen in de metadata (complete_scenariolist.csv)
# Alle scripts verwijzen hiernaar, zodat een naam maar op één plek aangepast hoeft te worden
KOL_ID = "Scenario ID"  # Scenarionummer
KOL_CID = "CID"  # Coverage-ID van de WCS (gemaakt in stap 00a)
KOL_TYPE = "Type overstroming"  # A, B, C, D of BRS
KOL_FREQUENTIE = "Overschrijdingsfrequentie"  # Herhalingstijd in jaren
KOL_X = "x-coordinaten doorbraaklocatie"  # X in RD
KOL_Y = "y-coordinaten doorbraaklocatie"  # Y in RD
KOL_RESOLUTIE = "Modelresolutie"  # Resolutie van het model in meters
KOL_SCHADE = "Totaal schade"  # Schade in euro's
KOL_SLACHTOFFERS = "Totaal slachtoffers"  # Aantal slachtoffers

# ---------------------------------------------------------------- stap 01a: overlap tussen scenario's
METADATA_01A = DATA_MAP / "01a_metadata_LIWO.parquet"  # Uitvoer van stap 01a
AANTAL_BUREN = 5  # Met hoeveel dichtstbijzijnde scenario's wordt de overlap vergeleken
# Kolommen die stap 01a toevoegt
KOL_MEESTE_OVERLAP_SCENARIO = "Meeste_overlap_scenario"  # Scenario ID van de buur met de meeste overlap
KOL_OVERLAP = "Overlap_pct"  # Overlap met die buur in procenten
KOL_VERSCHIL_SCHADE = "Verschil_schade_pct"  # Verschil in schade met die buur in procenten
KOL_VERSCHIL_SLACHTOFFERS = "Verschil_slachtoffers_pct"  # Verschil in slachtoffers met die buur in procenten

# ---------------------------------------------------------------- stap 01b: overlap met water
WATER_MIN_PCT = 100  # Een watercel telt alleen als minstens dit % van de cel water is (100 = de hele cel)
NAT_MIN_PCT = 100  # Een scenariocel telt alleen als minstens dit % van de cel overstroomd is (100 = de hele cel)
KOL_WATER_CELLEN = "Water_overlap_cellen"  # Aantal 25 m-cellen van het scenario die helemaal overstroomd én helemaal water zijn
KOL_WATER_CELLEN_BUITEN_STROOK = "Water_overlap_cellen_buiten_oeverstrook"  # Zelfde telling, zonder de strook langs de oever
WATER_STROOK_MAX_CELLEN = 4  # Oeverstrook = modelresolutie (minstens 1, hoogstens 4 cellen van 25 m)

# ---------------------------------------------------------------- stap 01c: kwaliteit per scenario
METADATA_KWALITEIT = DATA_MAP / "01c_metadata_LIWO.parquet"  # Uitvoer van stap 01c (metadata + KI's)
KOL_DATUM = "Scenariodatum"  # Datum van het scenario
KOL_METHODE = "Berekeningsmethode"  # Bijv. 2d model, bakjesmodel
KOL_LEEFTIJD = "Leeftijd"  # Leeftijd van het scenario in jaren (gemaakt in stap 01c)
KOL_KI_LEEFTIJD = "KI_leeftijd"  # Kwaliteit van de leeftijd: 3 = goed, 2 = gemiddeld, 1 = matig, 0 = onbekend
KOL_KI_SOFTWARE = "KI_software"  # Kwaliteit van de berekeningsmethode, zelfde klassen
KOL_METADATA_PCT = "Metadata_verplicht_pct"  # Percentage ingevulde verplichte metadatavelden
KOL_KI_METADATA = "KI_metadata"  # Kwaliteit van de metadata: 1 tot 5 sterren, 0 = onbekend
KOL_KI_RESOLUTIE = "KI_resolutie"  # Kwaliteit van de modelresolutie: 1 tot 5 sterren, 0 = onbekend
KOL_KI_ONDERSCHEIDEND = "KI_onderscheidend"  # Check voldoende onderscheidend: 5 = ✓, 1 = ✗, 0 = onbekend
KOL_KI_WATER = "KI_water"  # Check buitenwater afgeknipt: 5 = ✓, 1 = ✗, 0 = onbekend
KOL_TOTAALSCORE = "Totaalscore"  # Gemiddelde van de KI's van het scenario zelf (KI_SCENARIO, onbekend telt niet mee; zonder spreiding herhalingstijd)
# Grenzen voor 1 tot 5 sterren (grens1..grens4): 20/40/60/80%-punten van de data (opnieuw te berekenen met scripts/bepaal_grenzen_sterren.py).
# Gelijke waarden krijgen altijd dezelfde ster; daardoor komt een ster soms niet voor. Pas bij wijzigen ook de uitleg in INDICATOR_INFO_STERREN aan.
GRENZEN_STERREN = {
    "Leeftijd": {"grens1": 3, "grens2": 4, "grens3": 5, "grens4": 10},  # jaar, lager is beter
    "Resolutie": {"grens1": 2.0, "grens2": 5.0, "grens3": 5.0, "grens4": 40.0},  # m, lager is beter
    "Metadata": {"grens1": 68.42, "grens2": 71.05, "grens3": 73.68, "grens4": 79.17},  # % ingevuld, hoger is beter
    "Frequentie": {"grens1": 10, "grens2": 100, "grens3": 100, "grens4": 300},  # spreiding herhalingstijd, hoger is beter
}
# Grenzen voor de checks (✓ als de waarde binnen de grens blijft)
CHECK_WATER_MAX_CELLEN = 100  # Buitenwater afgeknipt: hoogstens zoveel overstroomde cellen zijn water (buiten de oeverstrook)
CHECK_OVERLAP_MAX_PCT = 90  # Voldoende onderscheidend: altijd goed als de overlap met de buur minder dan zoveel % is
CHECK_VERSCHIL_MIN_PCT = 50  # ... bij meer overlap alleen goed als schade én slachtoffers meer dan zoveel % verschillen
KI_WATER_NIET_VOOR_TYPEN = ["A"]  # Buitendijkse scenario's liggen altijd aan het water: check water telt niet

# ---------------------------------------------------------------- stap 02a: scenario's koppelen aan breslocaties
BRESLOCATIES_PARQUET = OVERIG_MAP / "breslocaties.parquet"  # Breslocaties van LIWO (uit stap 00d)
METADATA_02A = DASHBOARD_DATA_MAP / "02a_metadata_LIWO.parquet"  # Uitvoer van stap 02a (metadata + breslocatie)
KOPPEL_AFSTAND_BRES_M = 1  # Een scenario hoort bij een breslocatie als die binnen deze afstand (m) ligt
KOL_NAAM_BRES = "Naam doorbraaklocatie"  # Naam van de doorbraaklocatie in de metadata
KOL_BRES_ID = "Bres_ID"  # Unieke ID van de breslocatie: type + id van LIWO, bijv. B_386
KOL_BRES_AFSTAND = "Bres_afstand_m"  # Afstand tussen scenario en breslocatie in meters (leeg bij koppeling op naam)
KOL_BRES_KOPPELING = "Bres_koppeling"  # Hoe is gekoppeld: "coördinaten" of "naam"

# ---------------------------------------------------------------- stap 02b: kwaliteit per breslocatie
KWALITEIT_BRES = DASHBOARD_DATA_MAP / "02b_kwaliteit_bres.parquet"  # Uitvoer van stap 02b: breslocaties met hun kwaliteit
KOL_N_SCENARIOS = "n_scenarios"  # Aantal scenario's op de breslocatie
KOL_FACTOR = "Factor_herhalingstijd"  # Hoogste herhalingstijd gedeeld door de laagste op de breslocatie
KOL_KI_FREQUENTIE = "KI_frequentie"  # Spreiding van de herhalingstijd: 1 tot 5 sterren, 0 = onbekend

# ---------------------------------------------------------------- stap 03a/03b: breslocaties koppelen aan lijnen
TRAJECTEN_PARQUET = OVERIG_MAP / "trajecten_primair.parquet"  # Primaire trajectdelen (uit stap 00d)
KOPPELING_TRAJECTDEEL = DATA_MAP / "03a_koppeling_bres_trajectdeel.parquet"  # Uitvoer van stap 03a: breslocatie -> trajectdeel
KERINGEN_PARQUET = OVERIG_MAP / "keringen_niet_primair.parquet"  # Niet-primaire keringen (uit stap 00d)
KOPPEL_AFSTAND_KERING_M = 500  # Een regionale breslocatie hoort bij de dichtstbijzijnde kering binnen deze afstand (m)
KOPPELING_KERING = DATA_MAP / "03b_koppeling_bres_kering.parquet"  # Uitvoer van stap 03b: breslocatie -> regionale kering
# ---------------------------------------------------------------- stap 03c/03d: kwaliteit per trajectdeel en per kering
KWALITEIT_TRAJECTDEEL = DASHBOARD_DATA_MAP / "03c_kwaliteit_trajectdeel.parquet"  # Uitvoer van stap 03c
KWALITEIT_KERINGEN = DASHBOARD_DATA_MAP / "03d_kwaliteit_keringen.parquet"  # Uitvoer van stap 03d
KOL_KI_BRESSEN = "KI_bressen"  # Check één breslocatie per trajectdeel: 5 = ✓, 1 = ✗ (meerdere), 0 = onbekend (geen)
KOPPEL_AFSTAND_TRAJECT_M = 500  # Zoekafstand (m) voor een trajectdeel in dezelfde dijkring als de breslocatie
KOPPEL_AFSTAND_ONBEKEND_M = 100  # Zoekafstand (m) als de dijkring van de breslocatie onbekend is (geen check mogelijk)
KOL_GEBIEDSNAAM = "Gebiedsnaam"  # Bijv. "Dijkring 45 - Gelderse Vallei"
KOL_TRAJECTDEEL_ID = "trajectdeel_id"  # ID van het trajectdeel (TRAJECT_DL in LIWO, bijv. 010014)
KOL_N_BRESLOCATIES = "n_breslocaties"  # Aantal breslocaties op het trajectdeel
KOL_BRES_IDS = "Bres_IDs"  # De breslocaties op het trajectdeel, bijv. "B_386, B_387"
KOL_DIJKRING_CHECK = "Dijkring_check"  # Klopt de dijkring van de breslocatie met het traject: "gelijk" of "onbekend"

# ---------------------------------------------------------------- stap 04: kwaliteit per traject
KWALITEIT_TRAJECT = DASHBOARD_DATA_MAP / "04_kwaliteit_traject.parquet"  # Uitvoer van stap 04

# ---------------------------------------------------------------- stap 05: kwaliteit per waterschap
KWALITEIT_WATERSCHAP_PARQUET = DASHBOARD_DATA_MAP / "05_kwaliteit_waterschap.parquet"  # Uitvoer van stap 05: per waterschap en type
KWALITEIT_WATERSCHAP_EXCEL = CONTROLE_MAP / "05_kwaliteit_waterschap.xlsx"  # Zelfde inhoud, om in Excel te bekijken
SIMPLIFY_WATERSCHAPPEN = 50  # Tolerantie (m) om de waterschapsvlakken eenvoudiger te maken voor het dashboard

# ---------------------------------------------------------------- stap 06: dashboard
DASHBOARD_HTML = BASIS_MAP / "output" / "LVO_dashboard_v2.html"  # Uitvoer van stap 06 (nieuwe naam: het oude dashboard blijft bestaan)
# Lettertypes van LIWO (Rijksoverheid Sans) in assets/fonts; stap 06 zet ze in het HTML-bestand (familie, bestand, dikte, stijl)
LETTERTYPES = [
    ("RijksoverheidSansText", "ROsanswebtextregular.woff", 400, "normal"),
    ("RijksoverheidSansText", "ROsanswebtextbold.woff", 700, "normal"),
    ("RijksoverheidSansText", "ROsanswebtextitalic.woff", 400, "italic"),
]
