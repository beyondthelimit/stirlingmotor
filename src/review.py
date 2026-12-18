import pymupdf as pdf
from PIL import Image,ImageDraw
from pathlib import Path
import math
for fn in Path('output/pdf').glob('G30-*.pdf'):
 if 'Test' in fn.name:continue
 d=pdf.open(fn);print(fn,len(d))
 sheet=Image.new('RGB',(4*405,math.ceil(len(d)/4)*294),'#dddddd')
 for j,page in enumerate(d):
  im=page.get_pixmap(matrix=pdf.Matrix(1,1))
  pic=Image.frombytes("RGB",(im.width,im.height),im.samples)
  pic.save('tmp/'+fn.stem+str(j+1)+'.png')
  pic.thumbnail((400,290));sheet.paste(pic,((j%4)*405,(j//4)*294))
  assert 'LAUFNACHWEIS' in page.get_text()
  for a,b,c,e,t,*_ in page.get_text('words'):
   assert a>0 and b>0 and c<page.rect.width and e<page.rect.height,(j,t)
 sheet.save('tmp/'+fn.stem+'.png')
