"""Draws the README's vector art from the site's own data (run from the repo root: python docs/make_art.py)."""
import json, math, random, os
import numpy as np
import shapely
from shapely.geometry import shape
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import minimum_spanning_tree, depth_first_order

OUT = 'docs/art'; os.makedirs(OUT, exist_ok=True)
FONT = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
PAL = ['#e15759', '#4e79a7', '#59a14f', '#f28e2b', '#b07aa1', '#edc948', '#76b7b2', '#9c755f']
INK, BG, MUTE, ACC, ST, GEN = '#f1f1f1', '#121212', '#a8a8a8', '#ff6a43', '#33c2a2', '#454545'
D = 'data'
NEW = json.load(open(f'{D}/pc_new.json'))['features']
OLD = json.load(open(f'{D}/pc_old.json'))['features']
STS = json.load(open(f'{D}/states.json'))
REG = json.load(open(f'{D}/regions.json'))

def proj_factory(geoms, W, H, pad=10):
    b = shapely.bounds(shapely.union_all([g.envelope for g in geoms]))
    lat0 = math.radians((b[1]+b[3])/2); k = math.cos(lat0)
    sx = (W-2*pad)/((b[2]-b[0])*k); sy = (H-2*pad)/(b[3]-b[1]); s = min(sx, sy)
    ox = pad+((W-2*pad)-(b[2]-b[0])*k*s)/2; oy = pad+((H-2*pad)-(b[3]-b[1])*s)/2
    return lambda x, y: (ox+(x-b[0])*k*s, oy+(b[3]-y)*s)

def path(g, P, tol=0.0):
    if tol: g = shapely.simplify(g, tol, preserve_topology=True)
    polys = g.geoms if g.geom_type == 'MultiPolygon' else [g]
    out = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            pts = [P(x, y) for x, y in ring.coords]
            if len(pts) < 3: continue
            out.append('M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + 'Z')
    return ''.join(out)

def greedy_colours(geoms):
    tree = shapely.STRtree(geoms); col = []
    for i, g in enumerate(geoms):
        used = {col[j] for j in tree.query(g.buffer(0.01), predicate='intersects') if j < i}
        col.append(next(c for c in range(len(PAL)) if c not in used) if len(used) < len(PAL) else i % len(PAL))
    return col

def save(name, body, W, H):
    import re
    body = re.sub(r'&(?![a-zA-Z#][a-zA-Z0-9]*;)', '&amp;', body)
    open(f'{OUT}/{name}', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">{body}</svg>')
    print(name, os.path.getsize(f'{OUT}/{name}')//1024, 'KB')

# 1 ─ banner: India's 824 projected seats as a mosaic
W, H = 1280, 560
geoms = [shapely.simplify(shape(f['geometry']), 0.03, preserve_topology=True) for f in NEW]
P = proj_factory(geoms, 560, 540, 8)
cols = greedy_colours(geoms)
mosaic = ''.join(f'<path d="{path(g, P)}" fill="{PAL[c]}"/>' for g, c in zip(geoms, cols))
body = f'''<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1a1a"/><stop offset="1" stop-color="#0b0b0b"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="22" fill="url(#g)"/>
<g transform="translate(700,10)" stroke="{BG}" stroke-width="0.6" stroke-linejoin="round">{mosaic}</g>
<g fill="{INK}"><text x="64" y="96" font-size="22" fill="{MUTE}" font-weight="600" letter-spacing="0.5">INDIA SEAT ATLAS · DELIMITATION 2026</text>
<text x="62" y="190" font-size="92" font-weight="800">543 <tspan fill="{ACC}">→ 824</tspan></text>
<text x="66" y="236" font-size="26" fill="{MUTE}">Lok Sabha seats, every state +50%, shares frozen</text>
<text x="62" y="330" font-size="64" font-weight="800">4,123 <tspan fill="{ACC}">→ 6,216</tspan></text>
<text x="66" y="370" font-size="26" fill="{MUTE}">Assembly seats, each wholly inside one MP seat</text>
<text x="66" y="450" font-size="24">Carved from 5.9 lakh Census 2011 villages</text>
<text x="66" y="486" font-size="20" fill="{MUTE}">Projection, not an official Delimitation Commission map</text></g>'''
save('banner.svg', body, W, H)

# 2 ─ pipeline
steps = [('Census 2011', '5.9 lakh villages + towns', 'population · SC · ST · literacy'),
         ('Village maps', 'SHRUG boundaries', 'gaps filled to nearest village'),
         ('City split', 'big cities cut on', '2008 MLA seats'),
         ('MP seats', 'spanning-tree cuts', 'equal 2011 population'),
         ('MLA seats', 'k per MP seat', 'nested, never crossing'),
         ('Smoothing', 'border villages move', 'within ±2% / ±3.5%'),
         ('Reservation', 'SC · ST by share', 'women: one-third'),
         ('Links + web', 'old→new seat shares', 'D3 maps, JSON')]
W, H = 1280, 300; bw, gap = 140, 18
x0 = (W-(len(steps)*bw+(len(steps)-1)*gap))/2
parts = [f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<text x="40" y="52" font-size="24" font-weight="800" fill="{INK}">How the seats are made</text>',
         f'<text x="40" y="80" font-size="15" fill="{MUTE}">pipeline/prep.py → build.py → export.py → regions.py → postfix.py</text>']
for i, (a, b, c) in enumerate(steps):
    x = x0+i*(bw+gap); y = 118; col = PAL[i % len(PAL)]
    parts.append(f'<rect x="{x:.0f}" y="{y}" width="{bw}" height="138" rx="14" fill="#1d1d1d" stroke="{col}" stroke-width="2"/>')
    parts.append(f'<circle cx="{x+22:.0f}" cy="{y+24}" r="13" fill="{col}"/><text x="{x+22:.0f}" y="{y+29}" font-size="14" font-weight="800" text-anchor="middle" fill="#111">{i+1}</text>')
    parts.append(f'<text x="{x+12:.0f}" y="{y+66}" font-size="17" font-weight="700" fill="{INK}">{a}</text>')
    parts.append(f'<text x="{x+12:.0f}" y="{y+94}" font-size="13" fill="{MUTE}">{b}</text><text x="{x+12:.0f}" y="{y+114}" font-size="13" fill="{MUTE}">{c}</text>')
    if i < len(steps)-1:
        ax = x+bw+2; parts.append(f'<path d="M{ax:.0f},{y+69} l{gap-6},0" stroke="{MUTE}" stroke-width="2"/><path d="M{ax+gap-6:.0f},{y+64} l6,5 l-6,5z" fill="{MUTE}"/>')
save('pipeline.svg', ''.join(parts), W, H)

# 3 ─ spanning-tree carving, computed for real on random "villages"
rng = np.random.default_rng(7)
pts = []
while len(pts) < 260:
    x, y = rng.uniform(-1, 1, 2)
    if (x/1.0)**2+(y/0.78)**2 < 1 and not (x > 0.35 and y < -0.25): pts.append((x, y))
pts = np.array(pts); pop = rng.lognormal(0, 0.6, len(pts))
tri = Delaunay(pts); E = set()
for s in tri.simplices:
    for i in range(3):
        a, b = sorted((s[i], s[(i+1) % 3]))
        if np.hypot(*(pts[a]-pts[b])) < 0.45: E.add((a, b))
E = np.array(sorted(E))
from scipy.sparse.csgraph import connected_components
assert connected_components(coo_matrix((np.ones(len(E)), (E[:,0], E[:,1])), shape=(len(pts),)*2))[0] == 1
def split(nodes, target, seed):
    loc = -np.ones(len(pts), int); loc[nodes] = np.arange(len(nodes))
    m = (loc[E[:, 0]] >= 0) & (loc[E[:, 1]] >= 0); a, b = loc[E[m, 0]], loc[E[m, 1]]
    w = np.hypot(*(pts[nodes][a]-pts[nodes][b]).T)*np.random.default_rng(seed).uniform(.5, 1.5, len(a))
    T = minimum_spanning_tree(coo_matrix((w, (a, b)), shape=(len(nodes),)*2).tocsr()); T = T+T.T
    order, pred = depth_first_order(T, 0, directed=False); sub = pop[nodes].copy()
    for v in order[::-1]:
        if pred[v] >= 0: sub[pred[v]] += sub[v]
    size = np.ones(len(nodes), int)
    for v in order[::-1]:
        if pred[v] >= 0: size[pred[v]] += size[v]
    pos = np.empty(len(nodes), int); pos[order] = np.arange(len(nodes))
    v = int(np.argmin(np.abs(sub-target)+np.where(pred < 0, 1e9, 0)))
    mask = np.zeros(len(nodes), bool); mask[order[pos[v]:pos[v]+size[v]]] = True
    tree_edges = [(nodes[i], nodes[pred[i]]) for i in range(len(nodes)) if pred[i] >= 0]
    return mask, tree_edges, (nodes[v], nodes[pred[v]])
allN = np.arange(len(pts))
m1, tree1, cut1 = split(allN, pop.sum()/2, 3)
A, Bn = allN[m1], allN[~m1]
mA, _, _ = split(A, pop[A].sum()/2, 5); mB, _, _ = split(Bn, pop[Bn].sum()/2, 6)
groups4 = np.zeros(len(pts), int); groups4[A[mA]] = 0; groups4[A[~mA]] = 1; groups4[Bn[mB]] = 2; groups4[Bn[~mB]] = 3
grp2 = np.where(m1, 0, 1)
W, H = 1280, 380; pw = 290
def panel(ix, title, sub, edges, colours, cut=None):
    ox = 30+ix*(pw+20); sc = 120; cx, cy = ox+pw/2, 205
    X = lambda p: (cx+p[0]*sc, cy-p[1]*sc)
    s = [f'<rect x="{ox}" y="20" width="{pw}" height="340" rx="16" fill="#1a1a1a"/>',
         f'<text x="{ox+18}" y="54" font-size="18" font-weight="800" fill="{INK}">{title}</text><text x="{ox+18}" y="78" font-size="13" fill="{MUTE}">{sub}</text>']
    for a, b in edges:
        (x1, y1), (x2, y2) = X(pts[a]), X(pts[b])
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#6b6b6b" stroke-width="1.3"/>')
    if cut:
        (x1, y1), (x2, y2) = X(pts[cut[0]]), X(pts[cut[1]])
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{ACC}" stroke-width="7" stroke-linecap="round"/>')
        mx, my = (x1+x2)/2, (y1+y2)/2; s.append(f'<text x="{mx+8:.0f}" y="{my-8:.0f}" font-size="16" font-weight="800" fill="{ACC}">✂</text>')
    for i, p in enumerate(pts):
        x, y = X(p); s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.2+pop[i]*1.1:.1f}" fill="{colours(i)}"/>')
    return ''.join(s)
body = f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>'
body += panel(0, '1 · Villages', 'dot size = population; lines = neighbours', [tuple(e) for e in E], lambda i: '#9a9a9a')
body += panel(1, '2 · Spanning tree', 'random tree through every village', tree1, lambda i: '#9a9a9a', cut1)
body += panel(2, '3 · One cut, two halves', 'the edge that splits population 50:50', tree1, lambda i: PAL[grp2[i]+1])
body += panel(3, '4 · Repeat', 'halves split again until seat count is met', [], lambda i: PAL[groups4[i]])
save('carving.svg', body, W, H)

# 4 ─ seats per state, before vs after
S = sorted(STS, key=lambda s: -s['new']); W = 1280; rowh = 26; H = 110+rowh*len(S)
mx = max(s['new'] for s in S); bx = 330; bwid = W-bx-160
parts = [f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<text x="40" y="52" font-size="24" font-weight="800" fill="{INK}">Lok Sabha seats by state: now → after the Bill</text>',
         f'<text x="40" y="80" font-size="15" fill="{MUTE}"><tspan fill="{GEN}">■</tspan> now (543)   <tspan fill="{ACC}">■</tspan> after (824)   every state ×1.5, rounded</text>']
for i, s in enumerate(S):
    y = 104+i*rowh
    parts.append(f'<text x="{bx-14}" y="{y+15}" font-size="14" fill="{INK}" text-anchor="end">{s["s"]}</text>')
    parts.append(f'<rect x="{bx}" y="{y+2}" width="{bwid*s["new"]/mx:.1f}" height="18" rx="3" fill="{ACC}"/>')
    parts.append(f'<rect x="{bx}" y="{y+2}" width="{bwid*s["cur"]/mx:.1f}" height="18" rx="3" fill="#6a6a6a"/>')
    parts.append(f'<text x="{bx+bwid*s["new"]/mx+10:.1f}" y="{y+16}" font-size="14" fill="{INK}" font-weight="700">{s["cur"]} → {s["new"]}</text>')
save('seats_by_state.svg', ''.join(parts), W, H)

# 5 ─ one MP seat and its MLA seats (real shapes, Uttar Pradesh)
up = json.load(open(f'{D}/st/uttar-pradesh.json'))
pc = next(f for f in NEW if f['properties']['id'] == 'uttar-pradesh-60')
acs = [f for f in up['acNew'] if f['properties']['pc'] == pc['properties']['id']]
W, H = 1280, 520
ag = [shape(f['geometry']) for f in acs]; P = proj_factory(ag, 600, 460, 10)
parts = [f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<text x="40" y="58" font-size="26" font-weight="800" fill="{INK}">One MP seat, five MLA seats</text>',
         f'<text x="40" y="88" font-size="16" fill="{MUTE}">{pc["properties"]["n"]}, Uttar Pradesh · {pc["properties"]["pop"]:,} people (Census 2011)</text>']
parts.append(f'<g transform="translate(620,40)" stroke="{BG}" stroke-width="2" stroke-linejoin="round">')
for g, c in zip(ag, PAL): parts.append(f'<path d="{path(g, P)}" fill="{c}"/>')
parts.append(f'<path d="{path(shapely.union_all(ag), P)}" fill="none" stroke="{INK}" stroke-width="3"/></g>')
for i, (f, c) in enumerate(zip(acs, PAL)):
    p = f['properties']; y = 150+i*66
    parts.append(f'<rect x="40" y="{y}" width="22" height="22" rx="5" fill="{c}"/><text x="76" y="{y+17}" font-size="19" font-weight="700" fill="{INK}">{p["n"]}</text>')
    parts.append(f'<text x="76" y="{y+42}" font-size="14" fill="{MUTE}">{p["pop"]:,} people · SC {p["sc"]}% · from old {p["oac"][0][0]} ({p["oac"][0][1]}%)</text>')
parts.append(f'<text x="40" y="{H-28}" font-size="14" fill="{MUTE}">UP: 120 MP seats × 5 = 600 MLA seats. Every MLA seat sits wholly inside one MP seat, as the Bill requires.</text>')
save('nesting.svg', ''.join(parts), W, H)

# 6 ─ before / after, Telangana (real shapes)
tg_old = [shape(f['geometry']) for f in OLD if f['properties']['s'] == 'Telangana']
tg_new = [shape(f['geometry']) for f in NEW if f['properties']['s'] == 'Telangana']
tgU = shapely.union_all(tg_old).buffer(0.01)
tg_new = [g.intersection(tgU) for g in tg_new]
W, H = 1280, 600; P = proj_factory(tg_old, 560, 470, 10)
parts = [f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<text x="40" y="56" font-size="26" font-weight="800" fill="{INK}">Telangana: 17 MP seats → 26</text>',
         f'<text x="40" y="86" font-size="16" fill="{MUTE}">Hyderabad metro grows from 19.5% to 26.4% of the state\'s seats as its 2011 population catches up</text>']
for ox, gs, lab in ((40, tg_old, 'Before · 2008 seats'), (660, tg_new, 'After · projected')):
    cs = greedy_colours(gs)
    parts.append(f'<text x="{ox+10}" y="128" font-size="18" font-weight="700" fill="{INK}">{lab}</text><g transform="translate({ox},120)" stroke="{BG}" stroke-width="1.2" stroke-linejoin="round">')
    parts += [f'<path d="{path(g, P, 0.004)}" fill="{PAL[c]}"/>' for g, c in zip(gs, cs)]
    parts.append('</g>')
save('telangana_before_after.svg', ''.join(parts), W, H)

# 7 ─ reserved seats waffle: 824 squares
cats = {'GEN': 0, 'SC': 0, 'ST': 0}
for f in NEW: cats[f['properties']['c']] += 1
w = {k: round(v/3) for k, v in cats.items()}
cells = (['STW']*w['ST']+['ST']*(cats['ST']-w['ST'])+['SCW']*w['SC']+['SC']*(cats['SC']-w['SC'])+['GW']*w['GEN']+['G']*(cats['GEN']-w['GEN']))
C = {'G': GEN, 'GW': '#a855f7', 'SC': ACC, 'SCW': '#ec4899', 'ST': ST, 'STW': '#6366f1'}
cols_n = 52; sz = 19; W = 40+cols_n*sz+30; rows = math.ceil(len(cells)/cols_n); H = 150+rows*sz+70
parts = [f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<text x="40" y="56" font-size="26" font-weight="800" fill="{INK}">824 MP seats, one square each</text>',
         f'<text x="40" y="86" font-size="16" fill="{MUTE}">SC {cats["SC"]} · ST {cats["ST"]} · general {cats["GEN"]}  —  about one in three of each group reserved for women ({sum(w.values())})</text>']
for i, c in enumerate(cells):
    x = 40+(i % cols_n)*sz; y = 110+(i//cols_n)*sz
    parts.append(f'<rect x="{x}" y="{y}" width="{sz-3}" height="{sz-3}" rx="3" fill="{C[c]}"/>')
ly = 110+rows*sz+30; lx = 40
for k, lab in (('G', 'General'), ('GW', 'General, women'), ('SC', 'SC'), ('SCW', 'SC, women'), ('ST', 'ST'), ('STW', 'ST, women')):
    parts.append(f'<rect x="{lx}" y="{ly-13}" width="16" height="16" rx="3" fill="{C[k]}"/><text x="{lx+24}" y="{ly}" font-size="15" fill="{INK}">{lab}</text>'); lx += 24+len(lab)*8.6+30
save('reservation_waffle.svg', ''.join(parts), W, H)

# 8 ─ biggest regional gains and losses
rows = []
for st, d in REG.items():
    if not d.get('named'): continue
    for r in d['regions']: rows.append((r['mns']-r['mos'], r['r'], st, r['mo'], r['mn']))
rows.sort(); top = rows[-8:][::-1]; bot = rows[:8]
W, H = 1280, 560; mxv = max(abs(r[0]) for r in top+bot); half = 300
parts = [f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<text x="40" y="56" font-size="26" font-weight="800" fill="{INK}">Who gains and who loses inside their state</text>',
         f'<text x="40" y="86" font-size="16" fill="{MUTE}">Change in a region\'s share of its state\'s MP seats, percentage points (2008 seats → projected)</text>']
for col, data, colr, x0 in ((0, top, '#4b93c9', 40), (1, bot, '#e0785a', 660)):
    parts.append(f'<text x="{x0}" y="130" font-size="18" font-weight="700" fill="{INK}">{"Biggest gains" if col == 0 else "Biggest losses"}</text>')
    for i, (c, r, st, mo, mn) in enumerate(data):
        y = 150+i*48; L = half*abs(c)/mxv
        parts.append(f'<text x="{x0}" y="{y+16}" font-size="15" font-weight="700" fill="{INK}">{r}</text><text x="{x0}" y="{y+34}" font-size="12" fill="{MUTE}">{st} · {mo:.1f} → {mn:.1f} MP seats</text>')
        parts.append(f'<rect x="{x0+250}" y="{y+8}" width="{L:.1f}" height="20" rx="4" fill="{colr}"/><text x="{x0+258+L:.1f}" y="{y+24}" font-size="15" font-weight="800" fill="{colr}">{c:+.1f}</text>')
save('region_movers.svg', ''.join(parts), W, H)

# 9 ─ animated: Telangana seats cross-fade (CSS animation, plays inside GitHub's <img>)
W, H = 760, 620; P = proj_factory(tg_old, 700, 520, 10)
lay = []
for cls, gs in (('a', tg_old), ('b', tg_new)):
    cs = greedy_colours(gs)
    lay.append(f'<g class="{cls}" transform="translate(30,80)" stroke="{BG}" stroke-width="1.4" stroke-linejoin="round">' + ''.join(f'<path d="{path(g, P, 0.004)}" fill="{PAL[c]}"/>' for g, c in zip(gs, cs)) + '</g>')
css = ("<style>.a,.ta{animation:fa 8s infinite}.b,.tb{animation:fb 8s infinite}"
       "@keyframes fa{0%,40%{opacity:1}50%,90%{opacity:0}100%{opacity:1}}"
       "@keyframes fb{0%,40%{opacity:0}50%,90%{opacity:1}100%{opacity:0}}</style>")
body = (css + f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>' + ''.join(lay) +
        f'<text x="30" y="50" font-size="24" font-weight="800" fill="{INK}">Telangana</text>'
        f'<text class="ta" x="170" y="50" font-size="24" font-weight="700" fill="{MUTE}">2008 · 17 MP seats</text>'
        f'<text class="tb" x="170" y="50" font-size="24" font-weight="700" fill="{ACC}">projected · 26 MP seats</text>')
save('telangana_morph.svg', body, W, H)
