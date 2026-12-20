"""Model comparison (23 features, or 29 once app/osm_layers.npz exists), final model, SHAP, Moran's I and LISA. Run from the repository root: python scripts/train.py"""
import sys; sys.path.insert(0,'app')
import core
import pandas as pd, numpy as np, json, joblib, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold, ParameterSampler
from sklearn.metrics import r2_score, mean_squared_error
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
import shap, esda, libpysal
FEATS=core.FEATS
t=pd.read_csv('data/training_data.csv');d,_=core.validate(t);d=core.add_features(d);d['coord_check']=t.loc[d.index,'coord_check'].values
d.to_csv('data/regression_dataset.csv',index=False)
def run(df,tag):
    df=df.reset_index(drop=True);X=df[FEATS];y=np.log(df.unit_tl_m2)
    blk=(np.floor(df.x/3000).astype(int).astype(str)+'_'+np.floor(df.y/3000).astype(int).astype(str))
    g=blk.factorize()[0];cv=list(GroupKFold(5).split(X,y,g))
    space={'RF':(lambda p:RandomForestRegressor(random_state=0,n_jobs=2,**p),{'n_estimators':[200,400],'max_depth':[4,6,8,None],'min_samples_leaf':[1,2,4,8],'max_features':[0.5,0.8,1.0]}),
     'XGBoost':(lambda p:XGBRegressor(random_state=0,n_jobs=2,verbosity=0,**p),{'n_estimators':[150,300],'max_depth':[2,3,4,6],'learning_rate':[0.03,0.07,0.15],'subsample':[0.7,1.0],'colsample_bytree':[0.6,0.9]}),
     'LightGBM':(lambda p:LGBMRegressor(random_state=0,n_jobs=2,verbose=-1,min_child_samples=5,**p),{'n_estimators':[150,300],'num_leaves':[4,8,16],'learning_rate':[0.03,0.07,0.15],'subsample':[0.7,1.0],'colsample_bytree':[0.6,0.9],'subsample_freq':[1]})}
    def oof(mk,p):
        o=np.zeros(len(df))
        for tr,te in cv:
            m=mk(p).fit(X.iloc[tr].fillna(-1),y.iloc[tr]);o[te]=m.predict(X.iloc[te].fillna(-1))
        return o
    res=[];best={}
    for n,(mk,grid) in space.items():
        bs,bp,bo=-9,None,None
        for p in ParameterSampler(grid,12,random_state=1):
            o=oof(mk,p);s=r2_score(np.exp(y),np.exp(o))
            if s>bs:bs,bp,bo=s,p,o
        yt,yp=np.exp(y),np.exp(bo)
        res.append(dict(model=n,R2=round(r2_score(yt,yp),3),RMSE_TL_m2=round(mean_squared_error(yt,yp)**.5,0),R2_log=round(r2_score(y,bo),3),params=json.dumps({k:(v if v is not None else 'None') for k,v in bp.items()},default=str)))
        best[n]=(mk,bp,bo)
    r=pd.DataFrame(res);r.to_csv(f'outputs/model_comparison_{tag}.csv',index=False);print(tag,len(df));print(r.drop(columns='params').to_string())
    return df,X,y,r,best
df,X,y,r,best=run(d,'all300')
run(d[d.coord_check=='VERIFIED'],'verified_only')
# final models (all 300) + SHAP + Moran
top=r.sort_values('R2').iloc[-1].model;mk,bp,bo=best[top];print('best',top)
final=mk(bp).fit(X.fillna(-1),y);json.dump({k:(float(v) if hasattr(v,'item') else v) for k,v in bp.items()},open('outputs/best_params.json','w'),default=str)
ex=shap.TreeExplainer(final);sv=ex.shap_values(X.fillna(-1))
imp=pd.DataFrame({'feature':FEATS,'mean_abs_shap':np.abs(sv).mean(0)}).sort_values('mean_abs_shap',ascending=False);imp.to_csv('outputs/shap_importance.csv',index=False);print(imp.head(8).to_string())
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
shap.summary_plot(sv,X.fillna(-1),show=False);plt.tight_layout();plt.savefig('outputs/shap_summary.png',dpi=130);plt.close()
pts=np.c_[df.x,df.y];w=libpysal.weights.KNN.from_array(pts,k=8);w.transform='r'
mi=esda.Moran(y.values,w,permutations=999);res=y.values-bo;mr=esda.Moran(res,w,permutations=999)
print('Moran target I=%.3f p=%.3f | residual I=%.3f p=%.3f'%(mi.I,mi.p_sim,mr.I,mr.p_sim))
lisa=esda.Moran_Local(y.values,w,permutations=999,seed=1);q=lisa.q.copy();q[lisa.p_sim>=0.05]=0
lab={0:'ns',1:'HH',2:'LH',3:'LL',4:'HL'};df['lisa']=[lab[i] for i in q];print(df.lisa.value_counts().to_dict())
pass
fig,ax=plt.subplots(figsize=(6,5));c={'ns':'#ccc','HH':'#d7191c','LL':'#2c7bb6','LH':'#abd9e9','HL':'#fdae61'}
for k,v in c.items():
    s=df[df.lisa==k];ax.scatter(s.lon,s.lat,s=14,c=v,label=f'{k} ({len(s)})')
ax.legend(fontsize=7);ax.set_title('LISA clusters (log unit price)');plt.savefig('outputs/lisa_map.png',dpi=130);plt.close()
json.dump(dict(moran_I=mi.I,moran_p=mi.p_sim,resid_I=mr.I,resid_p=mr.p_sim,best=top),open('outputs/moran.json','w'))
