from pathlib import Path
import sys,re,json,hashlib,zipfile,csv,math
import pandas as pd
from lxml import etree as ET
from docx import Document
O=Path(__file__).resolve().parents[1];L=O/'logs';R=O/'results';X=L/'workbooks'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report=[]
for r in csv.DictReader((L/'source_manifest.csv').read_text(encoding='utf-8-sig').splitlines()):
 p=O.parent/r['path'];report.append([r['path'],r['sha256'],digest(p),r['sha256']==digest(p)])
pd.DataFrame(report,columns=['原始文件','开始SHA256','结束SHA256','一致']).to_csv(L/'integrity_check.csv',encoding='utf-8-sig',index=False)
print('原始文件',len(report),'一致',sum(v[-1] for v in report));assert all(row[-1] for row in report)
def d(s):return pd.read_csv(R/(s+'.csv'))
assert len(d('quality_flags_59520'))==59520 and len(d('trend_all_methods'))==9300
assert d('sample_selection_372').保留.sum()==155
assert len(d('strict_predictions_159'))==19080*4
assert d('quality_flags_59520').B插补.sum()==1991
assert d('quality_flags_59520').B.count()==59520
assert len(d('spatial_oof_all'))==4960
q=d('recommended_site_results')
print(q[q.q155<.05].groupby('指标').size())
print('问题总账',d('issue_register').等级.value_counts().to_dict())
for f in sorted(O.glob('*.docx')):
 doc=Document(f);print(f.name,'段落',len(doc.paragraphs),'表格',len(doc.tables))
 assert doc.paragraphs[0].text==('第二章数据与方法学专项核查报告' if f.name.startswith('01') else '推荐分析方案与后续章节衔接建议')
 assert 1+sum(p.style.name=='Heading 1' for p in doc.paragraphs)==(14 if f.name.startswith('01') else 6)
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  for k in z.namelist():
   if k.endswith('.xml'):ET.fromstring(z.read(k))
err=[];nb=0;files=[]
def cidx(s):
 v=0
 for x in s:
  if x.isdigit():break
  v=v*26+ord(x)-64
 return v-1
for file in sorted(O.glob('*.xlsx')):
 src=json.loads((X/(file.stem+'.json')).read_text(encoding='utf8'));nerr=len(err);tcount=0
 with zipfile.ZipFile(file) as z:
  assert z.testzip() is None
  wk=ET.fromstring(z.read('xl/workbook.xml'));names=[a.get('name') for a in wk.findall('.//{*}sheet')];assert names==[a['name'] for a in src]
  sst=[''.join(a.itertext()) for a in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
  for j,u in enumerate(src,1):
   xml=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%j));data=[u['columns']]+u['data'];assert not xml.xpath('//*[local-name()="c" and @t="e"]')
   rows=xml.findall('.//{*}row')
   for row,expected in zip(rows,data):
    actual=[None]*len(expected)
    for c in row.findall('{*}c'):
     key=c.get('r');k=cidx(key);val=c.findtext('{*}v');typ=c.get('t')
     if typ=='s':val=sst[int(val)]
     elif typ=='b':val=val=='1'
     elif typ=='inlineStr':val=''.join(c.itertext())
     elif val is not None and typ!='str':val=float(val)
     actual[k]=val
    for k,(a,b) in enumerate(zip(expected,actual)):
     if a is None and b is None:continue
     tcount+=1
     if isinstance(a,(float,int)) and isinstance(b,(float,int)) and math.isclose(a,b,rel_tol=2e-12,abs_tol=1e-310):continue
     if a==b:continue
     err.append([file.name,u['name'],row.get('r'),k+1,str(a)[:95],str(b)[:95]])
   assert len(rows)==len(data),(file,u['name'],len(rows),len(data))
 print(file.name,len(src),'表',tcount,'格',len(err)-nerr,'差异');nb+=tcount;files.append(file)
pd.DataFrame(err,columns='工作簿 表 行 列 来源值 读回值'.split()).to_csv(L/'book_checks.csv',index=False,encoding='utf-8-sig')
print('总核查格数',nb,'差异数',len(err),err[:2]);assert len(files)==9 and len(list(O.glob('*.docx')))==2
for f in O.glob('*.xlsx.inspect.ndjson'):
 target=X/f.name
 if target.exists():target=X/('final_'+f.name)
 if not target.exists():f.rename(target)
pd.DataFrame([[a.name,a.stat().st_size,digest(a)] for a in sorted(O.glob('*.xlsx'))+sorted(O.glob('*.docx'))],columns=['交付文件','字节数','SHA256']).to_csv(L/'delivery_sha256.csv',index=False,encoding='utf-8-sig')
env=L/'environment.json';z=json.loads(env.read_text(encoding='utf8'));z['说明']='常规流程使用内置 Python。原模型依赖单独安装在 logs/model_env，完整重跑 MGWR 带宽选择与空间交叉验证。';env.write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')

