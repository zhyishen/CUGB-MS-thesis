from importlib import util
from pathlib import Path
import pandas as pd,numpy as np,math,json,zipfile,re,hashlib
from PIL import Image,ImageDraw
spec=util.spec_from_file_location('a',Path(__file__).with_name('01_data_trends.py'));a=util.module_from_spec(spec);spec.loader.exec_module(a)
R,O,S,save,INDS=a.R,a.O,a.S,a.save,a.INDS
spec=util.spec_from_file_location('s',Path(__file__).with_name('03_spatial_clustering.py'));s=util.module_from_spec(spec);spec.loader.exec_module(s)
def main():
 q=pd.read_csv(R/'quality_flags_59520.csv');tr=pd.read_csv(R/'trend_all_methods.csv');rows=[]
 for scheme in ['A','B','C']:
  for (site,ind),g in q.groupby(['Site','indicator']):
   mat=g.sort_values('t')[scheme].to_numpy().reshape(8,12);rdf=pd.DataFrame(mat);rank=(rdf.rank()-(rdf.notna().sum()+1)/2).fillna(0).to_numpy();i,j=np.triu_indices(8,1);diff=np.nan_to_num(np.sign(mat[j]-mat[i]),nan=0);K=diff.T@diff;C=rank.T@rank;cov=(K+4*C)/3
   for m in range(12):cov[m,m]=a.mk(mat[:,m])[1]
   st=diff.sum();v=cov.sum();z,p=a.zp(st,v);rows.append(dict(scheme=scheme,Site=site,indicator=ind,method='M4_HS1984',S=st,variance=v,Z=z,P=p,sen_year=np.nanmedian((mat[j]-mat[i])/(j-i)[:,None]),说明='Hirsch-Slack1984跨季协方差修正；缺测比较记0；只有8年、强长记忆仍需谨慎'))
 hs=pd.DataFrame(rows);hs['q155']=hs.groupby(['scheme','indicator']).P.transform(a.bh);hs['q620']=hs.groupby('scheme').P.transform(a.bh);save(hs,'seasonal_HS1984');ss=[]
 for (scheme,ind),g in hs.groupby(['scheme','indicator']):
  for cut in ['P','q155','q620']:
   mask=g[cut]<.05;ss.append(dict(scheme=scheme,indicator=ind,method='M4_HS1984',校正=cut,显著=int(mask.sum()),上升=int((mask&(g.Z>0)).sum()),下降=int((mask&(g.Z<0)).sum())))
 save(ss,'seasonal_HS1984_summary')
 # 对保存面板复现趋势，区分微小舍入对并列值的影响
 orig=pd.read_csv(S/'trend_matrix.csv');fresh=pd.read_csv(R/'student_reproduction/trend_matrix.csv');detail=[]
 for c in ['ar1_r1','MK_S','MK_Z','MK_P','sen_slope']:
  x=orig[c]-fresh[c];detail.append(dict(变量=c,最大绝对误差=abs(x).max(),误差超过1e_8=int((abs(x)>1e-8).sum())))
 detail.append(dict(变量='significant分类不一致',最大绝对误差=int((orig.significant!=fresh.significant).sum()),误差超过1e_8=0));save(detail,'trend_reproduction_detail')
 sd=pd.read_csv(R/'serial_diagnostics.csv');save(sd.groupby('indicator').agg(r1_raw_median=('r1_raw','median'),r1_PW_median=('r1_PW','median'),r12_PW_median=('r12_PW','median'),PW_lag1_count=('PW_lag1_exceeds','sum'),PW_lag12_count=('PW_lag12_exceeds','sum')).reset_index(),'serial_summary')
 # 更严格的白噪声诊断，Q(12)参考卡方12（估计r导致自由度近似）
 lb=[]
 for (site,ind),g in q.groupby(['Site','indicator']):
  x=g.sort_values('t').B.to_numpy();r=a.corr(x);xp=x[1:]-r*x[:-1];n=len(xp);Q=n*(n+2)*sum(a.corr(xp,k)**2/(n-k) for k in range(1,13));p=math.exp(-Q/2)*sum((Q/2)**j/math.factorial(j) for j in range(6));lb.append(dict(Site=site,indicator=ind,Q12=Q,P_approx=p,说明='卡方12近似白噪声筛查，估计参数影响自由度'))
 save(lb,'PW_ljung_box')
 quality=[]
 for ind,g in q.groupby('indicator'):
  gaps=[];b_original=[]
  for _,z in g.groupby('Site'):
   gaps.append(a.maxgap(z['B插补']));b_original.append(a.maxgap(z['原始缺失']))
  quality.append(dict(indicator=ind,原始缺失=int(g['原始缺失'].sum()),物理异常=int(g['物理越界'].sum()),统计异常=int(g['统计异常'].sum()),异常总计=int(g['物理越界'].sum()+g['统计异常'].sum()),B插补=int(g['B插补'].sum()),端点候选异常=int(g['端点候选异常'].sum()),最长原始缺失=max(b_original),最长插补=max(gaps),测试插补=int(g[g.t>=84]['B插补'].sum())))
 save(quality,'quality_summary')
 # 多年均值、季节相位、汇总线性斜率、年度范围与正文复核
 panel=pd.read_csv(S/'standardized_long_dataset.csv');out=[]
 for ind in INDS:
  m=panel.groupby('date')[ind].mean();dates=pd.to_datetime(m.index);cl=m.groupby(dates.month).mean();annual=m.groupby(dates.year).mean();quant=panel.groupby('date')[ind].quantile([.1,.9]).unstack();out.append(dict(indicator=ind,均值=m.mean(),汇总线性斜率年=np.polyfit(np.arange(96)/12,m,1)[0],年均min=annual.min(),年均max=annual.max(),峰月=int(cl.idxmax()),谷月=int(cl.idxmin()),季节振幅=cl.max()-cl.min(),湖间分位带平均宽=(quant[.9]-quant[.1]).mean()))
 save(out,'chapter_descriptive_facts')
 # 固定已选择MGWR带宽的独立回拟合，不能代替训练折重新搜索
 coords=pd.read_csv(R/'projected_coords.csv')[['x_km','y_km']].to_numpy();D=s.distances(coords,coords);loc=pd.read_csv(S/'mgwr_tvalues.csv');su=pd.read_csv(S/'mgwr_summary.csv');checks=[]
 for ind in INDS:
  z=panel.groupby('Site')[ind].mean().to_numpy();z=(z-z.mean())/z.std(ddof=1);lo=loc[loc.indicator==ind].sort_values('Site');y=lo.sen_slope.to_numpy();ssu=su[su.indicator==ind].iloc[0];w0=s.kernel(D,ssu.bw_intercept);w1=s.kernel(D,ssu.bw_baseline_mean);C0=w0/w0.sum(1)[:,None];C1=z[:,None]*w1*z[None,:]/(w1@(z*z))[:,None];f0=np.repeat(y.mean(),155);f1=np.zeros(155)
  for iteration in range(3000):
   old=f0+f1;f0=C0@(y-f1);f1=C1@(y-f0)
   if np.max(abs(f0+f1-old))<1e-13:break
  pred=f0+f1;arch=lo.local_intercept_mgwr.to_numpy()+lo.local_baseline_mean_mgwr.to_numpy()*z;checks.append(dict(indicator=ind,带宽截距=ssu.bw_intercept,带宽斜率=ssu.bw_baseline_mean,iterations=iteration+1,预测最大误差=max(abs(pred-arch)),R2_fixed_bw=1-np.sum((y-pred)**2)/np.sum((y-y.mean())**2),说明='已选带宽独立回拟合收敛解；非官方选择及ENP复现'))
 save(checks,'mgwr_fixed_bandwidth_refit')
 # 数学实现的独立已知结果与不变性检查
 checks=[];assert a.mk([1,2,3,4])[:2]==(6.,26/3);assert abs(a.sen([1,3,5,7])-2)<1e-12;assert np.allclose(a.bh([.01,.04,.03,.002]),[.02,.04,.04,.008]);assert abs(s.student_p(0)-1)<1e-12
 checks.append(dict(检查='S/并列修正/BH/斜率/Student_t边界',结果='通过'));save(checks,'algorithm_checks')
 # 原DOCX嵌入图片与图注逐一定位，保存只读提取资产
 from lxml import etree
 with zipfile.ZipFile(a.ROOT/'第二章.docx') as z:
  ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'};root=etree.fromstring(z.read('word/document.xml'));rel=etree.fromstring(z.read('word/_rels/document.xml.rels'));rels={x.get('Id'):x.get('Target') for x in rel};assets=[]
  for ix,el in enumerate(root.find('w:body',ns)):
   for rid in el.xpath('.//a:blip/@r:embed',namespaces=ns):
    target=rels[rid];p='word/'+target;data=z.read(p);dest=O/'figures'/('original_'+Path(target).name);dest.write_bytes(data);assets.append(dict(block=ix,rid=rid,asset=dest.name,sha256=hashlib.sha256(data).hexdigest()))
 save(assets,'embedded_figure_assets');ims=[]
 for item in assets:
  try:
   im=Image.open(O/'figures'/item['asset']).convert('RGB');im.thumbnail((430,300));tile=Image.new('RGB',(460,335),'white');tile.paste(im,((460-im.width)//2,25));ImageDraw.Draw(tile).text((8,5),f"B{item['block']} {item['asset']}",fill='black');ims.append(tile)
  except Exception:pass
 if ims:
  for part in range(0,len(ims),8):
   cc=Image.new('RGB',(920,335*math.ceil(len(ims[part:part+8])/2)), '#dddddd')
   for j,im in enumerate(ims[part:part+8]):cc.paste(im,((j%2)*460,(j//2)*335))
   cc.save(O/'figures'/f'original_contact_{part//8+1}.png')
 print(pd.DataFrame(ss).to_string(index=False));print(pd.DataFrame(quality).to_string(index=False));print(pd.DataFrame(checks).to_string(index=False))
if __name__=='__main__':main()

