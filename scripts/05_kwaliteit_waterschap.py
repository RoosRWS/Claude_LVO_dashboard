"""Stap 05: vat per waterschap de kwaliteit van de scenario's samen (gemiddelde totaalscore), per overstromingstype."""

import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import pandas as pd  # Tabeldata

import config as cfg  # Eigen configuratie


def koppel_scenarios_aan_waterschap(scenarios, waterschappen):
    """Geef elk scenario het waterschap waarin zijn doorbraaklocatie ligt (leeg als die buiten elk waterschap ligt)."""
    # Punten maken van de doorbraaklocaties (RD)
    punten = gpd.GeoDataFrame(scenarios[[cfg.KOL_CID]], crs=cfg.CRS_RD,
                              geometry=gpd.points_from_xy(scenarios[cfg.KOL_X], scenarios[cfg.KOL_Y]))

    # In welk waterschap ligt het punt?
    binnen = gpd.sjoin(punten, waterschappen[[cfg.KOL_WATERSCHAP, "geometry"]], how="left", predicate="within")
    return binnen.drop_duplicates(cfg.KOL_CID).set_index(cfg.KOL_CID)[cfg.KOL_WATERSCHAP]


def vat_samen_per_waterschap(scenarios):
    """Per waterschap en overstromingstype: aantal scenario's en breslocaties, en de gemiddelde totaalscore van de scenario's."""
    groep = scenarios.groupby([cfg.KOL_WATERSCHAP, cfg.KOL_TYPE])
    return pd.DataFrame({
        cfg.KOL_N_SCENARIOS: groep[cfg.KOL_CID].nunique(),
        cfg.KOL_N_BRESLOCATIES: groep[cfg.KOL_BRES_ID].nunique(),
        cfg.KOL_TOTAALSCORE: groep[cfg.KOL_TOTAALSCORE].mean().round(2),  # Gemiddelde totaalscore van de scenario's
    }).reset_index()


def main():
    # Lees de waterschappen (00d) en repareer ongeldige vlakken (2 van de 21 hebben een rand die zichzelf kruist)
    waterschappen = gpd.read_parquet(cfg.WATERSCHAPPEN_PARQUET)
    waterschappen["geometry"] = waterschappen.geometry.make_valid()

    # Lees de scenario's met hun totaalscore en breslocatie (02a); elk scenario één keer
    scenarios = pd.read_parquet(cfg.METADATA_02A).drop_duplicates(cfg.KOL_CID)

    # Elk scenario aan een waterschap koppelen (alleen als de doorbraaklocatie binnen het waterschap ligt)
    scenarios[cfg.KOL_WATERSCHAP] = scenarios[cfg.KOL_CID].map(koppel_scenarios_aan_waterschap(scenarios, waterschappen))

    # Samenvatten per waterschap en type, en opslaan (parquet en Excel)
    samenvatting = vat_samen_per_waterschap(scenarios.dropna(subset=[cfg.KOL_WATERSCHAP]))
    cfg.KWALITEIT_WATERSCHAP_PARQUET.parent.mkdir(parents=True, exist_ok=True)  # Map voor de dashboardbestanden aanmaken
    samenvatting.to_parquet(cfg.KWALITEIT_WATERSCHAP_PARQUET, index=False)
    cfg.CONTROLE_MAP.mkdir(exist_ok=True)
    samenvatting.to_excel(cfg.KWALITEIT_WATERSCHAP_EXCEL, index=False)

    # Samenvatting
    print(f"{scenarios[cfg.KOL_WATERSCHAP].notna().sum()} van {len(scenarios)} scenario's gekoppeld aan een waterschap "
          f"({scenarios[cfg.KOL_WATERSCHAP].isna().sum()} daarbuiten)")
    print(f"{len(samenvatting)} combinaties van waterschap en type -> {cfg.KWALITEIT_WATERSCHAP_PARQUET}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
