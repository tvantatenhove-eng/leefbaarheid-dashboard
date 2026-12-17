"""
Voegt ALG-clusters met werkzaamheden uit de meerjarenonderhoudsbegroting (MJOB) toe aan
data/dashboard-data.json, plus een kaartlocatie per cluster.

Gebruik:
  python3 scripts/build_clusters.py "pad/naar/map/met/MJOB-excels"
  DASHBOARD_USER=... DASHBOARD_PASSWORD=... python3 scripts/encrypt_data.py

- Leest alle *.xlsx in de opgegeven map met tabblad-kolommen Planningniveau, Code, Omschrijving, ..., 2027..2089.
- Locaties staan in data/open/alg_locaties.json (PDOK Locatieserver, december 2026). Ligt het gevonden
  adres niet in de buurt van het cluster volgens de eenhedendata, dan krijgt het cluster een vaste
  (benaderde) plek binnen die buurt.
- Er gaan geen persoonsgegevens in: alleen complexomschrijving, bouwdelen, hoeveelheden en ramingen.
"""
import sys, json, glob, re, math, random, warnings
from pathlib import Path
import openpyxl

warnings.filterwarnings('ignore')
ROOT = Path(__file__).parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
J0, J1 = 2027, 2036          # werkzaamheden in detail: 10 jaar
JC = list(range(2027, 2047))  # jaarbedragen voor de grafiek: 20 jaar

data = json.loads((ROOT / 'data' / 'dashboard-data.json').read_text())
ALG = {a['alg']: a for a in data['algs']}
locs = json.loads((ROOT / 'data' / 'open' / 'alg_locaties.json').read_text())


def dec(polys):
    out = []
    for p in polys:
        rings = []
        for r in p:
            x = y = 0; ring = []
            for dx, dy in r:
                x += dx; y += dy; ring.append((x / 1e4, y / 1e4))  # lon, lat
            rings.append(ring)
        out.append(rings)
    return out


def inside(pt, polys):
    x, y = pt
    for p in polys:
        c = False
        for ring in p:
            n = len(ring)
            for i in range(n):
                x1, y1 = ring[i]; x2, y2 = ring[i - 1]
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    c = not c
        if c:
            return True
    return False


GEO = {k: dec(v) for k, v in data['geo']['bu'].items()}


def point_in_buurt(code, seed):
    polys = GEO[code]
    xs = [x for p in polys for r in p for x, _ in r]; ys = [y for p in polys for r in p for _, y in r]
    rnd = random.Random(seed)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for _ in range(4000):
        pt = (rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys)))
        # liefst niet tegen de rand: kies punten dichter bij het midden
        pt = (cx + (pt[0] - cx) * .7, cy + (pt[1] - cy) * .7)
        if inside(pt, polys):
            return pt
    return (cx, cy)


def num(v):
    return v if isinstance(v, (int, float)) else 0


clusters = {}
for f in sorted(glob.glob(str(SRC / '*.xlsx'))):
    ws = openpyxl.load_workbook(f, read_only=True, data_only=True).worksheets[0]
    rows = ws.iter_rows(values_only=True)
    hdr = list(next(rows))
    if 'Planningniveau' not in str(hdr[0]):
        continue
    yi = {int(h): i for i, h in enumerate(hdr) if str(h).isdigit()}
    port = ws.title
    cur = grp = mel = onderdeel = None
    for r in rows:
        if not r or not r[0]:
            continue
        r = tuple(r) + (None,) * (len(hdr) - len(r))
        alg, code, oms = r[0], str(r[1] or ''), (r[2] or '').strip()
        if code == alg:
            cur = clusters[alg] = {'oms': oms, 'port': port, 'jaren': [round(num(r[yi[j]])) for j in JC],
                                   'groepen': {}, 'elementen': {}, 'werk': []}
            continue
        if cur is None:
            continue
        if code.isdigit():
            grp = oms; mel = None
            cur['groepen'][grp] = round(sum(num(r[yi[j]]) for j in range(J0, J1 + 1)))
        elif code.startswith('M'):
            mel = oms
            t = round(sum(num(r[yi[j]]) for j in range(J0, J1 + 1)))
            if t:
                cur['elementen'][mel] = cur['elementen'].get(mel, 0) + t
        elif code.startswith('N'):
            onderdeel = oms
        elif code.startswith('P'):
            jaren = [(j, num(r[yi[j]])) for j in range(J0, J1 + 1) if num(r[yi[j]]) > 0.5]
            if not jaren:
                continue
            q = r[4] if r[4] not in (None, 0) else r[3]
            cur['werk'].append({'j': [j for j, _ in jaren], 'b': round(sum(v for _, v in jaren)),
                                'o': oms, 'e': mel or grp or '', 'd': onderdeel or '',
                                'h': round(q, 1) if isinstance(q, float) else q, 'eh': r[5] or '',
                                'c': str(r[7]).rstrip('j') if r[7] else None})

print('clusters in MJOB:', len(clusters))

# locaties
algs_buurt = {a: v['buurt'] for a, v in ALG.items()}
placed = {}
stat = {'adres': 0, 'straat': 0, 'buurt': 0, 'buurt_via_adres': 0, 'geen': 0}
for a, c in clusters.items():
    g = locs.get(a)
    bu = algs_buurt.get(a)
    pt = None; how = None
    if g and g[1]:
        m = re.match(r'POINT\(([\d.]+) ([\d.]+)\)', g[1]); gp = (float(m.group(1)), float(m.group(2)))
        if bu and bu in GEO:
            if inside(gp, GEO[bu]):
                pt, how = gp, ('adres' if g[2] == 'adres' else 'straat')
        else:
            for code, polys in GEO.items():
                if g[2] in ('adres', 'weg') and inside(gp, polys):
                    pt, how, bu = gp, ('adres' if g[2] == 'adres' else 'straat'), code
                    break
    if pt is None and bu and bu in GEO:
        pt, how = point_in_buurt(bu, a), 'buurt'
    if pt is None:
        stat['geen'] += 1
        c['loc'] = None
    else:
        stat[how] += 1
        c['loc'] = how
        c['ll'] = [round(pt[1], 5), round(pt[0], 5)]
    c['buurt'] = bu

# stippen op hetzelfde punt iets uit elkaar leggen (ca. 25 m)
from collections import defaultdict
same = defaultdict(list)
for a, c in clusters.items():
    if c.get('ll'):
        same[tuple(c['ll'])].append(a)
for pt, lst in same.items():
    if len(lst) > 1:
        for k, a in enumerate(sorted(lst)):
            ang = 2 * math.pi * k / len(lst)
            clusters[a]['ll'] = [round(pt[0] + .00022 * math.sin(ang), 5), round(pt[1] + .00036 * math.cos(ang), 5)]

for c in clusters.values():
    c['tot10'] = sum(c['jaren'][:10])
    c['groepen'] = sorted(c['groepen'].items(), key=lambda x: -x[1])
    c['elementen'] = sorted(c['elementen'].items(), key=lambda x: -x[1])
    c['werk'].sort(key=lambda w: (w['j'][0], -w['b']))
    for w in c['werk']:  # jaren compact: "2027-2036" of "2029,2037"
        j = w['j']
        w['j'] = f"{j[0]}-{j[-1]}" if len(j) > 2 and j == list(range(j[0], j[-1] + 1)) else ','.join(map(str, j))
        if w['d'] == w['o']:
            del w['d']

print('locaties:', stat)
data['clusters'] = clusters
data['cluster_jaren'] = JC
(ROOT / 'data' / 'dashboard-data.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
print('werkregels:', sum(len(c['werk']) for c in clusters.values()), 'grootte:', (ROOT / 'data' / 'dashboard-data.json').stat().st_size)
