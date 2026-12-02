"""Stap B: bepaal per scenario de kwaliteitsindicatoren (KI's) en schrijf data/resultaten_bres.shp.

Invoer: metadata_LIWO.xlsx, metadata_info.xlsx, Bodemhoogte.xlsx, Software.xlsx en Grenzen.csv (allemaal in data/).
Let op: de leeftijd (en dus KI_leeftijd) hangt af van de datum waarop dit script draait.
"""

import re  # Reguliere expressies (duur ontleden)
import sys  # Zoekpad aanpassen
from datetime import date, datetime  # Datums
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Projectmap vindbaar maken

import geopandas as gpd  # Geodata
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie

vandaag = date.today()  # Peildatum voor de leeftijd
AANTAL_KOLOMMEN = 90  # Aantal metadatakolommen (gebruikt door tel_leeg_metadata)


def geef_sterren_5(waarde, bc):
    """Sterren op basis van klassegrenzen (grens1..grens4): hoe lager de waarde, hoe meer sterren."""

    sterren = None  # Startwaarde

    try:  # Ontbrekende waarden geven een fout -> 0 sterren
        if waarde > bc.grens4:  # Boven de hoogste grens
            sterren = 1  # 1 ster
        elif waarde > bc.grens3:  # Tussen grens3 en grens4
            sterren = 2  # 2 sterren
        elif waarde > bc.grens2:  # Tussen grens2 en grens3
            sterren = 3  # 3 sterren
        elif waarde > bc.grens1:  # Tussen grens1 en grens2
            sterren = 4  # 4 sterren
        elif waarde <= bc.grens1:  # Op of onder de laagste grens
            sterren = 5  # 5 sterren
        else:  # Niet vergelijkbaar (bijv. NaN)
            sterren = 0  # Onbekend

    except:  # Bijv. None kan niet vergeleken worden
        sterren = 0  # Onbekend

    return sterren  # Resultaat

def geef_sterren(waarde, bc):
    """Sterren op basis van klassegrenzen (grens1..grens4): hoe lager de waarde, hoe meer sterren."""

    sterren = None  # Startwaarde

    try:  # Ontbrekende waarden geven een fout -> 0 sterren
        if waarde > bc.grens2:  # Boven grens2
            sterren = 1  
        elif waarde > bc.grens1:  # Tussen grens1 en grens2
            sterren = 2 
        elif waarde <= bc.grens1:  # Op of onder de laagste grens
            sterren = 3 # 
        else:  # Niet vergelijkbaar (bijv. NaN)
            sterren = 0  # Onbekend

    except:  # Bijv. None kan niet vergeleken worden
        sterren = 0  # Onbekend

    return sterren  # Resultaat



def geef_sterren_hoog(waarde, bc):
    """Sterren op basis van klassegrenzen: hoe HOGER de waarde, hoe meer sterren (bijv. herhalingstijd)."""
    # Ontbrekende of ongeldige waarden (leeg, -9999) zijn onbekend
    if pd.isna(waarde) or waarde <= 0:
        return 0
    # Op of boven grens1 = 3 sterren, op of boven grens2 = 2 sterren, daaronder 1 ster
    if waarde >= bc.grens1:
        return 3
    if waarde >= bc.grens2:
        return 2
    return 1


def factor_per_breslocatie(df):
    """Per scenario: de hoogste herhalingstijd gedeeld door de laagste, op dezelfde breslocatie.

    Breslocatie = coördinaten afgerond op hele meters (dezelfde indeling als het dashboard).
    Ongeldige herhalingstijden (leeg, -9999) tellen niet mee.
    Heeft een breslocatie maar één herhalingstijd (factor 1), dan blijft de factor leeg (= onbekend).
    """
    # Breslocatie-sleutel, bijv. "114718_493224"
    plek = df["X (RD_new)"].round(0).astype(int).astype(str) + "_" + df["Y (RD_new)"].round(0).astype(int).astype(str)
    # Alleen geldige herhalingstijden (groter dan 0)
    geldig = df["Frequentie"].where(df["Frequentie"] > 0)
    # Per breslocatie de hoogste en laagste herhalingstijd, terug bij elk scenario van die locatie
    hoogste = geldig.groupby(plek).transform("max")
    laagste = geldig.groupby(plek).transform("min")
    factor = hoogste / laagste
    # Factor 1 betekent: geen spreiding te bepalen -> leeg (onbekend)
    return factor.where(factor > 1)


def naar_3_klassen(score):
    """Zet een tabelscore (0 t/m 5) om naar 3 klassen: 4-5 = 3 (goed), 3 = 2 (gemiddeld), 1-2 = 1 (matig), 0 = onbekend."""
    if score >= 4:
        return 3
    if score == 3:
        return 2
    if score >= 1:
        return 1
    return 0


def is_leeg(kolom: pd.Series) -> pd.Series:
    """True waar een metadataveld leeg is: NaN, alleen spaties, een opvulteken (zoals '-') of een code als -999."""
    tekst = kolom.astype(str).str.strip()  # Als tekst, zonder spaties eromheen
    leeg = kolom.isna() | tekst.isin(cfg.METADATA_LEEG_TEKST)  # Echt leeg, alleen spaties of opvulteken
    leeg |= pd.to_numeric(kolom, errors="coerce").isin(cfg.METADATA_LEEG_GETAL)  # Codes zoals -999 en -9999
    return leeg  # Per rij: leeg ja/nee


def tel_leeg_metadata(row, aantal_kolommen=AANTAL_KOLOMMEN):
    """Fractie lege metadatavelden (wordt nu niet gebruikt)."""
    aantal_leeg = row.isna().sum(axis=1)  # Aantal lege velden
    percentage_leeg = aantal_leeg / aantal_kolommen  # Als fractie
    return percentage_leeg  # Resultaat


def bepaal_leeftijd(scenario_datum):
    """Bepaalt hoe oud het scenario is in jaren."""

    scenario_datum = str(scenario_datum)  # Altijd als tekst behandelen

    try:  # Eerst ISO-formaat proberen (2019-06-06 ...)
        datum = datetime.fromisoformat(scenario_datum).date()  # Omzetten naar datum
    except (ValueError, TypeError):  # Geen ISO-formaat
        try:  # Dan dag-maand-jaar proberen
            dag, maand, jaar = map(int, scenario_datum.split("-"))  # Delen ontleden
            datum = date(jaar, maand, dag)  # Datum maken
        except (ValueError, AttributeError):  # Ook dat lukt niet
            return None  # Leeftijd onbekend

    verschil_dagen = (vandaag - datum).days  # Aantal dagen tot vandaag
    return int(verschil_dagen / 365)  # Afgerond naar hele jaren


def bepaal_duur(waarde):
    """Zet een string als '0 d 00:10' om naar aantal dagen (float); None als het niet lukt."""

    waarde = str(waarde)  # Altijd als tekst behandelen

    if waarde is None or waarde == "":  # Leeg
        return None  # Geen duur

    match = re.match(r"(\d+)\s*d\s*(\d+):(\d+)", str(waarde).strip())  # Patroon 'D d UU:MM'
    if not match:  # Patroon past niet
        return None  # Geen duur (voorkomt een crash)

    dagen, uren, minuten = map(int, match.groups())  # Getallen uit de tekst
    duur = dagen + uren / 24 + minuten / (24 * 60)  # Omrekenen naar dagen

    return duur  # Resultaat


def geef_sterren_bodemhoogte(waarde, bodemhoogtes_df):
    """Sterren voor het bodemhoogtemodel volgens Bodemhoogte.xlsx (0 als onbekend)."""
    sterren = 0  # Standaard onbekend

    try:  # Opzoeken kan mislukken
        waarde = str(waarde)  # Als tekst vergelijken

        row = bodemhoogtes_df.loc[bodemhoogtes_df["Bodemhoogte model"].astype(str) == waarde, "Bodemscore"]  # Zoeken
        sterren = row.iloc[0]  # Eerste treffer

    except:  # Niet gevonden
        sterren = 0  # Onbekend

    return sterren  # Resultaat


def geef_sterren_berekeningsmethode(waarde):
    """Sterren voor de berekeningsmethode (0 als onbekend). Er is vanuit gegaan dat nieuwe modellen ook nieuwe software gebruiken."""

    sterren = 0  # Standaard onbekend

    if waarde == "2d model":
        sterren = 3
    elif waarde == "bakjesmodel" or waarde == "integraal model" or waarde == "koppelingsmodel":
        sterren = 2
    elif waarde == "waterstand gelijk aan waterstand systeem":
        sterren = 1 
    else:
        sterren = 0  # Onbekend

    return sterren


def bepaal_herhalingstijd_factor(herhalingstijden):
    """Gemiddelde factor tussen opeenvolgende herhalingstijden (wordt nu niet gebruikt)."""
    gesorteerde_waardes = sorted(herhalingstijden)  # Oplopend sorteren
    factoren = []  # Factoren tussen opeenvolgende waarden
    for i in range(len(gesorteerde_waardes) - 1):  # Per opeenvolgend paar
        if gesorteerde_waardes[i] != 0:  # Delen door 0 voorkomen
            factor = gesorteerde_waardes[i + 1] / gesorteerde_waardes[i]  # Verhouding
            factoren.append(factor)  # Bewaren
    average_factor = sum(factoren) / len(factoren) if factoren else 0  # Gemiddelde
    nr_waardes = len(herhalingstijden)  # Aantal waarden

    return average_factor, nr_waardes  # Resultaat


def main():
    """Bereken de KI's per scenario en schrijf de shapefile met één punt per scenario."""
    # ---- metadata-volledigheid: welke kolommen zijn verplicht of optioneel?
    metadata_info = pd.read_excel(cfg.XLSX_METADATA_INFO)  # Overzicht van de metadatakolommen
    verplicht = []  # Verplichte kolommen
    optioneel = []  # Optionele kolommen

    for _, rij in metadata_info.iterrows():  # Per kolom in het overzicht
        if rij["Verplicht"] == 1:  # Verplicht veld
            verplicht.append(rij["Bestaande kolom"])  # Toevoegen
        elif rij["Optioneel"] == 1:  # Optioneel veld
            optioneel.append(rij["Bestaande kolom"])  # Toevoegen

    verplicht = [x for x in verplicht if not (isinstance(x, float) and x is not None)]  # Lege namen (NaN) weg

    metadata = pd.read_excel(cfg.XLSX_METADATA)  # Metadata van alle scenario's
    columns_resultaten = ["Scenario", "Scenariodatum", "Naam buitenwater", "Naam doorbraaklocatie", "Gebiedsnaam",
                          "Duur", "Bodemhoogte model", "Modelleersoftware", "X (RD_new)", "Y (RD_new)", "Frequentie",
                          "linkurl", "Type overstroming", "Slachtoffers", "Schade", "Modelresolutie",
                          "Getroffenen"]  # Kolommen die mee naar de uitvoer gaan
    resultaten_tabel = metadata[columns_resultaten].copy()  # Uitvoertabel (kopie: geen SettingWithCopyWarning)
    df = metadata.copy()  # Werkkopie

    meta_df = pd.DataFrame()  # Tussentabel voor de volledigheid
    meta_df["aantal_verplicht_gevuld"] = sum(~is_leeg(df[c]) for c in verplicht)  # Gevulde verplichte velden (opvulwaarden tellen als leeg)
    meta_df["aantal_potentieel_gevuld"] = sum(~is_leeg(df[c]) for c in optioneel)  # Gevulde optionele velden (idem)
    totaal_verplicht = len(verplicht)  # Aantal verplichte velden
    totaal_potentieel = len(optioneel)  # Aantal optionele velden (nu niet gebruikt)
    meta_df["percentage_verplicht"] = meta_df["aantal_verplicht_gevuld"] / totaal_verplicht * 100  # % verplicht gevuld
    meta_df["percentage_optioneel"] = meta_df["aantal_potentieel_gevuld"] / totaal_verplicht * 100  # LET OP: deelt door verplicht (niet gebruikt in de score)

    scores = []  # Sterren voor metadata per scenario

    for _, rij in meta_df.iterrows():  # Per scenario
        pv = rij["percentage_verplicht"]  # % verplicht gevuld
        po = rij["percentage_optioneel"]  # % optioneel (niet gebruikt)
        if pv < 40:  # Minder dan 40%
            score = 1  # 1 ster
        elif pv < 55:  # 40 tot 55%
            score = 2  # 2 sterren
        elif pv < 70:  # 55 tot 70%
            score = 3  # 3 sterren
        elif pv <= 85:  # 70 tot en met 85%
            score = 4  # 4 sterren
        elif pv <= 100:  # Boven 85%
            score = 5  # 5 sterren

        scores.append(score)  # Bewaren

    # Klassegrenzen per indicator (Grenzen_3.csv of Grenzen_5.csv, zie BEOORDELING in config.py)
    GRENZEN = pd.read_csv(cfg.CSV_GRENZEN, sep=";", index_col=0)
    drie_klassen = cfg.BEOORDELING == "3_klassen"

    # KI metadata: bij 3 klassen het percentage indelen met de rij 'Metadata' (hoger is beter); anders de 5 sterren hierboven
    if drie_klassen:
        resultaten_tabel["KI_metadata"] = meta_df["percentage_verplicht"].apply(geef_sterren_hoog, bc=GRENZEN.loc["Metadata"])
    else:
        resultaten_tabel["KI_metadata"] = scores

    # ---- overige indicatoren

    df = metadata.copy()  # Verse werkkopie

    bestand_kolommen = ["band1", "band2", "band3", "band4", "band5", "band6", "band7"]  # Rasterbanden
    resultaten_tabel["aantal_banden_gevuld"] = df[bestand_kolommen].notna().sum(axis=1)  # Aantal aanwezige banden

    # resultaten_tabel["Duur_dagen"] = df["Duur"].apply(bepaal_duur)  # (uitgeschakeld)

    resultaten_tabel["Leeftijd"] = df["Scenariodatum"].apply(bepaal_leeftijd)  # Leeftijd in jaren
    # KI leeftijd: hoe jonger, hoe beter (3 klassen of 5 sterren)
    if drie_klassen:
        resultaten_tabel["KI_leeftijd"] = resultaten_tabel["Leeftijd"].apply(geef_sterren, bc=GRENZEN.loc["Leeftijd"])
    else:
        resultaten_tabel["KI_leeftijd"] = resultaten_tabel["Leeftijd"].apply(geef_sterren_5, bc=GRENZEN.loc["Leeftijd"])
    # resultaten_tabel["KI_duur"] = resultaten_tabel["Duur_dagen"].apply(geef_sterren, bc=GRENZEN.loc["Duur"])  # (uitgeschakeld)

    # KI resolutie: hoe kleiner de rekencel (in meters), hoe beter.
    # Bij sterren hebben primaire scenario's (type B) andere grenzen (ResolutieB) dan de rest (Resolutierest).
    if drie_klassen:
        resultaten_tabel["KI_resolutie"] = df["Modelresolutie"].apply(geef_sterren, bc=GRENZEN.loc["Resolutie"])
    else:
        resultaten_tabel["KI_resolutie"] = [
            geef_sterren_5(resolutie, GRENZEN.loc["ResolutieB" if soort == "B" else "Resolutierest"])
            for resolutie, soort in zip(df["Modelresolutie"], df["Type overstroming"])
        ]

    # KI frequentie: per breslocatie de factor tussen de hoogste en laagste herhalingstijd (groter is beter).
    # Bij sterren is er geen grens: 0 (onbekend)
    resultaten_tabel["Factor_herhalingstijd"] = factor_per_breslocatie(df)
    if drie_klassen:
        resultaten_tabel["KI_frequentie"] = resultaten_tabel["Factor_herhalingstijd"].apply(geef_sterren_hoog, bc=GRENZEN.loc["Frequentie"])
    else:
        resultaten_tabel["KI_frequentie"] = 0

    bodemhoogtes_df = pd.read_excel(cfg.XLSX_BODEMHOOGTE)  # Sterren per bodemhoogtemodel
    software_df = pd.read_excel(cfg.XLSX_SOFTWARE)  # Sterren per software

    resultaten_tabel["KI_bodemhoogte"] = df["Bodemhoogte model"].apply(geef_sterren_bodemhoogte, bodemhoogtes_df=bodemhoogtes_df)  # KI bodemhoogte
    resultaten_tabel["KI_software"] = df["Berekeningsmethode"].apply(geef_sterren_berekeningsmethode)  # KI software
    # Bij 3 klassen de tabelscores (0 t/m 5) omzetten naar 3 klassen
    if drie_klassen:
        resultaten_tabel["KI_bodemhoogte"] = resultaten_tabel["KI_bodemhoogte"].apply(naar_3_klassen)
        resultaten_tabel["KI_software"] = resultaten_tabel["KI_software"].apply(naar_3_klassen)

    # ---- punten per scenario (scenario's op dezelfde plek delen één geometrie)
    resultaten_gdf = gpd.GeoDataFrame(resultaten_tabel, geometry=gpd.points_from_xy(resultaten_tabel["X (RD_new)"], resultaten_tabel["Y (RD_new)"]), crs="EPSG:28992")  # Punten in RD

    gdf_geom = resultaten_gdf[["geometry"]].copy()  # Alleen de geometrie

    gdf_geom_uniek = gdf_geom.drop_duplicates(subset=["geometry"])  # Unieke locaties

    final_gdf = gpd.sjoin(gdf_geom_uniek, resultaten_gdf, how="left", predicate="intersects")  # Alle scenario's per locatie

    final_gdf.to_file(cfg.SHP_BRES, driver="ESRI Shapefile")  # Wegschrijven naar data/resultaten_bres.shp

    # ---- samenvatting
    print(f"{len(final_gdf)} scenario's op {len(gdf_geom_uniek)} locaties -> {cfg.SHP_BRES}")  # Aantallen
    for ki in ["KI_metadata", "KI_leeftijd", "KI_resolutie", "KI_frequentie", "KI_bodemhoogte", "KI_software"]:  # Per indicator
        print(f"  {ki}: {final_gdf[ki].value_counts().sort_index().to_dict()}")  # Verdeling van de sterren


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
