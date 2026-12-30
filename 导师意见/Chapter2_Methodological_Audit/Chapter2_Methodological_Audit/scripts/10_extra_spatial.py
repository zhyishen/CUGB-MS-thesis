"""补充验证时，事先固定按流域整组留出和随机8折各1次，不选优。"""
from pathlib import Path
import sys,os,importlib.util as iu
spec=iu.spec_from_file_location('orig',Path(__file__).with_name('07_original_models.py'));o=iu.module_from_spec(spec);spec.loader.exec_module(o)
import pandas as pd,numpy as np
def run(key):
 for scheme in ('basin','random'):
  dest=o.out/key/scheme;dest.mkdir(exist_ok=True)
  for name in ['mgwr_summary.csv','gwr_summary.csv','trend_matrix.csv','standardized_long_dataset.csv']:o.shutil.copyfile(o.out/key/name,dest/name)
  b="np.unique(sub.Basin.to_numpy(),return_inverse=True)[1]" if scheme=='basin' else "np.random.default_rng(42).permutation(len(y))%8"
  import inspect
  src=inspect.getsource(o.execute).replace(" print(name,dest,flush=True)",''' src=src.replace("REPEAT_SEEDS = [42, 43, 44]","REPEAT_SEEDS = [42]").replace("KMeans(n_clusters=N_BLOCKS, n_init=20, random_state=seed).fit_predict(coords)",b).replace("for fold in range(N_BLOCKS):","for fold in np.unique(blocks):").replace("n_folds=N_BLOCKS","n_folds=len(np.unique(blocks))").replace('spatial block KMeans K=8',scheme)
 print(name,dest,flush=True)''')
  g=dict(vars(o),b=b,scheme=scheme);exec(src,g);g['execute']('26_spatial_validation.py',dest,key,True)
if __name__=='__main__':
 if len(sys.argv)==2:run(sys.argv[1])
 else:
  jobs=[]
  for ind in ['WT','TN','TP','DO']:
   f=(o.L/f'extra_{ind}.log').open('w',encoding='utf8');jobs.append(o.subprocess.Popen([sys.executable,'-X','utf8','-u',__file__,ind],stdout=f,stderr=f))
  print([p.wait() for p in jobs])
