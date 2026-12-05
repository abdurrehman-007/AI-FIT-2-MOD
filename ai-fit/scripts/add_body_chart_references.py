"""Transcribe reviewed numerical facts; no external calls or inventory writes."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'datasets/pakistan_charts'
source='https://www.lcwaikiki.rs/en/static/sizechart'
facts={
 'men':{'source_labels':['46/XS','48/S','50/M','52/L','54/XL','56/XXL'],
        'chest':[86,92,98,104,110,118], 'waist':[83,88,93,98,104,112], 'hips':[93,98,103,108,114,120]},
 'women':{'source_labels':['34/XS','36/S','38/M','40/L','42/XL','44/2XL'],
          'chest':[78,84,90,95,100,106], 'waist':[66,70,74,79,84,90], 'hips':[86,92,98,103,108,114]},
}
presets=json.loads((folder/'verified_presets.json').read_text(encoding='utf8'))
presets=[p for p in presets if not p['id'].startswith('lcwaikiki-')]
for population,fact in facts.items():
    rows={size:{k:round(fact[k][i]/2.54,4) for k in ('chest','waist','hips')}
          for i,size in enumerate(['XS','S','M','L','XL','XXL'])}
    presets.append({
        'id':f'lcwaikiki-{population}', 'name':f'LC Waikiki {population} body reference',
        'brand':'LC Waikiki', 'source_url':source, 'verified_on':'2026-12-03',
        'units':'in', 'basis':'body circumference', 'source_units':'cm',
        'population':f'International {population}swear reference; not Pakistani population validation',
        'limitations':'General body targets, not product-specific garment dimensions or verified physical fit. Full-outfit comparison checks chest/bust, waist and hips only; separate set pieces may need different sizes. Confirm brand, cut, lengths and applicability before assigning.',
        'mapping':'Source cm divided by exactly 2.54; bust maps to chest, women 2XL maps to XXL. No ranges averaged, no missing dimensions inferred. Optional lengths are not imported.',
        'charts':{category:{size:{k:row[k] for k in keys} for size,row in rows.items()}
                  for category,keys in {'upper':['chest','waist'],'lower':['waist','hips'],'overall':['chest','waist','hips']}.items()},
    })
(folder/'verified_presets.json').write_text(json.dumps(presets,indent=2)+'\n',encoding='utf8')
(folder/'lcwaikiki_source_facts.json').write_text(json.dumps({
    'source_url':source,'verified_on':'2026-12-03','basis':'Body circumferences in cm',
    'source_sections':["Men's Body Measurements (cm)","Women's Body Measurements (cm)"],
    'licence':'No open dataset licence established. Numerical chart facts and attribution only; no page prose/images copied. No brand endorsement.',
    'original_values':facts,
},indent=2)+'\n',encoding='utf8')
print('Reference library updated; no store charts or products changed.')
