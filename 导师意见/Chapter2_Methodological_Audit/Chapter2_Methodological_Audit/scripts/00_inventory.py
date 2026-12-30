from pathlib import Path
import hashlib,json,sys,platform,importlib.util
import pandas as pd
from docx import Document
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'Chapter2_Methodological_Audit'
for n in ['scripts','results','figures','logs','missing_materials']: (OUT/n).mkdir(exist_ok=True)
rows=[]
for p in ROOT.rglob('*'):
 if not p.is_file() or OUT in p.parents: continue
 rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
pd.DataFrame(rows).to_csv(OUT/'logs/source_manifest.csv',index=False,encoding='utf-8-sig')
for p in ROOT.glob('*.docx'):
 d=Document(p); blocks=[]
 for i,el in enumerate(d.element.body):
  text=''.join(el.xpath('.//*[local-name()="t" and namespace-uri()="http://schemas.openxmlformats.org/wordprocessingml/2006/main"]/text()'))
  math=' '.join(el.xpath('.//*[local-name()="t" and namespace-uri()="http://schemas.openxmlformats.org/officeDocument/2006/math"]/text()'))
  if text or math: blocks.append(dict(block=i,text=text,math=math,kind=el.tag.split('}')[-1]))
 (OUT/'results'/f'{p.stem}_extracted.json').write_text(json.dumps(blocks,ensure_ascii=False,indent=2),encoding='utf-8')
 (OUT/'results'/f'{p.stem}_extracted.txt').write_text('\n'.join(f"[B{x['block']}] {x['text']} {x['math']}" for x in blocks),encoding='utf-8')
x=pd.ExcelFile(ROOT/'Lakedata.xlsx'); print('RAW sheets',x.sheet_names)
for s in x.sheet_names:
 d=pd.read_excel(x,s);print(s,d.shape,d.columns.tolist());print(d.head(3).to_string());d.to_csv(OUT/'results'/f'raw_{s}.csv',index=False,encoding='utf-8-sig')
print('FILES',len(rows))
