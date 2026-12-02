# Open databronnen voor de leefbaarheidsmonitor

Onderzocht op 2 december 2026. "Verwerkt" betekent dat de cijfers echt in het dashboard staan.

| Onderwerp | Bron | Toegang | In dashboard |
|---|---|---|---|
| Buurt- en wijkgrenzen | CBS Wijk- en buurtkaart 2024 | PDOK WFS `service.pdok.nl/cbs/wijkenbuurten/2024/wfs/v1_0`, vrij, geen sleutel | Verwerkt |
| Kerncijfers per buurt (inwoners, leeftijd, huishoudens, herkomst, WOZ, corporatiebezit, uitkeringen) | CBS Kerncijfers wijken en buurten 2024 | Zelfde WFS, of StatLine OData (`opendata.cbs.nl`) | Verwerkt |
| Inkomen, huishoudens rond sociaal minimum | CBS Kerncijfers editie 2023 (2024 nog niet gevuld) | PDOK WFS 2023 | Verwerkt |
| Misdrijven per buurt (totaal, woninginbraak, geweld, vernieling, overlast) | Politie via CBS-tabel 47018NED | OData `dataderden.cbs.nl/ODataApi/odata/47018NED`, vrij | Verwerkt (2024 en 2025) |
| Leefbaarometer (totaal en 5 dimensies) | Ministerie BZK, Leefbaarometer 3.0 | CSV-download `leefbaarometer.nl/page/Opendata`, CC0 | Verwerkt (2024, plus 2020 ter vergelijking) |
| Woonbeleving | Eigen woonbelevingsonderzoek 2025 | Intern | Verwerkt voor wijken Leidschendam-Voorburg, elders fictief |
| Soorten misdrijven per buurt (mishandeling, bedreiging, straatroof, inbraak, fietsdiefstal, drugs, openbare orde, vuurwerk, discriminatie) | Politie via 47018NED | Zelfde OData | Verwerkt (2024 en 2025) |
| Huiselijk geweld | Veilig Thuis via CBS 84847NED | OData `opendata.cbs.nl`, per gemeente; per buurt niet openbaar | Verwerkt (gemeente, 2024 en 2025) |
| Tevredenheid woonomgeving en woning, slaapverstoring, geluidhinder, hitte, groen, bewegen | RIVM Atlas Leefomgeving, buurtschattingen 2024 | WFS `data.rivm.nl/geo/alo/wfs`, laag `rivm_20251201_tevreden_woonomg_bu_2024` | Verwerkt |
| Luchtkwaliteit (NO2, PM2,5, roet) en geluid (Lden) | RIVM GCN-kaarten 2024, geluidkaart 2022 | WMS `data.rivm.nl/geo/alo/wms`, gemiddelde van 16 tot 25 punten per buurt | Verwerkt |
| Sociaal-economische status | CBS SES-WOA 86092NED | OData, per buurt | Verwerkt (2023) |
| Wmo, jeugdzorg, energieverbruik, afstand huisarts en supermarkt | CBS kerncijfers 2023 (85618NED) | OData | Verwerkt |
| Gezondheid (ervaren gezondheid, psychische klachten, mantelzorg, roken, overgewicht) | GGD/RIVM/CBS Gezondheidsmonitor 2024 (86137NED) | OData, per gemeente | Verwerkt (gemeente) |
| Veerkrachtkaarten | Aedes datacentrum | Alleen met ledenaccount; geen open API | Fictief |
| 112-meldingen | P2000 | Geen officiële open bron per buurt; feeds van derden zijn onofficieel | Fictief, advies: politie-incidenten via gemeente of 47018NED |
| Straatvuil / meldingen openbare ruimte | Gemeenten (MOR, vaak via Fixi) | Per gemeente verschillend; Den Haag publiceert deels open data | Fictief |
| Verkiezingsuitslagen | Kiesraad, uitslag per stembureau | Open data (EML/CSV) op data.overheid.nl; koppelen aan buurt via stembureaulocatie | Fictief (alleen opkomst) |

## Nog meer mogelijk (niet verwerkt)
- **Gezondheidsmonitor per buurt** (eenzaamheid): alleen als download via `statline.rivm.nl`, nog niet gekoppeld.
- **Stikstofdepositie** (RIVM/AERIUS): raster van 1 km, voor natuur; zegt weinig over stadsbuurten.
- **CO2-uitstoot**: alleen per gemeente (Klimaatmonitor, Emissieregistratie).
- **Energiearmoede** per buurt (TNO/CBS).
- **BAG** (bouwjaar en oppervlak per pand) via PDOK, om bouwjaren te controleren.
- **Klimaateffectatlas** (hittestress, wateroverlast) voor planmatig onderhoud.

## Extra onderzoek: milieu, gezondheid en omgeving (2 december 2026)

✔ = endpoint getest en bereikbaar; ○ = bekend, niet getest.

| Onderwerp | Wat | Niveau | Bron / toegang | Bruikbaar voor |
|---|---|---|---|---|
| Tevredenheid woonomgeving en woning | % tevreden met woonomgeving / woning (2024) | buurt | ✔ RIVM Atlas Leefomgeving WFS `data.rivm.nl/geo/alo/wfs`, lagen `rivm_20251201_tevreden_woonomg_bu_2024`, `..._tevreden_woning_bu_2024` | Objectieve aanvulling op het woonbelevingsonderzoek |
| Slaapverstoring door buren | % ernstig slaapverstoord door geluid van buren (2024) | buurt | ✔ zelfde WFS, `rivm_20251201_slaapverst_bu_buren_2024` (ook weg, trein, vliegtuig) | Burenoverlast, direct relevant |
| Geluidhinder | % ernstig gehinderd door buren / verkeer (2016, 2020) | buurt | ✔ zelfde WFS, `rivm_20230201_geluidhinder_bu_*` | Trend in overlast |
| Hitte | % zonder verkoeling binnen/buiten bij hitte (2024) | buurt | ✔ zelfde WFS, `rivm_20251201_geen_verkoeling_*_bu_2024` | Kwetsbare bewoners, planmatig onderhoud (zonwering, isolatie) |
| Tevredenheid groen | % tevreden met groen in de buurt (2024) | buurt | ✔ zelfde WFS, `rivm_20251201_tevreden_groen_bu_2024` | Schoon-Heel-Veilig, inrichting |
| Groen en bomen | Groenkaart, boomhoogte (2022) | raster 10 m | ✔ RIVM ALO WMS `rivm_20240101_groenkaart_2022`, `..._boomhoogte_2022` | % groen per buurt (zonale statistiek) |
| Luchtkwaliteit | NO2, fijnstof (PM10, PM2,5), roet (EC) jaargemiddeld | raster 25 m | ✔ RIVM ALO / GCN-kaarten (`rivm_nsl_*`, `rivm_jaargemiddeld_*_actueel`) | Gezondheidsrisico per complex |
| Luchtkwaliteit actueel | Metingen per uur per meetstation | station | ✔ Luchtmeetnet open API `api.luchtmeetnet.nl/open_api` | Live-indicator, weinig stations per gemeente |
| Stikstof (depositie) | Totale stikstofdepositie | raster 1 km / hexagonen | ○ RIVM GDN-kaarten, AERIUS Monitor | Vooral natuur; voor woonwijken weinig onderscheidend |
| CO2 en energie | Gas- en stroomverbruik, zonnepanelen, aardgasvrije woningen | buurt | ✔ al in CBS-kerncijfers (PDOK WFS) | Energietransitie, verduurzaming |
| CO2-uitstoot | Uitstoot per sector | gemeente (deels wijk) | ○ Klimaatmonitor `klimaatmonitor.databank.nl`, Emissieregistratie | Context op gemeenteniveau |
| Energiearmoede | % huishoudens met energiearmoede | buurt | ○ TNO/CBS energiearmoede-dashboard (open data) | Zeer relevant voor corporatie |
| Gezondheid | Eenzaamheid, ervaren gezondheid, psychische klachten, overgewicht | buurt (modelschatting) | ○ RIVM/GGD Gezondheid in beeld (`statline.rivm.nl`) | Kwetsbaarheid, plaatsingen |
| Beweegrichtlijn | % volwassenen dat voldoet aan beweegrichtlijn (2024) | buurt | ✔ RIVM ALO `rivm_20251201_beweegrichtlijn_bu_2024` | Gezondheid |
| Klimaatrisico | Hittestress, wateroverlast, overstroming, paalrot | raster/buurt | ○ Klimaateffectatlas (WMS) | Planmatig onderhoud |
| Lichtvervuiling | Lichtemissie | raster | ✔ RIVM ALO `rivm_lichtemissie_actueel` | Beperkt |
| Funderingsrisico | Kans op funderingsproblemen | buurt/pand | ○ KCAF / Klimaateffectatlas | Onderhoud, bouwjaar vóór 1970 |
| Sport en spelen | Sportverenigingen / beweegaanbod | buurt | ✔ RIVM ALO `mulier_20250502_kbo_buurt` | Voorzieningen |
| 112 / P2000 | Meldingen hulpdiensten | adres | Geen open API meer (livep2000-feed uit sinds 2021) | Alleen via eigen ontvanger of afspraak |
