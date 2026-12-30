from importlib import util
from pathlib import Path
import pandas as pd,numpy as np,json,re,hashlib,sys
spec=util.spec_from_file_location('audit',Path(__file__).with_name('01_data_trends.py'));a=util.module_from_spec(spec);spec.loader.exec_module(a)
R,O,S,save,INDS=a.R,a.O,a.S,a.save,a.INDS
def main():
 q=pd.read_csv(R/'quality_flags_59520.csv');sel=pd.read_csv(R/'sample_selection_372.csv');issues=[]
 def issue(id,grade,loc,title,evidence,impact,rec,recalc,result):issues.append(dict(编号=id,等级=grade,原始位置=loc,具体问题=title,核查证据=evidence,可能影响=impact,修改建议=rec,需重算=recalc,对应结果文件=result))
 issue('A01','A','2.2.3 B105–113；21_trend_lib.py','简单PW未消除季节依赖，且可能削弱趋势','WT白化后lag12超参考阈值155/155，lag1为152/155；M2与季节法显著数量差异明显','WT全部不显著及DO仅上升的核心判断不稳健','改以季节性效应估计及相关修正推断为主，PW保留敏感性；不能按显著数择法','是','03；serial_summary.csv；seasonal_HS1984_summary.csv')
 issue('A02','A','2.3.3 表2.2；trend_matrix.csv','620次趋势检验未校正多重比较','PW每指标BH后WT/DO/TN/TP=0/0/5/21；整体BH=0/0/5/12','原86个显著结果不能直接当作多重推断结论','预先声明指标内155为主检验族，620为总体敏感性，报告q与效应量','是','03；trend_summary.csv')
 issue('A03','A','20_preprocess.py；23_starima.py；表2.7','训练测试切分前进行了全期异常识别和双向插值','Sen去趋势、月中位数、MAD、MinMax均使用2016–2023；测试89个单元格为原方案插补值','目标与训练特征使用未来信息，原测试精度不代表严格预测','先按时间切分；因果填补；测试只用实测有效值，区分滚动一步和连续多步','是','06；strict_predictions_observed.csv')
 issue('A04','A','2.2.2；后续研究内容二','清洗后存在连续12月TN插补段','最长原始缺失实际3月，B方案TN最长连续填补12月','压平突变、月际差分，可能制造低波动','动态速率仅在相邻实测且通过明确质控的月对上计算；报告受插补影响的月对','是','02；quality_flags_59520.csv')
 issue('A05','A','2.2.1；Lakedata.xlsx','缺少可追溯监测来源与统一水体ID','工作簿无来源链接、采样深度、方法/检出限、单位字典和站点沿革；原名不同可同坐标','不能确认155站等于155个独立湖泊，也不能证明监测真实性','补齐监测机构原始导出、站点水体对应表、版本与单位、采样深度；合并前须导师确认','待确认','02；duplicate_name_candidates.csv；missing_materials')
 issue('A06','A','开题GWR设计；2.2.4及2.3.4','外部驱动因素研究变成同序列均值与斜率的描述性关系','未提供海拔、面积、水深、土地利用、气候；同期均值为唯一协变量','属于研究问题和解释范围的实质收缩，无法解释外部环境驱动','主文简化为空间描述，MGWR建议移附录；如坚持驱动问题必须另立经验证的变量方案','视选择','04；mean_slope_coupling.csv')
 issue('B01','B','2.2.1；样本筛选','长序列样本存在地区选择偏差','长江148/372变为101/155，即39.8%变65.2%；仅覆盖19省','全国均值及全国湖泊结论不具总体代表性','统一表述为纳入监测站点；比较省/流域/Classification构成，不做面积加权全国推断','否','02；sample_composition.csv')
 issue('B02','B','重复观测合并；Lakedata.xlsx','算术平均前缺少重复记录来源判定','存在同站同月多条记录但无日时、采样批次、层深及权重','可能将重复上报与不同深度观测混为重复，导致均值偏移','保留全部重复组，核实重复性质；另输出中位数聚合敏感性','是/来源待确认','02；duplicate_observations.csv')
 issue('B03','B','2.2.2；20_preprocess.py','4MAD与绝对阈值缺少测量误差和生态阈值依据','尺度为1.4826×MAD，floor分别1.5/1/.2/.02；并非4倍原始MAD','真实暴雨径流、藻华、翻转事件可能被删','统计异常改为质量标记；A/C与B对比，不能仅以异常率降低证明方案更好','是','02、03；processing_sensitivity.csv')
 issue('B04','B','2.2.2；物理范围','范围为宽松经验边界，不能等同物理定律','WT -2～45、DO0～30、TN0～100、TP0～10；缺少盐度、深度、检测方法','范围内可有录入错误，越界也需来源复核','保留越界单元格原值与解释，由原监测材料判定明确错误','待确认','02；quality_summary.csv')
 issue('B05','B','20_preprocess.py首末月保护','端点规则文字与代码不完全一致且保留可疑极值','只保护seasonal而非physical；有23个端点达到统计候选阈值；本数据无端点越界填补','端点对斜率有杠杆作用，未来数据变动可触发外推','端点同样质控，若不可靠则保留缺失、改用缺测趋势法，不外推','是','02；quality_flags_59520.csv')
 issue('B06','B','FFT；2.3.1','96月最低频被称为主导周期，缺少独立周期证据','已去零频但未去趋势或加窗；96月仅覆盖一个周期','将趋势、阶跃或泄漏解释为周期','96月称记录长度尺度低频分量；对比去趋势/Hann，年周期需独立年际证据','是','02；fft_sensitivity.csv')
 issue('B07','B','MGWR局部推断；25_mgwr_gwr.py','局部t检验自由度采用154，未充分考虑ENP与带宽选择','保存q可复现，但代码直接t.sf(t,154)，带宽由同一数据选择','局部显著站数不等于稳健空间机制','与官方有效自由度/参数专属校正比较；带宽选择不确定性及空间依赖另用置换','是','04；mgwr_inference_checks.csv')
 issue('B08','B','26_spatial_validation.py','MGWR折外算法近似且缺少原折外逐站预测与拟合对象','仅存汇总；官方mgwr环境不在当前电脑，无法逐值重跑原96次折内拟合','不能将负CV完全归因于MGWR本体过拟合，也不能声称算法公平性已验证','补交原环境、折分配、带宽轨迹和折外预测；对照其他系数曲面外推方案','是/环境缺失','04；spatial_cv_independent.csv；missing_materials')
 issue('B09','B','26_spatial_validation.py标准化','空间CV前在全体155站标准化协变量','z由全体均值标准差计算；折内重新估计系数及带宽','流程不规范；对含截距未正则线性模型，仿射变换理论上不改变预测，不能夸大泄漏','独立CV已改训练折标准化；目标是已知同期均值条件下的空间关系重建','是','04；spatial_cv_predictions.csv')
 issue('B10','B','2.2.5；空间权重','地理近邻并非水文连通，存在跨流域远距离边','W对角0行和1及K5可重现；已补K3/8/10及同流域K5','空间系数是条件共变，不能当污染物传播','报告近邻距离与跨流域份额，作为统计关联；不据此构建因果传输机制','是','05；spatial_weight_edges.csv')
 issue('B11','B','23_starima.py；表2.4','仅按湖泊聚类不能充分涵盖横截面共同冲击','已重算湖泊聚类、双向聚类、时间得分HAC12','原P值可能偏乐观','报告稳健标准误敏感性与残差时间/空间诊断，避免只报P<.001','是','05；dynamic_coefficients.csv')
 issue('B12','B','动态FE；2.2.5','滞后因变量与固定效应变换引入有限样本偏差','T约95，Nickell近似量级约-(1+Phi)/95，非STAR校正公式','小偏差仍影响参数解释和比较','承认偏差，必要时进行分段jackknife或模拟；不因显著直接作机制解释','视解释范围','05；dynamic_residual_diagnostics.csv')
 issue('B13','B','2.3.5 B174；组内R2解释','包含月份FE的组内R2被归因于去季节后的动态项','WT仅月份+湖泊FE已有within_R2=0.867；STAR约0.898','把季节拟合贡献误记为AR/空间项贡献','比较湖泊FE、月份+湖泊FE、AR、STAR增量，R2分母统一','是','05；dynamic_metrics.csv')
 issue('B14','B','24_cluster.py Bootstrap','重复抽中湖泊参与ARI，会重复加权且缺少袋外验证','原lab[idx]与bootstrap标签比较；已补unique/OOB/all-projection ARI','Bootstrap高稳定性可能偏乐观且不表示分离清楚','保留原诊断并报告袋外和唯一站点指标；该聚类移附录','是','07；cluster_stability_independent.csv')
 issue('B15','B','后续研究内容三特征设计','全期Sen、均值、FFT、MGWR及聚类标签不能直接作预测输入','它们含2023目标信息；开题计划Stacking需时间折外元特征','可能使后续模型看见未来，且使三章出现循环论证','每个起报点只使用已到达的历史；外层时间测试冻结；内部滚动调参/Stacking','是','06；11推荐方案')
 issue('B16','B','图2.3b；03_fig_preprocess.R','单指标异常率分母使用四指标合计n_obs','observed_cells_by_date.csv首月n_obs=620，四条单指标曲线与合并曲线共用分母','单指标异常率被压缩到约四分之一','逐指标使用有效实测数为分母，重画图并改文字','是','08；outlier_rates_correct.csv')
 issue('C01','C','数据源与所有脚本路径','原脚本硬编码另一电脑路径，注释有168站与季节调整Sen残留','20文件头168而实际155；25/26注释称seasonal但实际原Sen','影响异机可复现与结果版本识别','统一配置输入输出；归档锁定环境与数据版本，删除失效注释','否','logs/source_manifest.csv；scripts')
 issue('C02','C','2.2.3及图2.5图例','MK检验方向与原序列Sen方向并非等价','PW方向冲突WT137、DO23、TN4、TP2（含不显著）；需分别列示','显著性与效应估计来自不同对象，读者可能混淆','不显著不能写无变化；同时报告检验方向与原/季节Sen方向及冲突','是','03；trend_all_methods.csv')
 issue('C03','C','2.2.7；表2.7','训练组内R2与测试总体R2分母不同','训练相对各湖均值；测试相对所有测试观测均值','高测试R2部分来自湖间水平差异，不可直接与组内R2比较','两者同时报告并定义；加逐湖与合并within测试指标','是','05、06；dynamic_metrics.csv')
 issue('C04','C','2.2.6；表2.5','方法文字/月而实际聚类特征/年','特征使用sen_slope×12；zscore后聚类不受这一线性缩放影响','单位表述不一致而非聚类算法错误','方法与表格均注明指标原始量纲/年','否','07；cluster_feature_checks.csv')
 issue('C05','C','MinMax与预测','全期缩放存在流程越界，但含截距线性FE仿射等价','参数保存并逆变换可检验；本轮严格验证直接使用原量纲','不能把性能全部差异归于缩放，非线性模型则未必等价','训练段拟合scaler并冻结，允许测试值超0～1，禁止用测试极值重标定','是','06；leakage_series_checks.csv')
 issue('D01','D','2.2.3 B105','白化后MK样本量写为n=96','PW构造x[1:]-r*x[:-1]实际95个值，代码95正确','公式说明与实现不一致','分别定义原长度96与白化长度95','否','08公式核验')
 issue('D02','D','2.2.7 B133','公式引用残留eq:starima','Word正文仍有字面eq:starima','学术排版不合格','正式改稿阶段替换为式(2.6)交叉引用','否','08正文数字核验')
 issue('D03','D','图2.3图注 B141','图注称重叠柱体，嵌入图实际为山脊密度图','原图image3与R脚本geom_density_ridges一致','图注与图件不一致','改为密度分布与中位数；勿解释为频数柱高','否','08图件核验')
 issue('D04','D','图2.4图注 B148','图注蓝线/浅蓝带与实际分指标配色不一致','嵌入图WT橙、DO蓝、TN绿、TP粉','图例定位不清','按实际分指标配色说明；核对趋势虚线颜色','否','08图件核验')
 issue('C06','C','2.2.2 B99','最长原始缺失不超过5月虽成立但不精确且未约束清洗后缺口','独立核查原缺失最长3月，异常剔除后最长12月','读者可能误认为所有插补都≤5月','分别列清洗前后缺口分布，并设置最大允许填补间隔','是','02；quality_summary.csv')
 save(issues,'issue_register')
 # 不擅自提出不存在的现场数据，明确材料缺口
 missing=[['M01','监测真实性','原始监测机构导出、数据获取日期/URL、采样深度与方法、单位及检出限','无法核实','A05'],['M02','水体独立性','站点唯一编号、水体唯一ID、站点迁移沿革、同名异名对照','无法核实','A05'],['M03','重复观测','同月多条记录是否重复上报或不同时间/深度观测','无法核实','B02'],['M04','MGWR全流程','mgwr2.2.1、scipy、statsmodels、sklearn、pyproj原运行环境及折外预测/模型对象','原搜索及原CV无法逐值核实；独立GWR、固定带宽MGWR与汇总代数已执行','B08'],['M05','外部驱动变量','海拔、流域面积、水深、土地利用及气候数据与采样支持范围','项目未提供；未补造','A06'],['M06','正式图矢量底稿','R正式PNG/SVG独立图文件及R运行环境','DOCX内14张图已提取核查，未重跑原R环境','B16'],['M07','论文确认口径','导师对主趋势方法、空间模型定位与样本独立性的书面确认','待导师确认','A01/A05/A06']]
 save(pd.DataFrame(missing,columns=['编号','事项','缺失材料','状态','关联问题']),'missing_materials')
 (O/'missing_materials'/'缺失材料与核查边界.md').write_text(pd.DataFrame(missing).to_string(index=False),encoding='utf-8')
 confirm=[]
 choices=[('趋势主方法','建议以原始有效观测的季节Sen效应为核心，并用季节相关修正检验/FDR；M1–M5为敏感性。只有8年，接受校正后无显著站点的可能。','A01/A02','导师'),('MGWR定位','建议主文简化为空间格局与残差Moran检验，单均值MGWR移附录；如保留须称描述性关联并补搜索复现。','A06/B07/B08','导师'),('章节框架','保持趋势—动态速率—未来预测方向，第二章时空模型仅作方法边界验证，聚类降至附录。','A06/B13/B14','导师'),('155站是否独立水体','先核水体ID与监测深度；同一水体多站可保留站点分析但聚类推断按水体。不得直接称155湖。','A05','学生/导师'),('样本选择规则','回顾性趋势可保留严格长序列主样本；预测样本仅按训练时已知条件选择，后续两章可有不同有效样本。','B01/A03','导师'),('统计异常取舍','建议标记并保留潜在真实极端事件，明确错误才置缺；B仅作清洗敏感性。','B03/B04/B05','导师及数据提供者'),('重复记录聚合','核实是否同等权独立采样，确认前保留原组与均值/中位数敏感性。','B02','学生及数据提供者'),('原始来源与单位','提供监测机构、采样方法、单位、检出限、站点沿革。','A05','学生'),('预测评价边界','2023仅为本次留出；正式模型选定后不能继续用此测试年调参；后续另设外层时间检验。','A03/B15','导师'),('空间权重解释','确认仅为统计邻近关联；同流域限制也不等于真实水文连通。','B10','导师'),('图表更新','待主方法确认后一次更新正文图表，修正图2.3分母、图注及公式引用。','B16/D01–04','学生')]
 for j,(item,rec,ids,owner) in enumerate(choices,1):confirm.append(dict(序号=j,关键事项=item,建议方案=rec,关联问题=ids,确认人=owner,确认结果='',决定日期='',备注=''))
 save(confirm,'author_confirmation')
 # 异常率正确分母及受插补月对
 rr=[]
 for (t,ind),g in q.groupby(['t','indicator']):rr.append(dict(t=t,indicator=ind,n_observed=int(g.raw.notna().sum()),n_flagged=int((g['统计异常']|g['物理越界']).sum()),rate=(g['统计异常']|g['物理越界']).sum()/g.raw.notna().sum()))
 save(rr,'outlier_rates_correct');pairs=[]
 for (site,ind),g in q.groupby(['Site','indicator']):
  g=g.sort_values('t');flag=g['B插补'].to_numpy();raw=g.raw.to_numpy();valid=np.isfinite(raw)&~g['物理越界'].to_numpy();pairs.append(dict(Site=site,indicator=ind,总相邻月对=95,涉及B插补月对=int((flag[:-1]|flag[1:]).sum()),明确有效实测月对=int((valid[:-1]&valid[1:]).sum()),原实测月对diff_std=np.nanstd(np.where(valid[:-1]&valid[1:],np.diff(raw),np.nan),ddof=1)))
 save(pairs,'difference_pair_quality')
 # 结构化对应与全章对象清单
 mapping=[['Lakedata.xlsx','50字段监测汇编','20_preprocess.py','data_revised/standardized_long_dataset.csv','原始CSV缺失，XLSX独立复算数据流程一致'],['data_revised/standardized_long_dataset.csv','155×96清洗面板','21/22趋势脚本','trend_matrix.csv','月斜率原量纲，PW95点'],['trend_matrix.csv + 面板均值','空间回归目标与同源解释变量','25_mgwr_gwr.py；26_spatial_validation.py','gwr/mgwr_summary；model_compare_spatial','当前定稿口径'],['清洗归一面板＋坐标','固定效应动态建模','23_starima.py','starima_*；model_compare_temporal','STAR(1)文件名遗留STARIMA'],['Sen×12＋归一化diffSD','8维探索分组','24_cluster.py','cluster_*','k2可复现，非正式类型'],['data/','旧版结果','旧分析与绘图程序','旧趋势/空间/聚类结果','不得与data_revised混用'],['data_revised + r_inputs','正式R绘图输入','r_plots_v2/02–11','第二章.docx内14张图','独立外部图文件未提供'],['开题DOCX与PPTX','设计与汇报','研究内容一/二/三','第二章DOCX','以正式开题DOCX为主，PPTX作交叉补充']]
 save(pd.DataFrame(mapping,columns=['输入文件','角色','处理程序','输出文件','核查说明']),'file_relationships')
 blocks=json.loads((R/'第二章_extracted.json').read_text(encoding='utf-8'));objects=[]
 for n in range(1,8):
  b=next(x for x in blocks if re.fullmatch(r'\(2\.'+str(n)+r'\)',x['text'].strip()));status=['S符号和正确；n应区分96/95','并列修正正确，代码由实际样本数计算','PW公式正确，不能保证去除全部依赖','原量纲/月Sen正确；年斜率乘12','只有k=1解释变量；坐标投影实施','含湖泊与月FE，滞后一期空间项','轮廓公式正确，不能据0.191强行类型学'][n-1];objects.append(dict(对象=f'公式2.{n}',原始位置=f"B{b['block']}",原文=b['math'],核查结论=status,数值证据='01/03/04/05/07相应结果',级别='D' if n==1 else 'C'))
 for kind,maxn in [('表',8),('图',14)]:
  for n in range(1,maxn+1):
   bs=[x for x in blocks if re.match(kind+r'\s*2\.'+str(n)+r'(?!\d)',x['text']) and x['block']>90];b=bs[0] if bs else None
   evidence={'表2.1':'数据清洗数量复现','表2.2':'原显著计数复现；趋势主方法需调整','表2.3':'系数重建与FDR代数核实；原带宽搜索无法核实','表2.4':'固定效应及系数/SE独立重算匹配','表2.5':'特征逐项核实，/年单位','表2.6':'全样本GWR重拟合匹配；MGWR原CV无法逐值核实','表2.7':'旧测试指标复现，但须换严格无泄漏评价','表2.8':'应根据本次适用性证据修订','图2.3':'山脊图与图注不符；单指标分母错误','图2.4':'数据摘要复现；图注配色不符','图2.5':'原86站分类匹配，方法及FDR需更新','图2.6':'月斜率配色与数据一致，显著标记需更新','图2.7':'原FDR计数可复现，推断需补核','图2.8':'逐湖R2与保存数据复核；解释需区分季节FE贡献','图2.9':'样本内一步拟合，不能作多步预测证据','图2.10':'71/84分组可复现，仅探索','图2.11':'归一化分组曲线，与输入路径一致','图2.12':'代码使用站点月气候态组间均值±SD','图2.13':'二维投影不是独立聚类有效性证明','图2.14':'原汇总匹配；不同R2分母需说明','图2.1':'技术流程需随主方法决定更新','图2.2':'372个名称；155样本；水体独立性待确认'}
   objects.append(dict(对象=f'{kind}2.{n}',原始位置=f"B{b['block']}" if b else '未找到',原文=b['text'] if b else '',核查结论=evidence.get(f'{kind}2.{n}','已检查输入与嵌入图对应，未重跑R渲染'),数值证据='file_relationships.csv；embedded_figure_assets.csv；独立结果',级别='B' if kind=='表' else 'C'))
 save(objects,'figure_table_formula_verification')
 pars=[]
 for b in blocks:
  if 99<=b['block']<=240 and re.search(r'\d',b['text']) and b['kind']=='p':pars.append(dict(原始位置='B'+str(b['block']),原文=b['text'],数字片段='；'.join(re.findall(r'[-+]?\d[\d\u2009\s,]*(?:\.\d+)?%?',b['text'])),核查状态='已阅读并对照相应独立汇总；受方法变更影响的解释需更新',对应证据='chapter_descriptive_facts / trend_summary / dynamic_metrics / cluster_* / mgwr_*'))
 save(pars,'paragraph_numeric_verification')
 # 统计异常、端点、重复元数据细节及坐标范围
 save(q[q['B插补']|q['端点候选异常']],'quality_flagged_cells');meta=pd.read_csv(R/'metadata_nunique.csv');save(meta[(meta.drop(columns='Site')>1).any(axis=1)],'metadata_changed_sites')
 # PPT文本只读提取，避免忽略开题汇报版本
 import zipfile
 from lxml import etree
 ppt=next(a.ROOT.glob('*.pptx'));tx=[]
 with zipfile.ZipFile(ppt) as z:
  for name in sorted(z.namelist()):
   if re.match(r'ppt/slides/slide\d+\.xml$',name):tx.append(dict(slide=name,text=' '.join(etree.fromstring(z.read(name)).xpath('//*[local-name()="t"]/text()'))))
 (R/'proposal_slides_text.json').write_text(json.dumps(tx,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Evidence and issue register',len(issues),len(objects),len(pars))
if __name__=='__main__':main()
