"""After export: rename city corporations, rebuild any seat shape that simplification collapsed."""
import json, glob, re, pickle, numpy as np, shapely, os
os.chdir('/home/claude/site/data')
rep = {'Dmc':'Delhi','Bbmp':'Bengaluru','Greater Mumbai':'Mumbai','Greater Hyderabad':'Hyderabad','Ndmc':'New Delhi'}
for f in glob.glob('*.json')+glob.glob('st/*.json'):
    s = open(f).read(); o = s
    for a, b in rep.items(): s = re.sub(r'"%s( [IVX]+)?"' % a, lambda m: '"'+b+(m.group(1) or '')+'"', s)
    if s != o: open(f, 'w').write(s); print('renamed', f)
import sys; sys.path.insert(0, '/home/claude/raw'); os.chdir('/home/claude/raw')
import build as B
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
for name, codes, df in B.GROUPS:
    for kind in ('st', 'pc'):
        fn = f'../site/data/st/{slug(name)}.json' if kind == 'st' else '../site/data/pc_new.json'
        if not os.path.exists(fn): continue
        d = json.load(open(fn)); feats = d['acNew']+d['acOld'] if kind == 'st' else d['features']
        empty = [f for f in feats if f['properties'].get('s', name) == name and (not f['geometry']['coordinates'])]
        if not empty: continue
        r = pickle.load(open(f'out/{name}.pkl', 'rb')); G = shapely.from_wkb(r['UN']['g'])
        for f in empty:
            p = f['properties']; pid = p['id']
            if pid.startswith('old-'):
                k = pid[4+5:]; m = B.DMAC[B.DMAC.key == k]
                g = m.geometry.iloc[0] if len(m) else None
            elif kind == 'st':
                ac = np.array(r['ac_of']); g = shapely.union_all(G[ac == p['no']-1]) if (ac == p['no']-1).any() else None
            else:
                pc = np.array(r['pc_of']); g = shapely.union_all(G[pc == p['no']-1])
            if g is None: continue
            g = shapely.simplify(g.buffer(0.0003).buffer(-0.0002), 0.001, preserve_topology=True)
            f['geometry'] = shapely.geometry.mapping(shapely.orient_polygons(g, exterior_cw=True)); print('rebuilt', name, p['n'])
        json.dump(d, open(fn, 'w'), separators=(',', ':'))
