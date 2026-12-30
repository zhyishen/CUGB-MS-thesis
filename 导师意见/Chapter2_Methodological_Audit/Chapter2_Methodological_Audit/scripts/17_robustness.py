from pathlib import Path
import pandas as pd,numpy as np,itertools
O=Path(__file__).resolve().parents[1];R=O/'results'
def d(n):return pd.read_csv(R/(n+'.csv'))
def save(a,s):pd.DataFrame(a).to_csv(R/(s+'.csv'),index=False,encoding='utf-8-sig')
q=d('quality_flags_59520')
i,j=np.triu_indices(8,1)
def est(x):
 dif=(x[j]-x[i]);return np.nanmedian(dif/(j-i)[:,None])
perm=np.asarray([np.repeat(p,2)*2+np.arange(8)%2 for p in itertools.permutations(range(4))]);mat=np.sign(perm[:,j]-perm[:,i]);a=[]
for (site,ind),v in q.groupby(['Site','indicator']):
 v=v.sort_values('t');x=v.A.to_numpy().reshape(8,12);sen=est(x);S=np.nansum(np.sign(x[j]-x[i]),1);dist=mat@S;drop=[]
 for yr in range(8):
  z=x.copy();z[yr]=np.nan;drop.append(est(z))
 z=x.copy();z[v.端点候选异常.to_numpy().reshape(8,12)]=np.nan;alt=est(z)
 a.append([site,ind,sen,*drop,min(drop),max(drop),int(max(drop)<0),int(min(drop)>0),alt,np.mean(abs(dist)>=abs(S.sum())),int((min(drop)<0)&(max(drop)>0))])
b=pd.DataFrame(a,columns=['站名','指标','A季节Sen']+['略去'+str(y) for y in range(2016,2024)]+['最小','最大','均负','均正','删候选端点年率','双年块置换P','跨零'])
save(b,'omit_year');print(b.groupby('指标')[['均负','均正','跨零']].sum());print(b.groupby('指标')['双年块置换P'].min())
print('end diff',((b.A季节Sen*b.删候选端点年率)<0).sum())
# 共同评价集，按测试月拆分。每月站间相关，月数少，不据此作独立样本显著检验
v=d('strict_predictions_159');v=v[v.有实测].pivot(index=['指标','预测','月','Site','目标'],columns='模型',values='预测值').reset_index()
v['平方误差改善']=(v.AR-v.目标)**2-(v.STAR-v.目标)**2
v['绝对误差改善']=abs(v.AR-v.目标)-abs(v.STAR-v.目标)
h=v.groupby(['预测','指标','月'])[['平方误差改善','绝对误差改善']].mean().reset_index();save(h,'monthly_gain')
print(h.groupby(['预测','指标']).agg({'平方误差改善':lambda x:(x>0).sum(),'绝对误差改善':lambda x:(x>0).sum()}))
print('oob',d('cluster_stability_independent').ARI_oob.quantile([.05,.50,.95]))
print('source error',d('rerun_checks').query('超差或不一致>0'))
r=d('sample_selection_372');print(r[r.保留].Basin.value_counts())
print('min/max edges',d('spatial_weight_edges').groupby('方案').distance_km.describe().round(1))
print(d('cutoff_qc').sum(numeric_only=True));print('diff',d('difference_pair_quality').sum(numeric_only=True))
print(d('chapter_descriptive_facts').to_string(index=False))
print('versions',d('meta_changes_detail').query("Site=='小河口'").head().to_string(index=False))

m=[]
for (site,i),g in q.groupby(['Site','indicator']):
 g=g.sort_values('t');xa=g.A.diff();xb=g.B.diff();mask=xa.notna()
 m.append([site,i,int(mask.sum()),int((mask&((xb-xa).abs()>1e-10)).sum()),xa.std(),xb[mask].std(),xb.std(),xb[mask].std()/xa.std(),xb.std()/xa.std()])
m=pd.DataFrame(m,columns='站点 指标 实测对数 共同月对改值数 A标准差 共同月对B标准差 全部B标准差 共同月对B比A 全部B比A'.split());save(m,'matched_diff');print(m.groupby('指标')[['共同月对B比A','全部B比A']].median())
print('changed',m.共同月对改值数.sum())

