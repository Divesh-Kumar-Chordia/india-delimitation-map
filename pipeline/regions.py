"""Region-wise share of MP/MLA seats before (2008 seats) and after (projected), per state, on Census 2011 population."""
import pickle, json, numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.strtree import STRtree
import build as B

R = {
'Uttar Pradesh': {'Western UP':['Saharanpur','Muzaffarnagar','Meerut','Baghpat','Ghaziabad','Gautam Buddha Nagar','Bulandshahr','Aligarh','Mahamaya Nagar','Mathura','Agra','Firozabad','Mainpuri','Etah','Kanshiram Nagar','Etawah'],
  'Rohilkhand':['Bijnor','Moradabad','Rampur','Jyotiba Phule Nagar','Budaun','Bareilly','Pilibhit','Shahjahanpur'],
  'Awadh (Central UP)':['Kheri','Sitapur','Hardoi','Unnao','Lucknow','Rae Bareli','Bara Banki','Farrukhabad','Kannauj','Auraiya','Kanpur Dehat','Kanpur Nagar','Fatehpur','Sultanpur','Faizabad','Ambedkar Nagar','Pratapgarh','Bahraich','Shrawasti','Balrampur','Gonda'],
  'Bundelkhand':['Jalaun','Jhansi','Lalitpur','Hamirpur','Mahoba','Banda','Chitrakoot'],
  'Purvanchal (Eastern UP)':['Kaushambi','Allahabad','Siddharthnagar','Basti','Sant Kabir Nagar','Mahrajganj','Gorakhpur','Kushinagar','Deoria','Azamgarh','Mau','Ballia','Jaunpur','Ghazipur','Chandauli','Varanasi','Sant Ravidas Nagar (Bhadohi)','Mirzapur','Sonbhadra']},
'Maharashtra': {'Mumbai':['Mumbai','Mumbai Suburban'],'Konkan':['Thane','Raigarh','Ratnagiri','Sindhudurg'],
  'Western Maharashtra':['Pune','Satara','Sangli','Kolhapur','Solapur'],'North Maharashtra':['Nashik','Dhule','Nandurbar','Jalgaon','Ahmadnagar'],
  'Marathwada':['Aurangabad','Jalna','Bid','Latur','Osmanabad','Nanded','Hingoli','Parbhani'],
  'Vidarbha':['Buldana','Akola','Washim','Amravati','Yavatmal','Wardha','Nagpur','Bhandara','Gondiya','Gadchiroli','Chandrapur']},
'Karnataka': {'Bengaluru (urban)':['Bangalore'],'Old Mysore (south)':['Bangalore Rural','Ramanagara','Kolar','Chikkaballapura','Tumkur','Mandya','Mysore','Chamarajanagar','Hassan'],
  'Malnad & central':['Shimoga','Chikmagalur','Kodagu','Chitradurga','Davanagere'],'Coastal Karnataka':['Dakshina Kannada','Udupi','Uttara Kannada'],
  'Kittur Karnataka':['Belgaum','Bagalkot','Bijapur','Dharwad','Gadag','Haveri'],'Kalyana Karnataka':['Bidar','Gulbarga','Yadgir','Raichur','Koppal','Bellary']},
'Bihar': {'Tirhut & Saran':['Pashchim Champaran','Purba Champaran','Sheohar','Sitamarhi','Muzaffarpur','Vaishali','Gopalganj','Siwan','Saran'],
  'Mithila & Kosi':['Madhubani','Darbhanga','Samastipur','Supaul','Saharsa','Madhepura'],'Seemanchal':['Araria','Kishanganj','Purnia','Katihar'],
  'Anga & Munger':['Bhagalpur','Banka','Munger','Lakhisarai','Sheikhpura','Jamui','Khagaria','Begusarai'],
  'Magadh & Patna':['Patna','Nalanda','Gaya','Nawada','Jehanabad','Arwal','Aurangabad'],'Bhojpur (Shahabad)':['Bhojpur','Buxar','Kaimur (Bhabua)','Rohtas']},
'Madhya Pradesh': {'Gwalior–Chambal':['Sheopur','Morena','Bhind','Gwalior','Datia','Shivpuri','Guna','Ashoknagar'],'Bundelkhand':['Tikamgarh','Chhatarpur','Panna','Sagar','Damoh'],
  'Vindhya (Baghelkhand)':['Satna','Rewa','Sidhi','Singrauli','Shahdol','Anuppur','Umaria'],
  'Malwa':['Neemuch','Mandsaur','Ratlam','Ujjain','Shajapur','Dewas','Indore','Rajgarh','Dhar','Jhabua','Alirajpur'],
  'Nimar':['Khargone (West Nimar)','Barwani','Khandwa (East Nimar)','Burhanpur'],'Bhopal–Narmadapuram':['Bhopal','Sehore','Raisen','Vidisha','Betul','Harda','Hoshangabad'],
  'Mahakoshal':['Katni','Jabalpur','Narsimhapur','Dindori','Mandla','Chhindwara','Seoni','Balaghat']},
'Rajasthan': {'Jaipur division':['Jaipur','Dausa','Sikar','Jhunjhunun','Alwar'],'Bharatpur division':['Bharatpur','Dhaulpur','Karauli','Sawai Madhopur'],
  'Ajmer division':['Ajmer','Bhilwara','Nagaur','Tonk'],'Jodhpur division':['Jodhpur','Barmer','Jaisalmer','Jalor','Pali','Sirohi'],
  'Bikaner division':['Bikaner','Churu','Ganganagar','Hanumangarh'],'Udaipur division':['Udaipur','Banswara','Dungarpur','Chittaurgarh','Pratapgarh','Rajsamand'],
  'Kota division':['Kota','Bundi','Baran','Jhalawar']},
'Gujarat': {'Kutch':['Kachchh'],'North Gujarat':['Banas Kantha','Patan','Mahesana','Sabar Kantha','Gandhinagar'],
  'Central Gujarat':['Ahmadabad','Anand','Kheda','Panch Mahals','Dohad','Vadodara'],'Saurashtra':['Surendranagar','Rajkot','Jamnagar','Porbandar','Junagadh','Amreli','Bhavnagar'],
  'South Gujarat':['Narmada','Bharuch','The Dangs','Navsari','Valsad','Surat','Tapi']},
'West Bengal': {'North Bengal':['Darjiling','Jalpaiguri','Koch Bihar','Uttar Dinajpur','Dakshin Dinajpur','Maldah'],'Murshidabad & Nadia':['Murshidabad','Nadia'],
  'Kolkata metro':['Kolkata','North Twenty Four Parganas','South Twenty Four Parganas','Haora','Hugli'],
  'Rarh & Jangalmahal (west)':['Birbhum','Barddhaman','Bankura','Puruliya','Paschim Medinipur','Purba Medinipur']},
'Tamil Nadu': {'Chennai metro':['Chennai','Thiruvallur','Kancheepuram'],'North TN':['Vellore','Tiruvannamalai','Viluppuram','Cuddalore','Krishnagiri','Dharmapuri'],
  'West TN (Kongu)':['Salem','Namakkal','Erode','The Nilgiris','Coimbatore','Tiruppur','Karur'],
  'Central TN (Cauvery delta)':['Tiruchirappalli','Perambalur','Ariyalur','Thanjavur','Thiruvarur','Nagapattinam','Pudukkottai'],
  'South TN':['Madurai','Theni','Dindigul','Virudhunagar','Sivaganga','Ramanathapuram','Thoothukkudi','Tirunelveli','Kanniyakumari']},
'Andhra Pradesh': {'North Coastal (Uttarandhra)':['Srikakulam','Vizianagaram','Visakhapatnam'],'Godavari–Krishna':['East Godavari','West Godavari','Krishna','Guntur'],
  'South Coastal':['Prakasam','Sri Potti Sriramulu Nellore'],'Rayalaseema':['Kurnool','Anantapur','Y.S.R.','Chittoor']},
'Telangana': {'Hyderabad metro':['Hyderabad','Rangareddy'],'North Telangana':['Adilabad','Nizamabad','Karimnagar','Medak','Warangal'],'South Telangana':['Mahbubnagar','Nalgonda','Khammam']},
'Odisha': {'Northern Odisha':['Sambalpur','Bargarh','Jharsuguda','Debagarh','Sundargarh','Kendujhar','Anugul','Balangir','Subarnapur'],
  'Central (coastal) Odisha':['Baleshwar','Bhadrak','Cuttack','Dhenkanal','Jagatsinghapur','Jajapur','Kendrapara','Khordha','Mayurbhanj','Nayagarh','Puri'],
  'Southern Odisha':['Baudh','Gajapati','Ganjam','Kalahandi','Kandhamal','Koraput','Malkangiri','Nabarangapur','Nuapada','Rayagada']},
'Kerala': {'Malabar (north)':['Kasaragod','Kannur','Wayanad','Kozhikode','Malappuram','Palakkad'],'Central (Kochi)':['Thrissur','Ernakulam','Idukki','Kottayam'],
  'Travancore (south)':['Alappuzha','Pathanamthitta','Kollam','Thiruvananthapuram']},
'Assam': {'Lower Assam':['Kokrajhar','Dhubri','Goalpara','Barpeta','Bongaigaon','Chirang','Kamrup','Kamrup Metropolitan','Nalbari','Baksa'],
  'North Bank':['Darrang','Udalguri','Sonitpur','Lakhimpur','Dhemaji'],'Central Assam':['Nagaon','Morigaon'],
  'Upper Assam':['Tinsukia','Dibrugarh','Sivasagar','Jorhat','Golaghat'],'Hill districts':['Karbi Anglong','Dima Hasao'],'Barak Valley':['Cachar','Karimganj','Hailakandi']},
'Jharkhand': {'Palamu':['Garhwa','Palamu','Latehar'],'North Chotanagpur':['Chatra','Kodarma','Giridih','Dhanbad','Bokaro','Hazaribagh','Ramgarh'],
  'South Chotanagpur':['Ranchi','Khunti','Gumla','Simdega','Lohardaga'],'Kolhan':['Purbi Singhbhum','Pashchimi Singhbhum','Saraikela-Kharsawan'],
  'Santhal Pargana':['Deoghar','Godda','Sahibganj','Pakur','Dumka','Jamtara']},
'Chhattisgarh': {'Surguja (north)':['Koriya','Surguja','Jashpur'],'Bilaspur':['Bilaspur','Korba','Janjgir - Champa','Raigarh'],'Raipur':['Raipur','Mahasamund','Dhamtari'],
  'Durg':['Durg','Rajnandgaon','Kabeerdham'],'Bastar (south)':['Uttar Bastar Kanker','Bastar','Narayanpur','Dakshin Bastar Dantewada','Bijapur']},
'Punjab': {'Majha':['Amritsar','Tarn Taran','Gurdaspur'],'Doaba':['Jalandhar','Kapurthala','Hoshiarpur','Shahid Bhagat Singh Nagar'],
  'Malwa':['Ludhiana','Moga','Firozpur','Muktsar','Faridkot','Bathinda','Mansa','Patiala','Rupnagar','Sahibzada Ajit Singh Nagar','Sangrur','Barnala','Fatehgarh Sahib']},
'Haryana': {'Ambala division':['Panchkula','Ambala','Yamunanagar','Kurukshetra','Kaithal'],'Rohtak division':['Rohtak','Jhajjar','Sonipat','Panipat','Karnal'],
  'Hisar division':['Hisar','Jind','Fatehabad','Sirsa','Bhiwani'],'Gurgaon division (NCR south)':['Gurgaon','Faridabad','Palwal','Mewat','Rewari','Mahendragarh']},
'Jammu & Kashmir': {'Kashmir':['Kupwara','Badgam','Baramula','Bandipore','Srinagar','Ganderbal','Pulwama','Shupiyan','Anantnag','Kulgam'],
  'Jammu':['Punch','Rajouri','Kathua','Doda','Ramban','Kishtwar','Udhampur','Reasi','Jammu','Samba']},
'Uttarakhand': {'Hills':['Uttarkashi','Chamoli','Rudraprayag','Tehri Garhwal','Garhwal','Pithoragarh','Bageshwar','Almora','Champawat'],'Plains':['Dehradun','Hardwar','Udham Singh Nagar','Nainital']},
'Himachal Pradesh': {'Kangra division':['Chamba','Kangra','Una'],'Mandi division':['Bilaspur','Hamirpur','Kullu','Lahul AND Spiti','Mandi'],'Shimla division':['Kinnaur','Shimla','Sirmaur','Solan']},
}

DC = pd.read_csv('dist_census.csv'); dname = {int(r['District code']): r['District name'] for _, r in DC.iterrows()}
DIST = gpd.read_file('dist/2011_Dist.shp'); DIST = DIST[DIST.censuscode > 0].reset_index(drop=True)
DTREE = STRtree(DIST.geometry.values)
PCOLD = gpd.read_file('pc2019.geojson'); PTREE = STRtree(PCOLD.geometry.values)
ACTREE = STRtree(B.DMAC.geometry.values)

out = {}; GEO = []
import re
slug = lambda x: re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')
for name, codes, df in B.GROUPS:
    LAST = []
    r = pickle.load(open(f'out/{name}.pkl', 'rb'))
    D = r['UN']; G = shapely.from_wkb(D['g']); V = D['v']; AC = list(D['ac'])
    pcof = np.array(r['pc_of']); acof = np.array(r['ac_of']) if r['ac_of'] else None
    live = np.where(pcof >= 0)[0]; pop = V[:, 0]
    pts = shapely.points([(G[i].representative_point().x, G[i].representative_point().y) for i in live])
    # district of each unit, among this state's own districts only
    m = DIST.ST_CEN_CD.map(lambda x: f'{int(x):02d}').isin(codes)
    if df: m &= DIST.censuscode.map(lambda c: df(f'{int(c):03d}'))
    SD = DIST[m].reset_index(drop=True); st_tree = STRtree(SD.geometry.values)
    dist = np.full(len(G), -1)
    nn = st_tree.query_nearest(pts, all_matches=False); dist[live[nn[0]]] = SD.censuscode.values[nn[1]]
    # old MP seat of each unit, among this state's own 2019 seats only
    fixst = {'Orissa':'Odisha','Daman & Diu':'Dadra & Nagar Haveli and Daman & Diu','Dadra & Nagar Haveli':'Dadra & Nagar Haveli and Daman & Diu','Andaman & Nicobar':'Andaman & Nicobar Islands'}
    pst = np.array([('Ladakh' if n == 'Ladakh' else fixst.get(x, x)) for n, x in zip(PCOLD.pc_name, PCOLD.st_name)])
    cand = np.where(pst == name)[0]; ctree = STRtree(PCOLD.geometry.values[cand])
    oldpc = np.full(len(G), -1)
    nn = ctree.query_nearest(pts, all_matches=False); oldpc[live[nn[0]]] = cand[nn[1]]
    dm = B.DMAC[B.DMAC.key.str[:2].isin(codes)].reset_index(drop=True)
    if name != 'Gujarat' and len(dm) and r['ac_of']:
        nn = STRtree(dm.geometry.values).query_nearest(pts, all_matches=False)
        for u, p_ in zip(nn[0], nn[1]): AC[live[u]] = '2008-' + dm.key.iloc[p_]
    noac = [i for i in live if not AC[i]]
    if noac:
        rp = shapely.points([(G[i].representative_point().x, G[i].representative_point().y) for i in noac])
        a_, b_ = ACTREE.query(rp, predicate='within')
        for u, p_ in zip(a_, b_): AC[noac[u]] = '2008-' + B.DMAC.key.iloc[p_]
    regmap = R.get(name)
    def region(code):
        dn = dname.get(int(code), str(code))
        if regmap:
            for rg, ds in regmap.items():
                if dn in ds: return rg
            return 'Other'
        return dn
    reg = np.array([region(dist[i]) if i in set() or dist[i] >= 0 else 'Other' for i in range(len(G))], dtype=object)
    regs = sorted(set(reg[live]), key=lambda x: (list(regmap).index(x) if regmap and x in regmap else 99, x))
    def seat_eq(assign, ids):
        """seat-equivalents per region (fractional) and seats whose majority lies in each region"""
        a = assign[ids]; p = pop[ids]; rr = reg[ids]
        seats = np.unique(a[a >= 0]) if a.dtype != object else np.unique(a[a != ''])
        sp = {s: 0.0 for s in seats}
        for s, x in zip(a, p):
            if s in sp: sp[s] += x
        med = np.median(list(sp.values())) if sp else 0
        sp = {s: v for s, v in sp.items() if v >= 0.05*med}; seats = list(sp)
        eq = {g: 0.0 for g in regs}; cnt = {g: 0 for g in regs}; byseat = {}
        for s, x, g in zip(a, p, rr):
            if s in sp and sp[s] > 0:
                eq[g] += x/sp[s]; byseat.setdefault(s, {}); byseat[s][g] = byseat[s].get(g, 0)+x
        maj = {}
        for s, d in byseat.items():
            g = max(d, key=d.get); cnt[g] += 1; maj.setdefault(g, []).append(s)
        LAST.append(maj)
        return eq, cnt, len(seats)
    res = []
    mp_old, mpc_old, nmo = seat_eq(oldpc, live)
    mp_new, mpc_new, nmn = seat_eq(pcof, live)
    ac_old = ac_new = None
    if acof is not None:
        ac_old, acc_old, nao = seat_eq(np.array(AC, dtype=object), live)
        ac_new, acc_new, nan_ = seat_eq(acof, live)
    tot = pop[live].sum()
    sl = slug(name)
    ids_of = {'mo': lambda s: f'old-{int(PCOLD.pc_id[s])}', 'mn': lambda s: f'{sl}-{int(s)+1}', 'ao': lambda s: f'old-{s}', 'an': lambda s: f'{sl}-a{int(s)+1}'}
    keys = ['mo', 'mn'] + (['ao', 'an'] if acof is not None else [])
    MAJ = dict(zip(keys, LAST))
    # region outlines from 2011 districts
    for g in regs:
        if regmap: dsel = [c for c in SD.censuscode if region(c) == g]
        else: dsel = [c for c in SD.censuscode if dname.get(int(c)) == g]
        gg = shapely.union_all(shapely.make_valid(SD.geometry[SD.censuscode.isin(dsel)].values))
        gg = shapely.simplify(gg, 0.008, preserve_topology=True); gg = shapely.set_precision(gg, 0.001)
        gg = shapely.orient_polygons(gg, exterior_cw=True)
        GEO.append(dict(type='Feature', geometry=shapely.geometry.mapping(gg), properties=dict(s=name, r=g)))
    for g in regs:
        ids = live[reg[live] == g]; pg = pop[ids].sum()
        dl = sorted({dname.get(int(c), str(c)) for c in set(dist[ids])})
        row = dict(r=g, pop=int(pg), ps=round(100*pg/tot, 2), d=dl,
                   mo=round(mp_old[g], 2), mn=round(mp_new[g], 2), mos=round(100*mp_old[g]/nmo, 2), mns=round(100*mp_new[g]/nmn, 2),
                   mco=mpc_old[g], mcn=mpc_new[g])
        if ac_old is not None:
            row.update(ao=round(ac_old[g], 2), an=round(ac_new[g], 2), aos=round(100*ac_old[g]/nao, 2), ans=round(100*ac_new[g]/nan_, 2),
                       aco=acc_old[g], acn=acc_new[g])
        row['seats'] = {k: [ids_of[k](x) for x in MAJ[k].get(g, [])] for k in keys}
        res.append(row)
    out[name] = dict(regions=res, mpOld=nmo, mpNew=nmn, acOld=(nao if acof is not None else None), acNew=(nan_ if acof is not None else None),
                     named=bool(regmap))
    print(name, [(x['r'], x['mos'], x['mns']) for x in res][:6], flush=True)
json.dump(out, open('../site/data/regions.json', 'w'), separators=(',', ':'))
json.dump(dict(type='FeatureCollection', features=GEO), open('../site/data/regions_geo.json', 'w'), separators=(',', ':'))
print('done')
