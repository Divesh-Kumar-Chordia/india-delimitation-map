import pandas as pd, numpy as np
cols=['shrid2','pc11_pca_tot_p','pc11_pca_p_sc','pc11_pca_p_st','pc11_pca_p_lit','pc11_pca_p_06','pc11_pca_tot_m','pc11_pca_tot_f','pc11_pca_no_hh']
P=pd.read_csv('shrug-pca11-csv/pc11_pca_clean_shrid.csv',usecols=cols)
P=P.rename(columns={'shrid2':'shrid','pc11_pca_tot_p':'pop','pc11_pca_p_sc':'sc','pc11_pca_p_st':'st','pc11_pca_p_lit':'lit','pc11_pca_p_06':'p06','pc11_pca_tot_m':'m','pc11_pca_tot_f':'f','pc11_pca_no_hh':'hh'})
D=pd.read_csv('pckeys/shrid_pc11dist_key.csv',dtype=str).rename(columns={'shrid2':'shrid'}).drop_duplicates('shrid')
SD=pd.read_csv('pckeys/shrid_pc11subdist_key.csv',dtype=str).rename(columns={'shrid2':'shrid'}).drop_duplicates('shrid')
P=P.merge(D,on='shrid',how='left').merge(SD[['shrid','pc11_subdistrict_id']],on='shrid',how='left')
print('missing district',P.pc11_district_id.isna().sum(), P[P.pc11_district_id.isna()]['pop'].sum())
# urban: shrid composed of towns
U=pd.read_csv('pckeys/pc11u_shrid_key.csv',dtype={'shrid2':str})
upop=U.groupby('shrid2').pc11_pca_tot_p.sum()
P['urb']=P.shrid.map(upop).fillna(0).clip(upper=P['pop'])
# old AC (2008) with fragment weights
K=pd.read_csv('shrug-con-keys-csv/shrid_frag_con08_key.csv',usecols=['shrid2','ac08_id','fragment_wt_con08_norm']).rename(columns={'shrid2':'shrid','fragment_wt_con08_norm':'w'})
K.to_parquet('ackey.parquet')
P.to_parquet('units.parquet')
print(len(P),P['pop'].sum(), P.groupby('pc11_state_id')['pop'].sum().head(40).to_dict())
# tv -> shrid for polygon join
R=pd.read_csv('pckeys/pc11r_shrid_key.csv',dtype=str)[['shrid2','pc11_village_id']].rename(columns={'pc11_village_id':'tv'})
T=pd.read_csv('pckeys/pc11u_shrid_key.csv',dtype=str)[['shrid2','pc11_town_id']].rename(columns={'pc11_town_id':'tv'})
pd.concat([R,T]).rename(columns={'shrid2':'shrid'}).to_parquet('tvkey.parquet')
print('tv keys',len(R),len(T))
