from pathlib import Path
import pypdfium2 as pdf
from PIL import Image
d=Path(r'D:\ai-fit\ai-fit\output\fyp-report-dec09')
doc=pdf.PdfDocument(d/'proof.pdf'); sheet=Image.new('RGB',(1200,2*390),'#bbbbbb')
for i,pg in enumerate(doc):
 im=pg.render(scale=1.4).to_pil();im.save(d/f'page-{i+1}.png');im.thumbnail((290,378));sheet.paste(im,((i%4)*300,(i//4)*390));s=pg.get_textpage().get_text_range();print(i+1,len(s),s[-95:].encode('ascii','replace'))
sheet.save(d/'overview.jpg')
