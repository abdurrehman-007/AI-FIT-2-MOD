"""Present measured synthetic-reference pilot scores with their limits."""
from pathlib import Path
import json,html,shutil,collections,hashlib
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'instance/module1-metrics-2026-12-08'
m=json.loads((BASE/'metrics.json').read_text())
manifest=json.loads((BASE/'manifest.json').read_text())
pairs=json.loads((BASE/'pair_metrics.json').read_text())
rows=[json.loads(l) for l in (BASE/'results.jsonl').read_text().splitlines()]
dest=ROOT.parent
esc=lambda x:html.escape(str(x))
def num(x,d=4):return f'{x:.{d}f}' if x is not None else 'Not measured'
metric_rows=[]
for key,label in [('SSIM','SSIM higher is better'),('PSNR_dB','PSNR dB higher is better'),('LPIPS_alex','LPIPS Alex lower is better')]:
 v=m['paired_metrics'][key];metric_rows.append((label,num(v['mean']),f"{m['generated']} successful paired outputs; full frame 512 x 512"))
dm=m['distribution_metrics']
metric_rows.extend([
 ('FID lower is better',num(dm.get('frechet_inception_distance')),f"Exploratory small sample, {m['generated']} generated and {m['generated']} references"),
 ('KID lower is better',num(dm.get('kernel_inception_distance_mean'),6),'Raw MMD squared, not multiplied by 100 or 1000'),
 ('KID subset SD',num(dm.get('kernel_inception_distance_std'),6),'100 random subsets; subset variation, not confidence interval')])
def table(headers,data):
 return '<table><thead><tr>'+''.join('<th>'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in r)+'</tr>' for r in data)+'</tbody></table>'
category=[]
for k,v in m['by_category'].items():category.append((k,v['n'],num(v['metrics']['SSIM']['mean']),num(v['metrics']['PSNR_dB']['mean']),num(v['metrics']['LPIPS_alex']['mean'])))
statuses={r['case']:r for r in rows}
pv={r['case']:r for r in pairs}
cases=[]
for spec in manifest['cases']:
 r=statuses.get(spec['case'],{})
 p=pv.get(spec['case'])
 cases.append((spec['case'],r.get('status','not attempted'),num(p['SSIM']) if p else '-',num(p['PSNR_dB']) if p else '-',num(p['LPIPS_alex']) if p else '-',num(r.get('seconds'),2),p.get('backend') if p else r.get('error','')))
summary=f"""AI-FIT MODULE 1 LOCAL SYNTHETIC REFERENCE PILOT
Date 8 December 2026
Planned {m['planned']}; attempted {m['attempted']}; generated {m['generated']}; rejected {len(m['rejections'])}.
Dataset CURVTON-205K easy sample, synthetic paired targets.
Pretrained training overlap unknown. Not verified held-out. Not real-person physical ground truth.
"""
summary+='\n'.join(f'{name}: {value}' for name,value,_ in metric_rows)
summary+='\n\nSlide caption\nLocal 12-case synthetic-reference pilot, AI-FIT auto routing, full-frame 512 x 512 scoring. Paired metrics cover successful outputs only. Rejections reported separately. FID/KID are exploratory due to small sample.\n'
summary+='\nRoman Urdu explanation\nYe hamare current AI-FIT pipeline ke locally measured pilot scores hain. Generated images ko corresponding synthetic reference targets se compare kiya hai. Ye real customer accuracy nahi aur published VITON-HD scores se directly comparable nahi.\n'
summary+='\nLimitations\n'+'\n'.join(m['limitations'])
summary+='\n\nObserved visual defects\nSingle assistant review, not independent acceptance labels. Some previews have shortened garments, incorrect shorts/skirt structure or pattern/colour differences. Full-frame scores can remain high because the face and background dominate unchanged pixels.\n'
summary+='\nKID interpretation\nOnly 9 images per collection. Subset size equals 9, so all 100 subsets contain the same samples in different orders. The near-zero subset SD is not evidence of certainty. The negative unbiased estimate must not be clamped or advertised as better-than-perfect quality.\n'
summary+='\n\nReproduce\ncd D:\\ai-fit\\ai-fit\n.\\.gpu-runtime\\Scripts\\python.exe scripts\\evaluate_module1_pilot.py --stage score\n'
(dest/'AI-FIT_Module1_Metrics.txt').write_text(summary,encoding='utf8')
body='''<!doctype html><html><head><meta charset="utf-8"><title>AI-FIT Module 1 measured pilot metrics</title><style>
body{font:16px/1.45 Calibri,Arial,sans-serif;color:#142434;max-width:1120px;margin:36px auto;padding:0 20px}h1{font-size:30px}h2{font-size:22px;margin-top:30px}table{border-collapse:collapse;width:100%;margin:15px 0}th,td{border:1px solid #d9d9d9;padding:9px;text-align:left}th{background:#142434;color:white}tr:nth-child(even){background:#f3f5f6}.note{font-weight:bold}code{overflow-wrap:anywhere;font-size:12px}li{margin:7px 0}@media print{body{margin:12mm;font-size:10pt}tr{break-inside:avoid}h2{break-after:avoid}}
</style></head><body><h1>AI-FIT Module 1 measured pilot metrics</h1>'''
body+=f'<p>8 December 2026. CURVTON-205K synthetic easy-subset references. Planned {m["planned"]}, attempted {m["attempted"]}, generated {m["generated"]}, rejected {len(m["rejections"])}.</p>'
body+='<p class="note">Local exploratory pilot. These numbers are image-reference agreement scores, not model accuracy percentages or proof of production readiness.</p>'
body+=table(['Measure','Local result','Scope'],metric_rows)
body+='<h2>Slide wording</h2><p>'+esc(summary.split('Slide caption\n')[1].split('\nRoman Urdu')[0])+'</p>'
body+='<h2>Category results on successful outputs</h2>'+table(['Category','N','SSIM','PSNR dB','LPIPS Alex'],category)
body+='<h2>All planned cases</h2>'+table(['Case','Outcome','SSIM','PSNR','LPIPS','Seconds','Backend or rejection'],cases)
body+='<h2>Protocol and limitations</h2><ul>'+''.join('<li>'+esc(x)+'</li>' for x in m['limitations'])+'</ul>'
body+='<p><strong>Visual review found remaining defects.</strong> Single assistant inspection observed shortened garments, incorrect shorts/skirt structure and pattern or colour differences. This is not an independent human acceptance study. The numerical scores must not conceal these findings.</p>'
body+='<p>SSIM uses Gaussian sigma 1.5 and 11 pixel window with population covariance. PSNR uses full RGB MSE and data range 1. LPIPS uses pretrained AlexNet version 0.1 with input range -1 to 1. All paired inputs use EXIF transpose, RGB conversion and full-frame Lanczos resizing to 512 by 512, without alignment or garment-only masking.</p>'
body+='<p>FID/KID use torch-fidelity Inception v3 pool3 2048-dimensional features. KID uses 100 subsets of size min(10, generated count), RNG seed 20261208. Small-sample FID is unstable and biased. KID subset SD is not a confidence interval. An unbiased KID estimate can be negative.</p>'
body+='<p>Here subset size equals all 9 samples, so subsets vary only in order. The near-zero subset SD does not measure uncertainty. Do not interpret negative KID as perfect generation or as evidence that these small collections match the real-customer population.</p>'
body+='<p>Selection was fixed before output scoring. Visual preflight corrected one category mismatch before that case was generated. This did not use generated quality to choose cases. The trench coat is evaluated as long upper clothing. Pretrained dataset overlap is unknown.</p>'
body+='<h2>Provenance and reproducibility</h2><p>Dataset revision <code>'+esc(manifest['revision'])+'</code>. Dataset <a href="https://huggingface.co/datasets/curvton2/curvton2">CURVTON-205K</a>. Synthetic references are academic non-commercial assets under the dataset and upstream license notices.</p>'
body+='<p>Source fingerprint <code>'+esc(', '.join(m['source_fingerprints']))+'</code>. Per-image source URLs and SHA-256 hashes are in the private evaluation manifest. Generation settings and engine/attempt headers are saved in the results journal.</p>'
body+='<p>Metric versions <code>'+esc(json.dumps(m['versions']))+'</code>. No try-on model source or foundation weights were modified to obtain these scores.</p>'
body+='<p>Files under instance/module1-metrics-2026-12-08 preserve the manifest, targets, original outputs, normalized scoring images, raw per-case metrics, package versions and results. Metric definitions <a href="https://github.com/richzhang/PerceptualSimilarity">LPIPS</a> and <a href="https://github.com/toshas/torch-fidelity">torch-fidelity</a>.</p></body></html>'
(dest/'AI-FIT_Module1_Metrics.html').write_text(body,encoding='utf8')
shutil.copy2(BASE/'metrics.json',dest/'AI-FIT_Module1_Metrics.json')
shutil.copy2(BASE/'pair_metrics.csv',dest/'AI-FIT_Module1_Per_Image_Metrics.csv')
print(summary)
