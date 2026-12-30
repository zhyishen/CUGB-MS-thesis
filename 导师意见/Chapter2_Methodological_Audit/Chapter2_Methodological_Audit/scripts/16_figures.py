from pathlib import Path
import pandas as pd,numpy as np
from PIL import Image,ImageDraw,ImageFont
O=Path(__file__).resolve().parents[1];R=O/'results';F=O/'figures';keys=['WT','DO','TN','TP']
def read(s):return pd.read_csv(R/(s+'.csv'))
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def make(h):
 global im,dr
 im=Image.new('RGB',(1540,h),'white');dr=ImageDraw.Draw(im)
def label(x,y,s,n=32,co='#163447',a='lm'):dr.text((x,y),str(s),font=font(n),fill=co,anchor=a)
def end(s):im.save(F/(s+'.png'),dpi=(240,240))
blue='#10677D';brown='#AE4623';gray='#5F6F78'
v=read('trend_summary');g=v[v.scheme=='B']
make(560)
for x,t in [(237,'P < 0.05'),(900,'BH 校正后 q < 0.05')]:
 label(x+262,36,t,36,blue,'mm');cut='P' if x==237 else 'q155'
 for b,i in enumerate(keys):
  u=x+b*138;label(u+66,105,i,35,gray,'mm')
  for j,m in enumerate(['M1','M2','M3','M4','M5']):
   y=145+80*j;num=int(g[(g.indicator==i)&(g.校正==cut)&(g.method==m)].显著.iloc[0])
   if x==237 and b==0:label(8,y+35,['M1  原始','M2  PW','M3  TFPW','M4  分月','M5  修正'][j],34,brown if j==1 else gray)
   c=np.array([11,95,112]);c=tuple(np.int32([245,249,249]-(np.array([245,249,249])-c)*num/100))
   dr.rectangle((u,y,u+131,y+70),fill=c);label(u+66,y+33,num,36,'white' if num>60 else '#123746','mm')
end('01_trend_comparison')
for sc in ['A','B','C']:
 v=read('trend_all_methods');v=v[v.scheme==sc];make(1690)
 for a,i in enumerate(keys):label(335+a*337,40,i,34,blue,'mm')
 for j,m in enumerate(['M1','M2','M3','M4','M5']):
  for k,cut in enumerate(['P','q155','q620']):
   y=90+j*318+k*101;label(11,y+44,m+' '+cut,26,gray)
   for h,i in enumerate(keys):
    x=171+h*337;g=v[(v.indicator==i)&(v.method==m)];dr.rectangle((x,y,x+326,y+99),fill='#F6F8F8')
    for _,r in g.sort_values(cut,ascending=False,na_position='first').iterrows():
     xx=x+10+(r.Longitude-98)*9.2;yy=y+94-(r.Latitude-18.8)*3.30;sig=r[cut]<.05;l=4 if sig else 1.8
     dr.ellipse((xx-l,yy-l,xx+l,yy+l),fill=('#B63C1E' if r.Z>0 else '#0563A1') if sig else '#CAD2D2')
 label(170,1663,'站点经纬度示意    红色上升    蓝色下降    灰色未入选    各格共用坐标范围，密集处重叠    方案 '+sc,28,gray)
 end('02_trend_sites_'+sc)
def dot(data,xlo,xhi,ticks,labels,name):
 make(565);x=lambda v:240+(v-xlo)/(xhi-xlo)*1260
 for a,s in enumerate(labels):
  u=195+412*a;dr.ellipse((u,18,u+27,45),fill=[blue,brown,gray][a]);label(u+42,32,s,34)
 for t in ticks:
  u=x(t);dr.line((u,90,u,482),fill=gray if t==0 else '#CDDADA',width=3 if t==0 else 2);label(u,523,'%g'%t,32,gray,'mm')
 for h,i in enumerate(keys):
  y=137+97*h;label(10,y,i,39)
  dr.line((x(min(data[i])),y,x(max(data[i])),y),fill='#99AAAB',width=6)
  for b,v in enumerate(data[i]):
   r=14;xx=x(v);yy=y+23*(b-(len(labels)-1)/2);dr.ellipse((xx-r,yy-r,xx+r,yy+r),fill=[blue,brown,gray][b])
 end(name)
cv=read('spatial_variants').query("模型=='MGWR'").groupby(['指标','划分']).R2.mean()
fit=read('rerun_mgwr_summary').set_index('indicator')
dot({i:[fit.at[i,'R2'],cv[i,'原分块'],cv[i,'随机八折']] for i in keys},-1.12,.68,[-1,-.75,-.5,-.25,0,.25,.5],['全样本 R²','空间分块 R²','随机八折 R²'],'03_spatial_validation')
u=read('strict_train_selected').query("评价=='实测目标' and 预测=='逐月一步' and 模型=='STAR'").set_index('指标')
dot({i:[u.at[i,k] for k in ['R2','within_R2','median_lake_R2']] for i in keys},-.48,1,[-.4,-.2,0,.2,.4,.6,.8,1],['合并 R²','站内 R²','逐站 R² 中位数'],'04_test_scores')
q=read('processing_sensitivity_summary').set_index(['indicator','scheme'])
dot({i:[q.loc[(i,k),'月差标准差相比A比例中位数'] for k in 'BC'] for i in keys},.745,1.01,[.75,.8,.85,.9,.95,1],['原稿清洗 B / A','仅补缺和越界 C / A'],'05_volatility')

