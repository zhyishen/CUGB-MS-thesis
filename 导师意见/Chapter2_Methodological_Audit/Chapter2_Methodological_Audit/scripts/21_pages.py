from pathlib import Path
import pypdfium2 as pf
from PIL import Image
O=Path(__file__).resolve().parents[1];L=O/'logs'
for f in L.glob('*.pdf'):
 doc=pf.PdfDocument(f);print(f.name,len(doc))
 for start in range(0,len(doc),8):
  grid=Image.new('RGB',(4*292,2*378),'#c9c9c9')
  for i in range(start,min(start+8,len(doc))):
   p=doc[i];pic=p.render(scale=1.45).to_pil();pic.save(L/(f.name[:2]+'-p'+str(i+1)+'.png'))
   txt=p.get_textpage().get_text_range();print(i+1,len(txt),txt.splitlines()[1:3][0][:26] if len(txt)>12 else '')
   pic.thumbnail((287,373));grid.paste(pic,((i-start)%4*292,(i-start)//4*378))
  grid.save(L/(f.name[:2]+'-check'+str(start)+'.png'))

