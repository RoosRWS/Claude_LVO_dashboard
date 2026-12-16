# LVO Dashboard kwaliteit
Dit dashboard is bedoeld om een indicatie te geven van de kwaliteit van overstromings scenarios in Nederland. Dit is gebaseerd op 

## Implementatie
Voordat je de code runt, installeer je eerst alle packages (zorg dat python geinstalleerd is.):

`` pip install -r requirements.txt ``

daarna kunnen alle scripts gerund worden in een keer met: 

``python scripts/run_alle_scripts.py``

Dit duurt ongeveer 3 - 4 uur mochten de downloads nog niet aanwezig zijn. 

## LIWO updates
Voor nu is het dashboard gemaakt op basis van LIWO in december 2026. Als er nieuwe scenarios beschikbaar zijn in LIWO dan zijn die niet automatisch toegevoegd aan het dashboard. Als dit het geval is dan moet er een nieuw metadata bestand worden toegevoegd onder "data". Deze naam moet dan ook worden toegevoegd aan config.py. Houd er rekening mee dat met de update van LIWO, wms links kunnen veranderen en/of kolomnamen in excel. Check dit dus eerst voordat je de scripts runt. 

## Kwaliteits indicatoren

### Scenario niveau 
* Metadata: Welk deel van de verplichte metadata velden is ingevuld. Een veld telt als leeg als het niets bevat, alleen spaties of "-", of de waarde -999 of -9999. De verplichte metadata velden zijn:
    * Scenario Identificatie
    * Scenarionaam
    * Type overstroming
    * Variant beschrijving
    * Scenariodatum
    * Projectnaam
    * Eigenaar overstromingsinformatie
    * Beschrijving scenario
    * Berekeningsmethode
    * x-coordinaten doorbraaklocatie
    * y-coordinaten doorbraaklocatie
    * Naam buitenwater
    * Naam doorbraaklocatie
    * Gebiedsnaam
    * Rivierknoop
    * Buitenwatertype
    * Maximale buitenwaterstand
    * Waterstand randvoorwaarden(rvw) locatie
    * Overschrijdingsfrequentie
    * Bodemhoogte model
    * Duur
    * Modelleersoftware
    * Modelresolutie
    * Regionale keringen of hoge lijnelementen standzeker

  Als er gebruik is gemaakt van een 2d model (veld "Berekeningsmethode") dan moeten de volgende bresvelden ook ingevuld zijn:
    * Materiaal kering
    * Bresdiepte
    * Duur bresgroei in verticale richting
    * Initiele bresbreedte
    * Methode bresgroei
    * Startmoment bresgroei
    * Maximale bresbreedte
    * Kritieke stroomsnelheid (Uc)
    * bresgroeifactor 1 (f1)
    * bresgroeifactor 2 (f2)
    * Initial Crest [m+NAP]
    * Lowest crest
    * Maximaal bresdebiet
    * Maximale instroom

  De lijsten met verplichte velden staan in config.py (VERPLICHTE_VELDEN en VERPLICHTE_VELDEN_BRES).
* Leeftijd scenario: Hoe oud is het scenario. Dit is gebaseerd op de datum dat het scenario is toegevoegd aan LIWO.
* Software: Welk model is gebruikt voor het scenario. Dit is gebaseerd op het veld "Berekeningsmethode" in de metadata van LIWO.
* Resolutie: De resolutie van het scenario, gebasseerd op de resolutie die in de metadata van LIWO staat bij "Modelresolutie".
* Onderscheidendheid: Alle scenarios zijn naar hetzelfde grid met cellen van 25 x 25 meter gebracht zodat deze analyse niet te land duurt. Elke cel heeft een aparte ID en alleen die IDs die bij een scenario overstroomd zijn worden geregistreerd. De scenarios zijn vergeleken met de 5 dichtsbijzijnde scenarios van hetzelfde overstromingstype. Als een scenario veel overlap heeft op basis van overtromingsextent met andere scenarios is deze minder onderscheidend. Hierbij wordt ook het verschil in schade en slachtoffers meegenoemen.
* Buitenwater afgeknipt: Deze check is toegevoegd om te kijken of meren, rivieren en zee goed is afgeknipt. Dit kan namelijk een vertekend beeld geven van de ovestroming.

### Bresniveau
* Spreiding herhalingstijd: Een spreiding van minimaal 100 is nodig voor een compleet beeld van het overstromingsrisico. Het gaat dan om een factor 10 verschil tussen de laagste/hoogste herhalingstijd en de norm.

### Trajectdeel niveau
* Check één breslocatie per trajectdeel: Één breslocatie hoort voldoende representatief te zijn voor een trajectdeel. Als er meerdere of geen breslocaties zijn dan voldoet het trajectdeel niet aan deze check. 
