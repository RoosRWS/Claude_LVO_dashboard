"""Stap 03a: koppel primaire breslocaties aan het trajectdeel waar ze op liggen (in dezelfde dijkring)."""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import numpy as np  # Rekenen
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie


def koppel_bres_aan_trajectdeel(breslocaties, trajectdelen):
    """Koppel elke breslocatie aan het dichtstbijzijnde trajectdeel in dezelfde dijkring (binnen 500 m), of binnen 100 m als de dijkring onbekend is."""
    # Alle trajectdelen binnen de grootste zoekafstand zoeken (een cirkel rond elke breslocatie)
    cirkels = breslocaties[[cfg.KOL_BRES_ID, "dijkring", "geometry"]].copy()
    cirkels["geometry"] = cirkels.buffer(max(cfg.KOPPEL_AFSTAND_TRAJECT_M, cfg.KOPPEL_AFSTAND_ONBEKEND_M))
    kandidaten = gpd.sjoin(cirkels, trajectdelen[[cfg.KOL_TRAJECTDEEL_ID, "traject_id", "geometry"]], predicate="intersects")

    # Afstand van elke breslocatie tot elk kandidaat-trajectdeel
    punt = breslocaties.set_index(cfg.KOL_BRES_ID).geometry
    lijn = trajectdelen.set_index(cfg.KOL_TRAJECTDEEL_ID).geometry
    kandidaten["afstand"] = [punt[b].distance(lijn[t]) for b, t in zip(kandidaten[cfg.KOL_BRES_ID], kandidaten[cfg.KOL_TRAJECTDEEL_ID])]

    # Dijkring van het traject ("45-1" of "#44-3" geeft 45 of 44) vergelijken met de dijkring uit de Gebiedsnaam
    dijkring_traject = kandidaten["traject_id"].str.extract(r"(\d+)", expand=False).astype(float)
    kandidaten[cfg.KOL_DIJKRING_CHECK] = np.where(kandidaten["dijkring"].isna(), "onbekend",
                                                  np.where(kandidaten["dijkring"] == dijkring_traject, "gelijk", "anders"))

    # Zelfde dijkring binnen 500 m; dijkring onbekend alleen binnen 100 m; een andere dijkring telt niet mee
    toegestaan = ((kandidaten[cfg.KOL_DIJKRING_CHECK] == "gelijk") & (kandidaten["afstand"] <= cfg.KOPPEL_AFSTAND_TRAJECT_M)) | (
        (kandidaten[cfg.KOL_DIJKRING_CHECK] == "onbekend") & (kandidaten["afstand"] <= cfg.KOPPEL_AFSTAND_ONBEKEND_M))
    kandidaten = kandidaten[toegestaan]

    # Per breslocatie het dichtstbijzijnde toegestane trajectdeel
    kandidaten = kandidaten.sort_values("afstand").drop_duplicates(cfg.KOL_BRES_ID)
    return kandidaten[[cfg.KOL_BRES_ID, cfg.KOL_TRAJECTDEEL_ID, cfg.KOL_DIJKRING_CHECK, "afstand"]]


def main():
    # Lees de trajectdelen (00d), de breslocaties (02b) en de scenario's met hun breslocatie (02a)
    trajectdelen = gpd.read_parquet(cfg.TRAJECTEN_PARQUET)
    breslocaties = gpd.read_file(cfg.KWALITEIT_BRES_GPKG)
    scenarios = pd.read_parquet(cfg.METADATA_02A).drop_duplicates(cfg.KOL_CID)

    # Alleen primaire breslocaties en scenario's (type B)
    typen = cfg.KOPPEL_TYPEN["primair"]
    breslocaties = breslocaties[breslocaties[cfg.KOL_TYPE].isin(typen)].copy()
    scenarios = scenarios[scenarios[cfg.KOL_TYPE].isin(typen)]

    # Dijkring per breslocatie uit de Gebiedsnaam van zijn scenario's ("Dijkring 45 - ..." geeft 45)
    dijkring = scenarios.groupby(cfg.KOL_BRES_ID)[cfg.KOL_GEBIEDSNAAM].first().str.extract(r"Dijkring\s*(\d+)", expand=False).astype(float)
    breslocaties["dijkring"] = breslocaties[cfg.KOL_BRES_ID].map(dijkring)

    # Koppelen en opslaan
    koppeling = koppel_bres_aan_trajectdeel(breslocaties, trajectdelen)
    koppeling.to_parquet(cfg.KOPPELING_TRAJECTDEEL, index=False)
    print(f"{len(koppeling)} van {len(breslocaties)} primaire breslocaties gekoppeld: "
          f"{koppeling[cfg.KOL_DIJKRING_CHECK].value_counts().to_dict()} -> {cfg.KOPPELING_TRAJECTDEEL}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
