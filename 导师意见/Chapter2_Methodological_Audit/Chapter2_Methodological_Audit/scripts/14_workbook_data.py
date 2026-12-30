from pathlib import Path
import pandas as pd,numpy as np,json
O=Path(__file__).resolve().parents[1];R=O/'results';X=O/'logs/workbooks';X.mkdir(exist_ok=True)
def d(s):return pd.read_csv(R/(s+'.csv'),low_memory=False)
def save(a,s):pd.DataFrame(a).to_csv(R/(s+'.csv'),index=False,encoding='utf-8-sig')
def tab(cols,text):return pd.DataFrame([line.split('|') for line in text.strip().splitlines()],columns=cols.split())
a=d('issue_register');a=a[a.编号!='D08'];a.loc[len(a)]=['D08','D','表2.6、B194','三位小数及上界不准确','TN GWR −0.9454828应为−0.945。TP MGWR标准差0.0010476略超0.001','舍入与不确定性解释偏差','统一精度并撤回三次分区验证稳定性的断言','否','08；table_cell_audit.csv'];save(a,'issue_register')
a=a[a.编号!='C10'].reset_index(drop=True)
a.loc[len(a)]=['C10','C','B118','将均值回归写为固有耦合','同步年度置换四项P均不小于0.27，TN分段后反号','易把风险写成数学必然','报告共享误差和分段敏感性，避免断言必然相关','已复算','04；mean_slope_coupling.csv']
a.loc[a.编号=='B08','需重算']='已复算';a.loc[a.编号=='B09','对应结果文件']='04；spatial_variants.csv';save(a,'issue_register')
h=d('mgwr_inference_checks');h['说明']='保存结果代数复核。另已完整重跑官方带宽选择，见带宽与ENP及原输出对照';save(h,'mgwr_inference_checks')
f=d('figure_table_formula_verification');f.loc[f.对象=='表2.6','核查结论']='重跑汇总匹配归档。TN GWR三位小数应−0.945，分区非独立';save(f,'figure_table_formula_verification')
u=d('paragraph_numeric_verification');u.loc[u.原始位置=='B194','核查状态']='TN GWR应−0.945。TP标准差略超0.001。三次划分不独立';save(u,'paragraph_numeric_verification')
v=d('processing_sensitivity_summary').rename(columns={'相比A斜率方向反转':'与A符号不同含零'});save(v,'processing_sensitivity_summary')
m=d('dynamic_metrics');m['阶段']=m.阶段.fillna('全期一步拟合');m['单位']=m.单位.fillna('全期MinMax');save(m,'dynamic_metrics')
q=d('quality_flags_59520')
def book(no,suffix,title,notes,items):
 if no==3:
  items['逐年删除与双年块']='omit_year';items['合成零趋势实验']='null_experiment';items['共同月对']='matched_diff'
  notes+='\n极小概率|M5 有一个几乎退化的正方差，A方案龙感湖湖心(皖)出现机器下溢。以对数还原的科学计数文本显示，不能当作零概率或可靠推断。\n合成检验|每情景1000条96月无趋势、余弦年周期及单位标准差高斯AR误差序列，按有效检验数计5%拒绝率。仅用于说明模型假设，未填入观测数据。'
 if no==6:items['按月比较STAR与AR']='monthly_gain'
 def frame(name,df):
  if isinstance(df,str):df=d(df)
  df=df.rename(columns={'indicator':'指标','scheme':'方案','method':'方法','model':'模型','Site':'站名','Longitude':'经度','Latitude':'纬度','Province':'省份','Basin':'流域','sen_year':'Sen每年','sen_month':'Sen每月','direction':'方向','variance':'S方差','within_R2':'组内R²','median_lake_R2':'逐站R²中位','negative_lakes':'负R²站数','Classification':'分类编码','raw':'月均原值','date':'月份','HR_factor':'HR方差因子'})
  val=df.astype(object).where(pd.notna(df),None).values.tolist()
  if name.endswith('逐站五法'):
   import math
   for row in val:
    if row[df.columns.get_loc('P')]==0:
     v=abs(row[df.columns.get_loc('Z')]);lg=(-v*v/2+math.log(math.sqrt(2/math.pi)/v*(1-1/v**2+3/v**4-15/v**6)))/math.log(10)
     for nn,scale in [('P',1),('q155',155),('q620',620)]:
      y=lg+math.log10(scale);row[df.columns.get_loc(nn)]=f'{10**(y-math.floor(y)):.5f}E{math.floor(y)}'
  return dict(name=name,columns=list(df.columns),floats=[i for i,k in enumerate(df.dtypes) if k.kind=='f'],data=val)
 steps=[frame(k,v) for k,v in items.items()]
 arr=[['专题',title]]+[row.split('|') for row in notes.strip().splitlines()]+[['证据范围','核查目录内 results 保留原精度CSV。空白表示缺测、不适用或暂未确认。重复计算与原始结果分开保存。'],['工作表索引','以下行数均不含表头']]+[[v['name'],str(len(v['data']))+' 行'] for v in steps]
 steps.insert(0,frame('阅读说明',pd.DataFrame(arr,columns=['第二章专项核查',title])))
 file=f'{no:02d}_{suffix}';(X/(file+'.json')).write_text(json.dumps(steps,ensure_ascii=False),encoding='utf8')
 print(file,sum(len(v['data']) for v in steps))
chain=tab('核查项目 原稿 独立结果 判断',"""初始站名|372|372|站点键取原始名称
监测年月|2016–2023|2016–2023|首尾共96月
记录|26490|26490|原始汇编表
合并后|25882|25882|减少608条
完整框架|35712|35712|9830个空站月
四项单元格|142848|142848|含全空月
初始缺失|46598|46598|39320全空月单元格加7278项内缺失
保留|155|155|首尾实测且每项缺失不超过12
排除|217|217|逐站见筛选
保留站单元格|59520|59520|缺失928
原始缺失|928|928|原面板1.56%
异常|1063|1063|1个越界加1062个统计标记
插补|1991|1991|原面板3.35%，余缺0""")
book(2,'Data_and_Sample_Audit','从汇编工作簿到分析站群',"""复核起点|原始采样与仪器记录未随附。按原始站名复现，并列报告异名拼接假设，未修改站群。
标记规则|A保留实测仅去越界，B复现全期清洗，C仅补缺和越界。标记子表另包括端点候选，全部59520格在 quality_flags_59520.csv，t从0开始。
样本组成|分类码按原始记录保留，不能用Type推断独立湖泊数。经纬度和省名须结合元数据变更核查。
复现精度|原始记录在 raw_Sheet1.csv，完整月框架在 observed_grid_372.csv，重复观测原行见 duplicate_observations.csv。""",{'数据链':chain,'文件对应':'file_relationships','372站筛选':'sample_selection_372','地区和类型':'sample_composition','覆盖':'geo_coverage','异名模拟':'name_checks','名称候选':'duplicate_name_candidates','元数据变化':'meta_changes_detail','邻近点':'nearby_pairs','重复组':'duplicate_groups','质量汇总':'quality_summary','标记单元格':q[q.B插补|q.端点候选异常],'连续填补':'fill_runs','逐月异常率':'outlier_rates_correct','缩放逆变换':'scalers_check','季节频率':'fft_summary','逐序列FFT':'fft_sensitivity','月对可用性':'difference_pair_quality','归档对照':'reproduction_checks'})
z=d('trend_all_methods');mx=d('trend_summary');e=d('recommended_site_results')
for x in [e]:
 x['BY155']=np.minimum(1,x.q155*sum(1/np.arange(1,156)))
save(e,'recommended_site_results')
comp=[]
for key,g in mx.groupby(['scheme','method','indicator']):
 tmp=g.set_index('校正');comp.append([*key,*[tmp.at[c,b] for c in ['P','q155','q620'] for b in ['显著','上升','下降']],tmp.at['P','无效']])
comp=pd.DataFrame(comp,columns='方案 方法 指标 原显著 原升 原降 BH155 升155 降155 BH620 升620 降620 无效'.split())
book(3,'Trend_Sensitivity_Analysis','趋势方向、效应量和多重检验',"""先读哪张表|先看五法速查，再看整年置换与跨月协方差。原稿是B方案M2。建议以A方案季节Sen为主，整年置换要求年份可交换。
三种口径|A去越界且不插补，B原稿清洗，C仅对缺失和越界内插。WT为℃，其余按原稿为mg/L。斜率每年等于每月乘12。
五法|M1原始MK，M2简单PW，M3去趋势预白化，M4分月独立方差季节MK及同月Sen，M5 Hamed–Rao。A只白化连续有效月，M5缺测时为近似。
判读|方向是Z符号，不等于显著。双侧P或BH调整值严格小于0.05。q155逐指标，q620四指标共同。M5非正方差留空，保留族规模。BY155为任意依赖保守对照。
区间|推荐站点附599次两年循环残差块探索95%区间，只有8年。季节Sen基于实际年距，年对比较数为累计有效同月配对数。
空间核查|省级对比含A、B、C五法，逐站表可按经纬度和流域筛选。原稿PW与独立复算12个S有小差异，显著分类相同。
相关诊断|lag计数使用1.96除以根号95粗筛。Q12使用去均值、固定分母自相关和11自由度近似，季节依赖下仅诊断。""",{'五法速查':comp,'整年置换汇总':'exact_summary','推荐站点':e,'跨月协方差汇总':'seasonal_HS1984_summary','清洗影响':'processing_sensitivity_summary','白化残留':'serial_summary','检验方向与斜率':mx,'原稿等级':'p_levels','长江对照':'basin_contrast',**{f'{c}逐站五法':z[z.scheme==c].drop(columns=['sen_iid_L','sen_iid_U','CI说明','缺测说明']) for c in 'ABC'},'五法分省对比':'geographic_full','整年置换明细':'exact_year','跨月协方差明细':'seasonal_HS1984','逐站相关':'serial_diagnostics','白化Q检验':'PW_ljung_box','逐站波动':'processing_sensitivity','PW归档对照':'trend_reproduction_detail'})
book(4,'Spatial_Model_Audit','空间关系重建与外推边界',"""原模型|因变量为B普通Sen每月斜率。解释变量是同站同期均值的横截面标准分。未知站不能凭位置直接获得该协变量。
折外比较|原空间块与仅在训练折标准化均为8折3组，流域留出与随机8折各一轮。合并折外预测算每轮R²，三轮取均值。
延拓|MGWR按原脚本局部加性曲面近似。IDW5用最近5个训练系数反距离加权，非标准MGWR。逐折逐站预测保留在spatial_oof_all.csv。
残差|投影距离K5行标准化，999次双侧置换。局部BH按每指标155次，未计入带宽搜索和斜率估计不确定性。""",{'主模型复现':'rerun_model_compare_spatial','验证方案':d('spatial_variants').groupby(['指标','划分','模型'],as_index=False)[['R2','RMSE','MAE','最近训练距离中位km']].mean(),'每次验证':'spatial_variants','分块相似度':'blocks_ARI','同源耦合':'mean_slope_coupling','残差Moran':'spatial_residual_moran','带宽与ENP':'rerun_mgwr_summary','局部系数':'rerun_mgwr_tvalues','局部显著省份':'mgwr_province','局部推断复核':'mgwr_inference_checks','固定带宽回代':'mgwr_fixed_bandwidth_refit','外部字段':'external_variable_inventory','原输出对照':'rerun_checks'})
book(5,'STAR_Model_Audit','季节固定效应与空间增量',"""原程序名称|STARIMA标签指当前STAR(1)。K5为原方案，FE_lake仅站点效应，FE再加月份，AR和STAR依次加本地和邻站上月状态。
指标边界|组内R²相对各站时间均值，总体R²相对合并均值，逐站中位数不加权。无测试的拟合是全期14725个转移。严格测试另见06。
稳健性|同流域不足5个就用全部可用近邻，孤立站为空行。双向聚类与HAC为敏感性，未做动态偏差校正。""",{'模型对照':m[m.n==14725],'估计与标准误':'dynamic_coefficients','残差诊断':'dynamic_residual_diagnostics','权重检查':'weight_checks','邻接明细':'spatial_weight_edges','原程序系数':'models_original/other/starima_coefficients','逐站拟合':'models_original/other/starima_r2_by_lake','原程序比较':'models_original/other/model_compare_temporal'})
leak=tab('环节 实际路径 结论 严格流程',"""选站|全期首末月及缺失|使用未来可用性|仅用前84月重选159站
双向线性插补|全期后切分|31条序列末训练月借用后值|前向保持只用于输入，禁补测试真值
Sen去趋势|全期估计|进入异常判定|严格测试不调用
季节中位数及MAD|全期拟合|截断前后416格标记改变|物理筛查保留统计极端
MinMax|全部站全部月按指标|越界拟合，线性FE仿射等价|原量纲估计或仅训练折拟合
FFT|全期96个月|存在于成果，未作23脚本输入|每个原点用历史窗重算
均值斜率与MGWR|全期空间解释|未作23脚本输入，直接进入未来模型将泄漏|训练站内历史拟合，空间参数须折外
特征与超参数|固定K5和一阶，未见脚本测试集寻优|人工选型历史无法核实|滚动内层选型，外层只评分
聚类与Stacking|全期标签，后续拟用集成|不能直接输入|内折重拟合标准化和中心，元模型仅用过去折外输出""")
book(6,'Data_Leakage_Audit','预测时点与实测目标',"""推荐看法|严格159站按截至2022年12月的资料选样。训练响应和测试目标只用范围内观测，历史缺口前向保持。假定上月观测在本月预报前已发布。
评价|主行取实测目标，另行限制两种基准所需的滞后也实测。逐月一步固定训练参数，连续12步从2022年底起报，不更新真实状态。
其他表|固定155站便于对照，带未来可用性条件。原程序的训练R²为组内，测试为总体，原误差归一化。新测试误差为℃或mg/L。
完整留痕|strict_predictions_159.csv含各模型逐月逐站预测，缺测真值保留为空。不同站群和目标不能直接作精度增减归因。""",{'步骤判定':leak,'严格159站':'strict_train_selected','原155站复现':'models_original/other/model_compare_temporal','原流程只评实测':'original_pipeline_observed_targets','固定155对照':m[m.n!=14725],'训练选站':'training_only_cohort','截止日标记':'cutoff_qc','泄漏逐站':'leakage_series_checks'})
book(7,'Clustering_Audit','探索性分组与袋外稳定性',"""解释边界|轮廓最高不构成选k的充分依据。两簇仅供描述，建议附录。未为提高分离度重选特征。
特征|普通Sen年率和全体归一化月差标准差各四维，再按列标准化。总体SD标准化组间差与合并组内SD不同。
稳定性|原Bootstrap在重复抽中的样本上比较ARI。补充去重、全样本投影及袋外ARI。独立Lloyd与原程序不同初始化，高k不要求完全相同。""",{'原程序簇数':'models_original/other/cluster_k_selection','原程序稳定性':'models_original/other/cluster_stability','随机种子':'models_original/other/cluster_seed_stability','独立重复':'cluster_stability_independent','独立簇数':'cluster_k_recomputed','独立二分':'cluster_reproduction','八维特征':'models_original/other/cluster_features','特征复核':'cluster_feature_checks','相关矩阵':'cluster_feature_correlations','差异分母':'effect_sizes','归属':'models_original/other/cluster_results'})
book(8,'Figure_Table_Verification','从原稿位置定位至独立证据',"""定位|B为DOCX正文XML直接子元素从零计数的序号，包含表格。正文原文和公式提取见第二章_extracted.txt。
数值核查|表2.1至2.7提取254个统计量，按最后一位的半个单位比较。表2.8为定性表。图件核对嵌图、脚本和数据，未用原R环境逐像素重画。
等级|A级影响核心结论，B级需补验证，C级为方法描述和解释，D级为文字图式。详见问题总账。""",{'公式表图':f,'逐格核数':'table_cell_audit','表格原行':'word_table_rows','关键段落':u[u.原始位置.str[1:].astype(int).between(135,222)],'等级核对':'p_levels','均值与季节':'chapter_descriptive_facts','图件索引':'embedded_figure_assets','程序对照':'rerun_checks','问题总账':a})
book(9,'Methodological_References','方法题录与适用条件',"""核实界限|作者超过三人时部分题录仅列第一作者等。题名保留原文，DOI可直接复制解析。核实题录不表示每篇全文均可获得。
对应|R01–08趋势与多重检验，R09–12空间建模，R13–16动态推断与泄漏，R17–18及22聚类，R19–21水环境证据，R23空间相关。""",{'核实题录':'references'})
book(10,'Author_Confirmation_List','供导师与学生共同确认',"""先决定三项|趋势效应和推断、单一协变量MGWR定位、章节分工。确认结果、日期与备注保留空白供签认。
等级|A可能改变核心结论，B影响可靠性，C影响方法描述或解释，D涉及文字图表。原始位置B后接数字指正文XML位置。
边界|建议不代表已获同意。未合并站点，未对原始记录做改写，未修改开题报告或章节正文。""",{'待确认':'author_confirmation','A级优先':a[a.等级=='A'],'问题总账':a.sort_values('编号'),'缺失材料':'missing_materials','文件对应':'file_relationships'})

