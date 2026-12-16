"""Stap 04: vat de kwaliteit van de trajectdelen (stap 03c) samen per traject."""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import numpy as np  # Rekenen
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie


def vat_samen_per_traject(trajectdelen):
    """Per traject: aantallen en KI's (laagste, gemiddelde, hoogste) uit de trajectdelen van stap 03."""
    groep = trajectdelen.groupby("traject_id")
    per_traject = pd.DataFrame({
        cfg.KOL_N_BRESLOCATIES: groep[cfg.KOL_N_BRESLOCATIES].sum(),
        cfg.KOL_N_SCENARIOS: groep[cfg.KOL_N_SCENARIOS].sum(),
    })

    # Per KI: laagste van de laagste, hoogste van de hoogste, en een gewogen gemiddelde
    # (de KI's per scenario (KI_SCENARIO) wegen naar het aantal scenario's, frequentie naar het aantal breslocaties)
    for kolom, gewicht in [(ki, cfg.KOL_N_SCENARIOS) for ki in cfg.KI_SCENARIO] + [(cfg.KOL_KI_FREQUENTIE, cfg.KOL_N_BRESLOCATIES)]:
        per_traject[f"{kolom}_min"] = groep[f"{kolom}_min"].min()
        per_traject[f"{kolom}_max"] = groep[f"{kolom}_max"].max()
        gemiddelde = trajectdelen[f"{kolom}_mean"]
        gewichten = trajectdelen[gewicht].where(gemiddelde.notna())  # Trajectdelen zonder waarde tellen niet mee
        som = (gemiddelde * gewichten).groupby(trajectdelen["traject_id"]).sum()
        per_traject[f"{kolom}_mean"] = som / gewichten.groupby(trajectdelen["traject_id"]).sum().replace(0, np.nan)
    return per_traject


def check_aantal_bressen(aantal):
    """Check één breslocatie per traject: precies één = ✓ (CHECK_GOED), meer = ✗ (CHECK_FOUT), geen = onbekend (0)."""
    if aantal == 0:
        return 0
    return cfg.CHECK_GOED if aantal == 1 else cfg.CHECK_FOUT


def main():
    # Lees de trajectdelen met hun kwaliteit (stap 03c)
    trajectdelen = gpd.read_parquet(cfg.KWALITEIT_TRAJECTDEEL)

    # Trajectdelen samenvoegen tot één lijn per traject
    trajecten = trajectdelen[["traject_id", "geometry"]].dissolve(by="traject_id").reset_index()

    # Kwaliteit per traject toevoegen
    trajecten = trajecten.merge(vat_samen_per_traject(trajectdelen), left_on="traject_id", right_index=True, how="left")

    # Check: ligt er precies één breslocatie op het traject? Meer dan één = ✗
    trajecten[cfg.KOL_N_BRESLOCATIES] = trajecten[cfg.KOL_N_BRESLOCATIES].fillna(0).astype(int)
    trajecten[cfg.KOL_KI_BRESSEN] = trajecten[cfg.KOL_N_BRESLOCATIES].apply(check_aantal_bressen)
    # Ook als "gemiddelde"-kolom, zodat het dashboard deze check meeneemt in de totaalscore en kleur (onbekend = leeg)
    trajecten[f"{cfg.KOL_KI_BRESSEN}_mean"] = trajecten[cfg.KOL_KI_BRESSEN].replace(0, np.nan)

    # Opslaan als parquet
    cfg.KWALITEIT_TRAJECT.parent.mkdir(parents=True, exist_ok=True)  # Map voor de dashboardbestanden aanmaken
    trajecten.to_parquet(cfg.KWALITEIT_TRAJECT, index=False)

    # Kopie als Excel in temp om de resultaten te bekijken (zonder de kaartvorm, die kan Excel niet tonen)
    cfg.CONTROLE_MAP.mkdir(exist_ok=True)
    trajecten.drop(columns="geometry", errors="ignore").to_excel(cfg.CONTROLE_MAP / "04_kwaliteit_traject.xlsx", index=False)
    print(f"{len(trajecten)} trajecten, waarvan {(trajecten[cfg.KOL_N_BRESLOCATIES] == 0).sum()} zonder breslocatie -> {cfg.KWALITEIT_TRAJECT}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
