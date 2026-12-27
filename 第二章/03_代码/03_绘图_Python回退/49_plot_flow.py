# -*- coding: utf-8 -*-
"""Technical-flow diagram for final Chapter 2 (AR(1)-MK, official MGWR, STAR(1)+FE)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = "第二章/04_图件/正式PNG/fig_flow.png"

fig, ax = plt.subplots(figsize=(10.0, 6.46), dpi=200)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

bg = "#F7F9FC"
edge = "#B8C4D6"
main = "#2E5B9A"
head_col = "#1F3B63"
box_bg = "#FFFFFF"


def box(x0, y0, x1, y1, title, lines, num=None, title_size=11.0, line_size=8.0, fill=box_bg, lw=0.9):
    p = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                       boxstyle="round,pad=0.0,rounding_size=0.8",
                       linewidth=lw, edgecolor=edge, facecolor=fill, zorder=1)
    ax.add_patch(p)
    # title centred near the top; body lines centred in the remaining space
    title_y = y1 - 1.55
    ax.text((x0 + x1) / 2, title_y, title, ha="center", va="center",
            fontsize=title_size, fontweight="bold", color=head_col, zorder=3)
    n = len(lines)
    if n:
        mid = (title_y - 1.9 + y0 + 0.8) / 2
        step = 2.55
        ys = [mid + ((n - 1) / 2 - i) * step for i in range(n)]
        for line, y in zip(lines, ys):
            ax.text((x0 + x1) / 2 + (1.2 if num else 0), y, line, ha="center", va="center",
                    fontsize=line_size, color="#233246", zorder=3)
    if num is not None:
        ax.add_patch(Circle((x0 + 1.1, y1 - 1.35), 0.82, facecolor=main, edgecolor="none", zorder=4))
        ax.text(x0 + 1.1, y1 - 1.35, str(num), ha="center", va="center",
                color="white", fontsize=8.5, fontweight="bold", zorder=5)


def arrow(x0, y0, x1, y1, color="#8D9BB0", lw=1.1):
    a = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9,
                        linewidth=lw, color=color, zorder=0, shrinkA=0, shrinkB=0)
    ax.add_patch(a)


# boxes
box(20, 85.5, 80, 98.5, "湖泊水质监测数据",
    ["372 个站点 × 96 月（2016—2023）· WT / DO / TN / TP",
     "筛选 155 个长序列监测点位（75 个湖泊）（首末月实测、指标缺失 ≤ 12 个月）"],
    num=1, title_size=11.2, line_size=8.2)

box(18, 65.0, 82, 80.5, "数据预处理",
    ["重复观测合并 · 序列内线性插值",
     "季节—趋势残差 + MAD 异常识别 · 物理范围校验",
     "Min-Max 归一化 · FFT 周期特征提取"],
    num=2, title_size=11.2, line_size=8.2)

box(18, 44.5, 82, 60.0, "非参数趋势检验与强度量化",
    ["AR(1) 预白化 → Mann–Kendall 检验（P < 0.05）",
     "Sen 斜率 → 155 个监测点位 × 4 指标趋势量化矩阵"],
    num=3, title_size=11.2, line_size=8.2)

box(2.0, 22.0, 49.0, 38.0, "MGWR 空间异质性分析",
    ["Sen 斜率为因变量 · 多年均值为协变量",
     "官方 mgwr 2.2.1 · AICc → 局部系数（描述性）"],
    num=4, title_size=10.4, line_size=7.7)

box(51.0, 22.0, 98.0, 38.0, "STAR(1) 时空联动分析",
    ["K = 5 最近邻空间权重 · 月份与站点固定效应",
     "堆叠 OLS · 站点聚类标准误 → 一步拟合"],
    num=5, title_size=10.4, line_size=7.7)

box(18, 5.5, 82, 18.5, "K-Means 探索性波动分组",
    ["Sen 趋势斜率 + 月际差分标准差（每指标 2 项）",
     "轮廓系数偏弱 → 低波动组 / 高波动组（仅探索）"],
    num=6, title_size=11.2, line_size=8.2)

box(22, -5.5, 78, -0.8, "155 个监测点位（75 个湖泊）水质演变时空格局与探索性波动分组", [],
    num=None, title_size=9.0, fill="#E9EEF5", lw=0.8)

# arrows
arrow(50, 85.5, 50, 80.6)
arrow(50, 65.0, 50, 60.1)
# fork from trend box to the two branch boxes
ax.plot([50, 50], [44.5, 41.0], color="#8D9BB0", lw=1.1, zorder=0)
ax.plot([25.5, 74.5], [41.0, 41.0], color="#8D9BB0", lw=1.1, zorder=0)
arrow(25.5, 41.0, 25.5, 38.1)
arrow(74.5, 41.0, 74.5, 38.1)
# branches to clustering
ax.plot([25.5, 25.5], [22.0, 19.5], color="#8D9BB0", lw=1.1, zorder=0)
ax.plot([74.5, 74.5], [22.0, 19.5], color="#8D9BB0", lw=1.1, zorder=0)
ax.plot([25.5, 74.5], [19.5, 19.5], color="#8D9BB0", lw=1.1, zorder=0)
arrow(50, 19.5, 50, 18.6)
# output
arrow(50, 5.5, 50, 3.0)

# bottom output box is drawn last with negative y; shift it into view by extending ylim
ax.set_ylim(-6.5, 100.5)
fig.subplots_adjust(left=0.015, right=0.985, top=0.985, bottom=0.015)
fig.savefig(OUT, dpi=200, facecolor="white")
plt.close(fig)
print("saved", OUT)
