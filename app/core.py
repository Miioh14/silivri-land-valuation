"""Shared logic: feature engineering, training, spatial CV. Standalone (no GEE / Google calls)."""
import json, datetime as dt
import numpy as np, pandas as pd
from pyproj import Transformer
from pathlib import Path
from xgboost import XGBRegressor
from sklearn.model_selection import GroupKFold
from sklearn.metrics import r2_score, mean_squared_error

GEE_FEATS=['ndvi','ndbi','mndwi','viirs','elevation','slope','built_s']
OSM_FEATS=['dist_schools_m','dist_hospitals_m','dist_parks_m','dist_main_roads_m','dist_transport_m','dist_coast_m']
OSM_FILE=Path(__file__).parent/'osm_layers.npz'
OSM_AVAILABLE=OSM_FILE.exists()   # created by scripts/osm_features.py; without it the model keeps its 23 features
BASE_FEATS=['log_m2','imar_villa','imar_konut','imar_tarla','imar_ticari','imar_bag','kaks_emsal','gabari',
       'kaks_missing','gabari_missing','tapu_hisseli','kimden_owner','listing_age_days','x','y','dist_centre_km']+GEE_FEATS
FEATS=BASE_FEATS+(OSM_FEATS if OSM_AVAILABLE else [])
TEMPLATE_COLS=['lat','lon','m2','fiyat_tl','imar_durumu','ilan_tarihi','kaks_emsal','gabari','tapu_durumu','kimden']
MODEL_PARAMS=dict(n_estimators=300,max_depth=6,learning_rate=0.03,subsample=0.7,colsample_bytree=0.9,random_state=0,n_jobs=2,verbosity=0)
ALGO='XGBoost'
_T=Transformer.from_crs(4326,32635,always_xy=True)
CX,CY=_T.transform(28.248,41.074)           # approx. Silivri centre
REF_DATE=pd.Timestamp('2026-12-20')
BOUNDS=dict(lat=(41.03,41.70),lon=(27.80,28.60))

# ---- Earth Engine layers, exported once at 30 m (no Earth Engine call at run time) ----
_G=None
def _gee():
    global _G
    if _G is None:
        z=np.load(Path(__file__).parent/'gee_layers.npz')
        L=z['layers'].astype('float32');o=z['origin']
        _G=(L,float(o[0]),float(o[1]),float(o[2]),np.nanmedian(L.reshape(L.shape[0],-1),axis=1))
    return _G

def sample_gee(x,y):
    """Value of the 7 Earth Engine layers at UTM 35N coordinates; outside the raster, the raster median."""
    L,x0,y1,res,med=_gee()
    x=np.asarray(x,float);y=np.asarray(y,float)
    c=np.floor((x-x0)/res).astype(int);r=np.floor((y1-y)/res).astype(int)
    ok=(c>=0)&(c<L.shape[2])&(r>=0)&(r<L.shape[1])
    out={}
    for i,n in enumerate(GEE_FEATS):
        v=np.full(len(x),med[i],dtype='float32');v[ok]=L[i][r[ok],c[ok]];out[n]=v
    return out

# ---- OpenStreetMap distance layers (metres), same 30 m grid, built once by scripts/osm_features.py ----
_O=None
def sample_osm(x,y,force_reload=False):
    """Distance in metres to the nearest school, hospital, park, main road, transport stop and coastline.
    Outside the raster the raster median is used (same rule as the Earth Engine layers)."""
    global _O
    if _O is None or force_reload:
        z=np.load(OSM_FILE);L=z['layers'].astype('float32');o=z['origin']
        _O=(L,float(o[0]),float(o[1]),float(o[2]),np.median(L.reshape(L.shape[0],-1),axis=1),[str(n) for n in z['names']])
    L,x0,y1,res,med,names=_O
    x=np.asarray(x,float);y=np.asarray(y,float)
    c=np.floor((x-x0)/res).astype(int);r=np.floor((y1-y)/res).astype(int)
    ok=(c>=0)&(c<L.shape[2])&(r>=0)&(r<L.shape[1])
    out={}
    for n in OSM_FEATS:
        i=names.index(n);v=np.full(len(x),med[i],dtype='float32');v[ok]=L[i][r[ok],c[ok]];out[n]=v
    return out

def add_features(d):
    d=d.copy()
    d['x'],d['y']=_T.transform(d.lon.values,d.lat.values)
    d['dist_centre_km']=np.hypot(d.x-CX,d.y-CY)/1000
    for k,v in sample_gee(d.x.values,d.y.values).items(): d[k]=v
    if OSM_AVAILABLE:
        for k,v in sample_osm(d.x.values,d.y.values).items(): d[k]=v
    d['log_m2']=np.log(d.m2.astype(float))
    d['listing_age_days']=(REF_DATE-pd.to_datetime(d.ilan_tarihi,errors='coerce')).dt.days.fillna(0)
    im=d.imar_durumu.fillna('').astype(str)
    d['imar_villa']=(im=='Villa').astype(int);d['imar_konut']=(im=='Konut').astype(int);d['imar_tarla']=(im=='Tarla').astype(int)
    d['imar_ticari']=im.str.contains('Ticari').astype(int)
    d['imar_bag']=im.str.contains('Bağ|Bahçe|Arazi|Zeytinlik',regex=True).astype(int)
    d['kaks_emsal']=pd.to_numeric(d.kaks_emsal,errors='coerce');d['gabari']=pd.to_numeric(d.gabari,errors='coerce')
    d['kaks_missing']=d.kaks_emsal.isna().astype(int);d['gabari_missing']=d.gabari.isna().astype(int)
    d['tapu_hisseli']=d.tapu_durumu.fillna('').astype(str).str.contains('Hisseli').astype(int)
    d['kimden_owner']=(d.kimden.fillna('')=='Sahibinden').astype(int)
    return d

def validate(df):
    """Return (clean_df, list_of_error_strings)."""
    errs=[];miss=[c for c in TEMPLATE_COLS if c not in df.columns]
    if miss: return None,[f'Missing columns: {miss}']
    df=df[TEMPLATE_COLS].copy()
    for c in ['lat','lon','m2','fiyat_tl']: df[c]=pd.to_numeric(df[c],errors='coerce')
    bad=df[['lat','lon','m2','fiyat_tl']].isna().any(axis=1)
    if bad.any(): errs.append(f'{int(bad.sum())} rows with missing/non-numeric lat, lon, m2 or fiyat_tl removed (rows: {list(df.index[bad][:10])})')
    out=~df.lat.between(*BOUNDS['lat'])|~df.lon.between(*BOUNDS['lon'])
    if (out&~bad).any(): errs.append(f'{int((out&~bad).sum())} rows outside the study-area bounds removed')
    nz=(df.m2<=0)|(df.fiyat_tl<=0)
    if (nz&~bad).any(): errs.append(f'{int((nz&~bad).sum())} rows with m2 or price <= 0 removed')
    df=df[~(bad|out|nz)].copy()
    df['unit_tl_m2']=df.fiyat_tl/df.m2
    return df,errs

def spatial_cv(df,params=MODEL_PARAMS,k=5,block=3000):
    X=df[FEATS].fillna(-1);y=np.log(df.unit_tl_m2)
    g=(np.floor(df.x/block).astype(int).astype(str)+'_'+np.floor(df.y/block).astype(int).astype(str)).factorize()[0]
    o=np.zeros(len(df))
    for tr,te in GroupKFold(min(k,len(set(g)))).split(X,y,g):
        o[te]=XGBRegressor(**params).fit(X.iloc[tr],y.iloc[tr]).predict(X.iloc[te])
    yt,yp=np.exp(y),np.exp(o)
    return dict(R2=float(r2_score(yt,yp)),RMSE=float(mean_squared_error(yt,yp)**.5),n=int(len(df)))

def train(df,params=MODEL_PARAMS):
    m=XGBRegressor(**params).fit(df[FEATS].fillna(-1),np.log(df.unit_tl_m2))
    return m

def predict(model,X):
    return np.exp(model.predict(X[FEATS].fillna(-1)))

def row_features(lat,lon,m2,imar,kaks,gabari,hisseli=0,owner=0):
    r=pd.DataFrame([dict(lat=lat,lon=lon,m2=m2,imar_durumu=imar,ilan_tarihi=REF_DATE,kaks_emsal=kaks,gabari=gabari,
        tapu_durumu='Hisseli Tapu' if hisseli else 'Müstakil Tapulu',kimden='Sahibinden' if owner else 'Emlak Ofisinden')])
    return add_features(r)

def fair_price_class(asking,pred,tol=0.15):
    r=asking/pred
    return 'Underpriced' if r<1-tol else ('Overpriced' if r>1+tol else 'Fair')

def value_class(u,q):
    return 'Low' if u<q[0] else ('Medium' if u<q[1] else 'High')
