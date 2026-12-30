from pathlib import Path
import re,json,unicodedata
import pandas as pd,numpy as np
from docx import Document
O=Path(__file__).resolve().parents[1];R=O/'results';M=R/'models_original/other';S=O.parent/'第二章 数据/data_revised'
def d(s):return pd.read_csv(R/(s+'.csv'))
def save(a,s):pd.DataFrame(a).to_csv(R/(s+'.csv'),index=False,encoding='utf-8-sig')
def tab(cols,text):return pd.DataFrame([line.split('|') for line in text.strip().splitlines()],columns=cols.split())
m=d('missing_materials');m.loc[m.编号=='M04',['事项','缺失材料','状态']]=['空间模型原始快照','原折外逐站输出和原拟合对象未随项目归档','已补装mgwr 2.2.1，完整重跑25/26并保存每折预测，汇总与归档一致。无法比对原始折外逐站文件']
m.loc[m.编号=='M06','状态']='已检查嵌入图和R脚本。无法核实同环境像素级重绘。'
m=m[m.编号!='M08'];m.loc[len(m)]=['M08','历史输入','程序指定的原始Lakedata.csv与质控标签','从XLSX构造等价输入并复算。无法核实历史CSV逐字节一致及统计异常真伪。','A05/B03']
save(m,'missing_materials');(O/'missing_materials/缺失材料与核查边界.md').write_text('# 未闭合的证据\n\n'+'\n\n'.join(' · '.join(row) for row in m.values),encoding='utf8')
e=O/'logs/environment.json';j=json.loads(e.read_text(encoding='utf-8-sig'));j['初次环境缺项']=j.pop('unavailable',j.get('初次环境缺项',[]));j['完成情况']='统计环境已独立补齐，详见model_versions.txt及run_*.log。R绘图环境未恢复。';e.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf8')
a=d('issue_register');a.loc[a.编号=='B08','核查证据']='原96折已全重跑，汇总吻合。改变系数延拓后WT折外R²由−1.037变为−0.317，不能据近似算法排模型优劣'
a.loc[a.编号=='B08',['修改建议','对应结果文件']]=['两种外推规则并报。原实现仅作附录条件重建','04；spatial_variants.csv']
a.loc[a.编号=='B09','核查证据']='标准化改为折内，MGWR的WT由−1.037变−0.905。OLS、GWR几乎不变'
a.loc[a.编号=='A03','对应结果文件']='06；strict_train_selected.csv；strict_predictions_159.csv'
a.loc[a.编号=='A01','修改建议']='以A季节Sen效应为主。年度可交换时使用全年置换及BH，同时报跨月协方差修正。'
more=tab('编号 等级 原始位置 具体问题 核查证据 可能影响 修改建议 需重算 对应结果文件',"""
A07|A|2.2.1 站名键|站名异写会改变入选资格|西梁子湖湖心两种括号写法各自排除，拼接后满足条件。小河口有跨省坐标冲突|样本量或空间归属可能改变|核站码、版本和采样断面，保留异写未合并的对照样本|确认后|02；name_checks.csv
B17|B|2.3.4 空间残差|空间结构未消尽|MGWR的TP残差Moran I为0.383，置换P约0.002|局部推断可能偏乐观|并报残差和邻接假设，优先描述|已复算|04；spatial_residual_moran.csv
B18|B|2.3.7 空间分块|三次重复接近同一分区|43与44的ARI为1，42与其余约0.990|重复间波动严重低估空间划分不确定性|明确为同一区域方案近重复，补按流域留出|已复算|04；blocks_ARI.csv
B19|B|2.3.1 B139|声称季节误报消失|无异常真值标签，旧判据比较混有样本版本变化|把低检出率误作高准确性|只报检出，先核实旧分母与事件记录|需标签|02；outlier_rates_correct.csv
B20|B|2.2.1 与测试集|用2023年末完整性预筛预测站|155站使用末月，训练期条件得到159站|测试样本选择偏差|按预测时点确定可服务站群|已复算|06；training_only_cohort.csv
C07|C|B150|其余显著漏写中间等级|表2.2中0.001至0.01另有DO 2、TN 5、TP 16|文字加总不闭合|补全互斥等级|否|08；p_levels.csv
C08|C|B179、208、24脚本|标准化差未用合并组内标准差，部分数值舍入有偏|全样本标准差下TP差分1.0747，DO斜率0.1149|不应称标准Cohen d|按1.07与0.11规范舍入，明确分母|已复算|07；effect_sizes.csv
C09|C|表2.8|四指标共同斜率有歧义|每项指标独立拟合，共享的是跨站动态参数|误解为多元联合估计|改为逐指标拟合，站间共享参数|否|05；dynamic_coefficients.csv
D05|D|B122–123|月份项下标及逐湖R²求和、均值符号需修整|公式邻接说明的符号不完整|公式可读性不足|用原生公式明确月索引、站内均值和求和上下界|否|08；第二章_extracted.txt
D06|D|图2.5 B155|图注称上下三角与三级大小|05_fig_trend_maps.R用shape 16并按方向赋大小|图例误读|统一图注和正式图，显著等级另表报告|是|08；embedded_figure_assets.csv
D07|D|B204、217|定稿与作者决定等过程文字|含作者确定的定稿口径|方法依据表达不规范|改写为数据结构和统计依据|否|08；paragraph_numeric_verification.csv
""")
a=pd.concat([a,more],ignore_index=True).drop_duplicates('编号',keep='last');save(a,'issue_register')
f=d('author_confirmation');f.loc[0,'建议方案']='建议A原尺度季节Sen为主。年度可交换才做整年向量置换及指标内BH，补跨季相关修正和620族，不以显著数决定。'
f.loc[1,'建议方案']='主文保留空间分布与残差检验，单均值MGWR连同已复现的空间验证放附录。若需外部驱动解释，先补齐并核实协变量。'
f=f[f.序号<=11];f.loc[len(f)]=[12,'同名与异名记录','确认西梁子湖湖心、小河口、扎西岛记录的站点沿革后方可拼接。','A07','数据提供者及导师','','','']
f.loc[len(f)]=[13,'动态速率有效月对','仅相邻有效实测，另报跨年同月与插补敏感性。核实白龟山水库12个月TN记录。','A04','导师及学生','','','']
save(f,'author_confirmation')
b=d('figure_table_formula_verification')
for k,v in {'表2.3':'25完整重跑带宽、系数、ENP及BH匹配，局部检验仍为近似','表2.6':'26原96折重跑汇总吻合，3次分区近乎重复','图2.5':'86个站点指标组合，非86个独立站。R为圆点，图注错称三角和三级大小','图2.7':'局部BH计数0、132、66、85复现，不能作趋势显著站数','表2.8':'四指标共同斜率表述需改为逐指标、跨站共享参数','公式2.6':'逐站和日历月固定效应。B122–123另需核月下标和逐站R²符号'}.items():b.loc[b.对象==k,'核查结论']=v
ev=['trend_reproduction_detail','trend_all_methods','serial_diagnostics','trend_all_methods','rerun_mgwr_summary','dynamic_coefficients','cluster_k_recomputed','quality_summary','p_levels','rerun_mgwr_summary','dynamic_coefficients','effect_sizes','rerun_model_compare_spatial','dynamic_metrics','issue_register','file_relationships','sample_composition','outlier_rates_correct','chapter_descriptive_facts','p_levels','trend_all_methods','rerun_mgwr_tvalues','dynamic_metrics','models_original/other/starima_r2_by_lake','cluster_assignments','cluster_assignments','cluster_feature_checks','effect_sizes','rerun_model_compare_spatial']
assert len(b)==len(ev);b['数值证据']=[x+'.csv' for x in ev];save(b,'figure_table_formula_verification')
z=d('trend_all_methods').query("scheme=='B' and method=='M2'");p=[]
for i,g in z.groupby('indicator'):
 p.append([i,(g.P<.001).sum(),((g.P>=.001)&(g.P<.01)).sum(),((g.P>=.01)&(g.P<.05)).sum(),(g.P>=.05).sum(),g.Z.abs().mean(),g.sen_month.min(),g.sen_month.median(),g.sen_month.max()])
save(pd.DataFrame(p,columns='指标 极显著千分之一 千分之一至百分之一 百分之一至百分之五 不显著 平均绝对Z 月最小 月中位 月最大'.split()),'p_levels')
print('unique sig',z.loc[z.P<.05,'Site'].nunique())
raw=d('raw_Sheet1');raw['规范名']=raw.Site.map(lambda x:unicodedata.normalize('NFKC',x).strip())
n=[]
for k,v in raw.groupby('规范名'):
 if v.Site.nunique()<2:continue
 g=v.groupby(['Year','Month'])[['WT','DO','TN','TP']].mean()
 n.append([k,'、'.join(v.Site.unique()),g.notna().all(axis=1).sum(),*list(96-g.count()),all((y,m) in g.index and g.loc[(y,m)].notna().all() for y,m in [(2016,'Jan'),(2023,'Dec')]) and min(g.count())>=84])
save(pd.DataFrame(n,columns='规范名 原始名 四项齐全月 WT缺 DO缺 TN缺 TP缺 模拟拼接合格'.split()),'name_checks');print(n)
p=d('paragraph_numeric_verification');D={}
for ids,msg,files in [
('136 138','站数和总量吻合，异常占实测，插补占面板，分母不同','quality_summary'),
('139','136站首个有效年为2021。合并峰值约6.58%。单指标分母错误，24%旧峰和假阳性不能用新方案反证','outlier_rates_correct'),
('143 145 146','均值线性年斜率与季节峰谷见独立描述表。汇总斜率不等于逐站Sen中位数','chapter_descriptive_facts'),
('144 216','101/155核实，不能称全国代表样本。原缺最长3月，清洗后12月','sample_composition'),
('150 152 156','表计数与月斜率范围吻合。B150漏述中间P等级，月斜率乘12才是年单位','p_levels'),
('153 206 207','保留原口径描述，省级显著分布依赖方法与校正，不能将无检出写成没有变化','geographic_full'),
('160 162 163 164','配套检验局部参数非趋势，带宽和正负显著数重跑一致。区域归属另见局部逐站表','rerun_mgwr_summary'),
('168 170 171 174 175 211','模型数值可重现，原拟合含季节。两例取WT缺月，逐站与总体分母分开','dynamic_metrics'),
('179 181 184 208','71/84及中心匹配，效应量须写全样本标准化差并按原始精度舍入','effect_sizes'),
('191','原种子与Bootstrap可复现，另报袋外不稳定性','cluster_stability_independent'),
('193 194 196 202 212 218','空间汇总重跑一致，负值针对条件重建，单次分区敏感，不能外推未知站','rerun_model_compare_spatial'),
('197 199 201','历史时间测试可复现，目标含插补。新旧站群和评分口径须分列','strict_train_selected'),
('204 210 217 220','原PW对应95个值，结论依赖方法，删定稿痕迹，保留回顾性范围','serial_summary'),
('214','逐指标共享跨站系数，趋势与空间局部检验含义不同','issue_register'),
('221','清洗量、421/620、趋势原计数、局部参数、STAR中位数和分组均可复现。显著性及预测口径须同步更新','issue_register'),
('222','全期特征限回顾性，未来特征按预测原点重建','cutoff_qc')]:
 for h in ids.split():D['B'+h]=(msg,files+'.csv')
for i,row in p.iterrows():
 if row.原始位置 in D:p.loc[i,['核查状态','对应证据']]=D[row.原始位置]
 elif int(row.原始位置[1:])>=224:p.loc[i,'核查状态']='原稿引文索引，不作为结果数值。独立方法文献见09'
save(p,'paragraph_numeric_verification')
doc=Document(O.parent/'第二章.docx');print([len(x.rows) for x in doc.tables])
rr=[]
for k,t in enumerate(doc.tables,1):
 for i,row in enumerate(t.rows):
  rr.append([k,i+1,*[c.text for c in row.cells]])
save(pd.DataFrame(rr,columns=['章内表序','行号']+['原格'+str(i+1) for i in range(max(map(len,rr))-2)]),'word_table_rows')
print('end year',raw.dropna(subset=['WT','DO','TN','TP'],how='all').groupby('Site').Year.max().value_counts())
print(a.等级.value_counts())

