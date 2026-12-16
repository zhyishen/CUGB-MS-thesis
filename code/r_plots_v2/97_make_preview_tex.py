# -*- coding: utf-8 -*-
"""Build a review-only chapter source that uses the redesigned R figures.

It also updates the figure captions and two visual-reference phrases that
describe the old encodings.  The official chapters/chap02.tex is untouched.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / "chapters" / "chap02.tex").read_text(encoding="utf-8")

src = src.replace("figs/chapter2/_trim/", "figs/chapter2/_trim_R2/")

# Give the wider redesigned figures a more legible width in the preview.
widths = {
    "fig_flow.png": "15cm",
    "fig_sites.png": "12cm",
    "fig_cluster_series.png": "12.5cm",
    "fig_cluster_seasonal.png": "15cm",
}
for name, width in widths.items():
    src = re.sub(r"\\includegraphics\[width=[^\]]+\]\{[^}]*" + re.escape(name) + r"\}",
                 r"\\includegraphics[width=" + width + r"]{figs/chapter2/_trim_R2/" +
                 {"fig_flow.png": "fig_flow.png",
                  "fig_sites.png": "fig_sites.png",
                  "fig_cluster_series.png": "step5_cluster/fig_cluster_series.png",
                  "fig_cluster_seasonal.png": "step5_cluster/fig_cluster_seasonal.png"}[name] + "}",
                 src)

new_captions = {
    "fig:preprocess": (
        r"数据质量控制概览（a：修复前全部 372 个站点的逐湖缺失月数分布（共 96 个月），"
        r"四色山脊为四项指标，竖向短线为中位数；各指标纵向错开显示，不表示频数可直接相加。"
        r"b：155 个分析湖泊在季节—趋势残差判据下的逐月异常检出率，黑色粗线为四指标合并口径，"
        r"彩色细线为各指标单独口径；黑点标出峰值 6.6\%）"
    ),
    "fig:ts_all": (
        r"四项指标 155 个长序列湖泊的月均值逐月序列（2016—2023 年；（a）水温 WT、（b）溶解氧 DO、"
        r"（c）总氮 TN、（d）总磷 TP；实线为 155 个湖泊的同期均值，同色阴影带为湖泊间的 "
        r"10\%～90\% 分位数范围，深灰虚线为线性趋势；各子图副标题给出线性趋势的年变化率，仅作描述性参考）"
    ),
    "fig:mk_all": (
        r"四项指标的 Mann-Kendall 趋势检验结果空间分布（AR(1) 预白化，显著性水平 0.05；"
        r"（a）WT、（b）DO、（c）TN、（d）TP；橙色圆点为显著上升，蓝色圆点为显著下降，"
        r"灰色小圆点为无显著趋势；各子图副标题标注上述三类湖泊数）"
    ),
    "fig:mgwr_all": (
        r"四项指标的 MGWR 多年均值项局部回归系数空间分布（（a）WT、（b）DO、（c）TN、（d）TP；"
        r"彩色圆点为局部 $|t|>1.96$ 的显著湖泊，颜色为系数值（以 0 为中心的发散色标），"
        r"橙色为正效应、蓝色为负效应；浅灰小圆点为局部不显著湖泊；各子图副标题标注显著与不显著湖泊数"
        r"及局部系数范围）"
    ),
    "fig:starima_all": (
        r"四项指标的 STAR(1) 逐湖一步拟合优度 $R^2$ 空间分布（（a）WT、（b）DO、（c）TN、（d）TP；"
        r"圆点颜色为逐湖 $R^2$ 的六档分箱：深红为 $R^2<0$，橙、黄、浅蓝到深蓝表示 $R^2$ 由低到高；"
        r"各子图副标题标注中位数与负值湖泊数）"
    ),
    "fig:starima_example": (
        r"STAR(1) 逐湖一步拟合示例（水温，归一化口径；左：高拟合湖泊富水水库；右：中等拟合湖泊里石门水库；"
        r"上子图为观测值（蓝）与一步拟合值（橙）曲线，浅蓝填充为两者差异；下子图为残差；"
        r"两湖修复前原始缺失分别为 8 和 6 个月）"
    ),
    "fig:cluster_map": (
        r"两类演变模式湖泊的空间分布与特征对比（左：155 个湖泊的聚类归属，绿色为平稳型（$n=61$）、"
        r"橙色为高波动型（$n=94$）；右：四项代表性聚类特征的小提琴图，叠加箱线图与湖泊散点；"
        r"箱线图横线为中位数，须线为 1.5 倍四分位距，散点为全部湖泊）"
    ),
    "fig:cluster_series": (
        r"两类演变模式湖泊的逐月水质序列（实线为簇内均值，阴影为 $\pm$1 个标准差；"
        r"四项指标按行排列，同行比较平稳型与高波动型两类湖泊）"
    ),
    "fig:cluster_seasonal": (
        r"两类演变模式湖泊的季节气候态（实线为簇内逐月均值，阴影为 $\pm$1 个标准差；"
        r"按指标分为四幅子图，每幅中比较平稳型与高波动型两类湖泊，数值为归一化口径）"
    ),
    "fig:cluster_scatter": (
        r"聚类特征空间中两类湖泊的分布（横轴为水温年周期振幅，纵轴为 TP 波动强度即去趋势残差标准差，"
        r"均为归一化口径；$k=2$，轮廓系数 0.214；虚线为各类的 80\% 数据椭圆，黑色星号为簇均值）"
    ),
}


def replace_caption(text, label, new):
    m = re.search(r"\\label\{" + re.escape(label) + r"\}", text)
    if not m:
        raise RuntimeError("label not found: " + label)
    before = text[:m.start()]
    i = before.rfind("\\caption{")
    if i < 0:
        raise RuntimeError("caption not found: " + label)
    j = i + len("\\caption{")
    depth = 1
    while depth:
        if before[j] == "{":
            depth += 1
        elif before[j] == "}":
            depth -= 1
        j += 1
    return text[:i] + "\\caption{" + new + "}" + before[j:] + text[m.start():]


for label, caption in new_captions.items():
    src = replace_caption(src, label, caption)

old = "（图~\\ref{fig:starima_all}a 右侧直方图）"
if old not in src:
    raise RuntimeError("starima histogram phrase not found")
src = src.replace(old, "（图~\\ref{fig:starima_all}a 子图副标题）")

old = "逐湖序列与簇内均值的对比直观印证了上述差异"
if old not in src:
    raise RuntimeError("cluster-series phrase not found")
src = src.replace(old, "两类湖泊逐月组内均值与离散程度的对比直观印证了上述差异")

out = ROOT / "analysis_output" / "chap02_R2preview.tex"
out.write_text(src, encoding="utf-8")
print("wrote", out)
