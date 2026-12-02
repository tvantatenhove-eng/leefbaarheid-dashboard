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
| Veerkrachtkaarten | Aedes datacentrum | Alleen met ledenaccount; geen open API | Fictief |
| 112-meldingen | P2000 | Geen officiële open bron per buurt; feeds van derden zijn onofficieel | Fictief, advies: politie-incidenten via gemeente of 47018NED |
| Straatvuil / meldingen openbare ruimte | Gemeenten (MOR, vaak via Fixi) | Per gemeente verschillend; Den Haag publiceert deels open data | Fictief |
| Verkiezingsuitslagen | Kiesraad, uitslag per stembureau | Open data (EML/CSV) op data.overheid.nl; koppelen aan buurt via stembureaulocatie | Fictief (alleen opkomst) |

## Nog meer mogelijk (niet verwerkt)
- **CBS Nabijheidsstatistiek** (afstand tot huisarts, supermarkt, school): zit al in dezelfde WFS.
- **Gezondheidsmonitor GGD/RIVM** (eenzaamheid, ervaren gezondheid) per buurt via `statline.rivm.nl`.
- **Jeugdzorg en Wmo-cliënten per buurt** (CBS, deels geheim bij kleine buurten).
- **Energiearmoede** per buurt (TNO/CBS).
- **BAG** (bouwjaar en oppervlak per pand) via PDOK, om bouwjaren te controleren.
- **Klimaateffectatlas** (hittestress, wateroverlast) voor planmatig onderhoud.
