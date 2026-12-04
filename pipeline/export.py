"""Turn carved seats into map data: new MP/MLA seats with 2011 profile, reservation, names, and old-seat links."""
import pickle, json, math, re, os, glob
import numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.strtree import STRtree
import build as B

PCOLD = gpd.read_file('pc2019.geojson')
fixst = {'Orissa':'Odisha','Daman & Diu':'Dadra & Nagar Haveli and Daman & Diu','Dadra & Nagar Haveli':'Dadra & Nagar Haveli and Daman & Diu','Andaman & Nicobar':'Andaman & Nicobar Islands'}
PCOLD['state'] = [('Ladakh' if n == 'Ladakh' else fixst.get(s, s)) for n, s in zip(PCOLD.pc_name, PCOLD.st_name)]
PCOLD.loc[PCOLD.pc_name.isin(['Lakshadweep', 'Dadra and Nagar Haveli']), 'pc_category'] = 'ST'
PTREE = STRtree(PCOLD.geometry.values)
ACTREE = STRtree(B.DMAC.geometry.values)
ACN = pd.read_csv('shrug-con-keys-csv/ac08_name_key.csv', dtype=str).set_index('ac08_id')['ac08_name'].to_dict()
_dm = gpd.read_file('ac/India_AC.shp')
for _, x in _dm.iterrows():
    kk = '2008-%02d-%03d' % (int(x.ST_CODE), int(x.AC_NO))
    if kk not in ACN and isinstance(x.AC_NAME, str): ACN[kk] = x.AC_NAME
os.makedirs('../site/data/st', exist_ok=True)
DIST = gpd.read_file('dist/2011_Dist.shp'); DIST = DIST[DIST.censuscode > 0]
def state_poly(codes, dfilter):
    m = DIST.ST_CEN_CD.map(lambda x: f'{int(x):02d}').isin(codes)
    if dfilter: m &= DIST.censuscode.map(lambda c: dfilter(f'{int(c):03d}'))
    return shapely.make_valid(shapely.union_all(shapely.make_valid(DIST[m].geometry.values)))

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def clean(g, tol):
    g = g.buffer(0.0004).buffer(-0.0004)
    g = shapely.simplify(g, tol, preserve_topology=True)
    g = shapely.set_precision(g, 0.001 if tol >= 0.003 else 0.0005)
    return g
def geo(g):  # d3 wants clockwise outer rings
    g = shapely.orient_polygons(g, exterior_cw=True)
    if g.geom_type == 'GeometryCollection':
        g = shapely.union_all([x for x in g.geoms if x.geom_type in ('Polygon', 'MultiPolygon')])
    return shapely.geometry.mapping(g)
def profile(v):
    v = np.asarray(v, float); p = v[0] or 1
    return dict(pop=int(round(v[0])), sc=round(100*v[1]/p, 1), st=round(100*v[2]/p, 1),
                lit=round(100*v[3]/max(v[0]-v[4], 1), 1), sr=int(round(1000*v[6]/max(v[5], 1))), urb=round(100*v[7]/p, 1),
                rel=[round(100*x/p, 1) for x in v[8:15]])
def top(d, tot, n=6):
    items = sorted(d.items(), key=lambda x: -x[1])[:n]
    return [[k, round(100*x/tot, 1)] for k, x in items if x/tot >= 0.005]
def rn(s): return ' '.join(w.capitalize() for w in str(s).split())

def name_seats(groups, names, pops, used):
    """name each seat after its most populous place; repeat names get Roman numerals"""
    raw = []
    for ids in groups:
        best = {}
        for i in ids: best[names[i]] = best.get(names[i], 0) + pops[i]
        raw.append(max(best, key=best.get) if best else 'Seat')
    out = []; cnt = {}
    for r in raw: cnt[r] = cnt.get(r, 0) + 1
    seen = {}
    roman = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX']
    for r in raw:
        if cnt[r] > 1:
            seen[r] = seen.get(r, 0) + 1; out.append(f'{r} {roman[min(seen[r]-1, 19)]}')
        else: out.append(r)
    return out

def reserve(profiles, n_sc, n_st):
    """ST seats where ST share is largest, then SC seats where SC share is largest among the rest"""
    cat = ['GEN']*len(profiles)
    for i in sorted(range(len(profiles)), key=lambda i: -profiles[i]['st'])[:n_st]: cat[i] = 'ST'
    rest = [i for i in range(len(profiles)) if cat[i] == 'GEN']
    for i in sorted(rest, key=lambda i: -profiles[i]['sc'])[:n_sc]: cat[i] = 'SC'
    return cat

india_new, india_old, states = [], [], []
for name, codes, df in B.GROUPS:
    r = pickle.load(open(f'out/{name}.pkl', 'rb'))
    D = r['UN']; G = shapely.from_wkb(D['g']); V = D['v']; N = D['n']; AC = D['ac']
    pcof = np.array(r['pc_of']); acof = np.array(r['ac_of']) if r['ac_of'] else None
    live = np.where(pcof >= 0)[0]
    AC = list(AC)
    USE_DM = name != 'Gujarat'
    dm = B.DMAC[B.DMAC.key.str[:2].isin(codes)].reset_index(drop=True)
    if USE_DM and len(dm) and r['ac_of']:
        rp = shapely.points([(G[i].representative_point().x, G[i].representative_point().y) for i in live])
        nn = STRtree(dm.geometry.values).query_nearest(rp, all_matches=False)
        for u, p_ in zip(nn[0], nn[1]): AC[live[u]] = '2008-' + dm.key.iloc[p_]
    else:
        noac = [i for i in live if not AC[i]]
        if noac:
            rp = shapely.points([(G[i].representative_point().x, G[i].representative_point().y) for i in noac])
            hu, hp = ACTREE.query(rp, predicate='within')
            for u, p_ in zip(hu, hp): AC[noac[u]] = '2008-' + B.DMAC.key.iloc[p_]
    # old PC of each unit by location (2019 boundaries)
    pts = shapely.points([(g.representative_point().x, g.representative_point().y) for g in G[live]])
    hit_u, hit_p = PTREE.query(pts, predicate='within')
    oldpc = np.full(len(G), -1); oldpc[live[hit_u]] = hit_p
    cand = PCOLD.index[PCOLD.state == name].values
    miss = live[oldpc[live] < 0]
    if len(miss) and len(cand):
        cg = PCOLD.geometry.values[cand]
        for i in miss: oldpc[i] = cand[int(np.argmin([c.distance(G[i]) for c in cg]))]
    pops = V[:, 0]; tot = pops[live].sum()
    # fill the gaps between village maps: each gap goes to the nearest village's seat
    SP = state_poly(codes, df)
    rp = [G[i].representative_point() for i in live]
    VC = np.empty(len(G), dtype=object); VC[:] = None
    try:
        cells = shapely.voronoi_polygons(shapely.MultiPoint(rp), extend_to=SP.envelope.buffer(1), ordered=True)
        cells = list(cells.geoms)
        if len(cells) == len(live):
            for i, c in zip(live, cells): VC[i] = c
    except Exception as e: print('voronoi failed', name, e)
    cover = shapely.union_all(shapely.make_valid(G[live]))
    GAPS = SP.difference(cover)
    def fill(ids):
        base = shapely.union_all(G[ids])
        cs = [VC[i] for i in ids if VC[i] is not None]
        if not cs or GAPS.is_empty: return base
        return shapely.union_all([base, shapely.union_all(cs).intersection(GAPS)])
    # ---- seat aggregation
    def seats(of, n):
        grp = [np.where(of == s)[0] for s in range(n)]
        out = []
        for ids in grp:
            v = V[ids].sum(0); p = profile(v)
            opc = {}; oac = {}
            for i in ids:
                k = int(oldpc[i]); opc[k] = opc.get(k, 0) + pops[i]
                if AC[i]: oac[AC[i]] = oac.get(AC[i], 0) + pops[i]
            p['opc'] = [[PCOLD.pc_name[k] if k >= 0 else '?', s] for k, s in top(opc, v[0])]
            p['oac'] = [[rn(ACN.get(k, k)), s] for k, s in top(oac, v[0], 8)]
            out.append((ids, p))
        return out
    npc = r['npc']; k = r['k']
    pc_seats = seats(pcof, npc)
    share_sc = V[live, 1].sum()/tot; share_st = V[live, 2].sum()/tot
    pc_cat = reserve([p for _, p in pc_seats], round(npc*share_sc), round(npc*share_st))
    pc_names = name_seats([ids for ids, _ in pc_seats], N, pops, None)
    feats = []
    for s, ((ids, p), c, nm) in enumerate(zip(pc_seats, pc_cat, pc_names)):
        g = clean(fill(ids), 0.004)
        p.update(id=f'{slug(name)}-{s+1}', n=nm, s=name, c=c, no=s+1)
        if k: p['acs'] = [f'{slug(name)}-a{a+1}' for a in range(s*k, (s+1)*k)]
        feats.append(dict(type='Feature', geometry=geo(g), properties=p))
    india_new += feats
    # old PCs of this state with exact 2011 profile from village units
    for kk in cand:
        ids = live[oldpc[live] == kk]
        if not len(ids): continue
        v = V[ids].sum(0); p = profile(v)
        p.update(id=f'old-{int(PCOLD.pc_id[kk])}', n=PCOLD.pc_name[kk], s=name, c=PCOLD.pc_category[kk])
        newd = {}
        for i in ids: newd[pc_names[pcof[i]]] = newd.get(pc_names[pcof[i]], 0) + pops[i]
        p['to'] = top(newd, v[0])
        g = clean(PCOLD.geometry[kk], 0.004)
        india_old.append(dict(type='Feature', geometry=geo(g), properties=p))
    st = dict(s=name, slug=slug(name), pop=int(round(tot)), cur=int((PCOLD.state == name).sum()), new=npc,
              sc=round(100*share_sc, 2), st=round(100*share_st, 2), newSC=pc_cat.count('SC'), newST=pc_cat.count('ST'),
              curSC=int(((PCOLD.state == name) & (PCOLD.pc_category == 'SC')).sum()), curST=int(((PCOLD.state == name) & (PCOLD.pc_category == 'ST')).sum()),
              pcmin=min(p['pop'] for _, p in pc_seats), pcmax=max(p['pop'] for _, p in pc_seats))
    # ---- assembly seats
    if k:
        nac = npc*k
        ac_seats = seats(acof, nac)
        ac_cat = reserve([p for _, p in ac_seats], round(nac*share_sc), round(nac*share_st))
        ac_names = name_seats([ids for ids, _ in ac_seats], N, pops, None)
        af = []
        for a, ((ids, p), c, nm) in enumerate(zip(ac_seats, ac_cat, ac_names)):
            g = clean(fill(ids), 0.0015)
            p.update(id=f'{slug(name)}-a{a+1}', n=nm, s=name, c=c, no=a+1, pc=f'{slug(name)}-{a//k+1}', pcn=pc_names[a//k])
            af.append(dict(type='Feature', geometry=geo(g), properties=p))
        # old assembly seats rebuilt from the same village units
        of = []
        acs = sorted(set(AC[i] for i in live if AC[i]))
        acidx = {a: j for j, a in enumerate(acs)}
        grp = [[] for _ in acs]
        for i in live:
            if AC[i]: grp[acidx[AC[i]]].append(i)
        for a, ids in zip(acs, grp):
            ids = np.array(ids); v = V[ids].sum(0)
            if v[0] < 500: continue
            p = profile(v); p.update(id=f'old-{a}', n=rn(ACN.get(a, a)), s=name, no=int(a[-3:]))
            newd = {}
            for i in ids: newd[ac_names[acof[i]]] = newd.get(ac_names[acof[i]], 0) + pops[i]
            p['to'] = top(newd, v[0])
            if USE_DM and (dm.key == a[5:]).any():
                g = clean(shapely.intersection(dm.geometry[dm.key == a[5:]].iloc[0], SP.buffer(0.001)), 0.0015)
            else:
                g = clean(fill(ids), 0.0015)
            of.append(dict(type='Feature', geometry=geo(g), properties=p))
        json.dump(dict(acNew=af, acOld=of), open(f'../site/data/st/{slug(name)}.json', 'w'), separators=(',', ':'))
        st.update(k=k, nac=nac, acNow=B.AC_NOW[name], acSC=ac_cat.count('SC'), acST=ac_cat.count('ST'),
                  acmin=min(p['pop'] for _, p in ac_seats), acmax=max(p['pop'] for _, p in ac_seats), oldac=len(of))
    states.append(st)
    print(name, npc, k, st.get('nac'), 'SC', st['newSC'], 'ST', st['newST'], flush=True)

json.dump(dict(type='FeatureCollection', features=india_new), open('../site/data/pc_new.json', 'w'), separators=(',', ':'))
json.dump(dict(type='FeatureCollection', features=india_old), open('../site/data/pc_old.json', 'w'), separators=(',', ':'))
json.dump(sorted(states, key=lambda x: -x['pop']), open('../site/data/states.json', 'w'), separators=(',', ':'))
print('done', len(india_new), len(india_old))
