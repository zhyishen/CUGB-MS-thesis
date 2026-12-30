"""原程序只读加载。模型复现用独立依赖目录，未改原文件。按指标分进程运行相同的折。"""
import sys,os,time,re,contextlib,traceback,shutil,subprocess
from pathlib import Path
O=Path(__file__).resolve().parents[1]; R=O/'results'; S=O.parent/'第二章 数据/data_revised'; C=O.parent/'第二章 代码/analysis';L=O/'logs'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','LOKY_MAX_CPU_COUNT']:os.environ[k]='1'
sys.path.insert(0,str(L/'model_env'));sys.dont_write_bytecode=True
out=R/'models_original';out.mkdir(exist_ok=True)
def execute(name,dest,ind=None,foldscale=False):
 src=(C/name).read_text(encoding='utf-8-sig')
 src=re.sub(r'^OUT = .*','OUT = '+repr(dest.as_posix()),src,flags=re.M)
 src=src.replace('fixed=False).fit()', 'fixed=False,n_jobs=1).fit()')
 if ind:src=src.replace('for ind in INDS:',f'for ind in [{ind!r}]:')
 if name.startswith('26'):
  if foldscale:
   src=src.replace('            Xtr = ztr.reshape','            ztr, zte = [(x-ztr.mean())/ztr.std(ddof=1) for x in (ztr,zte)]\n            Xtr = ztr.reshape')
  src=src.replace('        for m in pred_rep:', '''            pars=np.asarray(mfit.params)
            dd=pairwise(cte,ctr)
            order=dd.argsort(1)[:,:5]
            wi=1/np.maximum(np.take_along_axis(dd,order,1),1e-9)
            wi/=wi.sum(1,keepdims=True)
            alt=(wi*(pars[order,0]+pars[order,1]*zte[:,None])).sum(1)
            # 同一训练拟合，比较两种折外延拓，另查训练位置回代近似误差
            trainfit=predict_mgwr_surface(ctr,ytr,ztr,ctr,ztr,*mbw,pars)
            pd.DataFrame(dict(indicator=ind,seed=seed,fold=fold,Site=sub.Site.to_numpy()[te],ntrain=len(ti),obs=yte,OLS=pred_rep['OLS'][te],GWR=pred_rep['GWR'][te],MGWR=pred_rep['MGWR'][te],IDW5=alt,bwG=gbw,b0=mbw[0],b1=mbw[1],dist_min=dd.min(1),recon_RMSE=np.mean((trainfit-pars[:,0]-ztr*pars[:,1])**2)**.5)).to_csv(os.path.join(OUT,f'oof_{seed}_{fold}.csv'),index=False,encoding="utf-8-sig")
        for m in pred_rep:''')
 print(name,dest,flush=True)
 exec(compile(src,str(C/name),'exec'),{'__file__':str(C/name),'__name__':'__main__'})
def job(key):
 import pandas as pd,numpy as np
 folder=out/key; folder.mkdir(exist_ok=True)
 for f in ['standardized_long_dataset.csv','trend_matrix.csv','fft_features.csv']:shutil.copyfile(S/f,folder/f)
 if key=='other':
  shutil.copyfile(C/'21_trend_lib.py',folder/'21_trend_lib.py')
  src=(C/'22_trend.py').read_text(encoding='utf-8').replace('OUT = "通用/数据/data_revised"','OUT = '+repr(folder.as_posix()))
  exec(compile(src,'22_trend.py','exec'),{'__file__':str(folder/'22_trend.py'),'__name__':'__main__'})
  for f in ['23_starima.py','24_cluster.py']:execute(f,folder)
 else:
  execute('25_mgwr_gwr.py',folder,key);execute('26_spatial_validation.py',folder,key)
  fold=folder/'train_scale';fold.mkdir(exist_ok=True)
  for f in ['standardized_long_dataset.csv','trend_matrix.csv','mgwr_summary.csv','gwr_summary.csv']:shutil.copyfile(folder/f,fold/f)
  execute('26_spatial_validation.py',fold,key,True)
 print('DONE',key,flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:job(sys.argv[1])
 else:
  import importlib.metadata as md
  (L/'model_versions.txt').write_text('\n'.join(sorted(str(p.name)+'=='+p.version for p in md.distributions(path=[str(L/'model_env')]))),encoding='utf-8')
  jobs=[]
  for k in ['WT','DO','TN','TP','other']:
   f=(L/f'run_{k}.log').open('w',encoding='utf-8')
   jobs.append(subprocess.Popen([sys.executable,'-X','utf8','-u',__file__,k],stdout=f,stderr=f))
  codes=[p.wait() for p in jobs];print(codes);sys.exit(max(codes))
