import sys,json,datetime as dt,joblib;sys.path.insert(0,'app')
import pandas as pd,numpy as np,core
t=pd.read_csv('data/training_data.csv');df,e=core.validate(t);df=core.add_features(df)
cv=core.spatial_cv(df);m=core.train(df)
meta=dict(version='v1',trained=dt.datetime(2026,12,20,20,30).isoformat(),n=cv['n'],R2=round(cv['R2'],3),RMSE=round(cv['RMSE'],0),algo=core.ALGO)
joblib.dump(m,'app/model.joblib');json.dump([meta],open('app/model_history.json','w'),indent=1)
df.to_csv('app/train_current.csv',index=False)
print(meta)
# price grid 30 m (reference parcel)
import rasterio;from rasterio.transform import from_origin
from shapely.geometry import MultiPoint
hull=MultiPoint(list(zip(df.x,df.y))).convex_hull.buffer(1000)
res=30;x0=np.floor(hull.bounds[0]/res)*res;y1=np.ceil(hull.bounds[3]/res)*res
nx=int((hull.bounds[2]-x0)/res)+1;ny=int((y1-hull.bounds[1])/res)+1
print(nx,ny,nx*ny)
from shapely import contains_xy
xs=x0+res/2+np.arange(nx)*res;ys=y1-res/2-np.arange(ny)*res
out=np.full((ny,nx),np.nan,dtype='float32')
from pyproj import Transformer;inv=Transformer.from_crs(32635,4326,always_xy=True)
for i in range(0,ny,200):
    yy=ys[i:i+200];X,Y=np.meshgrid(xs,yy);msk=contains_xy(hull,X,Y)
    if not msk.any():continue
    lon,lat=inv.transform(X[msk],Y[msk])
    r=pd.DataFrame(dict(lat=lat,lon=lon,m2=500.0,imar_durumu='Konut',ilan_tarihi=core.REF_DATE,kaks_emsal=0.5,gabari=6.5,tapu_durumu='Müstakil Tapulu',kimden='Emlak Ofisinden'))
    f=core.add_features(r);blk=np.full(X.shape,np.nan,dtype='float32');pr=core.predict(m,f);pr[(f.mndwi>0.1).values]=np.nan;blk[msk]=pr;out[i:i+200]=blk  # sea cells (MNDWI > 0.1) are masked
with rasterio.open('outputs/land_value_30m.tif','w',driver='GTiff',height=ny,width=nx,count=1,dtype='float32',crs='EPSG:32635',transform=from_origin(x0,y1,res,res),nodata=np.nan,compress='lzw') as dst: dst.write(out,1)
med=np.nanmedian(out);idx=(out/med*100).astype('float32')
with rasterio.open('outputs/price_index_30m.tif','w',driver='GTiff',height=ny,width=nx,count=1,dtype='float32',crs='EPSG:32635',transform=from_origin(x0,y1,res,res),nodata=np.nan,compress='lzw') as dst: dst.write(idx,1)
print('median ref TL/m2',round(float(med)),'range',np.nanpercentile(out,[1,99]).round())
np.save('app/grid_meta.npy',np.array([x0,y1,res,nx,ny,med]))
# overlay for the app and the report figure (3 classes, as in the app legend)
from PIL import Image;import json
rgba=np.zeros((ny,nx,4),dtype='uint8');ok=~np.isnan(idx)
rgba[ok&(idx<80)]=[44,123,182,255];rgba[ok&(idx>=80)&(idx<=120)]=[224,161,0,255];rgba[ok&(idx>120)]=[215,25,28,255]
Image.fromarray(rgba).save('app/price_index_overlay.png')
inv2=Transformer.from_crs(32635,4326,always_xy=True);w_,s_=inv2.transform(x0,y1-ny*res);e_,n_=inv2.transform(x0+nx*res,y1)
json.dump({'bounds':[[s_,w_],[n_,e_]]},open('app/overlay_meta.json','w'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,6));ax.imshow(rgba,extent=[x0,x0+nx*res,y1-ny*res,y1]);ax.scatter(df.x,df.y,s=3,c='k',alpha=.5)
ax.set_title('Price index (median = 100), reference parcel');ax.set_xlabel('Easting (m, UTM 35N)');ax.set_ylabel('Northing (m)')
from matplotlib.patches import Patch;ax.legend(handles=[Patch(color='#2c7bb6',label='< 80'),Patch(color='#e0a100',label='80-120'),Patch(color='#d7191c',label='> 120')],loc='lower right')
plt.savefig('outputs/price_index_map.png',dpi=130,bbox_inches='tight')
print('idx p1-p99',np.nanpercentile(idx,[1,99]).round(),'valid cells',int(ok.sum()))
