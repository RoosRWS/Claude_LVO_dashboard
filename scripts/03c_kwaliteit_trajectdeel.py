"""Stap 03c: vat per trajectdeel de kwaliteit van de primaire scenario's samen en check of er één breslocatie op ligt."""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import numpy as np  # Rekenen
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie


def samenvatting_ki(waarden, groepen, naam):
    """Laagste, gemiddelde en hoogste score per groep; onbekend (0) telt niet mee."""
    per_groep = waarden.where(waarden > 0).groupby(groepen).agg(["min", "mean", "max"])
    per_groep.columns = [f"{naam}_{statistiek}" for statistiek in per_groep.columns]
    return per_groep


def check_aantal_bressen(aantal):
    """Check één breslocatie per trajectdeel: precies één = ✓ (CHECK_GOED), meer = ✗ (CHECK_FOUT), geen = onbekend (0)."""
    if aantal == 0:
        return 0
    return cfg.CHECK_GOED if aantal == 1 else cfg.CHECK_FOUT


def main():
    # Lees de trajectdelen (00d), de breslocaties (02b), de scenario's (02a) en de koppeling uit stap 03a
    trajectdelen = gpd.read_parquet(cfg.TRAJECTEN_PARQUET)
    breslocaties = gpd.read_parquet(cfg.KWALITEIT_BRES)
    scenarios = pd.read_parquet(cfg.METADATA_02A).drop_duplicates(cfg.KOL_CID)
    koppeling = pd.read_parquet(cfg.KOPPELING_TRAJECTDEEL)

    # Elk primair scenario krijgt het trajectdeel van zijn breslocatie
    scenarios = scenarios[scenarios[cfg.KOL_TYPE].isin(cfg.KOPPEL_TYPEN["primair"])]
    scenarios = scenarios.merge(koppeling[[cfg.KOL_BRES_ID, cfg.KOL_TRAJECTDEEL_ID]], on=cfg.KOL_BRES_ID, how="inner")
    bres_info = breslocaties[[cfg.KOL_BRES_ID, cfg.KOL_KI_FREQUENTIE]].merge(koppeling, on=cfg.KOL_BRES_ID, how="inner")

    # Per trajectdeel: welke en hoeveel breslocaties, hoeveel scenario's
    per_deel = pd.DataFrame({
        cfg.KOL_N_BRESLOCATIES: bres_info.groupby(cfg.KOL_TRAJECTDEEL_ID)[cfg.KOL_BRES_ID].nunique(),
        cfg.KOL_BRES_IDS: bres_info.groupby(cfg.KOL_TRAJECTDEEL_ID)[cfg.KOL_BRES_ID].agg(lambda ids: ", ".join(sorted(ids))),
        cfg.KOL_N_SCENARIOS: scenarios.groupby(cfg.KOL_TRAJECTDEEL_ID)[cfg.KOL_CID].nunique(),
    })

    # KI's samenvatten: de KI's per scenario (KI_SCENARIO) over alle scenario's, frequentie over de breslocaties
    for kolom in cfg.KI_SCENARIO:
        per_deel = per_deel.join(samenvatting_ki(scenarios[kolom], scenarios[cfg.KOL_TRAJECTDEEL_ID], kolom))
    per_deel = per_deel.join(samenvatting_ki(bres_info[cfg.KOL_KI_FREQUENTIE], bres_info[cfg.KOL_TRAJECTDEEL_ID], cfg.KOL_KI_FREQUENTIE))

    # Alle trajectdelen blijven staan; trajectdelen zonder breslocatie krijgen 0 en lege KI's
    resultaat = trajectdelen.merge(per_deel, left_on=cfg.KOL_TRAJECTDEEL_ID, right_index=True, how="left")
    for kolom in [cfg.KOL_N_BRESLOCATIES, cfg.KOL_N_SCENARIOS]:
        resultaat[kolom] = resultaat[kolom].fillna(0).astype(int)

    # Check: ligt er precies één breslocatie op het trajectdeel? Meer dan één = ✗
    resultaat[cfg.KOL_KI_BRESSEN] = resultaat[cfg.KOL_N_BRESLOCATIES].apply(check_aantal_bressen)
    # Ook als "gemiddelde"-kolom, zodat het dashboard deze check meeneemt in de totaalscore en kleur (onbekend = leeg)
    resultaat[f"{cfg.KOL_KI_BRESSEN}_mean"] = resultaat[cfg.KOL_KI_BRESSEN].replace(0, np.nan)
    cfg.KWALITEIT_TRAJECTDEEL.parent.mkdir(parents=True, exist_ok=True)  # Map voor de dashboardbestanden aanmaken
    resultaat.to_parquet(cfg.KWALITEIT_TRAJECTDEEL, index=False)

    # Kopie als Excel in temp om de resultaten te bekijken (zonder de kaartvorm, die kan Excel niet tonen)
    cfg.CONTROLE_MAP.mkdir(exist_ok=True)
    resultaat.drop(columns="geometry", errors="ignore").to_excel(cfg.CONTROLE_MAP / "03c_kwaliteit_trajectdeel.xlsx", index=False)

    # Samenvatting
    print(f"breslocaties per trajectdeel: {resultaat[cfg.KOL_N_BRESLOCATIES].value_counts().sort_index().to_dict()}")
    print(f"{cfg.KOL_KI_BRESSEN} (5 = goed, 1 = niet goed, 0 = geen breslocatie): {resultaat[cfg.KOL_KI_BRESSEN].value_counts().sort_index().to_dict()} -> {cfg.KWALITEIT_TRAJECTDEEL}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
