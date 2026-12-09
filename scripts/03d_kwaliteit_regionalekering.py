"""Stap 03d: vat per niet-primaire (regionale) kering de kwaliteit van de gekoppelde breslocaties en scenario's samen."""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie


def samenvatting_ki(waarden, groepen, naam):
    """Laagste, gemiddelde en hoogste score per groep; onbekend (0) telt niet mee."""
    per_groep = waarden.where(waarden > 0).groupby(groepen).agg(["min", "mean", "max"])
    per_groep.columns = [f"{naam}_{statistiek}" for statistiek in per_groep.columns]
    return per_groep


def main():
    # Lees de keringen (00d), de breslocaties (02b), de scenario's (02a) en de koppeling uit stap 03b
    keringen = gpd.read_parquet(cfg.KERINGEN_PARQUET)
    breslocaties = gpd.read_parquet(cfg.KWALITEIT_BRES)
    scenarios = pd.read_parquet(cfg.METADATA_02A).drop_duplicates(cfg.KOL_CID)
    koppeling = pd.read_parquet(cfg.KOPPELING_KERING)

    # Elk regionaal scenario (type C) krijgt de kering van zijn breslocatie
    scenarios = scenarios[scenarios[cfg.KOL_TYPE].isin(cfg.KOPPEL_TYPEN["niet-primair"])]
    scenarios = scenarios.merge(koppeling[[cfg.KOL_BRES_ID, "kering_id"]], on=cfg.KOL_BRES_ID, how="inner")
    bres_info = breslocaties[[cfg.KOL_BRES_ID, cfg.KOL_KI_FREQUENTIE]].merge(koppeling, on=cfg.KOL_BRES_ID, how="inner")

    # Per kering: welke en hoeveel breslocaties, hoeveel scenario's
    per_kering = pd.DataFrame({
        cfg.KOL_N_BRESLOCATIES: bres_info.groupby("kering_id")[cfg.KOL_BRES_ID].nunique(),
        cfg.KOL_BRES_IDS: bres_info.groupby("kering_id")[cfg.KOL_BRES_ID].agg(lambda ids: ", ".join(sorted(ids))),
        cfg.KOL_N_SCENARIOS: scenarios.groupby("kering_id")[cfg.KOL_CID].nunique(),
    })

    # KI's samenvatten: de KI's per scenario (KI_SCENARIO) over alle scenario's, frequentie over de breslocaties
    for kolom in cfg.KI_SCENARIO:
        per_kering = per_kering.join(samenvatting_ki(scenarios[kolom], scenarios["kering_id"], kolom))
    per_kering = per_kering.join(samenvatting_ki(bres_info[cfg.KOL_KI_FREQUENTIE], bres_info["kering_id"], cfg.KOL_KI_FREQUENTIE))

    # Alle keringen blijven staan; keringen zonder breslocatie krijgen 0 en lege KI's
    resultaat = keringen.merge(per_kering, left_on="kering_id", right_index=True, how="left")
    for kolom in [cfg.KOL_N_BRESLOCATIES, cfg.KOL_N_SCENARIOS]:
        resultaat[kolom] = resultaat[kolom].fillna(0).astype(int)
    cfg.KWALITEIT_KERINGEN.parent.mkdir(parents=True, exist_ok=True)  # Map voor de dashboardbestanden aanmaken
    resultaat.to_parquet(cfg.KWALITEIT_KERINGEN, index=False)

    # Samenvatting
    print(f"{len(resultaat)} keringen, waarvan {(resultaat[cfg.KOL_N_BRESLOCATIES] > 0).sum()} met minstens één breslocatie -> {cfg.KWALITEIT_KERINGEN}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
