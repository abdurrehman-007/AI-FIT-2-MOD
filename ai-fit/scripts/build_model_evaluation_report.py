"""Build an honest, offline HTML/JSON snapshot from the reviewed evaluation evidence.

No training, inference, external calls or changes to application records.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import collections
import hashlib
import html
import json
import statistics

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'output/evaluation-2026-12-08/Evaluation_Evidence.json'
AUDIT = ROOT / 'instance/evaluation-2026-12-02'
DEST = ROOT.parent


def build():
    evidence = json.loads(SOURCE.read_text(encoding='utf-8'))
    attempts = [json.loads(line) for line in (AUDIT / 'results.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    reviews = evidence['visual']['records']
    counts = collections.Counter(row['status'] for row in attempts)
    assert len(attempts) == evidence['sample']['attempts_recorded'] == 24
    assert dict(counts) == evidence['sample']['counts']
    generated = counts['technical_pass_needs_visual_review']
    assert len(reviews) == generated == 20
    assert len({row['case'] for row in reviews}) == generated
    assert {r['case'] for r in reviews} == {r['case'] for r in attempts if r['status'] == 'technical_pass_needs_visual_review'}
    visual = collections.Counter(row['verdict'] for row in reviews)
    assert dict(visual) == evidence['visual']['counts']
    durations = [r['seconds'] for r in attempts if r['status'] == 'technical_pass_needs_visual_review']
    rate = lambda n, d: round(100 * n / d, 2) if d else None
    missing = dict.fromkeys(['accuracy', 'balanced_accuracy', 'precision_macro', 'precision_weighted',
                            'recall_macro', 'recall_weighted', 'f1_macro', 'f1_weighted',
                            'confusion_matrix', 'log_loss', 'brier_score', 'calibration_ece'])
    metrics = {
        'report_created_at': datetime.now(ZoneInfo('Asia/Karachi')).isoformat(),
        'evidence_date': evidence['date'],
        'status': 'Historical bounded upper-garment evaluation snapshot; not a fresh inference run or population accuracy claim',
        'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'runtime_fingerprint': evidence['sample']['source_fingerprint'],
        'classification_metrics': {
            'sizing': {'method': 'chart-based active implementation; RF/KNN evaluation code exists',
                       'status': 'not evaluated on an independently fitting-labelled held-out cohort',
                       'classes': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
                       'matrix_orientation': 'rows=true independently confirmed size; columns=predicted size',
                       'metrics': missing},
            'tryon': {'method': 'FASHN / DeCo image generation',
                      'status': 'classification metrics not established; no independently labelled quality classifier predictions',
                      'metrics': missing},
        },
        'image_quality_metrics': {'SSIM': None, 'PSNR': None, 'LPIPS': None, 'FID': None, 'KID': None,
                                 'reason': 'No suitable evaluated paired target set/distribution protocol in this snapshot; original person photo is not a ground-truth target wearing the reference garment.'},
        'operational_sample': {
            'category': 'upper', 'attempts': len(attempts), 'generated': generated,
            'generation_completion_rate_percent': rate(generated, len(attempts)),
            'input_rejections': counts['input_rejected'],
            'generation_rejections': counts['generation_rejected'],
            'median_generated_request_seconds': round(statistics.median(durations), 2),
            'min_generated_request_seconds': min(durations), 'max_generated_request_seconds': max(durations),
            'timing_scope': 'client request duration; may include switching/refinement/waiting; selected successful outputs only, not an SLA',
        },
        'qualitative_visual_review': {
            'reviewer': evidence['visual']['reviewer'], 'scope': evidence['visual']['scope'],
            'reviewed_outputs': generated, 'preview_with_caveats': visual['preview_with_caveats'],
            'visual_issue': visual['visual_issue'],
            'preview_with_caveats_share_percent': rate(visual['preview_with_caveats'], generated),
            'visual_issue_share_percent': rate(visual['visual_issue'], generated),
            'strict_exact_garment_acceptance_rate': None,
            'note': '30% preview-with-caveats share is not model accuracy. No independent strict pass/fail labels or confusion matrix were collected.',
            'records': reviews,
        },
        'software_checks': evidence['software'],
        'coverage': {'upper_recorded_pairs': len(attempts), 'upper_inventory_matrix_pairs': 2475,
                     'upper_pair_attempt_coverage_percent': rate(len(attempts), 2475),
                     'bottom': 'not established by this upper-only snapshot',
                     'full_outfit': 'not established by this upper-only snapshot'},
        'source_files': [str(SOURCE), str(AUDIT / 'results.jsonl'), str(AUDIT / 'visual-review.json'),
                         str(ROOT / 'reports/MODULE2_EVALUATION.md'), str(ROOT / 'train_size.py')],
    }
    esc = lambda value: html.escape(str(value))
    def table(headers, rows):
        return '<div class="scroll"><table><thead><tr>' + ''.join('<th>'+esc(v)+'</th>' for v in headers) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
    metric_table = table(['Metric', 'Current value', 'What is required'], [
        ('Accuracy / balanced accuracy', 'Not evaluated', 'Independent true size labels and predictions on a held-out test cohort'),
        ('Precision, recall, F1 (per-class / macro / weighted)', 'Not evaluated', 'Same aligned true/predicted labels; class support and averaging stated'),
        ('Confusion matrix', 'Unavailable', 'True size vs predicted size counts; not a generated-image count table'),
        ('Log loss / Brier / calibration ECE', 'Not evaluated', 'Valid class probabilities and independently confirmed held-out labels'),
        ('SSIM / PSNR / LPIPS', 'Not evaluated', 'Suitable aligned ground-truth person wearing the target garment'),
        ('FID / KID', 'Not evaluated', 'Defined real/generated cohorts, adequate sample size and reproducible feature protocol'),
    ])
    matrix = table(['True / predicted', 'XS', 'S', 'M', 'L', 'XL', 'XXL'],
                   [(size, *(['N/E']*6)) for size in ['XS', 'S', 'M', 'L', 'XL', 'XXL']])
    outcome_table = table(['Observation', 'Count / denominator', 'Value', 'Interpretation'], [
        ('Generation completed', '20 / 24 attempts', '83.33%', 'Operational completion, not visual accuracy'),
        ('Input rejected', '1 / 24 attempts', '4.17%', 'Multiple-person input; rejection can be correct behavior'),
        ('Generation rejected', '3 / 24 attempts', '12.50%', 'No accepted generated output for those requests'),
        ('Preview with caveats', '6 / 20 reviewed outputs', '30.00%', 'Assistant qualitative assessment; approximate details remain'),
        ('Visual issue', '14 / 20 reviewed outputs', '70.00%', 'Assistant qualitative assessment; not independent accuracy'),
        ('Median generated request time', '20 completed requests', f"{statistics.median(durations):.2f} seconds", 'Historical sample; not a universal latency promise'),
        ('Upper pair attempts covered', '24 / 2475 inventory pairs', '0.97%', 'Includes an ineligible input; not full-matrix validation'),
    ])
    software_table = table(['Verification', 'Recorded result', 'Boundary'], [
        ('GPU regression', '137 passed', 'Software checks, not generated-image accuracy'),
        ('App / sizing / analytics', '55 passed', 'Software behavior, not physical fitting validation'),
        ('Audit integrity', '9 passed', 'Persistence/integrity checks'),
        ('JavaScript / mock browser flow', 'Passed', 'Mock inference does not validate image quality'),
        ('Real GPU browser flow', '2 completed', 'DeCo 30.01 s; FASHN 44.00 s; selected cases only'),
    ])
    details = table(['Audit row', 'Case ID', 'Review', 'Observation'],
                    [(r['row'], r['case'], r['verdict'].replace('_',' '), r['observation']) for r in reviews])
    body = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI-FIT | Model Evaluation</title><style>
body{{font:16px/1.6 system-ui,sans-serif;color:#162b2b;background:#f2f6f5;margin:0}}main{{max-width:1120px;margin:auto;padding:36px 22px}}header{{background:#103f39;color:white;padding:32px;border-radius:18px}}h1{{font-size:34px;margin:0}}h2{{margin-top:0;font-size:24px}}section{{background:white;padding:26px;border:1px solid #d5e1df;border-radius:14px;margin:20px 0}}.tag{{color:#c7e5de}}.notice{{border-left:5px solid #b36a14;background:#fff6e8;padding:16px;margin-top:20px}}.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{border:1px solid #d5e1df;padding:10px;text-align:left;vertical-align:top}}th{{background:#e9f1ef}}code{{overflow-wrap:anywhere}}small{{color:#506966}}button{{padding:10px 16px;border:0;border-radius:8px;cursor:pointer}}@media print{{body{{background:white}}main{{max-width:none;padding:0}}section{{break-inside:auto}}tr{{break-inside:avoid}}button{{display:none}}header{{color:#103f39;background:white}}}}
</style></head><body><main><header><div class="tag">EVIDENCE-BASED EVALUATION • 3 DECEMBER 2026</div><h1>AI-FIT Model Evaluation</h1><p>FASHN / DeCo virtual try-on · chart-based sizing · software verification</p><button onclick="window.print()">Print / Save as PDF</button></header>
<div class="notice"><strong>No validated overall model accuracy is available.</strong> This report separates image-generation completion, qualitative review and software checks. Missing metrics are N/E (not evaluated), never invented percentages or zero scores. This is the existing evidence snapshot, not a new test run.</div>
<section><h2>1. Accuracy, precision, recall and F1</h2><p>Current sizing uses retailer charts. RF/KNN training and evaluation code exists, but a production-enabled independently validated fitting model and held-out fitting cohort were not established. FASHN/DeCo generate images; they do not produce XS–XXL classification predictions or an independently validated good/bad classifier.</p>{metric_table}<p><strong>Definitions for future valid classification evaluation:</strong> accuracy = correct predictions / test examples; precision = TP / (TP + FP); recall = TP / (TP + FN); F1 = 2 × precision × recall / (precision + recall). For multiple sizes report per-class support and macro/weighted averages. Undefined denominators need an explicit reporting convention. Formula availability does not establish measured performance.</p></section>
<section><h2>2. Size confusion matrix — not evaluated</h2><p>Rows would be independently confirmed true sizes; columns would be predicted sizes. All entries are N/E because no eligible paired labels/predictions were supplied. <strong>This is a schema placeholder, not a measured matrix.</strong></p>{matrix}<p>A binary image-quality confusion matrix also cannot be derived from 6 qualitative previews and 14 issue labels alone: independently defined ground truth and corresponding system predictions are both required.</p></section>
<section><h2>3. What was actually observed</h2><p>Bounded upper-garment sample: 24 attempts, 20 generated outputs. All 20 outputs received a single assistant visual review, not an independent human study. Bottom/full-outfit quality is not established by this upper-only sample.</p>{outcome_table}<p><strong>Do not present 83.33% or 30% as model accuracy.</strong> Preview-with-caveats is not strict exact-garment acceptance. Different engines/settings/case selection are not controlled benchmarks.</p></section>
<section><h2>4. Software verification</h2>{software_table}<p>The 201 recorded Python checks passed. A test pass rate measures those software assertions; it is not model accuracy, fitting accuracy or proof that every input works.</p></section>
<section><h2>5. Reviewed image cases</h2><p>Source photos are excluded. Case IDs map to the private local audit gallery. Current defects include neckline retention, sleeves, old hems, closure/hood/pocket and garment-detail drift.</p>{details}</section>
<section><h2>6. How to obtain defensible model scores</h2><ol><li><strong>Sizing:</strong> collect consented physical fitting outcomes with true XS–XXL labels, retailer/category/chart scope and provenance. Split train/calibration/test by person and fitting session; keep the test set independent. Compare chart baseline, RF, KNN and any ensemble on the same test cohort.</li><li>Run the existing <code>train_size.py</code> evaluation only on suitable data. It can report confusion matrix, accuracy, balanced accuracy, per-class precision/recall/F1/support, calibration and probability scores. A test of the metric calculation itself is not an evaluated fitting model.</li><li><strong>Try-on:</strong> define a visual rubric and representative fixed category test set. Use independent reviewers, record each defect and disagreement. Establish suitable paired targets before paired image metrics; retain realistic failure/rejection counts.</li><li>Report category-level sample sizes, exclusions, uncertainty, engine/settings, runtime fingerprint and timings. Do not import a paper's published score as the local application's accuracy.</li></ol></section>
<section><h2>7. Evidence and reproducibility</h2><p>Evidence date: {esc(evidence['date'])}. Runtime fingerprint:</p><code>{esc(metrics['runtime_fingerprint'])}</code><p>Source evidence SHA-256:</p><code>{esc(metrics['source_sha256'])}</code><p>This report contains no credentials or photo bytes. It does not modify the database, models or website. Regenerate after updating the reviewed evidence:</p><code>cd D:\\ai-fit\\ai-fit<br>.\\.gpu-runtime\\Scripts\\python.exe scripts\\build_model_evaluation_report.py</code><p>Local sources:</p><ul>{''.join('<li><code>'+esc(p)+'</code></li>' for p in metrics['source_files'])}</ul></section>
<small>AI-FIT evaluation snapshot • Missing measures are unavailable, not zero. Open in a browser; use Print / Save as PDF for a portable copy.</small></main></body></html>'''
    json_path = DEST / 'AI-FIT_Model_Evaluation.json'
    html_path = DEST / 'AI-FIT_Model_Evaluation.html'
    json_path.write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding='utf-8')
    html_path.write_text(body, encoding='utf-8')
    print(json.dumps({'html': str(html_path), 'json': str(json_path), 'attempts': len(attempts),
                      'reviewed': len(reviews), 'classification_metrics': 'not evaluated'}, indent=2))


if __name__ == '__main__':
    build()
