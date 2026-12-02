"""Stap 1 van de pipeline: download de overstromingskansen van LIWO en sla ze op als GeoPackage in data/.

Een bestand wordt alleen overschreven als de data op de server veranderd is.
Zo hoeven de volgende stappen van de pipeline niet onnodig opnieuw te draaien.
"""

import io
import sys
from pathlib import Path

import geopandas as gpd
import requests
import shapely

# Zorg dat config.py (in de map erboven) gevonden wordt
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as cfg


def download(laag):
    """Haal één kaartlaag op bij de WFS-server van LIWO."""
    # Vraag de laag op als GeoJSON, in Rijksdriehoekscoördinaten
    antwoord = requests.get(cfg.WFS_BASIS, timeout=300, params={
        "service": "WFS", "version": "2.0.0", "request": "GetFeature",
        "typeNames": laag, "outputFormat": "application/json", "srsName": "EPSG:28992",
    })
    antwoord.raise_for_status()
    gdf = gpd.read_file(io.BytesIO(antwoord.content))

    # Maak de data gelijk aan de oude handmatige bestanden:
    # extra kolom 'id' weg, kolomnamen in HOOFDLETTERS, alleen x en y (geen hoogte)
    gdf = gdf.drop(columns="id", errors="ignore")
    gdf.columns = [c if c == "geometry" else c.upper() for c in gdf.columns]
    gdf["geometry"] = shapely.force_2d(gdf.geometry.values)
    return gdf.set_crs(cfg.CRS_RD, allow_override=True)


def is_gelijk(nieuw, bestand):
    """Kijk of de nieuwe download precies hetzelfde is als wat er al in het bestand staat."""
    if not bestand.exists():
        return False
    oud = gpd.read_file(bestand)
    return oud.equals(nieuw)


def main():
    # Loop alle lagen uit config.py langs (laagnaam op de server -> bestand in data/)
    for laag, bestand in cfg.WFS_KANSEN.items():
        # Downloaden; als dat mislukt en er is al een oud bestand, ga dan verder met het oude
        try:
            gdf = download(laag)
        except Exception as fout:
            if bestand.exists():
                print(f"WAARSCHUWING: {laag} niet gedownload ({fout}); het oude bestand blijft in gebruik")
                continue
            sys.exit(f"FOUT: {laag} niet gedownload ({fout}) en er is geen oud bestand")

        # Alleen opslaan als er iets veranderd is
        if is_gelijk(gdf, bestand):
            print(f"{bestand.name}: {len(gdf)} lijnen, ongewijzigd")
        else:
            gdf.to_file(bestand, driver="GPKG")
            print(f"{bestand.name}: {len(gdf)} lijnen, bijgewerkt")


if __name__ == "__main__":
    main()
