from pathlib import Path
import pandas as pd,numpy as np,re
O=Path(__file__).resolve().parents[1];R=O/'results';M=R/'models_original/other'
def d(s):return pd.read_csv(R/(s+'.csv'))
def save(a,s):pd.DataFrame(a).to_csv(R/(s+'.csv'),index=False,encoding='utf-8-sig')
def tab(cols,text):return pd.DataFrame([line.split('|') for line in text.strip().splitlines()],columns=cols.split())
ref=tab('作者 年份 原题 期刊 DOI 本章用途与限制',"""Mann HB|1945|Nonparametric Tests Against Trend|Econometrica|10.2307/1907187|独立序列秩趋势检验，不能自动消除季节性
Sen PK|1968|Estimates of the Regression Coefficient Based on Kendall’s Tau|Journal of the American Statistical Association|10.1080/01621459.1968.10480934|配对斜率中位数及区间，常规区间受序列依赖限制
Hirsch RM, Slack JR, Smith RA|1982|Techniques of trend analysis for monthly water quality data|Water Resources Research|10.1029/WR018i001p00107|月度水质同月比较和季节斜率，注意缺测机制
Hirsch RM, Slack JR|1984|A nonparametric trend test for seasonal data with serial dependence|Water Resources Research|10.1029/WR020i006p00727|跨季协方差修正，短记录或长记忆时推断仍有条件
Yue S, Pilon P, Phinney B, Cavadias G|2002|The influence of autocorrelation on the ability to detect trend in hydrological series|Hydrological Processes|10.1002/hyp.1095|趋势与自相关相互影响，比较PW和去趋势预白化
Hamed KH, Rao AR|1998|A modified Mann-Kendall trend test for autocorrelated data|Journal of Hydrology|10.1016/S0022-1694(97)00125-X|修正S方差，不能替代季节处理
Benjamini Y, Hochberg Y|1995|Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing|Journal of the Royal Statistical Society Series B|10.1111/j.2517-6161.1995.tb02031.x|在预定义检验族控制发现中的期望错误比例
Benjamini Y, Yekutieli D|2001|The control of the false discovery rate in multiple testing under dependency|The Annals of Statistics|10.1214/aos/1013699998|正依赖条件及一般依赖的保守修正
Brunsdon C, Fotheringham AS, Charlton ME|1996|Geographically Weighted Regression: A Method for Exploring Spatial Nonstationarity|Geographical Analysis|10.1111/j.1538-4632.1996.tb00936.x|局部加权关系，不能据此识别因果
Fotheringham AS, Yang W, Kang W|2017|Multiscale Geographically Weighted Regression (MGWR)|Annals of the American Association of Geographers|10.1080/24694452.2017.1352480|截距和斜率可用不同带宽，仍需解释尺度
Oshan TM, Li Z, Kang W, Wolf LJ, Fotheringham AS|2019|mgwr: A Python Implementation of Multiscale Geographically Weighted Regression for Investigating Process Spatial Heterogeneity and Scale|ISPRS International Journal of Geo-Information|10.3390/ijgi8060269|软件实现与推断。并未验证本项目自编折外延拓
Roberts DR et al.|2017|Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure|Ecography|10.1111/ecog.02881|分块方式应对应目标外推距离和可用数据
Pfeifer PE, Deutsch SJ|1980|A Three-Stage Iterative Procedure for Space-Time Modeling|Technometrics|10.1080/00401706.1980.10486099|时空序列模型识别估计与诊断，不能直接替代本项目固定效应诊断
Nickell S|1981|Biases in Dynamic Models with Fixed Effects|Econometrica|10.2307/1911408|动态固定效应有限期偏差，仅用单变量近似作量级参考
Driscoll JC, Kraay AC|1998|Consistent Covariance Matrix Estimation with Spatially Dependent Panel Data|Review of Economics and Statistics|10.1162/003465398557825|时间得分稳健推断的依据，需足够时间长度
Kapoor S, Narayanan A|2023|Leakage and the reproducibility crisis in machine-learning-based science|Patterns|10.1016/j.patter.2023.100804|预处理、选样、验证与真实使用场景一致
Rousseeuw PJ|1987|Silhouettes: A graphical aid to the interpretation and validation of cluster analysis|Journal of Computational and Applied Mathematics|10.1016/0377-0427(87)90125-7|比较簇内凝聚与最近其他簇距离，不预设硬阈值
Hennig C|2007|Cluster-wise assessment of cluster stability|Computational Statistics & Data Analysis|10.1016/j.csda.2006.11.025|重采样检验簇稳定性，与全局ARI互补
Ma T et al.|2020|China’s improving inland surface water quality since 2003|Science Advances|10.1126/sciadv.aau3798|中国内陆水质时空变化背景，监测总体和时间与本样本不同
Jane SF et al.|2021|Widespread deoxygenation of temperate lakes|Nature|10.1038/s41586-021-03550-y|温带湖泊溶解氧变化涉及采样水深及热分层，不能直接移植方向
Ji P, Chen J, Chen R et al.|2024|Nitrogen and phosphorus trends in lake sediments of China may diverge|Nature Communications|10.1038/s41467-024-46968-4|中国湖泊氮磷可能分化。沉积物记录与水柱月浓度不可等同
Hubert L, Arabie P|1985|Comparing partitions|Journal of Classification|10.1007/BF01908075|校正随机一致性的分区比较，须说明比较对象与重复加权
Moran PAP|1950|Notes on continuous stochastic phenomena|Biometrika|10.1093/biomet/37.1-2.17|空间自相关指标，本项目残差置换为探索性诊断""")
ref.insert(0,'编号',['R%02d'%i for i in range(1,len(ref)+1)]);ref['来源链接']='https://doi.org/'+ref.DOI;ref['核实范围']='已在线核题录和DOI，非逐篇全文审计';save(ref,'references')
z=d('trend_all_methods').query("scheme=='B' and method=='M2'");w=d('word_table_rows');w=w.fillna('');t=d('models_original/other/model_compare_temporal');coef=d('models_original/other/starima_coefficients');mg=d('rerun_mgwr_summary');sp=d('rerun_model_compare_spatial')
i4=['WT','DO','TN','TP'];cells=[]
def check(k,row,col,vals,label):
 r=w[(w.章内表序==k)&(w.行号==row)].iloc[0];s=str(r['原格'+str(col)]).replace(' ','').replace('−','-')
 s1=s
 for v in re.findall('×10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+',s):s=s.replace(v,'e'+v[3:].translate(str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹','-0123456789')))
 ns=re.findall(r'-?\d+\.?\d*(?:e-?\d+)?',s)
 if not isinstance(vals,list):vals=[vals]
 for h,x in enumerate(vals):
  u=ns[h];base,_,e=u.partition('e');tol=.5*10**(int(e or 0)-len(base.partition('.')[2]))
  cells.append([f'表2.{k}',row,col,h+1,label,s1,float(u),x,float(u)-x,tol,'吻合' if abs(float(u)-x)<=tol+1e-12 else '复查'])
raw=d('raw_Sheet1');q=d('quality_flags_59520');a=d('observed_grid_372');n=raw.groupby(['Site','Year','Month']).ngroups;mm=a[i4].isna().sum().sum()
for k,val in enumerate([len(raw),[n,len(raw)-n],[raw.Site.nunique(),96,len(a)],len(a)*4,[mm,mm/len(a)/4*100],q.Site.nunique(),len(q),[q.raw.isna().sum(),q.raw.isna().mean()*100],[q.B插补.sum()-q.raw.isna().sum(),100*(q.B插补.sum()-q.raw.isna().sum())/q.raw.count()],q.B插补.sum(),q.B.isna().sum(),d('fft_summary').query("处理=='原方案'").年频.sum()/620*100]):check(1,k+2,2,val,w.iloc[k+1].原格1)
for h,i in enumerate(i4):
 g=z[z.indicator==i];s=g[g.P<.05];m=mg[mg.indicator==i].iloc[0];f=coef[(coef.indicator==i)&(coef.model=='STARIMA')];u=t[(t.indicator==i)&(t.model=='STARIMA')].iloc[0]
 for j,x in enumerate([[len(s),len(s)*100/155],(s.Z>0).sum(),(s.Z<0).sum(),(g.P<.001).sum(),((g.P>=.001)&(g.P<.01)).sum(),[g.sen_month.min(),g.sen_month.max()]]):check(2,h+2,j+2,x,i)
 for j,x in enumerate([m.bw_intercept,m.bw_baseline_mean,m.R2,m.AICc,[m.sig_count_fdr05,m.neg_fdr,m.pos_fdr],[m.coef_min,m.coef_max]]):check(3,h+2,j+2,x,i)
 for j,x in enumerate([f.coef.iloc[1],f.coef.iloc[2],u.R2,u.median_lake_R2,u.neg_lake_R2]):check(4,h+2,j+2,x,i)
 for b,key in enumerate(['sen_year','diff_std']):
  for j,x in enumerate(d('models_original/other/cluster_feature_means')[i+'_'+key]):check(5,h+2+4*b,j+2,x,i+' '+key)
 for k,df in [(6,sp),(7,t)]:
  for off,(_,v) in enumerate(df[df.indicator==i].iterrows()):
   values=[v.R2,v.adj_R2,v.AICc,v.ENP,[v.test_R2,v.test_R2_sd],v.test_RMSE] if k==6 else [v.R2,v.RMSE,v.MAE,v.median_lake_R2,v.test_R2,v.test_RMSE]
   for j,x in enumerate(values):check(k,h*(9-k)+2+off,j+3,x,i+' '+v.model)
cells=pd.DataFrame(cells,columns='表 原行 原列 格内序号 指标或项目 原单元格 刊值 复算 刊减算 舍入容差 判定'.split());save(cells,'table_cell_audit');print(len(cells),cells[cells.判定=='复查'].to_string(index=False))
v=d('rerun_mgwr_tvalues').merge(d('sample_selection_372')[['Site','Province','Basin']],on='Site')
v['正负']=np.sign(v.local_baseline_mean_mgwr);save(v[v.q_baseline_mgwr<.05].groupby(['indicator','正负','Province']).size().reset_index(name='站数'),'mgwr_province')
print(v[v.q_baseline_mgwr<.05].groupby(['indicator','正负','Province']).size().unstack(fill_value=0).to_string())
print(z[z.P<.05].groupby(['indicator','方向','Province']).size().unstack(fill_value=0).to_string())

