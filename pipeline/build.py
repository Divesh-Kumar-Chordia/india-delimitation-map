"""Project post-delimitation Lok Sabha (MP) and Assembly (MLA) seats on Census 2011 village data.

Rules applied (Constitution 132nd Amendment Bill / Delimitation (Second) Bill 2026, as summarised by PRS):
- each State/UT keeps its new Lok Sabha total (current x1.5, PRS table) -> no inter-state change
- seats inside a State have equal 2011 population (Art. 81/170 principle), compact, contiguous
- every Assembly seat lies wholly inside one Lok Sabha seat; Assembly total is a whole multiple of LS seats
- ST seats where ST share is largest, SC seats where SC share is comparatively larger
Method: recursive population bisection over 2011 village/town polygons (exact equal population; a town is
split by area only when a cut falls inside it), then small detached fragments are merged into a neighbour.
"""
import sys, json, math, time
import numpy as np, pandas as pd, geopandas as gpd, shapely, pyarrow.parquet as pq
from shapely.geometry import box
from shapely.strtree import STRtree

NEW = {'Andhra Pradesh':38,'Arunachal Pradesh':3,'Assam':21,'Bihar':60,'Chhattisgarh':17,'Goa':3,'Gujarat':39,'Haryana':15,'Himachal Pradesh':6,'Jharkhand':21,'Karnataka':42,'Kerala':30,'Madhya Pradesh':44,'Maharashtra':72,'Manipur':3,'Meghalaya':3,'Mizoram':2,'Nagaland':2,'Odisha':32,'Punjab':20,'Rajasthan':38,'Sikkim':2,'Tamil Nadu':59,'Telangana':26,'Tripura':3,'Uttar Pradesh':120,'Uttarakhand':8,'West Bengal':63,'Andaman & Nicobar Islands':2,'Chandigarh':2,'Dadra & Nagar Haveli and Daman & Diu':3,'Jammu & Kashmir':8,'Ladakh':2,'Lakshadweep':2,'Delhi':11,'Puducherry':2}
# current assembly sizes (2008 order; J&K 2022 order; AP/TG per 2014 Act)
AC_NOW = {'Andhra Pradesh':175,'Arunachal Pradesh':60,'Assam':126,'Bihar':243,'Chhattisgarh':90,'Goa':40,'Gujarat':182,'Haryana':90,'Himachal Pradesh':68,'Jharkhand':81,'Karnataka':224,'Kerala':140,'Madhya Pradesh':230,'Maharashtra':288,'Manipur':60,'Meghalaya':60,'Mizoram':40,'Nagaland':60,'Odisha':147,'Punjab':117,'Rajasthan':200,'Sikkim':32,'Tamil Nadu':234,'Telangana':119,'Tripura':60,'Uttar Pradesh':403,'Uttarakhand':70,'West Bengal':294,'Delhi':70,'Puducherry':30,'Jammu & Kashmir':90}
TG = {'532','533','534','535','536','537','538','539','540','541'}
GROUPS = [  # name, pc11 state codes, district filter
 ('Jammu & Kashmir',['01'],lambda d: d not in ('003','004')),('Ladakh',['01'],lambda d: d in ('003','004')),
 ('Himachal Pradesh',['02'],None),('Punjab',['03'],None),('Chandigarh',['04'],None),('Uttarakhand',['05'],None),('Haryana',['06'],None),
 ('Delhi',['07'],None),('Rajasthan',['08'],None),('Uttar Pradesh',['09'],None),('Bihar',['10'],None),('Sikkim',['11'],None),
 ('Arunachal Pradesh',['12'],None),('Nagaland',['13'],None),('Manipur',['14'],None),('Mizoram',['15'],None),('Tripura',['16'],None),
 ('Meghalaya',['17'],None),('Assam',['18'],None),('West Bengal',['19'],None),('Jharkhand',['20'],None),('Odisha',['21'],None),
 ('Chhattisgarh',['22'],None),('Madhya Pradesh',['23'],None),('Gujarat',['24'],None),('Dadra & Nagar Haveli and Daman & Diu',['25','26'],None),
 ('Maharashtra',['27'],None),('Andhra Pradesh',['28'],lambda d: d not in TG),('Telangana',['28'],lambda d: d in TG),
 ('Karnataka',['29'],None),('Goa',['30'],None),('Lakshadweep',['31'],None),('Kerala',['32'],None),('Tamil Nadu',['33'],None),
 ('Puducherry',['34'],None),('Andaman & Nicobar Islands',['35'],None)]
FRAG = float(__import__("os").environ.get("FRAG","0.25"))
ATTR = ['pop','sc','st','lit','p06','m','f','urb','hi','mu','ch','si','bu','ja','ot']

def acs_per_pc(name):
    if name not in AC_NOW: return None
    n = NEW[name]; k = max(1, math.floor(1.5*AC_NOW[name]/n + 0.5))
    return k

# ---------- shared inputs
U = pd.read_parquet('units.parquet').set_index('shrid')
TV = pd.read_parquet('tvkey.parquet').drop_duplicates('tv')
K = pd.read_parquet('ackey.parquet')
ACN = pd.read_csv('shrug-con-keys-csv/ac08_name_key.csv', dtype=str).set_index('ac08_id')['ac08_name']
DC = pd.read_csv('dist_census.csv')
DC['oth'] = DC.Others_Religions + DC.Religion_Not_Stated
REL = {f'{int(r["District code"]):03d}': np.array([r.Hindus,r.Muslims,r.Christians,r.Sikhs,r.Buddhists,r.Jains,r.oth],float)/r.Population for _,r in DC.iterrows()}
PCOLD = gpd.read_file('pc2019.geojson')
DMAC = gpd.read_file('ac/India_AC.shp')
DMAC['key'] = DMAC.ST_CODE.astype(int).map('{:02d}'.format) + '-' + DMAC.AC_NO.astype(int).map('{:03d}'.format)
DMAC = DMAC.dissolve('key').reset_index()[['key','geometry']]

def title(s):
    s = str(s).split('(')[0].strip()
    return ' '.join(w.capitalize() for w in s.replace('_',' ').split())

# ---------- geometric split of one unit along an axis
def split_unit(g, axis, frac):
    """return (low, high) geometry so that area(low)/area(g)=frac, cutting perpendicular to axis"""
    minx, miny, maxx, maxy = g.bounds; A = g.area
    lo, hi = (minx, maxx) if axis == 0 else (miny, maxy)
    for _ in range(22):
        c = (lo+hi)/2
        b = box(minx-1, miny-1, c, maxy+1) if axis == 0 else box(minx-1, miny-1, maxx+1, c)
        if g.intersection(b).area/A < frac: lo = c
        else: hi = c
    c = (lo+hi)/2
    b1 = box(minx-1, miny-1, c, maxy+1) if axis == 0 else box(minx-1, miny-1, maxx+1, c)
    b2 = box(c, miny-1, maxx+1, maxy+1) if axis == 0 else box(minx-1, c, maxx+1, maxy+1)
    return g.intersection(b1), g.intersection(b2)

class Units:
    def __init__(self, geoms, vals, names, acold, cosl):
        self.g = list(geoms); self.v = [np.asarray(x, float) for x in vals]
        self.n = list(names); self.ac = list(acold); self.cosl = cosl
        self.c = [self._cen(x) for x in self.g]
    def _cen(self, g):
        p = g.representative_point() if not g.is_empty else None
        return (p.x*self.cosl, p.y) if p else (0, 0)
    def add(self, g, v, n, ac):
        self.g.append(g); self.v.append(v); self.n.append(n); self.ac.append(ac); self.c.append(self._cen(g)); return len(self.g)-1

from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import minimum_spanning_tree, depth_first_order, connected_components
from scipy.spatial import cKDTree
RNG = np.random.default_rng(2011)
DEBUG = []

def presplit(U_, live, maxpop):
    """cut units bigger than maxpop into grid cells (population shared by area)"""
    out = []
    for i in live:
        p = U_.v[i][0]
        if p <= maxpop: out.append(i); continue
        g = U_.g[i]; m = int(math.ceil(p/maxpop)); r = int(math.ceil(math.sqrt(m)))
        minx, miny, maxx, maxy = g.bounds; dx = (maxx-minx)/r; dy = (maxy-miny)/r
        cells = []
        for a in range(r):
            for b in range(r):
                c = g.intersection(box(minx+a*dx, miny+b*dy, minx+(a+1)*dx, miny+(b+1)*dy))
                if not c.is_empty and c.area > 0: cells.append(c)
        tot = sum(c.area for c in cells)
        for c in cells: out.append(U_.add(c, U_.v[i]*c.area/tot, U_.n[i], U_.ac[i]))
        U_.v[i] = U_.v[i]*0
    return out

def build_graph(U_, live):
    geoms = [U_.g[i] for i in live]
    tree = STRtree(geoms)
    a, b = tree.query([x.buffer(0.0003) for x in geoms], predicate='intersects')
    m = a < b; a, b = a[m], b[m]
    xy = np.array([U_.c[i] for i in live])
    n = len(live)
    # plus nearest neighbours: village maps have gaps in hill/forest areas
    kd0 = cKDTree(xy); kk = min(5, n)
    if n > 1:
        _, nb = kd0.query(xy, k=kk)
        ka = np.repeat(np.arange(n), kk-1); kb = nb[:, 1:].ravel()
        a = np.concatenate([a, ka]); b = np.concatenate([b, kb])
    # connect separate components (islands, gaps) by nearest neighbours
    while True:
        A = coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n))
        nc, lab = connected_components(A, directed=False)
        if nc <= 1: break
        big = np.bincount(lab).argmax(); ea, eb = [], []
        mainpts = np.where(lab == big)[0]; kd = cKDTree(xy[mainpts])
        for c in range(nc):
            if c == big: continue
            pts = np.where(lab == c)[0]; d, j = kd.query(xy[pts]); k = int(np.argmin(d))
            ea.append(pts[k]); eb.append(mainpts[j[k]])
        a = np.concatenate([a, ea]); b = np.concatenate([b, eb])
    return np.array(a), np.array(b), xy

def split_region(nodes, pop, ea, eb, xy, target, tries=int(__import__("os").environ.get("TRIES","30"))):
    """split connected node set into two connected parts, the first with ~target population.
    nodes: global node ids; returns boolean mask (True = first part)"""
    n = len(nodes); loc = -np.ones(len(xy), int); loc[nodes] = np.arange(n)
    keep = (loc[ea] >= 0) & (loc[eb] >= 0) if len(ea) else np.array([], bool)
    a = loc[ea[keep]]; b = loc[eb[keep]]
    p = pop[nodes]; tot = p.sum()
    d = np.hypot(*(xy[nodes][a]-xy[nodes][b]).T)+1e-9
    best = None
    for t in range(tries):
        w = d*RNG.uniform(0.5, 1.5, len(d))
        T = minimum_spanning_tree(coo_matrix((w, (a, b)), shape=(n, n)).tocsr())
        T = T + T.T
        root = int(RNG.integers(n))
        order, pred = depth_first_order(T, root, directed=False)
        if len(order) < n: DEBUG.append(('disconnected', n, len(order)))
        sub = p.copy()
        for v in order[::-1]:
            if pred[v] >= 0: sub[pred[v]] += sub[v]
        size = np.ones(n, int)
        for v in order[::-1]:
            if pred[v] >= 0: size[pred[v]] += size[v]
        pos = np.empty(n, int); pos[order] = np.arange(n)
        dev1 = np.abs(sub-target); dev2 = np.abs(sub-(tot-target))
        dev = np.minimum(dev1, dev2); dev[root] = np.inf
        cand = np.argsort(dev)[:4]
        for v in cand:
            mask = np.zeros(n, bool); mask[order[pos[v]:pos[v]+size[v]]] = True
            if dev2[v] < dev1[v]: mask = ~mask
            cut = int((mask[a] != mask[b]).sum())
            score = (round(dev[v]/max(target, 1)*200), cut)  # 0.5% buckets, then shortest border
            if best is None or score < best[0]: best = (score, mask)
    mask = repair(best[1], p, a, b, target, n)
    t1 = p[mask].sum(); DEBUG.append(('dev', round(abs(t1-target)/target*100,1), n))
    return mask

def _connected(sel, a, b, n):
    idx = np.where(sel)[0]
    if len(idx) <= 1: return True
    m = sel[a] & sel[b]
    A = coo_matrix((np.ones(m.sum()), (a[m], b[m])), shape=(n, n))
    nc, lab = connected_components(A, directed=False)
    return len(np.unique(lab[idx])) == 1

def repair(mask, p, a, b, target, n, tol=0.004):
    global RNG
    '''move boundary units from the over-full side to the other, keeping both sides connected'''
    for _ in range(int(__import__("os").environ.get("REP","400"))):
        t1 = p[mask].sum(); tot = p.sum(); diff = t1-target
        if abs(diff) <= tol*target: break
        heavy = mask if diff > 0 else ~mask; excess = abs(diff)
        bnd = np.unique(np.concatenate([a[heavy[a] & ~heavy[b]], b[heavy[b] & ~heavy[a]]]))
        bnd = bnd[p[bnd] <= excess*1.2]
        if not len(bnd): break
        RNG.shuffle(bnd); moved = False
        for batch in (bnd[:8], bnd[:1], bnd[1:2], bnd[2:3], bnd[3:4]):
            if not len(batch): continue
            batch = batch[np.cumsum(p[batch]) <= excess*1.2]
            if not len(batch): continue
            h2 = heavy.copy(); h2[batch] = False
            if _connected(h2, a, b, n):
                mask = h2 if diff > 0 else ~h2; moved = True; break
        if not moved: break
    return mask

def smooth(groups, pop, ea, eb, tol, passes=8):
    '''majority filter: move a border unit to the neighbouring seat that surrounds it most,
    if both seats stay within tol of their target and the donor stays connected around it'''
    n_all = len(pop); lab = -np.ones(n_all, int)
    for g_, ids in enumerate(groups): lab[ids] = g_
    cur = np.array([pop[ids].sum() for ids in groups], float)
    target = np.full(len(groups), cur.mean())
    m = (lab[ea] >= 0) & (lab[eb] >= 0)
    A = np.concatenate([ea[m], eb[m]]); Bv = np.concatenate([eb[m], ea[m]])
    order = np.argsort(A, kind='stable'); A = A[order]; Bv = Bv[order]
    start = np.searchsorted(A, np.arange(n_all)); end = np.searchsorted(A, np.arange(n_all), side='right')
    nbrs = lambda i: Bv[start[i]:end[i]]
    for _ in range(passes):
        moved = 0
        border = np.unique(A[lab[A] != lab[Bv]])
        for i in border:
            own = lab[i]; nb = nbrs(i); nl = lab[nb]
            cnt = np.bincount(nl, minlength=len(groups))
            b = int(np.argmax(cnt))
            if b == own or cnt[b] <= cnt[own] or cnt[b] < 2: continue
            if cur[own]-pop[i] < target[own]*(1-tol) or cur[b]+pop[i] > target[b]*(1+tol): continue
            same = nb[nl == own]
            if len(same) > 1:  # donor neighbours must stay linked without i
                sset = set(same.tolist()); seen = {same[0]}; stack = [same[0]]
                while stack:
                    x = stack.pop()
                    for y in nbrs(x):
                        if y in sset and y not in seen: seen.add(y); stack.append(y)
                if len(seen) < len(sset): continue
            lab[i] = b; cur[own] -= pop[i]; cur[b] += pop[i]; moved += 1
        if not moved: break
    return [np.where(lab == g_)[0] for g_ in range(len(groups))]

def partition(nodes, n, pop, ea, eb, xy, out):
    if n == 1: out.append(nodes); return
    n1 = n//2; target = pop[nodes].sum()*n1/n
    mask = split_region(nodes, pop, ea, eb, xy, target)
    partition(nodes[mask], n1, pop, ea, eb, xy, out); partition(nodes[~mask], n-n1, pop, ea, eb, xy, out)

def run(name, codes, dfilter):
    t0 = time.time()
    tb = pq.read_table('shrug-village-pc11.parquet', filters=[('pc11_s_id', 'in', codes)]).to_pandas()
    g = gpd.GeoDataFrame(tb, geometry=shapely.from_wkb(tb.geometry), crs=4326)
    g = g.merge(TV, left_on='pc11_tv_id', right_on='tv', how='inner')
    g = g[g.shrid.isin(U.index)]
    g['dist'] = U.loc[g.shrid, 'pc11_district_id'].values
    if dfilter: g = g[g['dist'].map(dfilter)]
    g = g[~g.geometry.is_empty & g.geometry.notna()].copy()
    g['geometry'] = shapely.make_valid(g.geometry.values)
    # fix tv pops so each shrid's tv pops add to the shrid PCA total; shrids w/o polygons fold into a neighbour unit
    us = U[U.index.isin(set(g.shrid)) | ((U.pc11_state_id.isin(codes)) & (U.pc11_district_id.map(dfilter) if dfilter else True))]
    s_tv = g.groupby('shrid').tvpop.sum()
    g['share'] = np.where(g.shrid.map(s_tv) > 0, g.tvpop/g.shrid.map(s_tv), 1/g.shrid.map(g.groupby('shrid').size()))
    A = U.loc[g.shrid]
    rel = np.vstack([REL.get(d, np.array([1,0,0,0,0,0,0.])) for d in g['dist']])
    base = np.column_stack([A['pop'], A.sc, A.st, A.lit, A.p06, A.m, A.f, A.urb]).astype(float) * g['share'].values[:, None]
    vals = np.column_stack([base, rel*base[:, :1]])
    missing = us[~us.index.isin(set(g.shrid))]
    # old AC (2008) per shrid: largest fragment
    kk = K[K.shrid.isin(set(g.shrid))].sort_values('w', ascending=False).drop_duplicates('shrid').set_index('shrid')['ac08_id']
    acold = g.shrid.map(kk).fillna('').values
    lat0 = float(g.geometry.iloc[:2000].centroid.y.mean()) if len(g) else 20
    names = [title(n) for n in g.tv_name]
    UN = Units(g.geometry.values, vals, names, acold, math.cos(math.radians(lat0)))
    # put population of shrids without polygons on the biggest unit of the same subdistrict (or district)
    if len(missing):
        sd = U.loc[g.shrid, 'pc11_subdistrict_id'].values
        for sh, r in missing.iterrows():
            cand = np.where(sd == r.pc11_subdistrict_id)[0]
            if not len(cand): cand = np.where(g['dist'].values == r.pc11_district_id)[0]
            if not len(cand): continue
            t = cand[np.argmax([UN.v[i][0] for i in cand])]
            rr = REL.get(r.pc11_district_id, np.array([1,0,0,0,0,0,0.]))
            UN.v[t] = UN.v[t] + np.concatenate([np.array([r['pop'], r.sc, r.st, r.lit, r.p06, r.m, r.f, r.urb], float), rr*r['pop']])
    # split very large towns along the 2008 MLA seats inside them. Those seats were drawn with equal
    # population (2001), so each piece gets population in proportion to the share of its seat that lies in the town.
    dm = DMAC[DMAC.key.str[:2].isin(codes)]
    dmt = STRtree(dm.geometry.values); dmA = dm.geometry.area.values
    big = [i for i in range(len(UN.g)) if UN.v[i][0] > 150000]
    for i in big:
        hits = dmt.query(UN.g[i], predicate='intersects')
        pieces = []
        for h in hits:
            x = UN.g[i].intersection(dm.geometry.values[h])
            if not x.is_empty and x.area > 0: pieces.append((x, '2008-' + dm.key.values[h], x.area/dmA[h]))
        if len(pieces) < 2: continue
        tot = sum(w for _, _, w in pieces); v = UN.v[i]
        for p, ac, w in pieces: UN.add(p, v*w/tot, UN.n[i], ac)
        UN.v[i] = v*0; UN.g[i] = shapely.Polygon()
    live = [i for i in range(len(UN.g)) if UN.v[i][0] > 0 and not UN.g[i].is_empty]
    npc = NEW[name]; k = acs_per_pc(name)
    seat_target = sum(UN.v[i][0] for i in live)/(npc*(k or 1))
    live = presplit(UN, live, max(2000, 0.04*seat_target))
    ea, eb, xy = build_graph(UN, live)
    pop = np.array([UN.v[i][0] for i in live])
    pcs = []; partition(np.arange(len(live)), npc, pop, ea, eb, xy, pcs)
    pcs = smooth(pcs, pop, ea, eb, 0.02)
    pc_of = [-1]*len(UN.g); ac_of = None
    for p, ids in enumerate(pcs):
        for j in ids: pc_of[live[j]] = p
    if k:
        ac_of = [-1]*len(UN.g); a = 0
        for p, ids in enumerate(pcs):
            sub = []; partition(ids, k, pop, ea, eb, xy, sub)
            if k > 1:
                loc = -np.ones(len(pop), int); loc[ids] = np.arange(len(ids))
                mm = (loc[ea] >= 0) & (loc[eb] >= 0)
                sub = [ids[x] for x in smooth([loc[x] for x in sub], pop[ids], loc[ea[mm]], loc[eb[mm]], 0.035)]
            for s_ in sub:
                for j in s_: ac_of[live[j]] = a
                a += 1
    return dict(name=name, UN=UN, pc_of=pc_of, ac_of=ac_of, k=k, npc=npc, secs=time.time()-t0, nunits=len(live))

if __name__ == '__main__':
    import pickle
    want = sys.argv[1:]
    for name, codes, df in GROUPS:
        if want and name not in want: continue
        r = run(name, codes, df)
        UNd = r['UN']; pickle.dump(dict(r, UN=dict(g=shapely.to_wkb(np.array(UNd.g, dtype=object)), v=np.vstack(UNd.v), n=UNd.n, ac=UNd.ac)), open(f'out/{name}.pkl', 'wb'))
        UN = r['UN']; pc = np.array(r['pc_of'])
        pops = np.array([sum(UN.v[i][0] for i in range(len(UN.g)) if pc[i] == p) for p in range(r['npc'])])
        msg = f"{name}: {r['nunits']} units, {r['npc']} PCs pop {pops.min():,.0f}-{pops.max():,.0f} (dev {100*(pops.max()-pops.min())/pops.mean():.1f}%)"
        if r['ac_of']:
            ac = np.array(r['ac_of']); na = r['npc']*r['k']
            ap = np.bincount(ac[ac >= 0], weights=[UN.v[i][0] for i in range(len(UN.g)) if ac[i] >= 0], minlength=na)
            msg += f", {na} ACs pop {ap.min():,.0f}-{ap.max():,.0f} (max dev {100*np.abs(ap/ap.mean()-1).max():.1f}%)"
        print(msg, f"{r['secs']:.0f}s", flush=True)
        dc=[d for d in DEBUG if d[0]=='disconnected']; dv=sorted([d[1] for d in DEBUG if d[0]=='dev'])
        print('  disconnected trees:',len(dc),dc[:3],' split devs % worst:',dv[-6:]); DEBUG.clear()
