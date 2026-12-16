"""Stap 01c: bepaal per scenario de kwaliteitsindicatoren (KI's): sterren (1-5) en checks (✓/✗)."""

import sys  # Zoekpad aanpassen
from datetime import date, datetime  # Datums
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import numpy as np  # Rekenen
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie

vandaag = date.today()  # Peildatum voor de leeftijd (let op: de uitkomst hangt af van de dag waarop je draait)


def bepaal_leeftijd(scenario_datum):
    """Bepaalt hoe oud het scenario is in hele jaren; leeg als de datum onbekend of ongeldig is."""
    scenario_datum = str(scenario_datum)  # Altijd als tekst behandelen

    try:  # Eerst ISO-formaat proberen (2019-06-06)
        datum = datetime.fromisoformat(scenario_datum).date()
    except ValueError:  # Geen ISO-formaat: dan dag-maand-jaar proberen
        try:
            dag, maand, jaar = map(int, scenario_datum.split("-"))
            datum = date(jaar, maand, dag)
        except ValueError:  # Ook dat lukt niet
            return np.nan

    return int((vandaag - datum).days / 365)  # Aantal dagen omrekenen naar hele jaren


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


def geef_sterren_5_hoog(waarde, bc):
    """Zelfde als geef_sterren_5, maar hoe HOGER de waarde, hoe meer sterren (bijv. metadata, spreiding herhalingstijd)."""

    sterren = None  # Startwaarde

    try:  # Ontbrekende waarden geven een fout -> 0 sterren
        if waarde < bc.grens1:  # Onder de laagste grens
            sterren = 1  # 1 ster
        elif waarde < bc.grens2:  # Tussen grens1 en grens2
            sterren = 2  # 2 sterren
        elif waarde < bc.grens3:  # Tussen grens2 en grens3
            sterren = 3  # 3 sterren
        elif waarde < bc.grens4:  # Tussen grens3 en grens4
            sterren = 4  # 4 sterren
        elif waarde >= bc.grens4:  # Op of boven de hoogste grens
            sterren = 5  # 5 sterren
        else:  # Niet vergelijkbaar (bijv. NaN)
            sterren = 0  # Onbekend

    except:  # Bijv. None kan niet vergeleken worden
        sterren = 0  # Onbekend

    return sterren  # Resultaat


def geef_sterren_berekeningsmethode(waarde):
    """Sterren voor de berekeningsmethode (0 als onbekend). Er is vanuit gegaan dat nieuwe modellen ook nieuwe software gebruiken."""

    sterren = 0  # Standaard onbekend

    if pd.isna(waarde):  # Geen methode ingevuld
        sterren = 0
    elif waarde == "2d model":
        sterren = 5
    elif waarde == "integraal model":
        sterren = 4
    elif waarde == "koppelingsmodel":
        sterren = 3
    elif waarde == "bakjesmodel":
        sterren = 2
    elif waarde == "waterstand gelijk aan waterstand systeem":
        sterren = 1
    else:
        sterren = 0  # Onbekend

    return sterren


def geef_check(goed):
    """Check: ✓ (goed) telt als CHECK_GOED sterren, ✗ (niet goed) als CHECK_FOUT; onbekend = 0."""
    if pd.isna(goed):  # Niet te beoordelen
        return 0
    return cfg.CHECK_GOED if goed else cfg.CHECK_FOUT


def is_leeg(kolom):
    """True waar een metadataveld leeg is: leeg, alleen spaties, een opvulteken (zoals '-') of een code als -999."""
    tekst = kolom.astype(str).str.strip()  # Als tekst, zonder spaties eromheen
    leeg = kolom.isna() | tekst.isin(cfg.METADATA_LEEG_TEKST)  # Echt leeg, alleen spaties of opvulteken
    leeg |= pd.to_numeric(kolom, errors="coerce").isin(cfg.METADATA_LEEG_GETAL)  # Codes zoals -999 en -9999
    return leeg


def percentage_metadata(metadata):
    """Percentage ingevulde verplichte metadatavelden per scenario; de bresvelden tellen alleen mee bij een 2d model."""
    # Welke scenario's zijn met een 2d model berekend? (lege methode = nee)
    is_2d = (metadata[cfg.KOL_METHODE] == cfg.METHODE_MET_BRES).fillna(False)

    # Verplichte velden die niet in de metadata staan, tellen als leeg (en worden gemeld)
    ontbreekt = [kolom for kolom in cfg.VERPLICHTE_VELDEN + cfg.VERPLICHTE_VELDEN_BRES if kolom not in metadata.columns]
    if ontbreekt:
        print(f"LET OP: verplichte velden die niet in de metadata staan (tellen als leeg): {ontbreekt}")

    # Aantal ingevulde velden: altijd de algemene, en bij een 2d model ook de bresvelden
    algemeen = sum(~is_leeg(metadata[kolom]) for kolom in cfg.VERPLICHTE_VELDEN if kolom in metadata.columns)
    bres = sum(~is_leeg(metadata[kolom]) for kolom in cfg.VERPLICHTE_VELDEN_BRES if kolom in metadata.columns)
    gevuld = algemeen + bres.where(is_2d, 0)

    # Aantal verplichte velden per scenario: alleen de algemene, of bij een 2d model ook de bresvelden
    totaal = len(cfg.VERPLICHTE_VELDEN) + is_2d.astype(int) * len(cfg.VERPLICHTE_VELDEN_BRES)
    return gevuld / totaal * 100


def main():
    # Lees de metadata van stap 01a (met de overlap en de overlap met water)
    metadata = pd.read_parquet(cfg.METADATA_01A)
    grenzen = {naam: pd.Series(waarden) for naam, waarden in cfg.GRENZEN_STERREN.items()}  # Grenzen (grens1..grens4) uit config.py

    # KI leeftijd: bepaal de leeftijd en geef sterren (hoe jonger, hoe beter)
    metadata[cfg.KOL_LEEFTIJD] = metadata[cfg.KOL_DATUM].apply(bepaal_leeftijd)
    metadata[cfg.KOL_KI_LEEFTIJD] = metadata[cfg.KOL_LEEFTIJD].apply(geef_sterren_5, bc=grenzen["Leeftijd"])

    # KI software: sterren voor de berekeningsmethode
    metadata[cfg.KOL_KI_SOFTWARE] = metadata[cfg.KOL_METHODE].apply(geef_sterren_berekeningsmethode)

    # KI metadata: percentage ingevulde verplichte velden (hoe hoger, hoe beter)
    metadata[cfg.KOL_METADATA_PCT] = percentage_metadata(metadata)
    metadata[cfg.KOL_KI_METADATA] = metadata[cfg.KOL_METADATA_PCT].apply(geef_sterren_5_hoog, bc=grenzen["Metadata"])

    # KI resolutie: Modelresolutie uit de metadata (hoe kleiner, hoe beter); 0 of minder is onbekend
    resolutie = pd.to_numeric(metadata[cfg.KOL_RESOLUTIE], errors="coerce")
    metadata[cfg.KOL_KI_RESOLUTIE] = resolutie.where(resolutie > 0).apply(geef_sterren_5, bc=grenzen["Resolutie"])

    # Check voldoende onderscheidend: altijd goed als de overlap met de buur minder dan CHECK_OVERLAP_MAX_PCT is;
    # bij een hogere overlap alleen goed als schade én slachtoffers meer dan CHECK_VERSCHIL_MIN_PCT verschillen
    # (een onbekend verschil telt als niet genoeg verschil; overlap onbekend = check onbekend)
    genoeg_verschil = ((metadata[cfg.KOL_VERSCHIL_SCHADE].abs() > cfg.CHECK_VERSCHIL_MIN_PCT)
                       & (metadata[cfg.KOL_VERSCHIL_SLACHTOFFERS].abs() > cfg.CHECK_VERSCHIL_MIN_PCT))
    goed_onderscheid = ((metadata[cfg.KOL_OVERLAP] < cfg.CHECK_OVERLAP_MAX_PCT) | genoeg_verschil).where(metadata[cfg.KOL_OVERLAP].notna())
    metadata[cfg.KOL_KI_ONDERSCHEIDEND] = goed_onderscheid.apply(geef_check)

    # Check buitenwater afgeknipt: hoogstens CHECK_WATER_MAX_CELLEN watercellen buiten de oeverstrook; niet voor type A (buitendijks)
    water = metadata[cfg.KOL_WATER_CELLEN_BUITEN_STROOK]
    goed_water = (water <= cfg.CHECK_WATER_MAX_CELLEN).where(water.notna())
    metadata[cfg.KOL_KI_WATER] = goed_water.apply(geef_check).where(~metadata[cfg.KOL_TYPE].isin(cfg.KI_WATER_NIET_VOOR_TYPEN), 0)

    # Totaalscore per scenario: gemiddelde van de KI's van het scenario zelf (sterren en checks); onbekend (0) telt niet mee
    ki_scores = metadata[cfg.KI_SCENARIO]
    metadata[cfg.KOL_TOTAALSCORE] = ki_scores.where(ki_scores > 0).mean(axis=1).round(2)

    # Opslaan als parquet
    metadata.to_parquet(cfg.METADATA_KWALITEIT, index=False)

    # Kopie als Excel in temp om de resultaten te bekijken (zonder de kaartvorm, die kan Excel niet tonen)
    cfg.CONTROLE_MAP.mkdir(exist_ok=True)
    metadata.drop(columns="geometry", errors="ignore").to_excel(cfg.CONTROLE_MAP / "01c_kwaliteit_scenario.xlsx", index=False)

    # Samenvatting: verdeling van de sterren en checks
    print(f"{len(metadata)} scenario's -> {cfg.METADATA_KWALITEIT}")
    for kolom in cfg.KI_SCENARIO:
        print(f"  {kolom}: {metadata[kolom].value_counts().sort_index().to_dict()}")
    print(f"  {cfg.KOL_TOTAALSCORE}: {metadata[cfg.KOL_TOTAALSCORE].describe()[['count', 'mean', 'min', '25%', '50%', '75%', 'max']].round(2).to_dict()}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
