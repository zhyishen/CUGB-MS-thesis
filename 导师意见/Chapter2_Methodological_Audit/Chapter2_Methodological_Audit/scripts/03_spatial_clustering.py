from importlib import util
from pathlib import Path
import numpy as np,pandas as pd,math,unicodedata,json
spec=util.spec_from_file_location('audit',Path(__file__).with_name('01_data_trends.py'));a=util.module_from_spec(spec);spec.loader.exec_module(a)
R,O,S,save,INDS=a.R,a.O,a.S,a.save,a.INDS
def kmeans(X,k,seed=42,ninit=80):
 rng=np.random.default_rng(seed);best=None
 for rep in range(ninit):
  c=[X[rng.integers(len(X))]]
  for j in range(1,k):
   dd=np.min(((X[:,None,:]-np.array(c)[None,:,:])**2).sum(2),1);c.append(X[rng.choice(len(X),p=dd/dd.sum())] if dd.sum()>0 else X[rng.integers(len(X))])
  c=np.array(c)
  for _ in range(300):
   d=((X[:,None,:]-c[None,:,:])**2).sum(2);lab=d.argmin(1);nc=np.array([X[lab==j].mean(0) if (lab==j).any() else X[rng.integers(len(X))] for j in range(k)])
   if np.max(abs(nc-c))<1e-8:break
   c=nc
  inertia=np.min(((X[:,None,:]-c[None,:,:])**2).sum(2),1).sum()
  if best is None or inertia<best[0]:best=(inertia,lab.copy(),c.copy())
 return best
def ari(l1,l2):
 tab=pd.crosstab(l1,l2).to_numpy();comb=lambda x:x*(x-1)/2;n=tab.sum();ix=comb(tab).sum();r=comb(tab.sum(1)).sum();c=comb(tab.sum(0)).sum();ex=r*c/comb(n);den=(r+c)/2-ex
 return (ix-ex)/den if den else 1.
def silhouette(X,l):
 D=np.sqrt(((X[:,None,:]-X[None,:,:])**2).sum(2));vals=[]
 for i in range(len(X)):
  own=l==l[i];aa=D[i,own].sum()/max(own.sum()-1,1);bb=min(D[i,l==j].mean() for j in np.unique(l) if j!=l[i]);vals.append((bb-aa)/max(aa,bb) if own.sum()>1 else 0)
 return np.mean(vals)
def albers(lon,lat):
 e=np.sqrt(0.0066943799901413165);rad=np.pi/180
 def q(phi):s=np.sin(phi);return (1-e*e)*(s/(1-e*e*s*s)-np.log((1-e*s)/(1+e*s))/(2*e))
 def m(phi):return np.cos(phi)/np.sqrt(1-e*e*np.sin(phi)**2)
 p1,p2=25*rad,47*rad;n=(m(p1)**2-m(p2)**2)/(q(p2)-q(p1));c=m(p1)**2+n*q(p1);rho=6378.137*np.sqrt(c-n*q(np.asarray(lat)*rad))/n;rho0=6378.137*np.sqrt(c-n*q(0))/n;theta=n*(np.asarray(lon)-105)*rad
 return np.column_stack([rho*np.sin(theta),rho0-rho*np.cos(theta)])
def distances(x,y):return np.sqrt(((x[:,None,:]-y[None,:,:])**2).sum(2))
def kernel(D,k):
 h=np.partition(D,int(k)-1,axis=1)[:,int(k)-1,None]*1.0000001;u=D/np.maximum(h,1e-12);return np.where(u<1,(1-u*u)**2,0)
def gwr(coords,y,z,bw,test=None,zt=None):
 D=distances(coords if test is None else test,coords);W=kernel(D,bw);X=np.column_stack([np.ones(len(z)),z]);xx=np.einsum('ij,jk,jl->ikl',W,X,X);inv=np.linalg.pinv(xx);bet=np.einsum('ijk,lk,il,l->ij',inv,X,W,y);zt=z if zt is None else zt;pred=bet[:,0]+bet[:,1]*zt
 if test is not None:return pred
 h=np.einsum('ij,ijk,ik->i',X,inv,X)*np.diag(W);enp=h.sum();rss=((y-pred)**2).sum();n=len(y);aicc=n*np.log(max(rss/n,1e-300))+n*np.log(2*np.pi)+n*(n+enp)/(n-enp-2) if n>enp+2 else np.inf
 return pred,bet,enp,aicc
def select_gwr(coords,y,z):
 best=(np.inf,None)
 for k in range(min(44,len(y)-2),len(y)+1):
  pred,bet,enp,ic=gwr(coords,y,z,k)
  if ic<best[0]:best=(ic,k)
 return best[1]
def moran(e,W,rng,B=999):
 v=e-e.mean();den=v@v;I=len(v)/W.sum()*(v@W@v)/den;sim=[]
 for b in range(B):u=rng.permutation(v);sim.append(len(v)/W.sum()*(u@W@u)/den)
 exp=-1/(len(v)-1);p=(1+np.sum(abs(np.array(sim)-exp)>=abs(I-exp)))/(B+1)
 return I,p
def student_p(t,df=154):
 # t双侧P=I_{df/(df+t²)}(df/2,1/2)，Lentz连分式
 def cf(aa,bb,x):
  qab=aa+bb;qap=aa+1;qam=aa-1;c=1.;d=1-qab*x/qap;d=1/max(d,1e-300);h=d
  for m in range(1,201):
   m2=2*m;v=m*(bb-m)*x/((qam+m2)*(aa+m2));d=1+v*d;d=d if abs(d)>1e-300 else 1e-300;c=1+v/c;c=c if abs(c)>1e-300 else 1e-300;d=1/d;h*=d*c;v=-(aa+m)*(qab+m)*x/((aa+m2)*(qap+m2));d=1+v*d;d=d if abs(d)>1e-300 else 1e-300;c=1+v/c;c=c if abs(c)>1e-300 else 1e-300;d=1/d;delta=d*c;h*=delta
   if abs(delta-1)<3e-14:break
  return h
 x=df/(df+t*t);aa=df/2;bb=.5
 if x>=1:return 1.
 bt=math.exp(math.lgamma(aa+bb)-math.lgamma(aa)-math.lgamma(bb)+aa*math.log(x)+bb*math.log1p(-x))
 return bt*cf(aa,bb,x)/aa if x<(aa+1)/(aa+bb+2) else 1-bt*cf(bb,aa,1-x)/bb
def main():
 rng=np.random.default_rng(20261221);panel=pd.read_csv(S/'standardized_long_dataset.csv');tm=pd.read_csv(S/'trend_matrix.csv');meta=panel.groupby('Site').first();sites=sorted(meta.index);meta=meta.loc[sites];coords=albers(meta.Longitude,meta.Latitude);save(pd.DataFrame(dict(Site=sites,x_km=coords[:,0],y_km=coords[:,1])),'projected_coords')
 # 聚类在完全相同特征下独立实现Lloyd算法，随机初始化实现与sklearn不同
 features=pd.read_csv(S/'cluster_features.csv').sort_values('Site');cols=[i+'_sen_year' for i in INDS]+[i+'_diff_std' for i in INDS];X=features[cols].to_numpy();Z=(X-X.mean(0))/X.std(0,ddof=1);checks=[]
 for j,c in enumerate(cols):
  ind=c.split('_')[0];v=tm[tm.indicator==ind].sort_values('Site').sen_slope.to_numpy()*12 if c.endswith('sen_year') else np.array([np.std(np.diff(g[ind+'_norm'].to_numpy()),ddof=1) for _,g in panel.groupby('Site')]);checks.append(dict(feature=c,最大误差=float(np.max(abs(v-X[:,j])))))
 save(checks,'cluster_feature_checks');save(pd.DataFrame(Z,columns=cols).corr().reset_index(),'cluster_feature_correlations');ks=[]
 for k in range(2,9):
  iner,lab,c=kmeans(Z,k);ks.append(dict(k=k,silhouette=silhouette(Z,lab),inertia=iner))
 _,lab,c=kmeans(Z,2,ninit=200);old=pd.read_csv(S/'cluster_results.csv').sort_values('Site').cluster.to_numpy();stability=[]
 for seed in [1,7,10,42,123,2026]:
  _,l,_=kmeans(Z,2,seed,ninit=100);stability.append(dict(类型='随机种子',重复=seed,ARI=ari(lab,l)))
 for b in range(100):
  idx=rng.integers(0,len(Z),len(Z));_,l,c=kmeans(Z[idx],2,seed=42,ninit=20);lu=((Z[:,None,:]-c[None,:,:])**2).sum(2).argmin(1);uniq=np.unique(idx);oob=np.setdiff1d(np.arange(len(Z)),uniq)
  stability.append(dict(类型='Bootstrap',重复=b,ARI=ari(lab[idx],l),ARI_all_projection=ari(lab,lu),ARI_unique=ari(lab[uniq],lu[uniq]),ARI_oob=ari(lab[oob],lu[oob]) if len(oob)>2 else np.nan))
 save(ks,'cluster_k_recomputed');save(stability,'cluster_stability_independent');save([dict(原簇人数=str(pd.Series(old).value_counts().to_dict()),独立人数=str(pd.Series(lab).value_counts().to_dict()),ARI=ari(old,lab))],'cluster_reproduction');save(pd.DataFrame(dict(Site=sites,independent_cluster=lab,original_cluster=old)),'cluster_assignments');print('clustering complete',flush=True)
 # 当前局部系数重建、ENP/AICc代数核对、独立GWR同带宽重拟合
 loc=pd.read_csv(S/'mgwr_tvalues.csv');summary=pd.read_csv(S/'mgwr_summary.csv');spatial=[];mor=[];qchecks=[];cv=[];cvpred=[];coupling=[]
 dist=distances(coords,coords);dd=dist.copy();np.fill_diagonal(dd,np.inf);W=np.zeros_like(dist)
 for j in range(155):ix=np.argsort(dd[j])[:5];W[j,ix]=1/dd[j,ix];W[j]/=W[j].sum()
 for ind in INDS:
  sub=tm[tm.indicator==ind].sort_values('Site');y=sub.sen_slope.to_numpy();means=panel.groupby('Site')[ind].mean().loc[sites].to_numpy();z=(means-means.mean())/means.std(ddof=1);lo=loc[loc.indicator==ind].sort_values('Site');su=summary[summary.indicator==ind].iloc[0];Xo=np.column_stack([np.ones(155),z]);bo=np.linalg.lstsq(Xo,y,rcond=None)[0]
  preds={'OLS':Xo@bo,'GWR_保存系数':lo.local_intercept.to_numpy()+lo.local_baseline_mean.to_numpy()*z,'MGWR_保存系数':lo.local_intercept_mgwr.to_numpy()+lo.local_baseline_mean_mgwr.to_numpy()*z};pg,bg,en,ic=gwr(coords,y,z,su.gwr_bw);preds['GWR_独立重拟合']=pg
  for model,p in preds.items():
   e=y-p;I,pp=moran(e,W,rng);mor.append(dict(indicator=ind,model=model,Moran_I=I,permutation_P=pp,B=999));spatial.append(dict(indicator=ind,model=model,R2=1-np.sum(e**2)/np.sum((y-y.mean())**2),RMSE=np.sqrt(np.mean(e**2)),GWR_coef_max_diff=np.max(abs(bg-lo[['local_intercept','local_baseline_mean']].to_numpy())) if model=='GWR_独立重拟合' else np.nan,ENP_recomputed=en if model=='GWR_独立重拟合' else np.nan,AICc_recomputed=ic if model=='GWR_独立重拟合' else np.nan))
  pp=np.array([student_p(t) for t in lo.t_baseline_mean_mgwr]);qq=a.bh(pp);qchecks.append(dict(indicator=ind,FDR数=int((qq<.05).sum()),q最大误差=np.max(abs(qq-lo.q_baseline_mgwr.to_numpy())),t系数除SE最大误差=np.max(abs(lo.local_baseline_mean_mgwr/lo.se_baseline_mgwr-lo.t_baseline_mean_mgwr)),ENP记录=su.ENP,trS记录=su.trS,说明='MGWR原保存系数重建及代数核验；官方带宽重搜索未运行'))
  for seed in [42,43,44]:
   _,bl,_=kmeans(coords,8,seed,ninit=20);out={m:np.zeros(155) for m in ['OLS','GWR']}
   for f in range(8):
    te=bl==f;tr=~te;mu=means[tr].mean();sd=means[tr].std(ddof=1);zt=(means[tr]-mu)/sd;ze=(means[te]-mu)/sd;bb=np.linalg.lstsq(np.column_stack([np.ones(tr.sum()),zt]),y[tr],rcond=None)[0];out['OLS'][te]=bb[0]+bb[1]*ze;bw=select_gwr(coords[tr],y[tr],zt);out['GWR'][te]=gwr(coords[tr],y[tr],zt,bw,coords[te],ze)
   for model,p in out.items():
    cv.append(dict(indicator=ind,seed=seed,model=model,R2=1-np.sum((y-p)**2)/np.sum((y-y.mean())**2),RMSE=np.sqrt(np.mean((y-p)**2)),说明='独立KMeans实现，训练折标准化，GWR整数带宽遍历；非原sklearn/黄金搜索逐值复现'))
    for j in range(155):cvpred.append(dict(indicator=ind,seed=seed,model=model,Site=sites[j],block=int(bl[j]),observed=y[j],predicted=p[j]))
  # 同序列均值-斜率耦合零假设：各站保持均值方差季节性，同步置换年份，不事先假定相关性
  mat=panel.pivot(index='date',columns='Site',values=ind).sort_index()[sites].to_numpy().T.reshape(155,8,12);yi,yj=np.triu_indices(8,1);obs=np.corrcoef(means,y)[0,1];sim=[]
  for b in range(499):
   perm=rng.permutation(8);v=mat[:,perm,:].reshape(155,96);ii,jj=np.triu_indices(96,1);sl=np.median((v[:,jj]-v[:,ii])/(jj-ii),axis=1);sim.append(np.corrcoef(means,sl)[0,1])
  early=mat[:,:4,:].mean((1,2));late=mat[:,4:,:].reshape(155,48);ii,jj=np.triu_indices(48,1);ls=np.median((late[:,jj]-late[:,ii])/(jj-ii),1);coupling.append(dict(indicator=ind,同期均值与斜率r=obs,零假设r中位数=np.median(sim),零假设r下限=np.quantile(sim,.025),零假设r上限=np.quantile(sim,.975),置换P=(1+np.sum(abs(np.array(sim))>=abs(obs)))/500,早期均值与后期斜率r=np.corrcoef(early,ls)[0,1],限制='499次同步年份置换保留同期空间结构和季节性，需年份可交换；非因果检验'))
  print('spatial complete',ind,flush=True)
 save(spatial,'spatial_fit_reconstruction');save(mor,'spatial_residual_moran');save(qchecks,'mgwr_inference_checks');save(cv,'spatial_cv_independent');save(cvpred,'spatial_cv_predictions');save(coupling,'mean_slope_coupling')
 # 名称同一化候选，不擅自合并
 sel=pd.read_csv(R/'sample_selection_372.csv');sel['normalized_name']=sel.Site.map(lambda x:unicodedata.normalize('NFKC',x).replace(' ',''));save(sel[sel.duplicated('normalized_name',False)],'duplicate_name_candidates')
if __name__=='__main__':main()
