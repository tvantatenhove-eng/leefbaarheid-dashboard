# Gebiedsmonitor WoonInvest (testversie)

Interactief dashboard voor consulenten leefbaarheid: per buurt, wijk en complex (ALG) een groen/oranje/rood-status op basis van interne en externe indicatoren. Gewichten en drempels zijn in het dashboard zelf in te stellen.

**Let op:** dit is een test. Buurtgrenzen, CBS-cijfers, politiecijfers, Leefbaarometer, aantallen woningen, bouwjaar, en energielabel zijn echt. Huurachterstand, mutatie, overlast, woonfraude, ontruimingen, ontruimingsvonnissen, kwetsbare plaatsingen, schouwrapporten, onderhoud, leeftijd, 112, straatvuil, veerkracht en opkomst zijn **fictief** en in het dashboard zo gelabeld.

## Inloggen
Het dashboard opent met een inlogscherm (gebruikersnaam + wachtwoord). De data staat alleen versleuteld in de repository (`data/dashboard-data.enc.json`, AES-256-GCM, sleutel afgeleid met PBKDF2 uit gebruikersnaam en wachtwoord). Zonder de juiste inlog is de data onleesbaar, ook als de repository of GitHub Pages openbaar is. De inloggegevens staan niet in de repository.

### Inloggegevens wijzigen
```
python3 scripts/build_data.py "pad/naar/Test Dashboard Leefbaarheid.xlsx"
DASHBOARD_USER=wooninvest DASHBOARD_PASSWORD='nieuw-wachtwoord' python3 scripts/encrypt_data.py
```
Commit daarna alleen `data/dashboard-data.enc.json` (de onversleutelde `dashboard-data.json` staat in `.gitignore`).

## Privacy (AVG)
- Er staan geen namen of gegevens van bewoners in de data; alles is geaggregeerd per complex (ALG), buurt en wijk. Per cluster staat wel de MJOB-omschrijving (straat en huisnummerreeks van het complex).
- Bedragen aan huurachterstand worden pas getoond vanaf 3 huishoudens met achterstand in een complex.
- Het Excel-bronbestand hoort **niet** in deze repository (`.gitignore` sluit `*.xlsx` uit).
- De onversleutelde `data/dashboard-data.json` staat in `.gitignore`; alleen de versleutelde versie wordt gepubliceerd.

## Bekijken
- Online: zet GitHub Pages aan (Settings → Pages → Deploy from branch → `main` / root). Let op: Pages op een privé-repo vraagt een betaald GitHub-abonnement; omdat de data versleuteld is, kan de repo ook openbaar.
- Lokaal: `python3 -m http.server` in deze map en open `http://localhost:8000`. Dubbelklikken op `index.html` werkt niet, omdat de data via `fetch` wordt geladen.

## Data opnieuw opbouwen
```
pip install pandas openpyxl numpy cryptography
python3 scripts/build_data.py "pad/naar/Test Dashboard Leefbaarheid.xlsx"
python3 scripts/build_clusters.py "pad/naar/map/met/MJOB-excels"
DASHBOARD_USER=... DASHBOARD_PASSWORD=... python3 scripts/encrypt_data.py
```
`build_clusters.py` voegt de ALG-clusters uit de meerjarenonderhoudsbegroting (MJOB 2028) toe: werkzaamheden 2027 t/m 2036, jaarbedragen 2027 t/m 2046 en een kaartlocatie per cluster (uit `data/open/alg_locaties.json`, PDOK Locatieserver). De MJOB-Excels zelf horen niet in de repository.

## ALG-clusters op de kaart
Elke stip is een cluster (ALG). De vulling is de complexstatus (groen/oranje/rood), navy is BOG of zorg zonder eigen status. Klik een stip of een rij in de complexentabel voor clustergegevens, een verzonnen vooraanzicht (illustratie, geen foto) en de werkzaamheden uit de MJOB, te filteren op jaar, bouwdeel en zoekwoord. Ligging: 52 clusters op adres, 86 op straat, 21 benaderd binnen de buurt; 15 BOG/zorg-clusters zonder bruikbaar adres staan alleen in de tabel.
Dit leest de open data uit `data/open/` en schrijft `data/dashboard-data.json`. De fictieve data gebruikt een vaste seed, dus de uitkomst is reproduceerbaar.

## Bestanden
- `index.html` — het dashboard (Leaflet-kaart, geen build nodig)
- `data/dashboard-data.enc.json` — versleutelde, geaggregeerde data voor het dashboard
- `scripts/encrypt_data.py` — versleutelt de data met de inloggegevens
- `data/open/` — opgehaalde open data (grenzen, CBS, politie, Leefbaarometer, woonbeleving op wijkniveau)
- `scripts/build_data.py` — bouwt de data
- `scripts/build_clusters.py` — voegt ALG-clusters en MJOB-werkzaamheden toe
- `BRONNEN.md` — overzicht van open databronnen

## Aannames
- CBS-buurtcode `BU06371119` (Zoetermeer) bestaat niet meer; gekoppeld aan Oosterheem-Zuid-West (`BU06370600`).
- Woonbeleving 2025 is per onderzoekswijk aan CBS-buurten gekoppeld; Den Haag, Zoetermeer en Lansingerland hebben fictieve scores.
- Achterstand: alleen huidige huurders (conditiecodes H1–H4, H6, H7), gekoppeld op adres en daarna per complex opgeteld.
