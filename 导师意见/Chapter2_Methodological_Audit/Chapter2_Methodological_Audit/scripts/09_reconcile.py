from pathlib import Path
import numpy as np,pandas as pd,math,re,hashlib,itertools,json
from docx import Document
O=Path(__file__).resolve().parents[1];R=O/'results';S=O.parent/'第二章 数据/data_revised'
def rd(n,p=R):return pd.read_csv(p/(n+'.csv'))
def save(x,n):
 if not isinstance(x,pd.DataFrame):x=pd.DataFrame(x)
 x.to_csv(R/(n+'.csv'),index=False,encoding='utf-8-sig');return x
I='WT DO TN TP'.split();raw=rd('raw_Sheet1');se=rd('sample_selection_372');obs=rd('observed_grid_372');q=rd('quality_flags_59520');tr=rd('trend_all_methods');meta=se[se.保留].set_index('Site')
def main():
 col=['Longitude','Latitude','Province','Basin','Classification','Type','BC']
 changes=raw.groupby('Site')[col].nunique()
 print('metadata nonmissing', (changes>1).sum().to_dict(),(changes.loc[meta.index]>1).sum().to_dict())
 save(raw[raw.Site.isin(changes[(changes>1).any(axis=1)].index)].groupby(['Site']+col,dropna=False).agg(起年=('Year','min'),末年=('Year','max'),记录数=('Year','size')).reset_index(),'meta_changes_detail')
 du=raw.groupby(['Site','Year','Month']);uv=du.size();dz=du[auditfields:=['WT','DO','TN','TP']].agg(lambda z:z.max()-z.min()) if False else du[I].max()-du[I].min();dz['数']=uv;dz['有数值冲突']=dz[I].gt(0).any(axis=1);dz['有坐标冲突']=du[col[:2]].nunique().gt(1).any(axis=1)
 print('dups',dz[dz.数>1].sum().to_dict(),'median diff',rd('duplicate_aggregation_sensitivity').有效观测差异月数.sum())
 save(dz[dz.数>1].reset_index(),'duplicate_groups')
 sl=obs[obs[I].notna().any(axis=1)].groupby('Site').t.agg(['min','max']);print('years', (2016+sl['min']//12).value_counts().to_dict(),(2016+sl['max']//12).value_counts().to_dict())
 print('nprov',se.Province.nunique(),meta.Province.nunique(),'basins',se.Basin.nunique(),meta.Basin.nunique())
 comp=[]
 for k,z in [('全部',se),('保留',se[se.保留]),('排除',se[~se.保留])]:
  comp.append([k,len(z),z.Longitude.min(),z.Longitude.max(),z.Latitude.min(),z.Latitude.max(),z.Longitude.median(),z.Latitude.median(),z.Province.nunique(),z.Basin.nunique()])
 print(comp);save(pd.DataFrame(comp,columns='组 站数 最西 最东 最南 最北 经度中位 纬度中位 省数 流域数'.split()),'geo_coverage')
 lon,lat=np.radians(se[['Longitude','Latitude']].values.T);dist=12742*np.arcsin(np.sqrt(np.sin((lat[:,None]-lat)/2)**2+np.cos(lat[:,None])*np.cos(lat)*np.sin((lon[:,None]-lon)/2)**2))
 ids=np.transpose(np.where(np.triu(dist<10,1)));save(pd.DataFrame([[se.Site[i],se.Site[j],dist[i,j],se.保留[i] and se.保留[j],se.Basin[i],se.Basin[j]] for i,j in ids],columns='甲 乙 间距km 均入样 流域甲 流域乙'.split()).sort_values('间距km'),'nearby_pairs')
 print('near',len(ids),sum(se.保留[i] and se.保留[j] for i,j in ids))
 # 将同名全半角两对假设合并，保留原表不变
 for k,z in rd('duplicate_name_candidates').groupby('normalized_name'):
  f=obs[obs.Site.isin(z.Site)].groupby('t')[I].mean();print('union',k,f.isna().sum().to_dict(),f.iloc[[0,-1]].notna().all().all())
 ex=rd('exact_year');ex=ex.merge(meta.reset_index()[['Site','Longitude','Latitude','Province','Basin']],on='Site');ex['区域']=np.where(ex.Basin.eq('YTB'),'长江','其他');save(ex[ex.方案=='A'],'recommended_site_results')
 comp=ex.groupby(['方案','指标','区域']).agg(数量=('Site','size'),年斜率中位=('年季节Sen','median'),正向=('年季节Sen',lambda x:(x>0).sum()),负向=('年季节Sen',lambda x:(x<0).sum()),逐指标BH=('q155',lambda x:(x<.05).sum())).reset_index();save(comp,'basin_contrast');print(comp.head(8).to_string(index=False))
 fft=rd('fft_sensitivity');print('fft',fft.groupby('处理').主导周期月.agg([lambda z:(z==12).sum(),lambda z:(z==96).sum()]))
 save(fft.groupby(['处理','indicator']).主导周期月.agg(年频=lambda z:(z==12).sum(),最低频=lambda z:(z==96).sum()).reset_index(),'fft_summary')
 scal=rd('minmax_scalers',S).set_index('Unnamed: 0');panel=rd('standardized_long_dataset',S);norm=[]
 for ind in I:
  lo,hi=scal.loc[ind];x=panel[ind];norm.append([ind,lo,hi,x.min(),x.max(),np.max(abs(panel[ind+'_norm']*(hi-lo)+lo-x))])
 save(pd.DataFrame(norm,columns='指标 保存min 保存max 复核min 复核max 逆变换最大误差'.split()),'scalers_check')
 edges=rd('spatial_weight_edges');print(edges.groupby('方案').agg(N=('Site','nunique'),跨流域=('同流域',lambda x:(~x).sum()),距离中位=('distance_km','median'),最大=('distance_km','max')).round(2))
 print('changes',rd('cutoff_qc').sum(numeric_only=True).to_dict(),rd('difference_pair_quality').涉及B插补月对.sum())
 print('ARI',rd('cluster_stability_independent').query("类型=='Bootstrap'").select_dtypes('number').quantile([.05,.5]).to_string())
 print('acf',rd('PW_ljung_box').groupby('indicator').P_approx.agg(lambda z:(z<.05).sum()))
 print('HR invalid',tr[tr.method=='M5'].groupby(['scheme','indicator']).P.agg(lambda x:x.isna().sum()))
 print('slopes conflict',tr.query("method=='M2' and scheme=='B' and P<.05")['方向冲突'].sum())
 print('edges',rd('dynamic_coefficients').query("term=='Theta'").groupby('indicator').coef.agg(['min','max']))
 print('Cohen')
 z=rd('cluster_features',S).set_index('Site');c=rd('cluster_results',S).set_index('Site').cluster;v=z.groupby(c).mean()
 report=pd.DataFrame({'低':v.loc[0],'高':v.loc[1],'比值':v.loc[1]/v.loc[0],'全样本SD标准化差':(v.loc[1]-v.loc[0])/z.std(),'合并组内SD标准化差':(v.loc[1]-v.loc[0])/np.sqrt((z[c==1].var()*83+z[c==0].var()*70)/153)})
 save(report.reset_index(),'effect_sizes');print(report.round(5))
 print('qcfacts',((q.统计异常|q.物理越界).groupby(q.date).sum()/q.raw.notna().groupby(q.date).sum()).nlargest(2))
 print('flagyear',((q.统计异常|q.物理越界).groupby(q.t//12).sum()/q.raw.notna().groupby(q.t//12).sum()).round(5))
 print('extremes',q[q.端点候选异常].sort_values('残差').iloc[[0,-1]][['Site','indicator','date','raw']])
 print('diffp',rd('difference_pair_quality').groupby('indicator').涉及B插补月对.sum())
 print('model compare',rd('model_compare_spatial',S).test_R2_sd.max())
 print('TP without',rd('trend_summary').query("scheme=='C' and method=='M4' and 校正=='P'"))
 print('diagnostic',rd('dynamic_metrics').query("W=='K5' and 阶段.isna()",engine='python')[['indicator','model','within_R2']])
 print('autoc',rd('serial_diagnostics').groupby('indicator')[['r1_raw','r1_detrend','r1_deseason','r12_annual_resid']].median())
 print('survey',q[q.Site.isin(['富水水库','里石门水库'])].groupby(['Site','indicator']).原始缺失.sum())
 print('r2',rd('starima_r2_by_lake',S).query("indicator=='WT'").R2_one_step.quantile([.05,.50,.95]))
 print('corr',z.corr().mask(np.eye(8,dtype=bool)).abs().max().max())
 print('older',rd('trend_matrix',O.parent/'第二章 数据/data').Site.nunique())
 save(pd.DataFrame([dict(文件=p.name,行数=len(pd.read_csv(p)),来源='原程序复现') for p in (R/'models_original/other').glob('*.csv')]),'model_file_list')
if __name__=='__main__':main()
