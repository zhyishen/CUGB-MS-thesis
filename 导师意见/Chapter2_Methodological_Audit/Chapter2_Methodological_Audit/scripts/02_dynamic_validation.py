from importlib import util
from pathlib import Path
import numpy as np,pandas as pd,math,json
spec=util.spec_from_file_location('audit',Path(__file__).with_name('01_data_trends.py'));a=util.module_from_spec(spec);spec.loader.exec_module(a)
R,O,S,save,INDS=a.R,a.O,a.S,a.save,a.INDS
def hav(coords):
 lon,lat=np.radians(coords.T);dl=lon[:,None]-lon;dt=lat[:,None]-lat;v=np.sin(dt/2)**2+np.cos(lat[:,None])*np.cos(lat)*np.sin(dl/2)**2
 return 12742*np.arcsin(np.sqrt(np.clip(v,0,1)))
def weight(D,k=5,basin=None):
 dd=D.copy();np.fill_diagonal(dd,np.inf)
 if basin is not None:dd[np.asarray(basin)[:,None]!=np.asarray(basin)]=np.inf
 W=np.zeros_like(dd)
 for i in range(len(D)):
  ids=np.argsort(dd[i])[:k];ids=ids[np.isfinite(dd[i,ids])];v=1/np.maximum(dd[i,ids],1e-6)
  if len(v):W[i,ids]=v/v.sum()
 return W
def des(m,W,start,end,model='STAR',month=True):
 n=m.shape[1];times=np.arange(start,end+1);ids=np.tile(np.arange(n),len(times));tt=np.repeat(times,n);cols=[np.ones(len(tt))]
 if model!='FE':cols.append(m[start-1:end].ravel())
 if model=='STAR':cols.append((m[start-1:end]@W.T).ravel())
 if month:cols.extend([(tt%12==j).astype(float) for j in range(1,12)])
 cols.extend([(ids==j).astype(float) for j in range(1,n)])
 return np.column_stack(cols),m[start:end+1].ravel(),ids,tt
def ols(X,y):
 inv=np.linalg.pinv(X.T@X,rcond=1e-12);b=inv@(X.T@y);e=y-X@b;return b,e,inv
def meat(scores):return scores.T@scores
def metrics(y,p,ids=None):
 ok=np.isfinite(y)&np.isfinite(p);y=y[ok];p=p[ok];e=y-p;tot=((y-y.mean())**2).sum();out=dict(n=len(y),R2=1-e@e/tot,RMSE=np.sqrt(np.mean(e**2)),MAE=np.mean(abs(e)))
 if ids is not None:
  ids=ids[ok];totw=0;rl=[]
  for j in np.unique(ids):
   ii=ids==j;sst=((y[ii]-y[ii].mean())**2).sum();totw+=sst;rl.append(1-np.sum(e[ii]**2)/sst if sst>0 else np.nan)
  out.update(within_R2=1-e@e/totw,median_lake_R2=np.nanmedian(rl),negative_lakes=int(np.sum(np.array(rl)<0)))
 return out
def main():
 panel=pd.read_csv(S/'standardized_long_dataset.csv');sites=sorted(panel.Site.unique());meta=panel.groupby('Site').first().loc[sites];D=hav(meta[['Longitude','Latitude']].to_numpy());W=weight(D);arch=pd.read_csv(S/'spatial_W_knn5.csv').to_numpy();save([dict(项目='W重算与保存矩阵最大差',值=np.max(abs(W-arch))),dict(项目='行和偏离1最大值',值=np.max(abs(W.sum(1)-1))),dict(项目='对角线最大值',值=abs(np.diag(W)).max())],'weight_checks')
 weights={f'K{k}':weight(D,k) for k in [3,5,8,10]};weights['K5同流域']=weight(D,5,meta.Basin.to_numpy());edges=[]
 for name,ww in weights.items():
  for i,j in zip(*np.where(ww>0)):edges.append(dict(方案=name,Site=sites[i],邻站=sites[j],distance_km=D[i,j],weight=ww[i,j],同流域=meta.Basin.iloc[i]==meta.Basin.iloc[j]))
 save(edges,'spatial_weight_edges');q=pd.read_csv(R/'quality_flags_59520.csv');coefs=[];fits=[];predrows=[];resdiag=[];train_cohort=[]
 for ind in INDS:
  m=panel.pivot(index='date',columns='Site',values=ind+'_norm').sort_index()[sites].to_numpy();raw=q[q.indicator==ind].pivot(index='t',columns='Site',values='raw')[sites].to_numpy().copy();phy=(raw<a.PHYS[ind][0])|(raw>a.PHYS[ind][1]);raw[phy]=np.nan
  # 严格时间流程：仅明确越界置缺、因果前向填补、原始实测目标评价
  causal=pd.DataFrame(raw).ffill().to_numpy();assert np.isfinite(causal).all()
  for wname,ww in weights.items():
   for model in (['FE_lake','FE','AR','STAR'] if wname=='K5' else ['STAR']):
    mod='FE' if model=='FE_lake' else model;X,y,ids,tt=des(m,ww,1,95,mod,model!='FE_lake');b,e,inv=ols(X,y);sc=X*e[:,None];ls=np.array([sc[ids==j].sum(0) for j in range(155)]);ts=np.array([sc[tt==j].sum(0) for j in range(1,96)]);n,p=X.shape
    cl=inv@meat(ls)@inv*(155/154)*((n-1)/(n-p));two=inv@(meat(ls)+meat(ts)-meat(sc))@inv
    dk=meat(ts)
    for lag in range(1,13):v=ts[lag:].T@ts[:-lag];dk+=(1-lag/13)*(v+v.T)
    dk=inv@dk@inv
    terms=['const']+(['Phi'] if mod!='FE' else [])+(['Theta'] if mod=='STAR' else [])
    for j,term in enumerate(terms):coefs.append(dict(indicator=ind,W=wname,model=model,term=term,coef=b[j],SE_lake=np.sqrt(max(cl[j,j],0)),P_lake=math.erfc(abs(b[j])/np.sqrt(max(cl[j,j],1e-30))/np.sqrt(2)),SE_two_way=np.sqrt(max(two[j,j],0)),SE_time_HAC12=np.sqrt(max(dk[j,j],0)),P_time_HAC12=math.erfc(abs(b[j])/np.sqrt(max(dk[j,j],1e-30))/np.sqrt(2)),说明='双向聚类有限样本未修正；时间得分HAC12为横截面相关敏感性'))
    met=metrics(y,y-e,ids);fits.append(dict(indicator=ind,W=wname,model=model,**met))
    if model=='STAR' and wname=='K5':
     er=e.reshape(95,155);resdiag.append(dict(indicator=ind,平均残差lag1=np.mean([a.corr(er[:,j]) for j in range(155)]),平均残差lag12=np.mean([a.corr(er[:,j],12) for j in range(155)]),Nickell一阶近似=-(1+b[1])/95,说明='一阶近似仅AR(1)平稳动态FE量级参考，不是STAR校正值'))
    if wname=='K5' and model in ['AR','STAR']:
     # 完整面板旧流程：2016-22训练，2023一步；严格流程分开保存
     xt,yt,*_=des(m,ww,1,83,model);bt,_,_=ols(xt,yt);xe,ye,le,_=des(m,ww,84,95,model);pm=xe@bt;fits.append(dict(indicator=ind,W=wname,model=model,阶段='旧清洗2023测试重算',**metrics(ye,pm,le)))
   print('dynamic fit',ind,wname,flush=True)
  # 原始实测为共同评价集。2023所有模型相同目标；单步滚动更新滞后值，参数固定2022末。
  obs=raw[84:96];good=np.isfinite(obs);ids=np.tile(np.arange(155),12)
  for model in ['上月基准','上年同期基准','FE','AR','STAR']:
   if model=='上月基准':one=causal[83:95];multi=np.repeat(causal[83:84],12,axis=0)
   elif model=='上年同期基准':one=causal[72:84];multi=one.copy()
   else:
    xt,yt,*_=des(causal,W,1,83,model);bt,_,_=ols(xt,yt);xe,_,_,_=des(causal,W,84,95,model);one=(xe@bt).reshape(12,155);mc=causal.copy()
    for t in range(84,96):
     x1,*_=des(mc,W,t,t,model);mc[t]=x1@bt
    multi=mc[84:96]
   for mode,pp in [('样本外滚动一步_参数固定',one),('连续12步_2022末起报',multi)]:
    target=obs.ravel();pv=pp.ravel();met=metrics(target,pv,ids);fits.append(dict(indicator=ind,W='K5',model=model,阶段=mode,单位='WT摄氏度/其余mgL',**met))
    for ti,j in zip(*np.where(good)):predrows.append(dict(indicator=ind,Site=sites[j],t=84+ti,场景=mode,model=model,实测=obs[ti,j],预测=pp[ti,j]))
  # 预处理差异，跨切分插值位置，目标中原插补份额
  for j,site in enumerate(sites):
   z=q[(q.Site==site)&(q.indicator==ind)].sort_values('t');tr=z[z.t<84];te=z[z.t>=84];train_cohort.append(dict(indicator=ind,Site=site,训练段原始缺失=int(tr['原始缺失'].sum()),测试原始有效=int(np.isfinite(raw[84:,j]).sum()),测试原方案插补=int(te['B插补'].sum()),末训练月是否插补=bool(z.iloc[83]['B插补']),训练因果与全局B差值最大=float(np.max(abs(causal[:84,j]-z.B.to_numpy()[:84]))),训练min=float(np.nanmin(raw[:84,j])),训练max=float(np.nanmax(raw[:84,j])),全期min=float(np.nanmin(z.B)),全期max=float(np.nanmax(z.B))))
 save(coefs,'dynamic_coefficients');save(fits,'dynamic_metrics');save(predrows,'strict_predictions_observed');save(resdiag,'dynamic_residual_diagnostics');save(train_cohort,'leakage_series_checks')
 print(pd.DataFrame(fits).query("阶段=='样本外滚动一步_参数固定'").to_string(index=False),flush=True)
if __name__=='__main__':main()

