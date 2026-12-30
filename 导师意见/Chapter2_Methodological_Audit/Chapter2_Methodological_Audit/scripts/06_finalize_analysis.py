from importlib import util
from pathlib import Path
import pandas as pd,numpy as np,json,re
sp=util.spec_from_file_location('a',Path(__file__).with_name('01_data_trends.py'));a=util.module_from_spec(sp);sp.loader.exec_module(a)
R,O,S,save,INDS=a.R,a.O,a.S,a.save,a.INDS
def main():
 q=pd.read_csv(R/'quality_flags_59520.csv');sens=pd.read_csv(R/'processing_sensitivity.csv');sumrows=[]
 for ind in INDS:
  d=sens[sens.indicator==ind];base=d[d.scheme=='A'].set_index('Site')
  for sc in 'ABC':
   z=d[d.scheme==sc].set_index('Site');sumrows.append(dict(indicator=ind,scheme=sc,Sen年中位数=z.Sen_year.median(),季节Sen年中位数=z.seasonal_Sen_year.median(),相比A斜率方向反转=int((np.sign(z.Sen_year)!=np.sign(base.Sen_year)).sum()),季节振幅中位数=z.season_amp.median(),月差标准差中位数=z.diff_std.median(),月差标准差相比A比例中位数=(z.diff_std/base.diff_std).median()))
 save(sumrows,'processing_sensitivity_summary')
 # 重复值均值vs中位数仅作为聚合敏感性，不自动改样本
 raw=pd.read_excel(a.ROOT/'Lakedata.xlsx');raw['Month']=raw.Month.map({m:i+1 for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])});raw['t']=(raw.Year-2016)*12+raw.Month-1;raw=raw.groupby(['Site','t'])[INDS].median();dr=[]
 for (site,ind),z in q.groupby(['Site','indicator']):
  mid=raw.loc[site].reindex(range(96))[ind].to_numpy();avg=z.sort_values('t').raw.to_numpy();dr.append(dict(Site=site,indicator=ind,月值最大差=np.nanmax(abs(mid-avg)),Sen年差=(a.sen(mid)-a.sen(avg))*12,有效观测差异月数=int((np.abs(mid-avg)>1e-10).sum())))
 save(dr,'duplicate_aggregation_sensitivity')
 # 不改变155固定比较队列，另列仅依训练信息可选样本，揭示队列条件含未来
 fullraw=pd.read_excel(a.ROOT/'Lakedata.xlsx');fullraw['Month']=fullraw.Month.map({m:i+1 for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])});fullraw['t']=(fullraw.Year-2016)*12+fullraw.Month-1;gr=fullraw.groupby(['Site','t'])[INDS].mean();trsel=[]
 for site in fullraw.Site.unique():
  x=gr.loc[site].reindex(range(84));eligible=x.iloc[0].notna().all() and (x.isna().sum()<=12).all();trsel.append(dict(Site=site,仅训练段条件可用=eligible,训练原始缺失合计=int(x.isna().sum().sum()),说明='预测可用样本示例规则：2016-01实测且训练每指标缺失≤12；不以2023可用性筛选'))
 save(trsel,'training_only_cohort')
 # 在同一真实目标上重评估原B预测，归一化逆变换
 ss=util.spec_from_file_location('d',Path(__file__).with_name('02_dynamic_validation.py'));d=util.module_from_spec(ss);ss.loader.exec_module(d);panel=pd.read_csv(S/'standardized_long_dataset.csv');sites=sorted(panel.Site.unique());meta=panel.groupby('Site').first().loc[sites];W=d.weight(d.hav(meta[['Longitude','Latitude']].to_numpy()));re=[]
 for ind in INDS:
  m=panel.pivot(index='date',columns='Site',values=ind+'_norm').sort_index()[sites].to_numpy();original=q[q.indicator==ind].pivot(index='t',columns='Site',values='raw')[sites].to_numpy().copy();original[(original<a.PHYS[ind][0])|(original>a.PHYS[ind][1])]=np.nan;lo=panel[ind].min();hi=panel[ind].max()
  for model in ['AR','STAR']:
   xt,yt,*_=d.des(m,W,1,83,model);b,*_=d.ols(xt,yt);xe,*_=d.des(m,W,84,95,model);p=(xe@b)*(hi-lo)+lo;ids=np.tile(np.arange(155),12);re.append(dict(indicator=ind,model=model,流程='原B全期预处理_仅原始有效测试目标',**d.metrics(original[84:].ravel(),p,ids)))
 save(re,'original_pipeline_observed_targets')
 # 趋势方法空间比较，所有方法相同坐标，可追踪更换显著站点
 tr=pd.read_csv(R/'trend_all_methods.csv');save(tr.query("scheme=='B'").groupby(['method','indicator','Province']).agg(raw_sig=('P',lambda z:(z<.05).sum()),fdr155_sig=('q155',lambda z:(z<.05).sum()),fdr620_sig=('q620',lambda z:(z<.05).sum())).reset_index(),'trend_geographic_counts')
 # 方案A所有原始缺测仍为NaN，避免误认为作插补预测
 print(pd.DataFrame(sumrows).to_string(index=False));print('training-only-cohort',sum(x['仅训练段条件可用'] for x in trsel));print(pd.DataFrame(re).to_string(index=False))
if __name__=='__main__':main()
