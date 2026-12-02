"""Stap 03b: koppel regionale breslocaties (type C) aan de dichtstbijzijnde niet-primaire kering."""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata

import config as cfg  # Eigen configuratie


def koppel_bres_aan_kering(breslocaties, keringen):
    """Koppel elke breslocatie aan de dichtstbijzijnde kering binnen KOPPEL_AFSTAND_KERING_M meter (zoals het oude dashboard)."""
    koppeling = gpd.sjoin_nearest(breslocaties[[cfg.KOL_BRES_ID, "geometry"]], keringen[["kering_id", "geometry"]],
                                  how="inner", max_distance=cfg.KOPPEL_AFSTAND_KERING_M, distance_col="afstand")
    # Bij gelijke afstand tot twee keringen: houd de dichtstbijzijnde
    koppeling = koppeling.sort_values("afstand").drop_duplicates(cfg.KOL_BRES_ID)
    return koppeling[[cfg.KOL_BRES_ID, "kering_id", "afstand"]]


def main():
    # Lees de breslocaties (02b) en de niet-primaire keringen (00d); alleen regionale breslocaties (type C)
    breslocaties = gpd.read_file(cfg.KWALITEIT_BRES_GPKG)
    breslocaties = breslocaties[breslocaties[cfg.KOL_TYPE].isin(cfg.KOPPEL_TYPEN["niet-primair"])]
    keringen = gpd.read_parquet(cfg.KERINGEN_PARQUET)

    # Koppelen en opslaan
    koppeling = koppel_bres_aan_kering(breslocaties, keringen)
    koppeling.to_parquet(cfg.KOPPELING_KERING, index=False)
    print(f"{len(koppeling)} van {len(breslocaties)} regionale breslocaties gekoppeld aan een kering -> {cfg.KOPPELING_KERING}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
