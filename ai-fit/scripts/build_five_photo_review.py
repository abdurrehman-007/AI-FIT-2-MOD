"""Build private, checkpointed visual evidence for the five supplied photos."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json,html
f=Path(__file__).resolve().parents[1]/'instance/five-photo-audit'
out=f/'review';out.mkdir(exist_ok=True)
rows=[]
for sub in ('run','puffer-fashn','final','recovery'):
 log=f/sub/'results.jsonl'
 if log.exists():
  rows.extend({**json.loads(x),'folder':sub} for x in log.read_text().splitlines())
notes=json.loads((f/'visual-review.json').read_text()) if (f/'visual-review.json').exists() else {}
cards=[]
for r in rows:
 tag=r['tag'];meta=json.loads((f/r['folder']/(tag+'-inputs.json')).read_text())
 paths=[Path(meta['person']['path']),Path(meta['product']['path'])]
 if r.get('output'):paths.append(f/r['folder']/r['output'])
 target=out/(tag+'.jpg')
 if not target.exists():
  canvas=Image.new('RGB',(900,448),'white');d=ImageDraw.Draw(canvas)
  for i,p in enumerate(paths):
   with Image.open(p) as im:tile=ImageOps.contain(ImageOps.exif_transpose(im).convert('RGB'),(294,412))
   canvas.paste(tile,(i*300+(300-tile.width)//2,28));d.text((i*300+4,5),['Source','Garment','Generated'][i],fill='black')
  canvas.save(target,quality=91)
 note=notes.get(tag,'Visual review pending.')
 cards.append('<section id="'+tag+'"><h2>'+html.escape(tag+' | '+r['product'])+'</h2><p>'+html.escape(note)+'</p><img loading="lazy" src="'+tag+'.jpg"><p>'+html.escape(str(r['seconds'])+' seconds | '+r['status']+' | '+r.get('engine','')+' '+r.get('error',''))+'</p></section>')
(out/'index.html').write_text('<!doctype html><meta charset=utf-8><title>Five photo inventory review</title><style>body{max-width:1100px;margin:30px auto;background:#fbf2e8;font:17px system-ui}section{background:white;padding:16px;margin:20px 0}img{width:100%}</style><h1>Five photo inventory review</h1><p>'+str(len(rows))+'/170 recorded. Generation completion and visual fidelity are reviewed separately.</p>'+''.join(cards),encoding='utf8')
print(len(rows),'recorded')
