"""Create private diagnostic source/reference/output boards; no image retouching."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont

def boards(folder):
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
    photos={p['name']:p for p in manifest['photos']}
    products={p['id']:p for p in manifest['products']}
    destination=folder/'review-boards';destination.mkdir(exist_ok=True)
    journal=folder/'results.jsonl'
    rows=[json.loads(line) for line in journal.read_text(encoding='utf8').splitlines()] if journal.exists() else []
    try:font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
    except OSError:font=ImageFont.load_default()
    for index,row in enumerate(rows,1):
        preview=row.get('output') or row.get('diagnostic')
        if not preview:continue
        target=destination/(f'case-{index:02d}.jpg' if row.get('output') else f'case-{index:02d}-rejected.jpg')
        if target.exists():continue
        board=Image.new('RGB',(1320,800),'#f5f5f5');draw=ImageDraw.Draw(board)
        draw.text((12,8),f"{index:02d} | {row['photo']} | {row['product']} | {row.get('backend')} | {row['seconds']}s",font=font,fill='black')
        for column,(label,path) in enumerate([('SOURCE PERSON',photos[row['photo']]['path']),('GARMENT REFERENCE',products[row['product_id']]['path']),('GENERATED PREVIEW' if row.get('output') else 'REJECTED CANDIDATE - NOT RETURNED',folder/preview)]):
            draw.text((column*440+14,38),label,font=font,fill='black')
            with Image.open(path) as source:
                im=ImageOps.exif_transpose(source).convert('RGB');im.thumbnail((420,720))
                board.paste(im,(column*440+(440-im.width)//2,65+(720-im.height)//2))
        board.save(target,quality=92)
    print(json.dumps({'attempts':len(rows),'boards':len(list(destination.glob('case-*.jpg')))}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('folder',type=Path)
    boards(parser.parse_args().folder)
