"""Draait alle scripts van de keten na elkaar, van 00a tot en met 06."""

import subprocess  # Om een ander Python-script te starten
import sys  # Om dezelfde Python te gebruiken en om te stoppen bij een fout
import time  # Om bij te houden hoe lang elk script duurt
from pathlib import Path  # Voor het werken met mappen en bestanden

# Map waarin de scripts staan (dezelfde map als dit bestand)
SCRIPT_MAP = Path(__file__).resolve().parent

# Zet op True om ook de downloads van LIWO en PDOK opnieuw te doen (duurt lang)
DOWNLOADS_MEEDRAAIEN = False

# Alle scripts in de volgorde waarin ze moeten draaien
SCRIPTS = [
    "00a_metadata_voorbewerken.py",
    "00b_download_overstroming.py",
    "00c_download_pdok.py",
    "00d_download_overig.py",
    "01a_bepaal_overlap.py",
    "01b_bepaal_overlap_water.py",
    "01c_kwaliteit_scenario.py",
    "02a_koppel_scenarios_bres.py",
    "02b_kwaliteit_bres.py",
    "03a_koppel_bres_trajectdeel.py",
    "03b_koppel_bres_regionalekering.py",
    "03c_kwaliteit_trajectdeel.py",
    "03d_kwaliteit_regionalekering.py",
    "04_kwaliteit_traject.py",
    "05_kwaliteit_waterschap.py",
    "06_maak_dashboard.py",
]

# Deze scripts downloaden data; ze worden overgeslagen als DOWNLOADS_MEEDRAAIEN False is
DOWNLOAD_SCRIPTS = ["00b_download_overstroming.py", "00c_download_pdok.py", "00d_download_overig.py"]


def main():
    # Bepaal welke scripts er gedraaid worden
    te_draaien = [s for s in SCRIPTS if DOWNLOADS_MEEDRAAIEN or s not in DOWNLOAD_SCRIPTS]
    start_totaal = time.time()

    # Draai de scripts één voor één
    for script in te_draaien:
        print(f"\n=== {script}")
        start = time.time()
        resultaat = subprocess.run([sys.executable, str(SCRIPT_MAP / script)])

        # Bij een fout: stoppen, zodat de volgende scripts niet met verkeerde gegevens verder gaan
        if resultaat.returncode != 0:
            print(f"\nGESTOPT: {script} gaf een fout. Los die eerst op en start daarna opnieuw.")
            sys.exit(1)
        print(f"--- {script} klaar in {time.time() - start:.0f} seconden")

    # Afsluitende melding met de totale tijd
    print(f"\nAlle {len(te_draaien)} scripts klaar in {(time.time() - start_totaal) / 60:.1f} minuten.")


if __name__ == "__main__":  # Alleen bij direct starten
    main()  # Uitvoeren
