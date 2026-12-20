import pandas as pd, numpy as np
from pyproj import Transformer
import geopandas as gpd
d=pd.read_csv('listings_coords.csv',encoding='utf-8-sig')
d['coord_check']=d.coord_status
d['coord_status']=np.where(d.coord_check=='VERIFIED','USER_PROVIDED','APPROX_MAHALLE')
d['unit_tl_m2']=d.fiyat_tl/d.m2
t=Transformer.from_crs(4326,32635,always_xy=True)
d['x'],d['y']=t.transform(d.lon.values,d.lat.values)
cx,cy=t.transform(28.248,41.074)  # Silivri centre (approx.)
d['dist_centre_km']=np.hypot(d.x-cx,d.y-cy)/1000
d['log_m2']=np.log(d.m2)
d['listing_age_days']=(pd.Timestamp('2026-12-20')-pd.to_datetime(d.ilan_tarihi)).dt.days
im=d.imar_durumu.fillna('Belirtilmemiş')
for k,n in {'Villa':'imar_villa','Konut':'imar_konut','Tarla':'imar_tarla'}.items(): d[n]=(im==k).astype(int)
d['imar_ticari']=im.str.contains('Ticari').astype(int)
d['imar_bag']=im.str.contains('Bağ|Bahçe|Arazi|Zeytinlik',regex=True).astype(int)
d['kaks_emsal']=pd.to_numeric(d.kaks_emsal,errors='coerce');d['gabari']=pd.to_numeric(d.gabari,errors='coerce')
d['kaks_missing']=d.kaks_emsal.isna().astype(int);d['gabari_missing']=d.gabari.isna().astype(int)
d['tapu_hisseli']=d.tapu_durumu.fillna('').str.contains('Hisseli').astype(int)
d['kimden_owner']=(d.kimden=='Sahibinden').astype(int)
d.to_csv('proj/data/regression_dataset_full.csv',index=False,encoding='utf-8-sig')
pub=d[['ilan_no','lat','lon','x','y','unit_tl_m2','m2','fiyat_tl','imar_durumu','ilan_tarihi','coord_status','coord_check']]
pub.drop(columns=['ilan_no']).to_csv('proj/data/value_points_public.csv',index=False,encoding='utf-8-sig')
g=gpd.GeoDataFrame(pub.drop(columns=['ilan_no']),geometry=gpd.points_from_xy(d.lon,d.lat),crs=4326)
g.to_file('proj/data/value_points.gpkg',driver='GPKG')
print(d.shape,d.unit_tl_m2.describe().round(0).to_dict())
