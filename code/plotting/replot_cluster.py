# -*- coding: utf-8 -*-
"""按审稿意见重绘聚类空间分布图：簇1改用对比色（橙），避免与 MK 图灰色"无趋势"混淆。"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r = pd.read_csv(r'E:\mycode\firstparagraf\outputs\ch3_1_Lakedata\cluster_results.csv')
c0 = r[r['cluster'] == 0]
c1 = r[r['cluster'] == 1]

plt.rcParams['font.size'] = 11
fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
ax.scatter(c0['Longitude'], c0['Latitude'], s=38, c='#1b9e77', edgecolors='white',
           linewidths=0.5, label=f'Cluster 0: stable (n={len(c0)})', zorder=2)
ax.scatter(c1['Longitude'], c1['Latitude'], s=38, c='#d95f02', edgecolors='white',
           linewidths=0.5, label=f'Cluster 1: high-variability (n={len(c1)})', zorder=3)
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')
ax.set_title('K-Means lake pattern clusters (k=2, silhouette=0.303)')
ax.legend(loc='lower left', framealpha=0.95)
fig.tight_layout()
fig.savefig(r'E:\mycode\CUGB-MS-thesis\figs\chapter2\fig_cluster_map.png', dpi=150)
print('saved')
