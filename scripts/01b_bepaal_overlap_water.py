"""Stap 01b: tel per scenario hoeveel overstroomde cellen water zijn (rivieren, meren, zee), met en zonder de strook langs de oever."""

import sys  # Zoekpad en opdrachtregel
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import numpy as np  # Rekenen
import pandas as pd  # Tabeldata
from scipy import ndimage  # Watervlak laten krimpen (afstand tot de oever)

import config as cfg  # Eigen configuratie


def maak_afstand_tot_oever():
    """Watervlak op het grid met per cel de afstand tot de oever in cellen: 0 = geen water, 1 = aan de oever, 2 = 25-50 m, enz."""
    bestand = cfg.WATER_MAP / "waterwegen_pdok.parquet"
    if not bestand.exists():  # Stap 00c voor heel Nederland is nog niet gedraaid
        sys.exit(f"FOUT: {bestand} bestaat niet; draai eerst stap 00c (zonder 'test')")
    water = pd.read_parquet(bestand)
    cellen = water.loc[water["wet_pct"] >= cfg.WATER_MIN_PCT, "cell_id"].to_numpy()  # Alleen cellen die helemaal water zijn

    # Water als vlak (True = water) op het grid van heel Nederland
    rijen = int(cellen.max() // cfg.GRID_KOLOMMEN) + 1
    water_vlak = np.zeros((rijen, cfg.GRID_KOLOMMEN), dtype=bool)
    water_vlak[cellen // cfg.GRID_KOLOMMEN, cellen % cfg.GRID_KOLOMMEN] = True

    # Steeds één cel van de rand af halen: wat overblijft ligt verder van de oever
    afstand = water_vlak.astype("uint8")
    binnenste = water_vlak
    for stap in range(2, cfg.WATER_STROOK_MAX_CELLEN + 2):
        binnenste = ndimage.binary_erosion(binnenste)
        afstand[binnenste] = stap
    return afstand


def bepaal_water_overlap(cid, resolutie, afstand):
    """Aantal overstroomde cellen dat water is: alle, en alleen die buiten de oeverstrook (breedte = modelresolutie)."""
    # Natte cellen van het scenario (uit stap 00b), alleen cellen die helemaal overstroomd zijn
    cellen = pd.read_parquet(cfg.DIEPTE_MAP / f"{cid}.parquet", columns=["cell_id", "wet_pct"])
    if len(cellen) == 0:  # Een scenario zonder natte cellen: niets te berekenen
        return np.nan, np.nan
    nat = cellen.loc[cellen["wet_pct"] >= cfg.NAT_MIN_PCT, "cell_id"].to_numpy()
    nat = nat[nat < afstand.size]  # Cellen buiten het watervlak zijn nooit water

    # Afstand tot de oever van elke natte cel (0 = geen water)
    afstand_nat = afstand[nat // cfg.GRID_KOLOMMEN, nat % cfg.GRID_KOLOMMEN]

    # Breedte van de oeverstrook in cellen: de modelresolutie (minstens 1 cel, hoogstens WATER_STROOK_MAX_CELLEN)
    strook = 1 if pd.isna(resolutie) else int(min(max(1, np.ceil(resolutie / cfg.GRID_CEL)), cfg.WATER_STROOK_MAX_CELLEN))
    return int((afstand_nat > 0).sum()), int((afstand_nat > strook).sum())


def main():
    # Lees de metadata van stap 01a; alle rijen en kolommen blijven behouden
    if not cfg.METADATA_01A.exists():  # Stap 01a moet eerst gedraaid zijn
        sys.exit(f"FOUT: {cfg.METADATA_01A} bestaat niet; draai eerst stap 01a")
    metadata = pd.read_parquet(cfg.METADATA_01A)

    # Alleen scenario's waarvan de natte cellen zijn gedownload (stap 00b); elke CID één keer, met zijn modelresolutie
    unieke = metadata.drop_duplicates(cfg.KOL_CID)
    unieke = unieke[unieke[cfg.KOL_CID].apply(lambda cid: (cfg.DIEPTE_MAP / f"{cid}.parquet").exists())]
    resolutie_per_cid = dict(zip(unieke[cfg.KOL_CID], pd.to_numeric(unieke[cfg.KOL_RESOLUTIE], errors="coerce")))

    # Optioneel: alleen de eerste N scenario's (om te testen), bijv. "python 01b_bepaal_overlap_water.py 10"
    cids = list(resolutie_per_cid)
    if len(sys.argv) > 1:
        cids = cids[:int(sys.argv[1])]

    # Per scenario de overlap met water: alle cellen en de cellen buiten de oeverstrook
    afstand = maak_afstand_tot_oever()
    resultaten = {cid: bepaal_water_overlap(cid, resolutie_per_cid[cid], afstand) for cid in cids}

    # Voeg beide als nieuwe kolommen toe (scenario's zonder resultaat blijven leeg) en sla op
    metadata[cfg.KOL_WATER_CELLEN] = metadata[cfg.KOL_CID].map({cid: r[0] for cid, r in resultaten.items()})
    metadata[cfg.KOL_WATER_CELLEN_BUITEN_STROOK] = metadata[cfg.KOL_CID].map({cid: r[1] for cid, r in resultaten.items()})
    metadata.to_parquet(cfg.METADATA_01A, index=False)
    print(f"{len(resultaten)} scenario's met water-overlap -> {cfg.METADATA_01A}")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
