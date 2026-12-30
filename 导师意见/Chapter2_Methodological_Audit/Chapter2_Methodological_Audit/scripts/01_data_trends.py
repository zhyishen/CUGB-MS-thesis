"""独立核查。仅numpy/pandas；所有月份保留原时间坐标。种子20261221。"""
from pathlib import Path
import sys,json,math,platform,runpy,contextlib,io
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[2]; O=ROOT/'Chapter2_Methodological_Audit'; R=O/'results'; S=ROOT/'第二章 数据'/'data_revised'; CODE=ROOT/'第二章 代码'/'analysis'
INDS=['WT','DO','TN','TP']; PHYS={'WT':(-2,45),'DO':(0,30),'TN':(0,100),'TP':(0,10)}; FLOOR=dict(zip(INDS,[1.5,1,.2,.02]))
def save(d,n):
 if not isinstance(d,pd.DataFrame):d=pd.DataFrame(d)
 d.to_csv(R/(n+'.csv'),index=False,encoding='utf-8-sig');return d
def sen(x,t=None):
 x=np.array(x,float);t=np.arange(len(x)) if t is None else np.asarray(t);ok=np.isfinite(x);x=x[ok];t=t[ok];i,j=np.triu_indices(len(x),1)
 return np.median((x[j]-x[i])/(t[j]-t[i])) if len(i) else np.nan
def mk(x):
 x=np.asarray(x);x=x[np.isfinite(x)];n=len(x);i,j=np.triu_indices(n,1);s=float(np.sign(x[j]-x[i]).sum());_,c=np.unique(x,return_counts=True);v=(n*(n-1)*(2*n+5)-np.sum(c*(c-1)*(2*c+5)))/18
 return s,v,n
def zp(s,v):
 if not np.isfinite(v) or v<=0:return np.nan,np.nan
 z=(s-np.sign(s))/np.sqrt(v);return z,math.erfc(abs(z)/np.sqrt(2))
def corr(x,k=1):
 a=x[:-k];b=x[k:];ok=np.isfinite(a)&np.isfinite(b)
 return np.corrcoef(a[ok],b[ok])[0,1] if ok.sum()>3 and np.std(a[ok])*np.std(b[ok])>0 else 0.
def bh(p):
 p=np.asarray(p);q=np.full(len(p),np.nan);ok=np.isfinite(p);v=p[ok];idx=np.argsort(v);tmp=np.empty(len(v));tmp[idx]=np.minimum(1,np.minimum.accumulate((v[idx]*len(v)/np.arange(1,len(v)+1))[::-1])[::-1]);q[ok]=tmp;return q
def maxgap(mask):
 cur=best=0
 for b in mask:cur=cur+1 if b else 0;best=max(best,cur)
 return best
def qc(x,ind):
 t=np.arange(len(x));ok=np.isfinite(x);physical=ok&((x<PHYS[ind][0])|(x>PHYS[ind][1]));b=sen(x);a=np.nanmedian(x-b*t);d=x-a-b*t
 med=pd.Series(d).groupby(t%12).transform('median').to_numpy();res=d-med;mad=np.nanmedian(np.abs(res-np.nanmedian(res)))*1.4826
 if not np.isfinite(mad) or mad==0:mad=np.nanstd(res,ddof=1)
 if not np.isfinite(mad):mad=0
 stat=ok&~physical&(np.abs(res)>max(4*mad,FLOOR[ind])) if mad>0 else np.zeros(len(x),bool)
 candidate=stat.copy();stat[[0,-1]]=False
 return physical,stat,candidate,res,mad,b
def fill(x):return pd.Series(x).interpolate(limit_area='inside').to_numpy()
def reproduce():
 """执行学生预处理与趋势原算法，只在执行副本替换输入输出路径。"""
 raw=pd.read_excel(ROOT/'Lakedata.xlsx');raw.to_csv(R/'raw_for_student.csv',index=False,encoding='gb18030')
 dest=O/'results'/'student_reproduction';dest.mkdir(exist_ok=True)
 for name in ['20_preprocess.py','21_trend_lib.py','22_trend.py']:
  src=(CODE/name).read_text(encoding='utf-8');lines=src.splitlines();out=[]
  for l in lines:
   if l.startswith('RAW ='):l='RAW = '+repr(str(R/'raw_for_student.csv'))
   if l.startswith('OUT ='):l='OUT = '+repr(str(dest))
   out.append(l)
  p=O/'scripts'/('student_'+name);p.write_text('\n'.join(out),encoding='utf-8')
 # 22脚本依赖同目录21库，独立复制版本
 (O/'scripts'/'21_trend_lib.py').write_text((CODE/'21_trend_lib.py').read_text(encoding='utf-8'),encoding='utf-8')
 with (O/'logs'/'student_reproduction.log').open('w',encoding='utf-8') as f,contextlib.redirect_stdout(f):
  runpy.run_path(str(O/'scripts'/'student_20_preprocess.py'),run_name='__main__');runpy.run_path(str(O/'scripts'/'student_22_trend.py'),run_name='__main__')
 checks=[]
 for name in ['standardized_long_dataset.csv','trend_matrix.csv','qc_report_by_series.csv','minmax_scalers.csv','fft_features.csv']:
  a=pd.read_csv(S/name);b=pd.read_csv(dest/name);nums=a.select_dtypes('number').columns.intersection(b.select_dtypes('number').columns)
  checks.append(dict(file=name,rows_original=len(a),rows_recomputed=len(b),max_numeric_abs_diff=float(np.nanmax(np.abs(a[nums].to_numpy()-b[nums].to_numpy())))))
 save(checks,'reproduction_checks')
def main():
 reproduce();print('student preprocess/trend executed',flush=True)
 raw=pd.read_excel(ROOT/'Lakedata.xlsx');raw['Month']=raw.Month.map({m:i+1 for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])});raw['t']=(raw.Year-2016)*12+raw.Month-1
 meta=['Longitude','Latitude','Province','Basin','Classification','BC','Type'];g=raw.groupby(['Site','Year','Month'],as_index=False).agg({**{c:'first' for c in meta},**{c:'mean' for c in INDS}});g['t']=(g.Year-2016)*12+g.Month-1
 sites=sorted(raw.Site.unique());mi=pd.MultiIndex.from_product([sites,range(96)],names=['Site','t']);full=g.set_index(['Site','t'])[INDS].reindex(mi);metadata=raw.groupby('Site')[meta].first().reindex(sites)
 selections=[];quality=[];schemes={k:[] for k in 'ABC'}
 for site in sites:
  x=full.loc[site];miss=x.isna().sum();st=x.iloc[0].notna().all();en=x.iloc[-1].notna().all();eligible=st and en and (miss<=12).all();reasons=[]
  if not st:reasons.append('2016-01至少一指标缺失')
  if not en:reasons.append('2023-12至少一指标缺失')
  if (miss>12).any():reasons.append('缺失超过12月:'+','.join(miss.index[miss>12]))
  selections.append(dict(Site=site,保留=eligible,排除原因='；'.join(reasons),首月四项实测=st,末月四项实测=en,**{f'{i}_missing':int(miss[i]) for i in INDS},**metadata.loc[site].to_dict()))
  if not eligible:continue
  for ind in INDS:
   v=x[ind].to_numpy();phy,stat,candidate,res,mad,b=qc(v,ind);a=v.copy();a[phy]=np.nan;bb=v.copy();bb[phy|stat]=np.nan
   vals={'A':a,'B':fill(bb),'C':fill(a)}
   for k in vals:schemes[k].append(dict(Site=site,indicator=ind,values=vals[k]))
   for t in range(96):quality.append(dict(Site=site,indicator=ind,t=t,date=str(pd.Timestamp('2016-01-01')+pd.DateOffset(months=t))[:10],raw=v[t],原始缺失=not np.isfinite(v[t]),物理越界=bool(phy[t]),统计异常=bool(stat[t]),端点候选异常=bool(candidate[t] and t in [0,95]),残差=res[t],MAD=mad,异常阈值=max(4*mad,FLOOR[ind]),A=vals['A'][t],B=vals['B'][t],C=vals['C'][t],B插补=bool(not np.isfinite(v[t]) or phy[t] or stat[t]),C插补=bool(not np.isfinite(v[t]) or phy[t])))
 sel=save(selections,'sample_selection_372');q=save(quality,'quality_flags_59520');print('independent sample/QC',q.shape,flush=True)
 counts=[]
 for field in ['Province','Basin','Classification','Type']:
  for group,z in sel.groupby(field,dropna=False):counts.append(dict(字段=field,类别=group,初始=len(z),保留=int(z['保留'].sum()),排除=int((~z['保留']).sum()),初始占比=len(z)/372,保留占比=z['保留'].sum()/155))
 save(counts,'sample_composition');save(raw[raw.duplicated(['Site','Year','Month'],keep=False)].sort_values(['Site','t']),'duplicate_observations')
 changes=raw.groupby('Site')[meta].nunique(dropna=False);save(changes.reset_index(),'metadata_nunique');save(metadata.reset_index()[metadata.reset_index().duplicated(['Longitude','Latitude'],False)],'same_coordinates')
 extras=[]
 for c in raw.columns:
  if c not in ['Site','Year','Month','t']+meta+INDS:extras.append(dict(变量=c,有效单元格=int(raw[c].notna().sum()),覆盖站点=int(raw[raw[c].notna()].Site.nunique()),说明='同期水环境变量或水位/流量/库容，非独立气候/土地利用资料；单位及来源待确认'))
 save(extras,'external_variable_inventory')
 rows=[];structure=[];sens=[];rng=np.random.default_rng(20261221)
 for scheme,series in schemes.items():
  for item in series:
   site,ind,x=item['Site'],item['indicator'],item['values'];t=np.arange(96);sl=sen(x);r1=corr(x);d=x-sl*t;rd=corr(d);cl=pd.Series(d).groupby(t%12).transform('median').to_numpy();adj=d-cl
   xp=x[1:]-r1*x[:-1];tf=d[1:]-rd*d[:-1]+sl*t[1:];s,v,n=mk(x);sp,vp,npw=mk(xp);sf,vf,ntf=mk(tf)
   sm=vm=0;ss=[];scount=0
   for m in range(12):
    xm=x[m::12];s0,v0,_=mk(xm);sm+=s0;vm+=v0;yy=np.arange(8);ok=np.isfinite(xm);ii,jj=np.triu_indices(ok.sum(),1);xx=xm[ok];tt=yy[ok];ss.extend(((xx[jj]-xx[ii])/((tt[jj]-tt[ii])*12)).tolist());scount+=len(ii)
   ssl=np.median(ss);rank=pd.Series(d).rank().to_numpy();rank=rank-np.nanmean(rank);ac=[];nvalid=np.isfinite(x).sum();den=np.nansum(rank**2)
   for k in range(1,96):
    a=rank[:-k];b2=rank[k:];ok=np.isfinite(a)&np.isfinite(b2);rho=np.nansum(a*b2)/den if den else 0
    if abs(rho)>1.96/np.sqrt(nvalid):ac.append((nvalid-k)*(nvalid-k-1)*(nvalid-k-2)*rho if k<nvalid else 0)
   factor=1+2*sum(ac)/(nvalid*(nvalid-1)*(nvalid-2));vh=v*factor
   # 原始量纲Sen iid区间仅为条件区间；季节残差按两年移动块Bootstrap为探索区间
   ok=np.isfinite(x);ii,jj=np.triu_indices(ok.sum(),1);xx=x[ok];tt=t[ok];slopes=np.sort((xx[jj]-xx[ii])/(tt[jj]-tt[ii]));ci=1.96*np.sqrt(v);l=max(0,int(np.floor((len(slopes)-ci)/2)));h=min(len(slopes)-1,int(np.ceil((len(slopes)+ci)/2)))
   for method,st,var,nn in [('M1',s,v,n),('M2',sp,vp,npw),('M3',sf,vf,ntf),('M4',sm,vm,n),('M5',s,vh,n)]:
    z,p=zp(st,var);slope=ssl if method=='M4' else sl
    rows.append(dict(scheme=scheme,Site=site,indicator=ind,method=method,n=nn,S=st,variance=var,Z=z,P=p,方向='上升' if z>0 else '下降' if z<0 else '不定',sen_month=slope,sen_year=slope*12,sen_iid_L=slopes[l]*12,sen_iid_U=slopes[h]*12,CI说明='iid条件区间不适合未经处理的自相关季节序列',HR_factor=factor if method=='M5' else np.nan,方向冲突=bool(np.sign(st)!=np.sign(slope) and st!=0 and slope!=0),缺测说明='A方案PW/TFPW仅用相邻有效月，HR为缺测秩近似敏感性结果' if scheme=='A' else '完整月序列'))
   if scheme=='B':
    structure.append(dict(Site=site,indicator=ind,r1_raw=r1,r1_detrend=rd,r1_deseason=corr(adj),r12_raw=corr(x,12),r1_PW=corr(xp),r12_PW=corr(xp,12),PW_lag1_exceeds=abs(corr(xp))>1.96/np.sqrt(95),PW_lag12_exceeds=abs(corr(xp,12))>1.96/np.sqrt(95),r12_annual_resid=corr(adj,12)))
   sens.append(dict(scheme=scheme,Site=site,indicator=ind,Sen_year=sl*12,seasonal_Sen_year=ssl*12,mean=np.nanmean(x),season_amp=float(pd.Series(x).groupby(t%12).mean().max()-pd.Series(x).groupby(t%12).mean().min()),diff_std=np.nanstd(np.diff(x),ddof=1),n_valid=int(np.isfinite(x).sum()),n_valid_diffs=int((np.isfinite(x[:-1])&np.isfinite(x[1:])).sum()),max_gap=maxgap(~np.isfinite(x))))
  print('trends',scheme,flush=True)
 tr=pd.DataFrame(rows);tr['q155']=tr.groupby(['scheme','method','indicator']).P.transform(lambda p:bh(p));tr['q620']=tr.groupby(['scheme','method']).P.transform(lambda p:bh(p));tr=tr.merge(sel[['Site','Longitude','Latitude','Province','Basin','Classification']],on='Site');save(tr,'trend_all_methods');save(structure,'serial_diagnostics');save(sens,'processing_sensitivity')
 summaries=[]
 for (scheme,method,ind),z in tr.groupby(['scheme','method','indicator']):
  for cutoff in ['P','q155','q620']:
   sig=z[cutoff]<.05;summaries.append(dict(scheme=scheme,method=method,indicator=ind,校正=cutoff,显著=int(sig.sum()),上升=int((sig&(z.Z>0)).sum()),下降=int((sig&(z.Z<0)).sum()),方向冲突=int(z['方向冲突'].sum())))
 save(summaries,'trend_summary')
 # 2年循环移动块残差Bootstrap；保留固定季节基线与斜率。区间因8年仅作敏感性。
 boot=[];perms=np.array([rng.permutation(8) for _ in range(1999)]);yi,yj=np.triu_indices(8,1)
 for item in schemes['B']:
  x=item['values'];mat=x.reshape(8,12);b=np.median((mat[yj]-mat[yi])/((yj-yi)[:,None]*12));t=np.arange(96);d=x-b*t;cl=pd.Series(d).groupby(t%12).transform('median').to_numpy();e=(d-cl).reshape(8,12);e=e-e.mean(axis=0);season_sl=[]
  starts=rng.integers(0,8,(399,4));ids=np.stack([starts,(starts+1)%8],axis=2).reshape(399,8);bx=(e[ids]+cl.reshape(8,12)[None,:,:]+b*t.reshape(8,12)[None,:,:]);slo=(bx[:,yj,:]-bx[:,yi,:])/((yj-yi)[None,:,None]*12);bs=np.median(slo,axis=(1,2))*12
  mat=x.reshape(8,12);ps=np.sign(mat[perms[:,yj]]-mat[perms[:,yi]]).sum(axis=(1,2));obs=np.sign(mat[yj]-mat[yi]).sum();pp=(1+np.sum(np.abs(ps)>=abs(obs)))/2000
  boot.append(dict(Site=item['Site'],indicator=item['indicator'],seasonal_sen_year=np.median((mat[yj]-mat[yi])/((yj-yi)[:,None]*12))*12,block2_ci_L=np.quantile(bs,.025),block2_ci_U=np.quantile(bs,.975),year_permutation_P=pp,限制='仅8年；年置换假设年际可交换，2年块区间为探索性敏感性'))
 bd=pd.DataFrame(boot);bd['q155']=bd.groupby('indicator').year_permutation_P.transform(lambda p:bh(p));bd['q620']=bh(bd.year_permutation_P);save(bd,'seasonal_block_bootstrap')
 # FFT对照：去均值、去线性趋势、Hann加窗，最低频对应记录长度并非已证实周期
 fr=[]
 for item in schemes['B']:
  x=item['values'];n=len(x);t=np.arange(n);d=x-np.polyval(np.polyfit(t,x,1),t)
  for label,vx in [('原方案',x-x.mean()),('线性去趋势',d),('去趋势_Hann',d*np.hanning(n))]:
   amp=2*np.abs(np.fft.rfft(vx))/n;amp[0]=0;k=np.argmax(amp);fr.append(dict(Site=item['Site'],indicator=item['indicator'],处理=label,主导周期月=n/k,年频振幅=amp[8],最低频振幅=amp[1]))
 save(fr,'fft_sensitivity')
 (O/'logs'/'environment.json').write_text(json.dumps(dict(python=sys.version,executable=sys.executable,platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__,seed=20261221,unavailable=['scipy','statsmodels','sklearn','mgwr','pyproj','matplotlib'],说明='未安装或修改原环境；复杂统计以numpy独立实现，官方MGWR重新带宽搜索无法核实'),ensure_ascii=False,indent=2),encoding='utf-8')
 print(pd.DataFrame(summaries).query("scheme=='B'").to_string(index=False),flush=True)
if __name__=='__main__':main()
