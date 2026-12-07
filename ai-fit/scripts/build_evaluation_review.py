"""Build a local review of evaluation source, reference and real generated output."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json,html
ROOT=Path(__file__).resolve().parents[1];F=ROOT/'instance/evaluation-dec07';D=F/'review';D.mkdir(exist_ok=True)
rows=[]; sections=[]
reviews=json.loads((F/'visual-review.json').read_text()) if (F/'visual-review.json').exists() else {}
for sub in ('online','hard','repair'):
 log=F/sub/'results.jsonl'
 if not log.exists():continue
 for line in log.read_text().splitlines():
  r=json.loads(line);tag=r['tag'];meta=json.loads(((F/'inputs' if sub=='online' else F/sub)/(tag+'-inputs.json')).read_text());paths=[Path(meta['person']['path']),Path(meta['product']['path'])]
  if r.get('output'):paths.append(F/sub/r['output'])
  canvas=Image.new('RGB',(1020,414),'white');draw=ImageDraw.Draw(canvas)
  for i,path in enumerate(paths):
   with Image.open(path) as im:tile=ImageOps.contain(ImageOps.exif_transpose(im).convert('RGB'),(332,379))
   canvas.paste(tile,(i*340+(340-tile.width)//2,28));draw.text((i*340+5,5),['Source','Garment','Generated'][i],fill='black')
  canvas.save(D/(tag+'.jpg'),quality=91)
  note=reviews.get(tag,'Visual review pending.'); esc=html.escape
  sections.append('<section><h2>'+esc(tag+' | '+r['product'])+'</h2><p>'+esc(note)+'</p><img width="1020" src="'+esc(tag)+'.jpg"><p>'+esc(str(meta['person']['path']))+'</p><small>'+esc(str(r['seconds']))+' seconds | '+esc(r['status'])+'</small></section>')
  rows.append((tag,r['status'],r['seconds']))
(D/'index.html').write_text('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>AI-FIT evaluation review</title><style>body{font:17px system-ui;max-width:1040px;margin:2rem auto;padding:1rem;background:#fbf4eb;color:#33251b}section{background:white;padding:1rem;margin:1rem 0;border-radius:12px}img{width:100%;height:auto}p{overflow-wrap:anywhere}</style><h1>Rang House | Evaluation review</h1><p>Private local review. Each row shows a test input, garment and recorded result. Times include generation and saving. Use the named input and product in the live app. Review notes explain visible limitations.</p>'+''.join(sections),encoding='utf8')
print(rows)
