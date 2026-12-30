from pathlib import Path
import sys,os
O=Path(__file__).resolve().parents[1]; L=O/'logs'; R=O/'results'; S=O.parent/'第二章 数据/data_revised'; M=R/'models_original';I=['WT','DO','TN','TP']
sys.path.insert(0,str(L/'model_env'));sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from scipy.stats import chi2
from sklearn.metrics import adjusted_rand_score
def d(fs):return pd.read_csv(R/(fs+'.csv'))
def save(a,s):pd.DataFrame(a).to_csv(R/(s+'.csv'),index=False,encoding='utf-8-sig')
def bh(v):
 x=v.fillna(1).to_numpy();a=x.argsort();ans=np.empty_like(x);ans[a]=np.minimum.accumulate((x[a]*len(x)/np.arange(1,len(x)+1))[::-1])[::-1];ans[v.isna()]=np.nan;return ans
z=d('trend_all_methods')
for col,key in [('q155',['scheme','method','indicator']),('q620',['scheme','method'])]:z[col]=z.groupby(key).P.transform(bh)
z.loc[z.method=='M4',['sen_iid_L','sen_iid_U']]=np.nan
z.loc[z.method=='M4','CI说明']='季节Sen不附普通区间，见A整年置换表探索界限'
z.loc[z.P.isna(),'方向']='无法检验'
save(z,'trend_all_methods')
t=[];geo=[]
for (sc,m,i),g in z.groupby(['scheme','method','indicator']):
 for c in ['P','q155','q620']:
  k=g[g[c]<.05]
  t.append([sc,m,i,c,len(k),(k.Z>0).sum(),(k.Z<0).sum(),g.方向冲突.sum(),g.P.isna().sum(),k.方向冲突.sum()])
  for p,v in g.groupby('Province'):
   q=v[v[c]<.05];geo.append([sc,m,i,c,p,len(v),(q.Z>0).sum(),(q.Z<0).sum()])
su=pd.DataFrame(t,columns='scheme method indicator 校正 显著 上升 下降 全部方向冲突 无效 显著方向冲突'.split());save(su,'trend_summary')
print(su.query("scheme=='B'").pivot(index=['method','校正'],columns='indicator',values='显著'))
save(pd.DataFrame(geo,columns='方案 方法 指标 校正 省份 总站数 上升 下降'.split()),'geographic_full')
a=[]
for (site,i),g in d('quality_flags_59520').groupby(['Site','indicator']):
 x=g.sort_values('t').B.to_numpy();r=np.corrcoef(x[1:],x[:-1])[0,1];e=x[1:]-r*x[:-1];e=e-e.mean();k=np.arange(1,13);ac=np.correlate(e,e,'full')[94+k]/(e@e);Q=95*97*np.sum(ac**2/(95-k));a.append([site,i,Q,chi2.sf(Q,11),ac[0],ac[-1]])
v=pd.DataFrame(a,columns='Site 指标 Q12 P_df11 acf1 acf12'.split());v['q155']=v.groupby('指标').P_df11.transform(bh);save(v,'PW_ljung_box');print(v[v.q155<.05].groupby('指标').size())
for key in ['model_compare_spatial','mgwr_summary','gwr_summary','mgwr_tvalues']:
 save(pd.concat([pd.read_csv(M/i/(key+'.csv')) for i in I]),'rerun_'+key)
diff=[]
for key in ['model_compare_spatial','mgwr_summary','gwr_summary','mgwr_tvalues','trend_matrix','model_compare_temporal','starima_coefficients','starima_r2_by_lake','cluster_results','cluster_k_selection','cluster_stability','cluster_features','cluster_feature_means','cluster_seed_stability']:
 orig=pd.read_csv(S/(key+'.csv'));new=d('rerun_'+key) if (R/('rerun_'+key+'.csv')).exists() else pd.read_csv(M/'other'/(key+'.csv'))
 for c in orig:
  x,y=orig[c],new[c];num=pd.api.types.is_numeric_dtype(x) and x.dtype!=bool
  err=np.abs(x.astype(float)-y.astype(float)) if num else None
  diff.append([key,c,len(x),len(y),err.max() if num else None,(~np.isclose(x,y,atol=1e-8,rtol=1e-7,equal_nan=True)).sum() if num else (x.fillna('').astype(str)!=y.fillna('').astype(str)).sum()])
diff=pd.DataFrame(diff,columns='文件 列 源行数 复算行数 最大绝对差 超差或不一致'.split());save(diff,'rerun_checks');print(diff[diff.超差或不一致>0].head(15))
o=[];ari=[]
for i in I:
 for name,folder in [('原分块',''),('折内标准化','train_scale'),('流域留出','basin'),('随机八折','random')]:
  h=pd.concat([pd.read_csv(f) for f in sorted((M/i/folder).glob('oof*.csv'))]);h['划分']=name; o.append(h)
  assert len(h)==(465 if name in ['原分块','折内标准化'] else 155)
  if name=='原分块':
   y=h.pivot(index='Site',columns='seed',values='fold')
   for j,k in [(42,43),(42,44),(43,44)]:ari.append([i,j,k,adjusted_rand_score(y[j],y[k])])
save(pd.DataFrame(ari,columns='指标 第一种子 第二种子 ARI'.split()),'blocks_ARI');print(ari[:3])
o=pd.concat(o,ignore_index=True);save(o,'spatial_oof_all')
rows=[]
for (i,n,sd),h in o.groupby(['indicator','划分','seed']):
 for mod in ['OLS','GWR','MGWR','IDW5']:
  err=h[mod]-h.obs
  rows.append([i,n,sd,mod,1-(err@err)/((h.obs-h.obs.mean())**2).sum(),np.sqrt((err**2).mean()),err.abs().mean(),h.dist_min.median(),h.recon_RMSE.max(),h.ntrain.min(),h.ntrain.max()])
cv=pd.DataFrame(rows,columns='指标 划分 种子 模型 R2 RMSE MAE 最近训练距离中位km MGWR回代最大RMSE 最小训练数 最大训练数'.split());save(cv,'spatial_variants');print(cv.groupby(['划分','指标','模型']).R2.mean().unstack().round(4).to_string());print(cv.groupby('划分')[['最近训练距离中位km','MGWR回代最大RMSE']].mean())
raw=d('raw_Sheet1');sel=d('sample_selection_372');print(sel['保留'].value_counts())
tab=raw.groupby('Site')[['Longitude','Latitude','Province','Basin','Classification']].first()
for k in ['Province','Basin','Classification','Latitude','Longitude']:
 x=sel.set_index('Site')[k];print(k,(x!=tab[k].reindex(x.index)).sum())
print(d('processing_sensitivity_summary').round(5).to_string(index=False))
print(d('quality_summary'))
print(d('strict_train_selected').query("评价=='实测目标'").pivot(index=['预测','模型'],columns='指标',values='R2').round(4))
print(d('rerun_mgwr_summary')[['indicator','bw_intercept','bw_baseline_mean','gwr_bw','sig_count_default_adj','sig_count_fdr05']].to_string(index=False))
print(d('trend_summary').query("scheme=='B' and 校正=='P'").to_string(index=False))

