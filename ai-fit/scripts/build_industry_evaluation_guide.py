from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re,json
root=Path(__file__).resolve().parents[1];out=root/'output/industry-evaluation-2026-12-08';out.mkdir(parents=True,exist_ok=True)
d=Document();s=d.sections[0]
s.page_width=Inches(8.27);s.page_height=Inches(11.69)
s.top_margin=s.bottom_margin=Inches(.65);s.left_margin=s.right_margin=Inches(.72)
normal=d.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10.5)
normal.paragraph_format.space_after=Pt(5);normal.paragraph_format.line_spacing=1.02
for name,size in [('Title',25),('Heading 1',19),('Heading 2',12)]:
 st=d.styles[name];st.font.name='Calibri';st.font.size=Pt(size)
 st.font.color.rgb=RGBColor.from_string('000000' if name=='Title' else '70402B')
 st.paragraph_format.space_after=Pt(7);st.paragraph_format.space_before=Pt(7)
header=s.header.paragraphs[0];header.text='AI FIT   |   Industry expert evaluation   |   8 December 2026'
header.runs[0].font.size=Pt(8)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.add_run('Team rehearsal guide   |   ')
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
def page(title,first=False):
 paragraph=d.add_paragraph(title,'Title' if first else 'Heading 1')
 if not first:paragraph.paragraph_format.page_break_before=True
def p(t):d.add_paragraph(t)
def h(t):d.add_paragraph(t,'Heading 2')
def b(t):d.add_paragraph(t,'List Bullet')
def table(headers,rows):
 t=d.add_table(rows=1,cols=len(headers));t.style='Light Shading Accent 1'
 for c,v in zip(t.rows[0].cells,headers):c.text=v
 for row in rows:
  for c,v in zip(t.add_row().cells,row):c.text=v
 for row in t.rows:
  row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for c in row.cells:
   for para in c.paragraphs:
    para.paragraph_format.space_after=Pt(4)
    for r in para.runs:r.font.size=Pt(9.5)
 for c in t.rows[0].cells:
  for r in c.paragraphs[0].runs:r.bold=True

page('AI FIT Industry Evaluation Preparation',True)
p('Rubric aligned speaking answers and practical rehearsal guide for the COMSATS BDA FYP II industry panel on 8 December 2026. Prepared from the supplied rubric, current source code and project evidence. English answers are supported with Roman Urdu explanations.')
h('Read this first')
p('AI-FIT is a working retailer prototype combining virtual try-on, chart-based size advice and interaction analytics. Demonstrate the integrated workflow with reviewed examples. Garment fidelity, consistent speed and independent physical-fitting validation remain unfinished.')
p('Use the first seven pages for the presentation and rehearsal. The detailed question bank follows, covering the full system. Learn the answers in your own words and show evidence when asked.')
h('The facts every member must know')
b('Vercel hosts the frontend and public catalog. Private account services and GPU generation still depend on the laptop API and ngrok connection.')
b('We integrated pretrained DeCo and FASHN. No foundation-model training or Pakistani-clothing fine-tuning by the team has been established.')
b('SQLite is the active default database. Firebase and Firestore support are optional integration paths.')
b('The size module currently uses chart-based advice. Production RF/KNN fitting accuracy and calibrated confidence are unavailable.')
b('Latest software evidence includes 93 application, 172 GPU-service and 25 helper checks. These 290 checks are not 290 real image generations.')
b('The current five-photo audit stopped at 40 of 170 combinations. There were 34 returned images and 6 rejections. Image-return rate is different from visual accuracy.')
b('Latest targeted generation times were about 53 seconds for denim, 88 for green shirt with retry and 140 for puffer with alternate-model retry. No fixed 20 to 40 second promise is supported.')
b('The earlier 80 percent completion estimate was subjective engineering judgement. It is not a measured accuracy, rubric score or commercial-readiness result.')
h('The way to answer')
p('State the current fact, explain why, give the evidence and acknowledge the limit. If something is unmeasured, say what test would answer it. Never invent a number to sound confident.')

page('The nine rubric criteria')
p('The supplied rubric totals 50 marks. It states that industrial panel evaluation carries 50 percent of the final FYP II grade. No score is guaranteed by preparation.')
table(['Criterion','Marks','Evidence and action'],[
['Problem Definition and Business Relevance','5','Identify the shopper/retailer task, realistic scope, need evidence and justified angle.'],
['Solution Design and Methodology','7','Explain data sources, pipeline, models and the link from problem to approach.'],
['Implementation and Integration','8','Show the complete data to model to interface workflow and connected modules.'],
['Live Demonstration Functionality and Interface','8','Run realistic data, clear interface and a working local alternative if internet fails.'],
['Testing Validation and Reliability','5','Explain validation method, actual metrics, limitations and bad-input handling.'],
['Business Impact and Industry Readiness','5','Argue value, deployment, capacity, security and a realistic adoption path.'],
['Presentation and Communication','6','Logical business story, useful visuals, time management and all members involved.'],
['Question and Answer Team Understanding','4','Accurate system-wide answers and clear actual contributions.'],
['Professionalism Ethics and Data Responsibility','2','Preparation, respect, lawful data, privacy, bias and third-party attribution.']])
h('What excellent performance requires')
p('The rubric emphasizes precise needs, clear methodology, integrated realistic use and honest answers. Implementation and demo carry 16 marks. With methodology and presentation, these total 29 marks, so give end-to-end explanation and rehearsal substantial attention.')
h('Use the right evidence')
p('Code supports an implementation claim. A real source, reference and result supports a scoped appearance example. Independent fitting data is needed for fitting accuracy. A screenshot and many unit tests do not establish universal image quality.')
p('Add correct registration numbers to the cover slide. The rubric does not set a presentation duration. The 10 minute plan in this guide is a rehearsal assumption. The earlier email reported 17:30 on 8 December. Confirm venue and arrival instructions with the department.')

page('Opening pitch and business relevance')
h('A ready one minute opening')
p('Good evening. We are presenting AI-FIT, a retailer-oriented virtual fitting prototype. A shopper often wants to know how a garment may look and which listed size to consider. Retailers also need a clearer view of product interest. Our website combines photo-based virtual try-on, category-specific size-chart advice and store analytics. Customers can enter through a store QR code in a normal browser. Retailers manage products and access through their account. We use pretrained try-on models and focus our contribution on the integrated application, preservation checks, privacy and validation. We will demonstrate the workflow and explain the current quality and deployment limits.')
h('Problem and target users')
p('The shopper task is choosing a garment and a plausible chart size. The retailer task is maintaining products and understanding interactions. Initial scope is a controlled independent-retailer pilot. Payment settlement, complete commerce checkout, exact measurements from an arbitrary photo and physically accurate cloth simulation are outside the demonstrated scope.')
p('Roman Urdu cue. Customer ko apni photo par kapra dekhna hai, chart ke hisab se size samajhna hai aur retailer ko product interest samajhna hai. Phir batayein hamare teen modules is need ko kaise address karte hain.')
h('Market gap and evidence')
p('Our hypothesis is that browser entry and a combined preview, sizing and insights workflow reduce shopping uncertainty and adoption friction. The retailer is the proposed paying customer and shoppers are users. We have not supplied representative market research, validated willingness to pay or measured sales/return uplift. Do not invent interviews or market-size figures.')
h('Proposed business model')
p('A B2B subscription with a usage allowance and optional kiosk onboarding is a proposal to test. Costing must cover GPU time, API/database hosting, storage, transfer, support and model rights. Pilot pricing is not yet established.')
h('A measurable pilot')
p('Start with one or two consented retailers, record a baseline and a comparable pilot period, then track eligible visits, purchases, returns, support burden and accepted previews. Define conversion as purchases divided by eligible visits and return rate as returned orders divided by orders. Account for stock changes and promotions.')
p('Hypothetical example only. Ten purchases from 100 visits versus twelve from 100 changes conversion from 10 percent to 12 percent, a 2 percentage point increase. These are not AI-FIT results. Causal impact needs an appropriate comparison design.')
p('ROI should use attributable net benefit and all costs over a stated period. We cannot claim a profitable commercial service from a free hosting tier alone.')

page('Presentation timing and team handovers')
p('Draft a 10 minute presentation with separate Q and A. Confirm the actual allotted time. Use eight clear slides and one real source, garment and result comparison.')
table(['Time','Speaker','What to say or show'],[
['0 to 1 minute','Usman','Problem, users and the opening pitch.'],
['1 to 2 minutes','Abdurrehman','Three modules, architecture and approach.'],
['2 to 3 minutes','Usman','Begin a reviewed live generation and explain inputs/consent.'],
['3 to 4.5 minutes','Ayesha','While GPU works, show size charts, relevant fields and honest confidence.'],
['4.5 to 6 minutes','Aleesha','Show analytics, event definitions and retailer value.'],
['6 to 7.5 minutes','Abdurrehman','Return to result, private history, reuse and account roles.'],
['7.5 to 8.5 minutes','Usman','Show actual test evidence, one failure and current timing.'],
['8.5 to 9.5 minutes','Aleesha','Explain pilot model, deployment limits and next steps.'],
['9.5 to 10 minutes','Ayesha','Close with what works, evidence and remaining work.']])
h('Suggested slide sequence')
p('Problem and users. Proposed workflow. Architecture and data. Models and methodology. Live demo. Testing and limitations. Business value and adoption. Contributions and next steps.')
h('Handovers')
p('Usman to Abdurrehman. Here is how those user needs connect to the application design. Abdurrehman to Ayesha. While the GPU prepares the preview, Ayesha will explain the independent size-advice module. Ayesha to Aleesha. These interactions also create retailer-level insights. Aleesha to Abdurrehman. We can now return to the result and its access controls.')
h('A ready closing')
p('AI-FIT demonstrates an integrated retailer workflow with real local inference, chart-based sizing and analytics. The next step is a controlled pilot with a fixed visual benchmark and confirmed fitting labels. We have identified design-fidelity and latency limits and will measure improvement against them.')
p('Use a business explanation first and technical details when they answer a question. Keep one member on the mouse, avoid reading dense slides and leave time for the panel.')

page('Live demonstration and fallback')
h('Preparation')
b('Connect laptop power and start D:/ai-fit/START-AI-FIT-LIVE.bat early. Wait for ready. Open both the production URL and http://127.0.0.1:5050. Stop the 170-case background audit and unnecessary downloads.')
b('Prepare consented input photos, exact product names, a reviewed recorded comparison and the phone for QR. Check the current catalog and selected chart. Rehearse one pair on the latest runtime before the panel.')
h('The demonstration')
b('Show public collection, search, audience and category filters. Explain that clothing preference is user-selected and catalog audience is metadata. We do not establish reliable visual gender detection.')
b('Sign in as a customer. Upload the reviewed photo with permission and select its garment. Press Generate once. Explain estimated progress without promising an arbitrary countdown.')
b('While processing, demonstrate size advice and discuss analytics. Return to the saved result, compare the reference and show private history. Demonstrate reuse if time allows.')
b('Switch to the retailer view to show inventory and in-store access controls. Scan the public QR on mobile data if ready. Sign out for shared-device handover.')
h('Reviewed inputs and their limits')
p('The earlier male-bottom.jpeg in instance/evaluation-dec07/demo-inputs pairs with Test Male 01 - Dress Pants. female-full.png pairs with Test Female 22 - Habesha Kemis. These recorded cases demonstrated the app workflow with documented detail differences. Both have not been rerun on every later fingerprint, so rehearse the chosen pair on the current version.')
h('If something fails')
p('If internet fails, use the running local application. Cached model weights can support local generation when the laptop worker is ready. Vercel catalog browsing alone cannot provide offline GPU inference.')
p('If GPU is unavailable or a render is delayed, state the current issue and show recorded evidence as an earlier result. Continue sizing and analytics while diagnosing the correct layer. Never present a saved image as a fresh live result.')
p('If asked to use an unseen photo, explain consent and input requirements, run it if feasible and describe acceptance, rejection or visible defects honestly. The third supplied testing photo lacks visible feet and cannot establish complete lower-body fidelity.')

page('Latest evidence and difficult numbers')
table(['Evidence','Defensible statement'],[
['Latest five-photo audit','40 of 170 combinations recorded. 34 images returned, 6 rejected. Five rejections were missing-leg/ankle input guards.'],
['Coverage','40 divided by 170 is 23.5 percent. Another 130 combinations remain untested in this audit.'],
['Return rate','34 divided by 40 is 85 percent request image-return rate. Some images contain visible defects. It is not visual accuracy.'],
['Latest targeted retests','Denim 52.64 seconds, green 88.28 seconds with retry, puffer 139.66 seconds with alternate-model retry.'],
['Software suites','93 application, 172 GPU-service and 25 helper tests passed in their recorded suites. They are not model training samples or image generations.'],
['Six selected app cases','Two tops, two bottoms and two full outfits generated and entered private history on 7 December. This is selected workflow evidence.'],
['Phone and kiosk','The team reported the complete phone and shared-kiosk flow passed on 6 December. This is user-reported physical evidence.']])
h('Accuracy answer')
p('We do not yet have an independently labelled visual benchmark or confirmed fitting cohort from which to report defensible visual or physical-fit accuracy. We report technical completion, rejection reasons and observed fidelity separately. Confidence, precision, recall, F1 and a confusion matrix need defined ground truth.')
h('What is still incomplete')
p('Garment opening, hood, sleeve and fine-detail preservation can vary. Consistent 30 to 40 second latency is not achieved. Broader male/female full-outfit validation and independent fitting labels remain. Production needs durable jobs, independent always-on API/storage, load/security testing and commercial rights review.')
h('Version scope')
p('The initial 40 audit cases use a fingerprint older than the last sleeve guard. Later targeted retests are scoped checks on the updated runtime. Historical results must not silently become a new-version benchmark.')
h('How to defend a limitation')
p('Show the observed source, reference and output, explain the attempted correction and name what still needs measurement. The rubric explicitly rewards accurate, direct and honest answers about limits.')

page('Roles ethics and final rehearsal')
table(['Member','Lead area','What to know'],[
['Usman','Clothing try-on with DeCo/FASHN','The generation workflow, one quality failure, actual timing and the demo.'],
['Abdurrehman','Clothing try-on with DeCo/FASHN','Routing, API/GPU integration, deployment and access.'],
['Ayesha','Size recommendation','Chart source, relevant measurements, confidence limits and research model settings.'],
['Aleesha','Analytics','Event meanings, store isolation, interest versus sales and the pilot value.']])
p('All four contributed to the website. These are reported work areas, not invented percentages. Each member should identify an actual file, implemented decision, failure and test from their contribution. Everyone should explain the complete architecture.')
h('Material license point')
p('DeCo upstream currently lists CC BY NC SA 4.0 for code and CC BY NC 4.0 for weights, with non-commercial restrictions linked to training data. The academic prototype does not establish permission for paid deployment. Obtain suitable rights or validate an appropriately licensed alternative before commercializing this exact stack.')
p('FASHN upstream lists Apache 2.0 for its project with third-party components. Review the exact release, weights and dependencies. Open source availability alone is not a complete commercial rights audit. Primary links appear at the end of this guide.')
h('Privacy and professionalism')
p('Use permitted demonstration photos. Keep passwords, GPU keys, ngrok tokens and private accounts off the projected screen. Explain owner access, retention and the Vercel/ngrok transport path honestly. Credit pretrained models, chart facts, assets, upstream code and development assistance accurately.')
h('Rehearsal checklist')
b('Run the complete presentation once with a timer. Ask each member five technical and business questions from the bank that follows. Practise an internet failure and a rejected input.')
b('Prepare charger, phone/hotspot, display adapter and local evidence. Confirm venue and reported 17:30 schedule. Add actual registration numbers.')
b('Avoid untested dependency upgrades or model changes immediately before the panel. Keep the catalog, charts and slides consistent.')
p('When unsure, say we have not measured that yet, describe current behavior and propose the test. Do not replace missing evidence with an invented number.')

# Update the existing comprehensive question bank to the verified snapshot.
text=(root/'AI-FIT_Viva_Preparation_2026-12-06.txt').read_text(encoding='utf8')
text=text[text.index('SCREENSHOT KE SAWALON'):text.index('Current application behavior:')]
text=text.replace('physical tablet validation is not confirmed','the team later confirmed phone and shared-kiosk end-to-end testing on 6 December; independent physical cross-account privacy attestation was not supplied')
text=text.replace('A physical tablet and real kiosk rehearsal remain separate checks.','The team later reported the physical phone and shared-kiosk workflow passed. Rehearse the current snapshot again before presenting.')
text=text.replace('Team visual sign-off, physical kiosk rehearsal, independent fit data','Team visual sign-off, current-snapshot kiosk rehearsal, independent fit data')
text=text.replace('The user confirmed the ABDUR REHMAN store opened','The user confirmed the earlier ABDUR REHMAN store, now Rang House, opened')
text=text.replace('The current QR task adds','The earlier QR task added')
text=text.replace('The Perfect fit tag is explicitly chart-estimated, not a guarantee.','The current prominent label is Close chart match. It remains chart-estimated and is not a guarantee.')
text=text.replace('Latest QR work records','Earlier QR work recorded')
text=text.replace('Asaan samajh: restaurant mein khana cook hona aur customer ko plate milna alag steps hain. ','Asaan samajh. ')
# Replace whole answers that became materially stale.
replacements={
4:('192 yani 137 plus 55 aur current tests ka matlab',
'These are software check counts. The historical 192 meant 137 GPU-service checks plus 55 application, analytics and sizing checks. The latest recorded suites passed 93 application, 172 GPU-service and 25 helper checks. None of these totals is a count of training images or live diffusion renders. Software suites and their versions must be identified separately from visual evaluation.'),
25:('20 se 30 seconds guarantee kar sakte hain',
'No fixed latency promise is supported across all cases. The latest selected retests took 52.64 seconds for denim, 88.28 for green shirt after retry and 139.66 for puffer after alternate-model retry. Earlier faster observations belong to other cases or versions. Background audits, switching, CPU parsing, verification and retries contribute. The large audit was stopped at 40 cases to release the GPU. A guard can improve a failure while making that request slower.'),
43:('Ab tak kya actual test hua aur kya nahi',
'The latest five-photo male/unisex audit recorded 40 of 170 combinations, with 34 image returns and 6 rejections, five due to missing required lower-body landmarks. The initial 40 use an older fingerprint than the final sleeve check. Three later targeted retests exercised the current guard. Six selected real app cases on 7 December covered two uppers, two lowers and two overall outfits with private history. Historical Day 3 recorded one source per full-outfit item, not every person/product combination. The team reported phone and shared-kiosk end-to-end testing passed on 6 December. These checks do not establish universal image quality.'),
}
for num,(title,answer) in replacements.items():
 pattern=rf'(?ms)^{num}\. .*?(?=^\d+\. |^[A-Z][A-Z ]{{8,}}$|\Z)'
 text=re.sub(pattern,str(num)+'. '+title+'\n'+answer+'\n\n',text,count=1)
# Present all technical questions in readable sections without copying stale heading language.
heading_map={'SCREENSHOT KE SAWALON KE SEEDHE JAWAB':'Workflow capacity and feasibility',
'PROJECT KO EK MINUTE MEIN EXPLAIN KAREIN':'Project purpose users and contribution',
'ARCHITECTURE AUR SOURCE CODE KA MAP':'Architecture and implementation',
'MODELS AUR GAN STYLEGAN KA IMPORTANT JAWAB':'Models and the GAN StyleGAN answer',
'POSE SLEEVES NECK AUR QUALITY CHECKS':'Pose sleeves neck and preservation',
'SPEED GPU MEMORY AUR MULTIPLE USERS':'Speed hardware memory and capacity',
'DATABASE FIREBASE PRIVACY AUR SECURITY':'Database privacy and access',
'DEPLOYMENT QR KIOSK AUR AVAILABILITY':'Deployment QR kiosk and uptime'}
for line in text.splitlines():
 line=line.strip()
 if not line:continue
 if line.isupper() and re.search('[A-Z]',line) and len(line)>8:
  page(heading_map.get(line,line.title()))
 elif re.match(r'^\d+\. ',line):
  if line.startswith('35. '):page('Size model research and confidence')
  para=d.add_paragraph(line,'Heading 2')
 else:
  # Remove explanation label colons while retaining URLs, field names and ratios.
  line=re.sub(r'^(Bolne wala jawab|Asaan samajh|Roman Urdu|Current code|Evidence|Theoretical|Operational|Numerical|Illustration|Example):\s*',r'\1. ',line)
  p(line)

page('Evidence sources and study order')
h('Primary rubric')
p('C:/Users/DELL/Downloads/FYP-II-Industry Expert Evaluation Rubric.docx. This guide maps all nine criteria and the 50 mark total. The rubric governs evaluation expectations, while project facts come from source and evidence.')
h('Current implementation and evidence')
p('Project root is D:/ai-fit/ai-fit. Read app.py, storage.py, sizing.py, analytics.py and sharing.py for application behavior. Read gpu_service/local_windows.py, clothing_mask.py, sleeve_surface.py and the two backend adapters for inference.')
p('reports/CURRENT_PROJECT_STATUS_2026-12-07.json records the measured scope and limitations. instance/five-photo-audit/review/index.html contains private comparisons. instance/five-photo-audit/run/results.jsonl has the initial 40 cases. The recovery folder contains later targeted retests.')
p('datasets/pakistan_charts/ALL_CATEGORY_REFERENCES.md describes the Pakistani EshalPreet womenswear reference and international LC Waikiki men/women body-chart references. These are not confirmed physical-fitting labels. The selected live retailer chart must be checked for applicability.')
p('instance/demo-final-2026-12-06/physical-device-confirmation.json records the team-reported phone and kiosk pass. reports/REAL_GPU_CANCEL_RECOVERY.json records a scoped cancellation and recovery test. Historical counts may differ from the current catalog.')
h('Verified external sources')
p('DeCo official implementation and license details, checked 7 December 2026. https://github.com/Levinna/DeCo-VTON')
p('FASHN official model description and license/component details, checked 7 December 2026. https://github.com/fashn-AI/fashn-vton-1.5')
p('NVIDIA StyleGAN2 ADA official implementation, checked 7 December 2026. https://github.com/NVlabs/stylegan2-ada-pytorch')
h('Where to open the project')
p('Production URL is https://ai-fit-2-mod.vercel.app. Local URL is http://127.0.0.1:5050. Source repo is https://github.com/abdurrehman-007/AI-FIT-2-MOD. Saved public source commit is cafbbc6. Latest refresh was dpl_9zVfQhq4fkzneJo7ftYtjjiZ61sY. The most recent publish check showed 54 products, while older reports recorded 58. Read the live count before quoting it.')
h('Study in this order')
p('First learn the one-minute pitch and current facts. Next rehearse the live flow and team handovers. Then study your lead module and the entire architecture. Finally challenge each other using GAN/StyleGAN, accuracy, charts, licensing, scaling, business value and failure questions. This guide supports preparation and does not certify uptime, physical fitting or commercial rights.')
d.core_properties.title='AI FIT Industry Evaluation Preparation'
d.core_properties.author='AI-FIT project team'
path=out/'AI-FIT_Industry_Evaluation_Preparation.docx';d.save(path)
print(path)
print('Questions',len(re.findall(r'^\d+\. ',text,re.M)))


