"""精确年度置换、训练信息选站、实测测试和质量诊断。"""
import os,sys,itertools,importlib.util as iu
from pathlib import Path
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import pandas as pd,numpy as np
def module(p):
 s=iu.spec_from_file_location('lib',Path(__file__).with_name(p+'.py'));m=iu.module_from_spec(s);s.loader.exec_module(m);return m
a=module('01_data_trends');d=module('02_dynamic_validation');R=a.R;save=a.save;load=lambda f:pd.read_csv(R/(f+'.csv'))
q=load('quality_flags_59520'); sel=load('sample_selection_372');raw=load('raw_Sheet1')
raw['Month']=raw.Month.map({m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())});raw['t']=(raw.Year-2016)*12+raw.Month-1
g=raw.groupby(['Site','t'])[a.INDS].mean();ix=pd.MultiIndex.from_product([sorted(raw.Site.unique()),range(96)],names=['Site','t']);g=g.reindex(ix)
save(g.reset_index(),'observed_grid_372')
print('coverage',raw.shape,raw.Site.nunique(),raw.t.min(),raw.t.max(),raw.groupby(['Site','t']).ngroups,g.shape,g.isna().sum().sum(),(raw.groupby(['Site','t']).size().value_counts()),flush=True)
cohort=load('training_only_cohort');sites=sorted(cohort.loc[cohort['仅训练段条件可用'],'Site']);mt=raw[raw.t<84].groupby('Site').first().loc[sites];coords=mt[['Longitude','Latitude']].to_numpy()
D=d.hav(coords);W=d.weight(D);M=[];P=[];lb=[];ff=[]
for ind in a.INDS:
 x=g[ind].unstack().loc[sites].to_numpy().T.copy();x[(x<a.PHYS[ind][0])|(x>a.PHYS[ind][1])]=np.nan
 m=pd.DataFrame(x).ffill().to_numpy();assert np.isfinite(m).all()
 train,truth=m[:84],x[84:];n=len(sites);ids=np.tile(np.arange(n),12);ok=np.isfinite(truth);strict=ok&np.isfinite(x[83:95])&np.isfinite(x[72:84])
 for key in ['上月','上年同期','FE','AR','STAR']:
  if key=='上月':one=m[83:95];multi=np.tile(m[83],(12,1))
  elif key=='上年同期':one=multi=m[72:84]
  else:
   X,y,*_=d.des(train,W,1,83,key)
   # 只在实测响应上估计，滞后协变量可按当时可见状态前填
   mask=np.isfinite(x[1:84].ravel());b,*_=d.ols(X[mask],y[mask])
   one=[];state=np.vstack([train,np.zeros((12,n))])
   for t in range(84,96):
    xx,*_=d.des(m,W,t,t,key);one.append(xx@b)
    xx,*_=d.des(state,W,t,t,key);state[t]=xx@b
   one=np.asarray(one);multi=state[84:]
  for path,pred in [('逐月一步',one),('连续12步',multi)]:
   for note,mask in [('实测目标',ok),('基准所需滞后实测',strict if path=='逐月一步' else (ok&np.isfinite(x[83])&np.isfinite(x[72:84])))]:
    M.append(dict(指标=ind,选站数=n,预测=path,模型=key,评价=note,**d.metrics(np.where(mask,truth,np.nan).ravel(),pred.ravel(),ids)))
   P.append(pd.DataFrame({'指标':ind,'模型':key,'预测':path,'Site':np.tile(sites,12),'月':np.repeat(np.arange(1,13),n),'目标':truth.ravel(),'有实测':ok.ravel(),'预测值':pred.ravel()}))
save(M,'strict_train_selected');save(pd.concat(P),'strict_predictions_159')
print(pd.DataFrame(M).query("评价=='实测目标'")[['指标','模型','预测','n','R2','within_R2']].round(4).to_string(index=False),flush=True)
# 8个年向量全排列，在缺测随年向量一起移动下，S的每个年份对权重不变，仅顺序变
i,j=np.triu_indices(8,1);perm=np.asarray(list(itertools.permutations(range(8))));sign=np.sign(perm[:,j]-perm[:,i]).astype('f')
ex=[];rng=np.random.default_rng(20261221);t=np.arange(8)[:,None];starts=rng.integers(0,8,(599,4));inds=np.stack([starts,(starts+1)%8],-1).reshape(-1,8)
for sc in 'ABC':
 base=[(k,z.sort_values('t')[sc].to_numpy().reshape(8,12)) for k,z in q.groupby(['Site','indicator'])]
 D=np.asarray([np.nansum(np.sign(x[j]-x[i]),1) for k,x in base],dtype='f');st=D.sum(1);null=sign@D.T;prob=(abs(null)>=abs(st)).mean(0)
 for h,((site,ind),x) in enumerate(base):
  sl=np.nanmedian((x[j]-x[i])/(j-i)[:,None]);e=x-t*sl
  row={'方案':sc,'Site':site,'指标':ind,'S':st[h],'年季节Sen':sl,'精确P':prob[h],'年对比较数':np.isfinite(x[j]-x[i]).sum()}
  if sc=='A':
   m=np.nanmedian(e,0);bs=(e-m)[inds]+m+t*sl;slb=np.nanmedian((bs[:,j]-bs[:,i])/(j-i)[None,:,None],axis=(1,2));row['探索下界'],row['探索上界']=np.quantile(slb,[.025,.975])
  ex.append(row)
e=pd.DataFrame(ex);e['q155']=e.groupby(['方案','指标'])['精确P'].transform(a.bh);e['q620']=e.groupby('方案')['精确P'].transform(a.bh);save(e,'exact_year');su=[]
for (sc,ind),z in e.groupby(['方案','指标']):
 for cut in ['精确P','q155','q620']:
  v=z[cut]<.05;su.append([sc,ind,cut,v.sum(),(v&(z.S>0)).sum(),(v&(z.S<0)).sum(),(z['年季节Sen']>0).sum(),(z['年季节Sen']<0).sum(),z['年季节Sen'].median()])
save(pd.DataFrame(su,columns='方案 指标 判据 显著 上升 下降 正斜率 负斜率 季节Sen中位数'.split()),'exact_summary')
for (site,ind),z in q.groupby(['Site','indicator']):
 z=z.sort_values('t');f=z['B插补'].to_numpy();x=z.raw.to_numpy()
 for start in np.where(f & ~np.r_[False,f[:-1]])[0]:
  end=np.where(~f[start:])[0][0]+start-1
  ff.append([site,ind,z.date.iloc[start],z.date.iloc[end],end-start+1,int(z['原始缺失'].iloc[start:end+1].sum()),int(z['统计异常'].iloc[start:end+1].sum()),start<84 and end>=83])
 p,s,*_=a.qc(x[:84],ind);lb.append([site,ind,(s!=z['统计异常'].to_numpy()[:84]).sum(),f[83],f[84:].sum()])
save(pd.DataFrame(ff,columns='站名 指标 起始 结束 连续月数 原缺失 统计标记 跨训练界'.split()).sort_values('连续月数',ascending=False),'fill_runs')
save(pd.DataFrame(lb,columns='站名 指标 截断重估标记差异 末训练月插补 测试插补'.split()),'cutoff_qc')
print('exact done',flush=True)
