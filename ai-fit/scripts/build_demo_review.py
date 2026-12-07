"""Build a private, local-only source/reference/output and team-review page."""
import argparse
import html
import json
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw


def build(folder, destination, title='Day 1 / Day 2', requirements=None):
    rows=[json.loads(line) for line in (folder/'results.jsonl').read_text(encoding='utf8').splitlines()]
    review=json.loads((folder/'review.json').read_text(encoding='utf8')) if (folder/'review.json').exists() else {'cases':{}}
    plan=json.loads((folder/'plan.json').read_text(encoding='utf8'))
    cards=[];data=[]
    for row in rows:
        tag=row['tag'];meta=json.loads((folder/(tag+'-inputs.json')).read_text(encoding='utf8'))
        verdict=review['cases'].get(tag,{'verdict':'visual_review_pending','note':row.get('error','Not yet visually reviewed.')})
        if row.get('output'):
            board=Image.new('RGB',(1500,840),'white');draw=ImageDraw.Draw(board)
            for i,(label,path) in enumerate([('Input',meta['person']['path']),('Reference',meta['product']['path']),('Output',str(folder/row['output']))]):
                image=ImageOps.contain(Image.open(path).convert('RGB'),(490,800));board.paste(image,(i*500+(490-image.width)//2,32));draw.text((i*500+8,8),label,fill='black')
            board_path=folder/(tag+'-review.jpg');board.save(board_path,quality=93)
            image_html='<a href="'+board_path.resolve().as_uri()+'"><img loading="lazy" src="'+board_path.resolve().as_uri()+'" alt="Input, product reference and generated output"></a>'
            image_html+='<p><a href="'+(folder/row['output']).resolve().as_uri()+'">Open saved output</a></p>'
        else:
            image_html='<p class="rejected">No generated preview was saved. '+html.escape(row.get('error','Rejected'))+'</p>'
        data.append({**row,'assistant_verdict':verdict['verdict'],'assistant_note':verdict['note']})
        cards.append('<article data-case="'+row['case']+'"><h2>'+html.escape(tag+' | '+row['product'])+'</h2><p>'+html.escape(row['source'])+' | '+html.escape(row.get('engine','not generated'))+' | '+str(row['seconds'])+' s</p>'+image_html+'<p><b>Assistant visual verdict:</b> '+html.escape(verdict['verdict'])+'</p><p>'+html.escape(verdict['note'])+'</p><label>Team verdict <select><option value="pending">Pending</option><option value="approved">Approved for selected demo</option><option value="caveat">Approved with stated caveats</option><option value="excluded">Exclude</option></select></label><label>Team note <input class="note" placeholder="Required caveats / reason"></label></article>')
    payload=json.dumps(data).replace('<','\\u003c')
    script='''const cases=PAYLOAD;const key='aifit-team-review-'+cases[0]?.source_version;let saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}')}catch{}
document.querySelectorAll('article').forEach(card=>{const id=card.dataset.case,select=card.querySelector('select'),note=card.querySelector('.note');select.value=saved[id]?.verdict||'pending';note.value=saved[id]?.note||'';const save=()=>{saved[id]={verdict:select.value,note:note.value};try{localStorage.setItem(key,JSON.stringify(saved))}catch{}};select.onchange=save;note.oninput=save});
document.querySelector('#export').onclick=()=>{const reviewer=document.querySelector('#reviewer').value.trim();if(!reviewer){alert('Enter the actual reviewer name first.');return}const data={reviewer,reviewed_at:new Date().toISOString(),note:'Private selected-case demo review; not universal accuracy.',cases:cases.map(c=>({...c,team:saved[c.case]||{verdict:'pending',note:''}}))};const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='AI-FIT-team-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};'''.replace('PAYLOAD',payload)
    page='''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI-FIT Day 1 / Day 2 private review</title><style>body{font:16px system-ui;background:#f9f0e6;color:#29231f;max-width:1400px;margin:24px auto;padding:0 20px}article{background:white;border:1px solid #d6c4b1;border-radius:12px;padding:22px;margin:22px 0}img{width:100%;max-height:900px;object-fit:contain}label{display:block;margin:12px 0}input,select,button{font:inherit;padding:10px;max-width:95%}.note{width:80%}.rejected{background:#fce4df;padding:18px}button{background:#9c4e31;color:white;border:0;border-radius:8px}h1{font-family:Georgia}aside{padding:18px;background:#fff;border-left:5px solid #9c4e31}</style></head><body><h1>AI-FIT: Day 1 / Day 2 review</h1><aside><b>Private local report.</b> Contains personal photos; do not publish or upload this page. Click a comparison to open it at full size.<br>HTTP success is not visual approval. Team members must review the selected pairs; do not approve unsupported or rejected results.<br>At least 3 distinct tops (short and long sleeves) and 3 distinct lower pairs are required for the selected demo. Record exclusions honestly.</aside><p>COMPLETION</p><label>Actual reviewer <input id="reviewer" placeholder="Team member name"></label><button id="export">Export team review JSON</button>CARDS<script>SCRIPT</script></body></html>'''
    page=page.replace('COMPLETION',str(len(rows))+' / '+str(len(plan['cases']))+' technical cases recorded. Team approval remains separate.').replace('CARDS',''.join(cards)).replace('SCRIPT',script)
    page=page.replace('Day 1 / Day 2',html.escape(title))
    if requirements:
        page=page.replace('At least 3 distinct tops (short and long sleeves) and 3 distinct lower pairs are required for the selected demo.',html.escape(requirements))
    destination.write_text(page,encoding='utf8')
    print(json.dumps({'review_page':str(destination),'technical_cases':len(rows),'total':len(plan['cases'])}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--folder',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--title',default='Day 1 / Day 2')
    parser.add_argument('--requirements')
    args=parser.parse_args();build(args.folder.resolve(),args.output.resolve(),args.title,args.requirements)
