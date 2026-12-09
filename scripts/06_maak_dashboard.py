"""Stap 06: maak het dashboard (één los HTML-bestand) uit de uitvoer van de vorige stappen.

Alle data (kaartlagen, scenario's, scores) wordt omgezet naar JSON en in het HTML-sjabloon
(assets/dashboard_sjabloon.html) geplakt. Het resultaat kun je zonder Python openen en delen.
"""

import base64  # Lettertypes omzetten naar tekst, zodat ze in het HTML-bestand passen
import json  # Data omzetten naar tekst voor de webpagina
import sys  # Zoekpad aanpassen
from pathlib import Path  # Padafhandeling

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Zodat config.py gevonden wordt

import geopandas as gpd  # Geodata
import numpy as np  # Rekenen
import pandas as pd  # Tabeldata
import shapely  # Vormen bewerken
from pyproj import Transformer  # Coördinaten omrekenen

import config as cfg  # Eigen configuratie

SJABLOON = cfg.BASIS_MAP / "assets" / "dashboard_sjabloon.html"  # HTML, CSS en JavaScript van het dashboard
DECIMALEN = 5  # Coördinaten afronden op 5 decimalen (ongeveer 1 meter): scheelt veel in bestandsgrootte


# ---------------------------------------------------------------- hulpfuncties (uit het oude script)

def lettertypes_css():
    """@font-face-regels met de Rijksoverheid-lettertypes ingebakken (base64), zodat het dashboard ze ook offline heeft."""
    regels = []
    for familie, bestand, dikte, stijl in cfg.LETTERTYPES:
        data = base64.b64encode((cfg.BASIS_MAP / "assets" / "fonts" / bestand).read_bytes()).decode()
        regels.append(f"@font-face{{font-family:{familie};src:url(data:font/woff;base64,{data}) format('woff');"
                      f"font-weight:{dikte};font-style:{stijl}}}")
    return "\n".join(regels)



def schoon(waarde):
    """Maak een waarde geschikt voor JSON: lege waarden worden None, numpy-getallen gewone getallen."""
    if waarde is None or waarde is pd.NA or (isinstance(waarde, float) and np.isnan(waarde)):
        return None
    if isinstance(waarde, np.integer):
        return int(waarde)
    if isinstance(waarde, np.floating):
        return float(waarde)
    return waarde


def naar_geojson(gdf, tolerantie=0):
    """Zet een kaartlaag om naar GeoJSON in WGS84 (voor de webkaart); lijnen eerst vereenvoudigd (tolerantie in m)."""
    gdf = gdf.copy()
    if tolerantie > 0:  # Vereenvoudigen in RD; lijnen die leeg zouden worden houden hun vorm
        eenvoudig = gdf.geometry.simplify(tolerantie, preserve_topology=True)
        gdf["geometry"] = eenvoudig.where(~(eenvoudig.isna() | eenvoudig.is_empty), gdf.geometry)
    gdf = gdf.to_crs(cfg.CRS_WGS84)
    gdf["geometry"] = shapely.transform(gdf.geometry.values, lambda xy: np.round(xy, DECIMALEN))
    gdf = gdf[~gdf.geometry.is_empty]
    return json.loads(gdf.to_json(drop_id=True, na="null"))


def gemiddelde_ki(scenarios):
    """Gemiddelde score per indicator over een groep scenario's (1 decimaal); onbekend (0) telt niet mee."""
    gemiddelden = []
    for kolom in cfg.KI_KOLOMMEN:
        if kolom not in scenarios:  # KI die alleen bij lijnen hoort (bijv. KI_bressen): onbekend
            gemiddelden.append(0)
            continue
        bekend = scenarios.loc[scenarios[kolom] > 0, kolom]
        gemiddelden.append(round(float(bekend.mean()), 1) if len(bekend) > 0 else 0)
    return gemiddelden


def totaal_van(ki):
    """Totaalscore = gemiddelde van de bekende indicatoren; niets bekend = geen totaalscore (grijs op de kaart)."""
    bekend = [waarde for waarde in ki if waarde > 0]
    return round(sum(bekend) / len(bekend), 1) if bekend else None


# ---------------------------------------------------------------- breslocaties met hun scenario's

def lees_wms_info(scenarios):
    """Per scenario: de werkruimte van de waterdieptekaart (kolom 'hulp') en het kaartgebied (hulp.1 t/m hulp.4, in RD)."""
    hoeken = ["hulp.1", "hulp.2", "hulp.3", "hulp.4"]
    naar_wgs = Transformer.from_crs(cfg.CRS_RD, cfg.CRS_WGS84, always_xy=True)
    uit = {}
    for _, rij in scenarios.iterrows():
        hoekpunten = pd.to_numeric(rij[hoeken], errors="coerce")
        if pd.isna(rij["hulp"]) or hoekpunten.isna().any():  # Zonder volledige gegevens geen kaartje
            continue
        x0, y0 = naar_wgs.transform(hoekpunten.iloc[0], hoekpunten.iloc[1])
        x1, y1 = naar_wgs.transform(hoekpunten.iloc[2], hoekpunten.iloc[3])
        uit[rij[cfg.KOL_ID]] = {"ws": str(rij["hulp"]),
                                "bbox": [round(min(y0, y1), 5), round(min(x0, x1), 5), round(max(y0, y1), 5), round(max(x0, x1), 5)]}
    return uit


def maak_breslocaties(scenarios, breslocaties):
    """Breslocaties (alleen met scenario's) als punten, plus per breslocatie de scenario's voor de popup."""
    wms = lees_wms_info(scenarios)
    per_bres = {}
    for bres_id, deel in scenarios.sort_values(cfg.KOL_DATUM).groupby(cfg.KOL_BRES_ID):
        lijst = []
        for _, rij in deel.iterrows():
            frequentie = pd.to_numeric(rij[cfg.KOL_FREQUENTIE], errors="coerce")
            lijst.append({
                "id": schoon(rij[cfg.KOL_ID]),
                "naam": schoon(rij["Scenarionaam"]),
                "datum": str(rij[cfg.KOL_DATUM])[:10] if pd.notna(rij[cfg.KOL_DATUM]) else None,
                "duur": schoon(rij["Duur"]),
                "bodemhoogte": schoon(rij["Bodemhoogte model"]),
                "software": schoon(rij["Modelleersoftware"]),
                "leeftijd": schoon(rij[cfg.KOL_LEEFTIJD]),
                "resolutie": schoon(pd.to_numeric(rij[cfg.KOL_RESOLUTIE], errors="coerce")),
                "methode": schoon(rij[cfg.KOL_METHODE]),
                "herhalingstijd": schoon(frequentie) if frequentie > 0 else None,  # 0 of lager is ongeldig
                "totaal": schoon(rij[cfg.KOL_TOTAALSCORE]),  # Totaalscore van het scenario (stap 01c)
                "ki": [int(rij[kolom]) if kolom in rij else 0 for kolom in cfg.KI_KOLOMMEN],  # KI's die alleen bij lijnen horen: 0
                "type": rij[cfg.KOL_TYPE],
                **wms.get(rij[cfg.KOL_ID], {}),  # Waterdieptekaart, als die bestaat
            })
        ki = gemiddelde_ki(deel)
        item = {"scenarios": lijst, "score": totaal_van(ki), "typen": "".join(sorted(set(deel[cfg.KOL_TYPE])))}
        if len(lijst) > 1:  # Bij meer dan één scenario eerst een overzicht met de gemiddelden
            item["overview"] = {"totaal": item["score"], "ki": ki}
        per_bres[bres_id] = item

    # De punten zelf: alleen breslocaties met scenario's; kleine eerst, zodat grote er bovenop liggen
    eerste = scenarios.groupby(cfg.KOL_BRES_ID).first()
    loc = breslocaties[breslocaties[cfg.KOL_BRES_ID].isin(per_bres)].sort_values(cfg.KOL_N_SCENARIOS)
    punten = gpd.GeoDataFrame({
        "id": loc[cfg.KOL_BRES_ID],
        "naam": loc["name"].fillna("(naamloos)"),
        "gebied": loc[cfg.KOL_BRES_ID].map(eerste[cfg.KOL_GEBIEDSNAAM]),
        "buitenwater": loc[cfg.KOL_BRES_ID].map(eerste["Naam buitenwater"]),
        "n": loc[cfg.KOL_N_SCENARIOS].astype(int),
        "score": [per_bres[i]["score"] for i in loc[cfg.KOL_BRES_ID]],
        "typen": [per_bres[i]["typen"] for i in loc[cfg.KOL_BRES_ID]],
    }, geometry=loc.geometry, crs=loc.crs)
    return naar_geojson(punten), per_bres


# ---------------------------------------------------------------- lijnlagen (trajectdelen, trajecten, keringen)

def maak_lijnlaag(gdf, id_kolom, naam, info, tolerantie):
    """Zet een lijnlaag uit stap 03c, 03d of 04 om naar GeoJSON met gemiddelde KI's, totaalscore en aantal scenario's."""
    # Gemiddelde per KI (de kolommen ..._mean); leeg of ontbrekend wordt 0 (onbekend)
    kolommen = [gdf[f"{kolom}_mean"] if f"{kolom}_mean" in gdf else pd.Series(np.nan, index=gdf.index) for kolom in cfg.KI_KOLOMMEN]
    ki = [[round(float(w), 1) if pd.notna(w) else 0 for w in waarden] for waarden in zip(*kolommen)]
    laag = gpd.GeoDataFrame({
        "id": gdf[id_kolom].astype(str),
        "naam": naam,
        "ki": ki,
        "score": [totaal_van(k) for k in ki],
        "n": gdf[cfg.KOL_N_SCENARIOS].astype(int),
        "info": info,
    }, geometry=gdf.geometry, crs=gdf.crs)
    return naar_geojson(laag, tolerantie)


def maak_waterschappen():
    """Waterschappen als vlakken: kleur = gemiddelde totaalscore van alle scenario's erin; in de popup per overstromingstype."""
    vlakken = gpd.read_parquet(cfg.WATERSCHAPPEN_PARQUET)
    vlakken["geometry"] = vlakken.geometry.make_valid()  # Ongeldige vlakken repareren
    per_type = pd.read_parquet(cfg.KWALITEIT_WATERSCHAP_PARQUET)

    scores, aantallen, informatie = [], [], []
    for naam in vlakken[cfg.KOL_WATERSCHAP]:
        deel = per_type[(per_type[cfg.KOL_WATERSCHAP] == naam) & per_type[cfg.KOL_TOTAALSCORE].notna()]
        aantal = int(deel[cfg.KOL_N_SCENARIOS].sum())
        # Gemiddelde over alle scenario's in het waterschap (gewogen naar het aantal scenario's per type)
        gemiddelde = (deel[cfg.KOL_TOTAALSCORE] * deel[cfg.KOL_N_SCENARIOS]).sum() / aantal if aantal else None
        scores.append(round(float(gemiddelde), 1) if gemiddelde else None)
        aantallen.append(aantal)
        # Per type: gemiddelde totaalscore en aantal scenario's, voor de popup
        informatie.append({cfg.OVERSTROMINGSTYPEN.get(r[cfg.KOL_TYPE], r[cfg.KOL_TYPE]):
                           f"{r[cfg.KOL_TOTAALSCORE]:.1f}".replace(".", ",") + f" ({int(r[cfg.KOL_N_SCENARIOS])} scenario's)"
                           for _, r in deel.iterrows()})

    laag = gpd.GeoDataFrame({"id": vlakken[cfg.KOL_WATERSCHAP], "naam": vlakken[cfg.KOL_WATERSCHAP], "ki": None,
                             "score": scores, "n": aantallen, "info": informatie}, geometry=vlakken.geometry, crs=vlakken.crs)
    return naar_geojson(laag, cfg.SIMPLIFY_WATERSCHAPPEN)


# ---------------------------------------------------------------- hoofdprogramma

def main():
    # Scenario's met KI's en breslocatie (stap 02a), met de spreiding herhalingstijd van hun breslocatie (stap 02b)
    breslocaties = gpd.read_parquet(cfg.KWALITEIT_BRES)
    scenarios = pd.read_parquet(cfg.METADATA_02A).drop_duplicates(cfg.KOL_CID).dropna(subset=[cfg.KOL_BRES_ID])
    scenarios = scenarios.merge(breslocaties[[cfg.KOL_BRES_ID, cfg.KOL_KI_FREQUENTIE]], on=cfg.KOL_BRES_ID, how="left")

    # Breslocaties en de primaire lijnlagen
    bres_geojson, per_bres = maak_breslocaties(scenarios, breslocaties)
    delen = gpd.read_parquet(cfg.KWALITEIT_TRAJECTDEEL)
    trajecten = gpd.read_parquet(cfg.KWALITEIT_TRAJECT)
    lagen = {
        "breslocaties": bres_geojson,
        "trajectdelen": maak_lijnlaag(delen, cfg.KOL_TRAJECTDEEL_ID, "Trajectdeel " + delen[cfg.KOL_TRAJECTDEEL_ID].astype(str),
                                      [{"Traject": schoon(t), "Klasse": schoon(k), "Omschrijving": schoon(o), "Breslocaties": schoon(b)}
                                       for t, k, o, b in zip(delen["traject_id"], delen["klasse"], delen["omschrijving"], delen[cfg.KOL_BRES_IDS])],
                                      cfg.SIMPLIFY_TRAJECTEN),
        "trajecten": maak_lijnlaag(trajecten, "traject_id", "Traject " + trajecten["traject_id"].astype(str),
                                   [{"Aantal breslocaties": schoon(n)} for n in trajecten[cfg.KOL_N_BRESLOCATIES]],
                                   cfg.SIMPLIFY_TRAJECTEN),
    }

    # Niet-primaire keringen (stap 03d), als die er al is
    if cfg.KWALITEIT_KERINGEN.exists():
        k = gpd.read_parquet(cfg.KWALITEIT_KERINGEN)
        lagen["keringen"] = maak_lijnlaag(k, "kering_id", k["naam"].fillna("(naamloos)"),
                                          [{"Beheerder": schoon(b), "Provincie": schoon(p), "Normfrequentie": schoon(n)}
                                           for b, p, n in zip(k["beheerder"], k["provincie"], k["normfrequentie"])],
                                          cfg.SIMPLIFY_KERINGEN)
    else:
        print("LET OP: keringen (stap 03d) nog niet gemaakt; die laag ontbreekt in het dashboard")

    # Waterschappen (stap 05), als die er al is
    if cfg.KWALITEIT_WATERSCHAP_PARQUET.exists():
        lagen["waterschappen"] = maak_waterschappen()
    else:
        print("LET OP: waterschappen (stap 05) nog niet gemaakt; die laag ontbreekt in het dashboard")

    # Alles wat de webpagina nodig heeft in één pakket
    data = {
        "lagen": lagen,
        "locaties": per_bres,
        "laagLabels": {k: v["label"] for k, v in cfg.LAGEN.items() if k in lagen},
        "typeLabels": cfg.OVERSTROMINGSTYPEN,
        "koppelTypen": {"trajectdelen": cfg.KOPPEL_TYPEN["primair"], "trajecten": cfg.KOPPEL_TYPEN["primair"],
                        "keringen": cfg.KOPPEL_TYPEN["niet-primair"]},
        "koppelAfstand": cfg.KOPPEL_AFSTAND_TRAJECT_M,
        "beoordeling": cfg.BEOORDELING,
        "kiLabels": list(cfg.KI_KOLOMMEN.values()),
        "kiNietInTabel": [i for i, k in enumerate(cfg.KI_KOLOMMEN) if k in cfg.KI_NIET_IN_OVERZICHTTABEL],
        "kiAlleenLijnen": [i for i, k in enumerate(cfg.KI_KOLOMMEN) if k in cfg.KI_ALLEEN_LIJNEN],  # Niet bij breslocaties tonen
        "kiCheck": [i for i, k in enumerate(cfg.KI_KOLOMMEN) if k in cfg.KI_CHECKS],  # Tonen als ✓/✗ in plaats van sterren
        "checkGoed": cfg.CHECK_GOED, "checkFout": cfg.CHECK_FOUT,
        "wmsBasis": cfg.WMS_BASIS,
        "kiInfo": [cfg.INDICATOR_INFO.get(k, {}) for k in cfg.KI_KOLOMMEN],
        "kiInfoConcept": cfg.INDICATOR_INFO_CONCEPT,
        "kleuren": cfg.KLEUREN,
        "klassen": cfg.SCORE_KLASSEN,
        "achtergronden": cfg.ACHTERGRONDEN,  # Achtergrondkaarten (adres en bronvermelding)
        "centrum": cfg.KAART_CENTRUM,
        "zoom": cfg.KAART_ZOOM,
    }

    # Naar JSON-tekst; '</' wordt '<\/' zodat tekst in de data de HTML-pagina niet kan breken
    tekst = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    # De data in het sjabloon plakken en het dashboard opslaan
    html = SJABLOON.read_text(encoding="utf-8").replace("/*__DATA__*/null", tekst)
    html = html.replace("/*__FONTS__*/", lettertypes_css())  # Lettertypes van LIWO in het bestand zetten
    cfg.DASHBOARD_HTML.parent.mkdir(parents=True, exist_ok=True)
    cfg.DASHBOARD_HTML.write_text(html, encoding="utf-8")
    print(f"Geschreven: {cfg.DASHBOARD_HTML} ({cfg.DASHBOARD_HTML.stat().st_size / 1e6:.1f} MB)")
    for laag, gj in lagen.items():
        print(f"  {laag}: {len(gj['features'])} objecten")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
