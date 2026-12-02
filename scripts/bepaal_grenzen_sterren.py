"""Hulpscript: bereken de grenzen voor 1 tot 5 sterren (20/40/60/80%-punten van de data), om in config.py (GRENZEN_STERREN) te zetten.

Draai dit na stap 02b. Het script verandert niets; het drukt de grenzen alleen af.
"""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie


def main():
    # Scenario's (elk één keer) met leeftijd, resolutie en metadata (stap 01c), en breslocaties met hun spreiding (stap 02b)
    scenarios = pd.read_parquet(cfg.METADATA_KWALITEIT).drop_duplicates(cfg.KOL_CID)
    breslocaties = gpd.read_file(cfg.KWALITEIT_BRES_GPKG)
    resolutie = pd.to_numeric(scenarios[cfg.KOL_RESOLUTIE], errors="coerce")

    # Per KI de waarden waarover de grenzen bepaald worden (onbekend telt niet mee)
    waarden = {
        "Leeftijd": scenarios[cfg.KOL_LEEFTIJD],
        "Resolutie": resolutie.where(resolutie > 0),
        "Metadata": scenarios[cfg.KOL_METADATA_PCT],
        "Frequentie": breslocaties[cfg.KOL_FACTOR],
    }

    # 20/40/60/80%-punten afdrukken in de vorm van GRENZEN_STERREN
    print("GRENZEN_STERREN = {")
    for naam, reeks in waarden.items():
        g = reeks.dropna().quantile([0.2, 0.4, 0.6, 0.8]).round(2).tolist()
        print(f'    "{naam}": {{"grens1": {g[0]}, "grens2": {g[1]}, "grens3": {g[2]}, "grens4": {g[3]}}},  # n = {reeks.notna().sum()}')
    print("}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
