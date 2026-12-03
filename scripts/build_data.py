"""
Bouwt data/dashboard-data.json voor het testdashboard leefbaarheid.

Invoer (NIET in de repository zetten, bevat persoonsgegevens):
  - Test Dashboard Leefbaarheid.xlsx  (eenheden met ALG-cluster en CBS-buurtcode, klanten met vervallen saldo)
Open data (vooraf opgehaald in raw/):
  - geo.json          buurtgrenzen + CBS kerncijfers (PDOK / CBS Wijken en buurten 2024, inkomen uit 2023)
  - crime.json        politie geregistreerde misdrijven per buurt (CBS 47018NED, 2024 en 2025)
  - lbm.json          Leefbaarometer 3.0 meting 2024 (en 2020) per buurt
  - woonbeleving.json WoonInvest woonbelevingsonderzoek 2025, wijkniveau (Leidschendam-Voorburg)
  - rivm.json         RIVM Atlas Leefomgeving 2024 per buurt (woonomgeving, slaapverstoring, hitte, groen, geluidhinder)
  - crime2.json       politie 47018NED uitgesplitst naar soort misdrijf, 2024 en 2025
  - ses.json          CBS 86092NED SES-WOA per buurt 2023
  - cbs2023.json      CBS 85618NED kerncijfers 2023 (Wmo, jeugdzorg, energie, voorzieningen)
  - lucht.json        RIVM GCN NO2/PM2.5 2024, roet, geluid Lden 2022 (gemiddelde punten per buurt)
  - veiligthuis.json  CBS 84847NED huiselijk geweld, Veilig Thuis per gemeente
  - gezondheid_gm.json CBS 86137NED Gezondheidsmonitor 2024 per gemeente

Uitvoer bevat alleen aggregaten per ALG (complex), buurt en wijk: geen namen, adressen of huisnummers.
Alle interne indicatoren behalve aantallen, bouwjaar, energielabel en huurachterstand zijn FICTIEF (seed 2026).
"""
import json, re, sys, math, random
from pathlib import Path
import pandas as pd
import numpy as np

XLSX = Path(sys.argv[1])
RAW = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent.parent / 'data' / 'open'
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).parent.parent / 'data' / 'dashboard-data.json'
rng = np.random.default_rng(2026)
random.seed(2026)

# ---------- 1. interne bron: eenheden en achterstanden (echt, geaggregeerd) ----------
b = pd.read_excel(XLSX, sheet_name='Buurtcodes')
e = pd.read_excel(XLSX, sheet_name=0)
k = pd.read_excel(XLSX, sheet_name='Klanten')
e = e.rename(columns={'Verhuurbare eenheid Nr.': 'Nr.', 'Verhuurbare eenheid type': 'type',
                      'Verhuurbare eenheid Bouwjaar': 'bouwjaar', 'Verhuurbare eenheid VERA-energielabel': 'label'})
u = b.merge(e[['Nr.', 'type', 'bouwjaar', 'label']], on='Nr.', how='left')
WON = ('APP-LIFT', 'APPARTEM', 'EENGEZINS', 'SENIORENW', 'KAMER')
u = u[u['type'].fillna('').str.startswith(WON) & u['Status'].isin(['Verhuurd', 'Leegstand'])].copy()
u = u.dropna(subset=['CBS-buurtcode'])
u['bu'] = 'BU' + u['CBS-buurtcode'].astype(int).astype(str).str.zfill(8)
u['bu'] = u['bu'].replace({'BU06371119': 'BU06370600'})  # oude Zoetermeerse code -> Oosterheem-Zuid-West (2024)
u['soort'] = u['type'].str.split(' ').str[0].map({'APP-LIFT': 'Appartement met lift', 'APPARTEM': 'Appartement zonder lift',
                                                   'EENGEZINS': 'Eengezinswoning', 'SENIORENW': 'Seniorenwoning', 'KAMER': 'Kamer'})

norm = lambda s: re.sub(r'[^A-Z0-9]', '', str(s).upper())
def key(r):
    f = lambda v, i=False: '' if pd.isna(v) else (str(int(v)) if i else str(v))
    return norm(str(r['Straatnaam']) + f(r['Huisnr.'], True) + f(r['Huisletter']) + f(r['Huisnummertoevoeging'])) + norm(r['Postcode'])
u['key'] = u.apply(key, axis=1)
k = k[k['Aanmaningsconditiecode'].isin(['H1_NIEUW', 'H2_HUURDER', 'H3_BETAAL', 'H4_HERHAAL', 'H6_BETREG', 'H7_DEURW'])].copy()
k['key'] = k['Adres'].map(norm) + k['Postcode'].map(norm)
k['vs'] = k['Vervallen saldo'].clip(lower=0)
k['achter'] = k['vs'] > 0
k['regeling'] = k['Aanmaningsconditiecode'].eq('H6_BETREG') | k['Betalingsregeling']
k['deurw'] = k['Aanmaningsconditiecode'].eq('H7_DEURW') | k['Deurwaarderdossier']
kk = k.groupby('key').agg(vs=('vs', 'sum'), achter=('achter', 'max'), regeling=('regeling', 'max'), deurw=('deurw', 'max')).reset_index()
u = u.merge(kk, on='key', how='left')
for c in ['vs']: u[c] = u[c].fillna(0)
for c in ['achter', 'regeling', 'deurw']: u[c] = u[c].fillna(False).astype(bool)
u['verhuurd'] = u['Status'].eq('Verhuurd')

# dominante buurt per ALG
alg_bu = u.groupby(['Cluster Code', 'bu']).size().reset_index(name='n').sort_values('n').drop_duplicates('Cluster Code', keep='last')
u = u.merge(alg_bu[['Cluster Code', 'bu']].rename(columns={'bu': 'alg_bu'}), on='Cluster Code')
lab_order = {'AP4': 0, 'AP3': 1, 'APP': 2, 'AP': 3, 'A': 4, 'B': 5, 'C': 6, 'D': 7, 'E': 8, 'F': 9, 'G': 10}

# ---------- 2. open data ----------
geo = json.load(open(RAW / 'geo.json'))
crime = json.load(open(RAW / 'crime.json'))
lbm = json.load(open(RAW / 'lbm.json'))
wb = json.load(open(RAW / 'woonbeleving.json'))
KEYS = geo['keys']
cbs = {}
for code, naam, wk, gm, vals, g in geo['bu']:
    cbs[code] = {kk_: (None if (v is None or v <= -99990) else v) for kk_, v in zip(KEYS, vals)}

# woonbeleving: CBS buurt -> wijk uit onderzoek (alleen L-V)
WB_MAP = {
 'Amstelwijk/De Heuvel/Duivenvoorde': ['BU19160600', 'BU19160601', 'BU19160602', 'BU19160101'],
 'Damcentrum/Klein Plaspoelpolder': ['BU19160500', 'BU19160501'],
 '‘t Lien/De Rietvink': ['BU19160300', 'BU19160301', 'BU19160302'],
 'Prinsenhof': ['BU19160200', 'BU19160201'],
 'Raadshuiskwartier/Verzetsheldenwijk': ['BU19160700', 'BU19160701', 'BU19160702', 'BU19160703', 'BU19160704'],
 'Leidschendam-Zuid': ['BU19160502', 'BU19160503', 'BU19160504'],
 'Bovenveen': ['BU19161000', 'BU19161001', 'BU19161002'],
 'Essesteijn': ['BU19160800', 'BU19160801', 'BU19160802', 'BU19160803', 'BU19160804'],
 'Voorburg-Midden': ['BU19160900', 'BU19160901', 'BU19160902'],
 'Voorburg-Noord': ['BU19161100', 'BU19161101'],
 'Voorburg-Oud': ['BU19161300', 'BU19161301'],
 'Voorburg-West': ['BU19161200', 'BU19161201', 'BU19161202'],
 'Stompwijk': ['BU19160400', 'BU19160401'],
}
wb_bu = {}
for wname, codes in WB_MAP.items():
    d = wb[wname]; it = d['items']
    tot = d['totaal'] or round(sum(it.values()) / len(it), 1)
    for c in codes:
        wb_bu[c] = {'wijk': wname.replace('‘', "'"), 'totaal': tot, 'veilig_avond': it.get('Gevoel van veiligheid ‘s avonds en ‘s nachts'),
                    'netheid': it.get('Netheid') or it.get('Netheid (zwerfvuil)'), 'thuis': it.get('Thuis voelen'),
                    'overlast': it.get('Geluidsoverlast'), 'rapportcijfer': it.get('Rapportcijfer buurt'), 'fictief': False}

# ---------- 3. per buurt: externe indicatoren + "stress" om fictieve data samenhangend te maken ----------
buurten = {}
for code, naam, wk, gm, vals, g in geo['bu']:
    c = cbs[code]; inw = c['aantalInwoners'] or 0
    cr = crime.get(code)
    L = lbm['d'].get(code, {})
    l24 = L.get('2024'); l20 = L.get('2020')
    m25 = (cr[1] / inw * 1000) if (cr and inw >= 500) else None
    m24 = (cr[0] / inw * 1000) if (cr and inw >= 500) else None
    gv = ((cr[3] + cr[4]) / inw * 1000) if (cr and inw >= 500) else None
    bijst = (c['aantalPersonenMetEenAlgBijstandsuitkeringTot'] / inw * 1000) if (inw >= 200 and c['aantalPersonenMetEenAlgBijstandsuitkeringTot'] is not None) else None
    afw = l24[1] if l24 else None
    stress = 0.0
    if afw is not None: stress += -afw * 4
    if m25 is not None: stress += (min(m25, 120) - 45) / 45
    if c['percentageHuishoudensOnderOfRondSociaalMinimum'] is not None: stress += (c['percentageHuishoudensOnderOfRondSociaalMinimum'] - 6) / 8
    stress = float(np.clip(stress / 2 + rng.normal(0, .25), -1.4, 1.8))
    buurten[code] = dict(code=code, naam=naam, wijk=wk, gemeente=gm, stress=stress, cbs=c,
        ext=dict(misdrijven_pk=None if m25 is None else round(m25, 1), misdrijven_pk_2024=None if m24 is None else round(m24, 1),
                 geweld_vernieling_pk=None if gv is None else round(gv, 1),
                 misdrijven=None if not cr else dict(tot2024=cr[0], tot2025=cr[1], woninginbraak=cr[2], geweld=cr[3], vernieling=cr[4], overlast_openbare_orde=cr[5]),
                 lbm=None if not l24 else dict(score=l24[0], afw=l24[1], fys=l24[2], onv=l24[3], soc=l24[4], vrz=l24[5], won=l24[6], afw2020=l20[1] if l20 else None),
                 bijstand_pk=None if bijst is None else round(bijst, 1),
                 sociaal_minimum=c['percentageHuishoudensOnderOfRondSociaalMinimum']))

# fictieve externe bronnen (duidelijk gelabeld)
for code, B in buurten.items():
    s = B['stress']; inw = B['cbs']['aantalInwoners'] or 0
    B['ext']['p112_pk'] = round(max(4, 22 + 12 * s + rng.normal(0, 3)), 1) if inw >= 200 else None
    B['ext']['straatvuil_pk'] = round(max(2, 18 + 10 * s + rng.normal(0, 4)), 1) if inw >= 200 else None
    B['ext']['veerkracht'] = int(np.clip(round(3 - 1.1 * s + rng.normal(0, .5)), 1, 5)) if inw >= 200 else None  # 1 zeer kwetsbaar .. 5 veerkrachtig
    B['ext']['opkomst'] = round(float(np.clip(78 - 9 * s + rng.normal(0, 3), 45, 92)), 1) if inw >= 200 else None
    if code in wb_bu:
        B['wb'] = wb_bu[code]
    elif inw >= 200:
        t = round(float(np.clip(6.95 - .35 * s + rng.normal(0, .15), 5.6, 7.9)), 1)
        B['wb'] = {'wijk': None, 'totaal': t, 'veilig_avond': round(t - .3 + rng.normal(0, .2), 1), 'netheid': round(t - .7 + rng.normal(0, .3), 1),
                   'thuis': round(t + .4 + rng.normal(0, .2), 1), 'overlast': round(t - .3 + rng.normal(0, .3), 1), 'rapportcijfer': round(t + .2, 1), 'fictief': True}
    else:
        B['wb'] = None

# ---------- 3b. extra open data (RIVM, politie detail, SES, CBS 2023, Veilig Thuis, GGD) ----------
def opt(name):
    f = RAW / name
    return json.load(open(f)) if f.exists() else None
rivm = opt('rivm.json'); cr2 = opt('crime2.json'); ses = opt('ses.json'); c23 = opt('cbs2023.json')
lucht = opt('lucht.json'); vt = opt('veiligthuis.json'); gez = opt('gezondheid_gm.json')
GMCODE = {"'s-Gravenhage": 'GM0518', 'Zoetermeer': 'GM0637', 'Lansingerland': 'GM1621', 'Leidschendam-Voorburg': 'GM1916'}
for code, B in buurten.items():
    inw = B['cbs']['aantalInwoners'] or 0
    e = B['ext']
    if rivm and code in rivm['d']:
        r = dict(zip(rivm['keys'], rivm['d'][code]))
        r = {k: (None if v is None or v < 0 else v) for k, v in r.items()}
        e['rivm'] = r
    if cr2 and code in cr2['d']:
        c = dict(zip(cr2['cats'], cr2['d'][code]['2025']))
        c24 = dict(zip(cr2['cats'], cr2['d'][code]['2024']))
        z = lambda d, ks: sum((d.get(k) or 0) for k in ks)
        e['politie'] = {k: v for k, v in c.items()}
        if inw >= 500:
            e['geweld_persoon_pk'] = round(z(c, ['1.4.3', '1.4.4', '1.4.5', '1.4.6']) / inw * 1000, 1)
            e['inbraak_pk'] = round(z(c, ['1.1.1']) / inw * 1000, 1)
            e['drugs_orde_pk'] = round(z(c, ['3.1.1', '2.1.1', '3.6.4', '2.7.3']) / inw * 1000, 1)
            e['fiets_pk'] = round(z(c, ['1.2.3']) / inw * 1000, 1)
            e['geweld_persoon_pk_2024'] = round(z(c24, ['1.4.3', '1.4.4', '1.4.5', '1.4.6']) / inw * 1000, 1)
    if ses and code in ses['d'] and ses['d'][code][0] is not None:
        e['ses'] = dict(zip(ses['keys'], ses['d'][code]))
    if c23 and code in c23['d']:
        e['cbs2023'] = dict(zip(c23['keys'], c23['d'][code]))
    if lucht and code in lucht['d']:
        e['lucht'] = lucht['d'][code]
    gm = GMCODE.get(B['gemeente'])
    if vt and gm in vt['d']:
        e['veilig_thuis'] = vt['d'][gm]['2025']['meldingen']

# ---------- 4. per ALG: echte aggregaten + fictieve interne indicatoren ----------
SCHOUW = {
 'Schoon': {'G': ['Entree en trappenhuis netjes, geen bijzonderheden.', 'Containerplaats opgeruimd, groen goed bijgehouden.'],
            'O': ['Zwerfvuil rond de containers; bewoners aangesproken.', 'Trappenhuis matig schoon, schoonmaakfrequentie bespreken met leverancier.', 'Losse fietsen en rommel in de bergingsgang.'],
            'R': ['Grofvuil bij de entree en containers vol; melding gemeente gedaan.', 'Ernstige vervuiling galerij en trappenhuis, extra schoonmaakronde ingepland.', 'Ongedierte gesignaleerd bij afvalberging, plaagdierbestrijding ingeschakeld.']},
 'Heel': {'G': ['Geen gebreken aan algemene ruimten.', 'Hekwerk en bestrating in orde.'],
          'O': ['Deurdranger entree defect, reparatieverzoek uitgezet.', 'Graffiti op bergingsdeuren, verwijderen ingepland.', 'Enkele tegels los op het pad naar de entree.'],
          'R': ['Lift regelmatig storing, bewoners klagen.', 'Vernielde brievenbussen en entreedeur; herstel en extra controle nodig.', 'Lekkage in het trappenhuis, vochtschade zichtbaar.']},
 'Veilig': {'G': ['Verlichting werkt, entree sluit goed.', 'Geen signalen van overlast of hangplekken.'],
            'O': ['Twee lampen galerij defect, vervanging aangevraagd.', 'Signalen van rondhangende jongeren in de avond.', 'Toegangsdeur blijft soms open staan.'],
            'R': ['Hangplek bij de fietsenberging met drugsoverlast; afstemming met politie en gemeente.', 'Entree slecht verlicht en deur sluit niet; onveilig gevoel bij bewoners.', 'Meerdere meldingen van inbraak in bergingen.']},
}
ONDERHOUD = ['Schilderwerk buiten', 'Dakvervanging', 'Kozijnvervanging (HR++)', 'Liftrenovatie', 'Gevelisolatie', 'Voegwerk en gevelherstel',
             'Vervangen cv-ketels', 'Renovatie entree en trappenhuis', 'Badkamer- en keukenvervanging', 'Installatie zonnepanelen']

algs = []
for alg, g in u.groupby('Cluster Code'):
    code = g['alg_bu'].iloc[0]
    if code not in buurten: continue
    B = buurten[code]; s = B['stress']
    n = len(g); verh = int(g['verhuurd'].sum())
    bj = int(g['bouwjaar'].replace(0, np.nan).median()) if g['bouwjaar'].replace(0, np.nan).notna().any() else None
    labels = g['label'].dropna()
    lab = labels.mode().iloc[0] if len(labels) else None
    soort = g['soort'].mode().iloc[0]
    n_ach = int(g['achter'].sum()); vs = float(g['vs'].sum())
    pct_ach = round(n_ach / verh * 100, 1) if verh else None
    a_s = s + rng.normal(0, .45) + (0.25 if (bj and bj < 1975) else 0) + (0.15 if soort == 'Appartement zonder lift' else 0)
    mut = round(float(np.clip(7.5 + 2.6 * a_s + rng.normal(0, 1.4) + (4 if soort == 'Kamer' else 0), 1.5, 25)), 1)
    opz = round(float(np.clip(mut * rng.uniform(.75, .95), 1, 24)), 1)
    mutaties2j = int(round(n * mut / 100 * 2))
    kw_pct = float(np.clip(18 + 12 * a_s + rng.normal(0, 7), 0, 70)) / 100
    kw = int(round(mutaties2j * kw_pct))
    kw_zorg = int(round(kw * rng.uniform(.3, .55))); kw_sh = int(round(kw * rng.uniform(.2, .45))); kw_uit = max(0, kw - kw_zorg - kw_sh)
    overlast = int(rng.poisson(max(.2, n * (0.045 + 0.03 * a_s))))
    fraude_m = int(rng.poisson(max(.05, n * (0.012 + 0.008 * a_s))))
    fraude_d = int(min(fraude_m, rng.binomial(fraude_m, .45)))
    leeftijd = round(float(np.clip((62 if soort == 'Seniorenwoning' else 24 if soort == 'Kamer' else 47) + rng.normal(0, 5) - 3 * a_s, 20, 85)), 0)
    schouw = {}
    for dim in ['Schoon', 'Heel', 'Veilig']:
        z = a_s + rng.normal(0, .7) + (.3 if dim == 'Schoon' else 0)
        col = 'R' if z > 1.0 else 'O' if z > .1 else 'G'
        schouw[dim] = {'kleur': col, 'opmerking': random.choice(SCHOUW[dim][col])}
    schouw_datum = f"2026-{rng.integers(7, 12):02d}-{rng.integers(1, 28):02d}"
    oh = []
    for _ in range(int(rng.integers(0, 3)) + (1 if (bj and bj < 1980) else 0)):
        oh.append({'jaar': int(rng.integers(2027, 2032)), 'soort': random.choice(ONDERHOUD), 'raming': int(round(n * rng.uniform(1.5, 12) , 0)) * 1000})
    oh.sort(key=lambda x: x['jaar'])
    algs.append(dict(alg=alg, buurt=code, n=n, soort=soort, bouwjaar=bj, label=lab,
        achterstand=dict(n=n_ach, pct=pct_ach, bedrag=None if n_ach < 3 else round(vs, -2), regeling=int(g['regeling'].sum()), deurwaarder=int(g['deurw'].sum()) if n >= 10 else None),
        mutatie=mut, opzegging=opz, mutaties2j=mutaties2j,
        kwetsbaar=dict(totaal=kw, zorg=kw_zorg, statushouders=kw_sh, uitstroom=kw_uit, pct=round(kw / mutaties2j * 100, 0) if mutaties2j else 0),
        overlast=overlast, fraude_meldingen=fraude_m, fraude_dossiers=fraude_d, leeftijd=int(leeftijd),
        schouw=schouw, schouw_datum=schouw_datum, onderhoud=oh))

# ---------- 5. trendreeksen (fictief, behalve gemarkeerde echte punten) ----------
# Aparte random-generator zodat de bestaande fictieve waarden niet veranderen.
trng = np.random.default_rng(7)
PERIODS = {
    'Q': ['2024-K4', '2025-K1', '2025-K2', '2025-K3', '2025-K4', '2026-K1', '2026-K2', '2026-K3'],
    'Y': ['2020', '2021', '2022', '2023', '2024', '2025'],
    'C': ['2019', '2020', '2021', '2022', '2023', '2024'],
    'G': ['2016', '2020', '2022', '2024'],
    'L': ['2020', '2022', '2024'],
    'W': ['2021', '2023', '2025'],
}
def walk(cur, n, scale, drift, lo=0.0, hi=None, nd=1):
    """Reeks die eindigt op de huidige waarde; terug in de tijd met trend (drift per stap) en ruis."""
    if cur is None: return None
    v = float(cur); out_ = [v]
    for _ in range(n - 1):
        v = v - drift * scale + trng.normal(0, scale * 0.35)
        if lo is not None: v = max(lo, v)
        if hi is not None: v = min(hi, v)
        out_.append(v)
    return [round(x, nd) for x in reversed(out_)]
def tr(p, vals, real=None):
    if vals is None: return None
    r = real or [0] * len(vals)
    return {'p': p, 'v': vals, 'r': r}

for a in algs:
    B = buurten[a['buurt']]; s = B['stress']
    d0 = trng.normal(0.3 * s, 0.3)  # positieve drift = stijgend risico
    n = len(PERIODS['Q'])
    ov = a['overlast'] / a['n'] * 100
    a['trend'] = {
        'achterstand': tr('Q', walk(a['achterstand']['pct'] or 0, n, max(1.5, (a['achterstand']['pct'] or 0) * .18), d0, 0, 100)),
        'mutatie': tr('Q', walk(a['mutatie'], n, max(.8, a['mutatie'] * .12), d0 * .6, .5, 40)),
        'overlast': tr('Q', walk(ov, n, max(.8, ov * .2), d0, 0, None)),
        'fraude': tr('Q', walk(a['fraude_meldingen'] / a['n'] * 100, n, .4, d0 * .5, 0, None, 2)),
        'kwetsbaar': tr('Q', walk(a['kwetsbaar']['pct'], n, 4, d0, 0, 100, 0)),
        'schouw': tr('Q', walk((({'G': 0, 'O': 50, 'R': 100}[a['schouw']['Schoon']['kleur']] + {'G': 0, 'O': 50, 'R': 100}[a['schouw']['Heel']['kleur']] + {'G': 0, 'O': 50, 'R': 100}[a['schouw']['Veilig']['kleur']]) / 3), n, 12, d0, 0, 100, 0)),
    }

# ontruimingen en ontruimingsvonnissen per jaar (fictief), eigen generator zodat de rest niet verandert
erng = np.random.default_rng(31)
JAREN = PERIODS['Y']
for a in algs:
    s = buurten[a['buurt']]['stress']; pct = a['achterstand']['pct'] or 0
    rate = max(.05, .2 + .03 * pct + .12 * s)            # vonnissen per 100 woningen per jaar
    drift = erng.normal(.03 * s, .05)
    von, ont = [], []
    for j, jr in enumerate(JAREN):
        f = max(.2, 1 + drift * (j - len(JAREN) + 1)) * {'2020': .55, '2021': .7}.get(jr, 1)  # coronajaren: minder
        v = int(erng.poisson(a['n'] * rate / 100 * f))
        o = int(erng.binomial(v, float(np.clip(.3 + .05 * s, .15, .5)))) if v else 0
        von.append(v); ont.append(o)
    a['vonnissen'] = von; a['ontruimingen'] = ont
    a['trend']['vonnis'] = tr('Y', [round(x / a['n'] * 100, 3) for x in von])
    a['trend']['ontruim'] = tr('Y', [round(x / a['n'] * 100, 3) for x in ont])

for code, B in buurten.items():
    e = B['ext']; s = B['stress']; inw = B['cbs']['aantalInwoners'] or 0
    d0 = trng.normal(0.3 * s, 0.3)
    T = {}
    def yr(cur, scale, drift, p='Y', lo=0, hi=None, nd=1, real_last=True):
        if cur is None: return None
        n = len(PERIODS[p]); v = walk(cur, n, scale, drift, lo, hi, nd)
        return tr(p, v, [0] * (n - 1) + [1 if real_last else 0])
    # politie: 2024 en 2025 echt
    if e.get('misdrijven_pk') is not None:
        t = {'p': 'Y'}
        t['v'] = walk(e['misdrijven_pk_2024'], 5, max(2, e['misdrijven_pk_2024'] * .06), d0) + [e['misdrijven_pk']]
        t['r'] = [0, 0, 0, 0, 1, 1]; T['misdrijven'] = t
    if e.get('geweld_persoon_pk') is not None:
        v = walk(e['geweld_persoon_pk_2024'], 5, max(.4, e['geweld_persoon_pk_2024'] * .1), d0) + [e['geweld_persoon_pk']]
        T['geweldp'] = tr('Y', v, [0, 0, 0, 0, 1, 1])
    for k, key, sc in [('geweld', 'geweld_vernieling_pk', .1), ('inbraak', 'inbraak_pk', .15), ('drugs', 'drugs_orde_pk', .15),
                       ('p112', 'p112_pk', .07), ('straatvuil', 'straatvuil_pk', .08)]:
        if e.get(key) is not None:
            T[k] = yr(e[key], max(.2, e[key] * sc), d0, 'Y', real_last=k not in ('p112', 'straatvuil'))
    if e.get('veilig_thuis') is not None:
        gm = GMCODE.get(B['gemeente']); vv = vt['d'][gm]
        v = walk(vv['2024']['meldingen'], 6, 40, d0 * .5, 0, None, 0) + [vv['2025']['meldingen']]
        T['hg'] = {'p': 'H', 'v': v, 'r': [0, 0, 0, 0, 0, 1, 1]}
    if e.get('lbm'):
        T['lbm'] = tr('L', [e['lbm']['afw2020'], round((e['lbm']['afw2020'] + e['lbm']['afw']) / 2 + trng.normal(0, .01), 3), e['lbm']['afw']], [1, 0, 1]) if e['lbm'].get('afw2020') is not None else None
    if e.get('sociaal_minimum') is not None: T['socmin'] = yr(e['sociaal_minimum'], .6, d0, 'C')
    if e.get('bijstand_pk') is not None: T['bijstand'] = yr(e['bijstand_pk'], max(1, e['bijstand_pk'] * .05), d0, 'C')
    if e.get('ses'): T['ses'] = yr(e['ses']['totaal'], .03, -d0, 'C', None, None, 3)
    c = e.get('cbs2023') or {}
    if c.get('wmo_pk') is not None: T['wmo'] = yr(c['wmo_pk'], max(2, c['wmo_pk'] * .05), d0, 'C', nd=0)
    if c.get('jeugdzorg_pct') is not None: T['jeugdzorg'] = yr(c['jeugdzorg_pct'], .5, d0, 'C')
    r = e.get('rivm') or {}
    for k, key, sc, sign, hi in [('tevrwo', 'b_tevr_wo', 1.2, -1, 100), ('slaap', 'b_sv_bu', .4, 1, 100), ('hitte', 'b_nverk_bi', 2, 1, 100), ('groen', 'b_tevr_gr', 1.5, -1, 100)]:
        if r.get(key) is not None: T[k] = yr(r[key], sc, sign * d0, 'G', 0, hi)
    l = e.get('lucht') or {}
    if l.get('no2') is not None: T['no2'] = yr(l['no2'], 1.4, -0.9, 'G', 0, None)   # NO2 daalt landelijk
    if l.get('pm25') is not None: T['pm25'] = yr(l['pm25'], .7, -0.9, 'G', 0, None)
    if l.get('lden') is not None: T['lden'] = yr(l['lden'], .4, 0, 'G', 0, None)
    if B.get('wb'):
        T['wb'] = yr(B['wb']['totaal'], .15, -d0, 'W', 1, 10, real_last=not B['wb'].get('fictief'))
    B['trend'] = {k: v for k, v in T.items() if v}
PERIODS['H'] = ['2019', '2020', '2021', '2022', '2023', '2024', '2025']

out = dict(
    gegenereerd='2026-12-02',
    buurten=[{kk_: v for kk_, v in B.items() if kk_ != 'stress'} for B in buurten.values()],
    algs=algs,
    wijken=[dict(code=w[0], naam=w[1], gemeente=w[2]) for w in geo['wk']],
    geo=dict(bu={bcode: g for bcode, _, _, _, _, g in geo['bu']}, gm=[[c, n_, g] for c, n_, g in geo['gm']]),
    lbm_kwantielen_nl=lbm['q'],
    perioden=PERIODS,
    rivm_nl=rivm['nl'] if rivm else None,
    gemeenten_extra={gm: dict(veilig_thuis=vt['d'][gm] if vt else None, gezondheid=dict(zip(gez['keys'], gez['d'][gm])) if gez else None) for gm in ['NL'] + list(GMCODE.values())},
    gemeente_codes=GMCODE,
)
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print('ALG', len(algs), 'woningen', sum(a['n'] for a in algs), 'bytes', OUT.stat().st_size)
