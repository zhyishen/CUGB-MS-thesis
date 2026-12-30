"""仅为合成无趋势校准示例，不填充任何监测记录。"""
from pathlib import Path
import itertools,sys,os
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
O=Path(__file__).resolve().parents[1];sys.path.insert(0,str(O/'logs/model_env'));sys.dont_write_bytecode=True
from scipy.stats import rankdata
from scipy.special import ndtr
import numpy as np,pandas as pd
rng=np.random.default_rng(20261221);nt=1000;t=np.arange(96);i,j=np.triu_indices(96,1);u,v=np.triu_indices(8,1)
perm=np.array(list(itertools.permutations(range(8))));w=np.sign(perm[:,v]-perm[:,u]).astype('f')
def score(x):
 h,k=np.triu_indices(x.shape[1],1);return np.sign(x[:,k]-x[:,h]).sum(1)
def prob(S,V):return 2*ndtr(-np.maximum(abs(S)-1,0)/np.sqrt(np.where(V>0,V,np.nan)))
def ar(x):
 a=x[:,1:];b=x[:,:-1];a=a-a.mean(1,keepdims=True);b=b-b.mean(1,keepdims=True);return (a*b).sum(1,keepdims=True)/np.sqrt((a*a).sum(1,keepdims=True)*(b*b).sum(1,keepdims=True))
def var(n):return n*(n-1)*(2*n+5)/18
rows=[]
for amp,rho in [(0,0),(4,0),(4,.4),(4,.75)]:
 x=rng.normal(size=(nt,96))
 for h in range(1,96):x[:,h]=rho*x[:,h-1]+np.sqrt(1-rho**2)*x[:,h]
 x+=amp*np.cos(2*np.pi*t/12)
 sl=np.median((x[:,j]-x[:,i])/(j-i),axis=1)[:,None];d=x-sl*t
 raw=score(x);p={'M1':prob(raw,var(96)),'M2':prob(score(x[:,1:]-ar(x)*x[:,:-1]),var(95)),'M3':prob(score(d[:,1:]-ar(d)*d[:,:-1]+sl*t[1:]),var(95))}
 z=x.reshape(nt,8,12);D=np.sign(z[:,v]-z[:,u]).sum(2);S=D.sum(1)
 p['M4']=prob(S,12*var(8))
 r=rankdata(d,axis=1)-48.5;fac=1.
 for k in range(1,94):
  a=(r[:,k:]*r[:,:-k]).sum(1)/(r*r).sum(1)
  fac=fac+2*(96-k)*(95-k)*(94-k)/(96*95*94)*np.where(abs(a)>1.96/np.sqrt(96),a,0)
 p['M5']=prob(raw,var(96)*fac)
 c=(rankdata(z,axis=1)-4.5).sum(2);p['HS84']=prob(S,((D*D).sum(1)+4*(c*c).sum(1))/3)
 p['年度置换']=np.concatenate([(abs(w@D[l:l+50].astype('f').T)>=abs(S[l:l+50])).mean(0) for l in range(0,nt,50)])
 for k,y in p.items():rows.append([amp,rho,k,np.isfinite(y).sum(),(y<.05).sum()/np.isfinite(y).sum()])
a=pd.DataFrame(rows,columns='季节半振幅 误差AR1 方法 有效数 有效中拒绝率'.split());a.to_csv(O/'results/null_experiment.csv',encoding='utf-8-sig',index=False);print(a.pivot(index=['季节半振幅','误差AR1'],columns='方法',values='有效中拒绝率').round(3))

