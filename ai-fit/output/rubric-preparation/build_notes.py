from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = Path(r'D:/ai-fit/AI-FIT_CLO_Wise_Evaluation_Notes.docx')
pages = [
dict(title='Problem Definition and Business Relevance', clo='CLO 2', marks=5, lead='Usman',
need='Precise aur worthwhile problem, identified users, realistic scope, evidence of need aur justified angle explain karna hai.',
say='AI-FIT browser-based fitting assistant hai. Shopper ko garment apni photo par preview karna aur relevant chart se size samajhna hota hai. Retailer ko products manage karne aur customer interest dekhne ki zaroorat hoti hai. Ham in tasks ko virtual try-on, size guidance aur store analytics ke through aik workflow mein connect karte hain. Initial target independent fashion retailers hain jo website ya QR kiosk ke through service offer kar saken.',
points=[('Business gap','Sirf product photo shopper ko apne upar appearance nahi dikhati. Size labels brands aur categories mein vary karte hain. Interaction data retailer ko investigation ki direction de sakta hai.'),('Project scope','Appearance preview, chart-based advice, inventory, private history, analytics aur QR access. Payment, checkout aur guaranteed physical fitting current scope mein nahi hain.'),('Our contribution','Pretrained try-on models ko application workflow, routing, input checks, sizing aur retailer controls ke saath integrate kiya hai.')],
qas=[('Need ka proof kya hai?','Ham appearance aur sizing uncertainty ko problem hypothesis ke taur par address kar rahe hain. Representative interviews, paid pilot aur measured return reduction ka evidence abhi establish nahi hua.'),('Existing shopping website se farq kya hai?','Customer apni photo se specific garment preview kar sakta hai, chart advice le sakta hai aur retailer usi store ki interactions dekh sakta hai. Novel foundation model invent karne ka claim nahi hai.')],
show='Customer journey ka aik realistic example dein. Product selection se preview aur size advice tak problem ka link dikhayein.',
limit='Market percentages, customer counts ya sales uplift tabhi bolna jab dated source aur measurement available ho.',
source='Rubric area 1. Presentation slides 2 and 13. Project scope and app workflow.'),
dict(title='Solution Design and Methodology',clo='CLO 2',marks=7,lead='Usman and Abdurrehman with Ayesha and Aleesha',
need='Problem se approach ka link, data sources, pipeline, models aur analytics clearly samjhana hai.',
say='Try-on mein permitted person photo aur selected garment input hain. Preparation mein pose checks, person parsing aur garment preparation hoti hai. Rule aur reference-based logic DeCo ya FASHN choose karti hai. Selected output checks aur bounded retry ke baad image save hoti hai. Sizing entered body measurements ko chart targets se compare karti hai. Analytics store events ko aggregate karti hai.',
points=[('Model choice','DeCo aur FASHN task-specific pretrained try-on models hain. Usually initial generation aik engine karti hai. Har request par dono outputs average nahi hote. Retry se latency barh sakti hai.'),('Data and sizing','Photos, garment images, store events aur size charts alag data sources hain. References mein EshalPreet womenswear aur LC Waikiki men/women charts hain. Chart coverage har brand ki universal fit guarantee nahi.'),('Analytics method','Python aur SQLite aggregations se counts, categories aur size interest calculate hote hain. Active production workflow mein verified Power BI ya trained body-type segmentation claim nahi karna.')],
qas=[('StyleGAN kyun nahi?','StyleGAN general image synthesis ke liye hai. Exact person aur supplied garment ke conditional try-on ke liye task-specific adaptation chahiye. Hamne suitable pretrained try-on assets choose kiye. Controlled StyleGAN comparison nahi kiya.'),('Training aur size ML model kya hai?','Team ne foundation weights train ya fine-tune nahi kiye. Current sizing chart-based hai. Research RF ke 200 trees aur KNN experiments ko active validated fitting model kehna durust nahi.')],
show='Photo to preparation to model to checks to private result ka flow samjhayein. Ayesha chart decision ka chhota example dein.',
limit='Routing ko learned best-model classifier, aur chart confidence ko calibrated physical-fit probability na kahein.',
source='Rubric area 2. Slides 3, 4, 6, 8 and appendix 17. sizing.py and GPU pipeline.'),
dict(title='Implementation and Integration',clo='CLO 2',marks=8,lead='Abdurrehman',
need='Planned modules aur data se model se interface tak end-to-end integration demonstrate karna hai.',
say='Hamari application mein browser interface HTML, CSS aur JavaScript use karta hai. Python Flask API workflow handle karti hai aur PyTorch CUDA worker local GPU par inference karta hai. SQLite application metadata store karti hai aur private image files local storage mein hoti hain. Vercel public frontend aur published catalog serve karta hai. Authenticated API traffic ngrok HTTPS se laptop backend tak jata hai.',
points=[('Connected workflow','Upload, preference, garment selection, progress, generation, checks, private save aur recent history aik flow hain. Saved result ko next input banaya ja sakta hai.'),('Access and modules','Customer ke liye try-on aur sizing. Retailer ke liye inventory, insights aur in-store controls bhi. Sirf menu hide karna access security ka substitute nahi, protected API access bhi relevant hai.'),('Current deployment','Local website 5050, public laptop API 5051 aur GPU worker 8001. Vercel par GPU inference nahi hoti. Published inventory backend offline hone par bhi browse ho sakti hai.')],
qas=[('Firebase kyun nahi use kar rahe?','Current active database SQLite hai. Local prototype ke liye simple aur deploy karna asan hai. Firebase migration mein auth, queries, access rules aur data migration validate karni hogi. Isay zero-impact switch nahi keh sakte.'),('Laptop band ho to kya hoga?','Public frontend aur published catalog available reh sakte hain. Login, private history aur generation ko current laptop API chahiye. Offline service message expected hai. Full independence ke liye hosted API, storage aur GPU chahiye.')],
show='Aik request ko UI, API, GPU aur saved history ke through trace karein. Inventory aur customer view ka same store link dikhayein.',
limit='All planned modules integrated hone aur every possible input par production quality milne ko alag rakhein.',
source='Rubric area 3. Slides 3 and 12. app.py, storage.py and live startup scripts.'),
dict(title='Live Demonstration Functionality and Interface',clo='CLO 2 and CLO 5',marks=8,lead='All four members',
need='System khud run ho, realistic use cases work karein, interface client ke liye clear ho aur internet failure par local fallback ready ho.',
say='Ab ham realistic photo aur inventory garment se end-to-end flow dikhayenge. Generation chalne ke dauran sizing aur insights explain karenge, phir result aur private history par wapas aayenge. Customer aur retailer access ka difference bhi dikhayenge. Agar public network fail hua to same prototype ka local browser use karenge.',
points=[('Before the panel','Laptop charged aur charger connected rakhein. START-AI-FIT-LIVE.bat start karke GPU, API aur public connection verify karein. Demo accounts, permitted photos, local model files aur tested garments ready hon.'),('Demo sequence','Customer sign-in, photo preference, upload, garment filter, generation, output aur history. Phir measurements se sizing. Retailer view mein inventory, insights aur QR access switch dikhayein.'),('Failure response','Internet fail ho to 127.0.0.1:5050 kholein. GPU fail ho to issue plainly batayein, other modules live dikhayein aur recorded result ko recorded label ke saath explain karein. Recorded evidence live success ka replacement claim nahi.')],
qas=[('Kya sirf prepared examples work karte hain?','Ham tested inputs se reliable demonstration start karenge. Allowed realistic new input bhi try kiya ja sakta hai, lekin pose, crop aur garment suitability se output vary hota hai.'),('QR ko same Wi-Fi chahiye?','Public deployed store link internet se open hota hai. Mobile-data store opening aur phone/shared-kiosk flow user ne pass confirm kiya. Current API aur GPU ki availability phir bhi required hai.')],
show='Main flow pehle rehearse karein. Sensitive customer data band rakhein. Progress, busy state aur invalid-input feedback calmly explain karein.',
limit='Demo mein fake processing, hidden preselected output ko live generation, ya universal perfect result present na karein.',
source='Rubric area 4. Slides 5, 7, 9, 12 and 15. Phone and kiosk result is user-confirmed.'),
dict(title='Testing Validation and Reliability',clo='CLO 3',marks=5,lead='Usman with Ayesha',
need='Metrics, validation method aur limitations honestly report karein. Bad inputs aur edge cases ka handling explain karein.',
say='Recorded software checks mein 93 application, 172 GPU-service aur 25 helper checks pass hue. Ye 290 software checks hain, 290 real generations nahi. Five-photo male/unisex audit mein 170 planned combinations mein se 40 test hue. 34 images return hui aur 6 rejects hue, jin mein 5 missing-leg ya ankle guards thay. 85 percent return rate visual accuracy nahi hai.',
points=[('Latency and quality','Updated guard ke targeted retests mein denim 52.64 s, green shirt 88.28 s aur puffer 139.66 s thay. Retry included ho sakti hai. Puffer hood-edge issue baqi tha. Initial 40 tests older code fingerprint par thay.'),('Image evaluation','Local paired SSIM/PSNR/LPIPS abhi pending hain. Aligned target photo chahiye jahan same person target garment pehne ho. Old-shirt input se new-shirt output compare karna garment fidelity ka valid benchmark nahi. FID/KID collections ko evaluate karte hain.'),('Sizing evaluation','Accuracy, precision, recall, F1 aur confusion matrix ke liye independent confirmed fitting labels chahiye. Chart se banaye labels par chart rule ko test karna real fitting validation establish nahi karta.')],
qas=[('Aapki accuracy kitni hai?','Abhi independently validated local visual aur physical-fit accuracy available nahi. Ham test coverage, return rate, observed defects aur latency report kar sakte hain.'),('Published scores kya hain?','DeCo authors ke 512 by 384 paired results mein VITON-HD SSIM 0.880, LPIPS 0.047, FID 4.438 aur DressCode 0.914, 0.031, 2.175 hain. Ye external baseline hai. SSIM 0.880 ko 88 percent accuracy nahi kehte.')],
show='Invalid or cropped photo rejection aur one successful output dikhayein. Test report aur selected results ready rakhein.',
limit='130 audit combinations untested thay. Female, bottom aur full-outfit broader validation aur labelled fit study remaining hain.',
source='Rubric area 5. Slides 10 and 11. Status report dated 7 Dec 2026. DeCo paper v2 Tables 1 and 2, arxiv.org/html/2511.18775v2.'),
dict(title='Business Impact and Industry Readiness',clo='CLO 2 and CLO 1',marks=5,lead='Aleesha with Abdurrehman',
need='Client value clearly argue ya quantify karein. Hosting, scale, security, documentation aur realistic adoption path explain karein.',
say='Customer ko personalized appearance preview aur understandable chart advice milti hai. Retailer product aur size interest dekh kar investigate kar sakta hai. Proposed offer retailer subscription with usage allowance aur optional kiosk onboarding hai. Revenue, return reduction aur willingness to pay ko abhi measured outcome nahi keh sakte. Pehla adoption step consented retailer pilot hai.',
points=[('Measure client value','Pilot mein accepted previews, conversion, actual returns aur support time agreed baseline ke against compare hon. Demo charts ya generation count ko causal sales impact na kahein.'),('Capacity and costs','Single GPU par one active render hai. Bounded waiting aur busy responses overload control karte hain. GPU runtime, idle capacity, API, database, images, transfer aur support total cost mein aate hain.'),('Production path','Always-on API/storage aur hosted GPU, durable queue, tenant isolation, monitoring, retention checks aur commercial license clearance chahiye. Multiple workers capacity barha sakte hain, lekin measured load testing zaroori hai.')],
qas=[('Multiple customers GPU overload kar denge?','Catalog aur basic browsing GPU use nahi karte. Generation requests worker limit follow karti hain. Busy/limited waiting handle hoti hai. Unlimited users ke simultaneous renders ka claim nahi.'),('Per image price ya cost kitni hai?','Verified paid cloud bill aur commercial price establish nahi. Cost per accepted preview = same period ki scoped operating cost divided by accepted previews. Purane theoretical AWS estimates ko actual cost nahi kehte.')],
show='Public catalog aur backend availability boundary explain karein. Pilot success criteria client ke saath agree karne ka plan dein.',
limit='DeCo ke non-commercial terms resolve kiye baghair current stack ko commercially cleared paid product na present karein.',
source='Rubric area 6. Slides 12 and 13, appendix 18. Current deployment and upstream model licenses.'),
dict(title='Presentation and Communication',clo='CLO 5 and CLO 1',marks=6,lead='All four members',
need='Logical story problem, approach, result, value ho. Slides concise aur business audience ke liye clear hon. Time manage ho aur sab members involved hon.',
say='AI-FIT retailer aur shopper ki fitting journey ko aik browser workflow mein connect karta hai. Pehle ham user problem explain karenge, phir three-module approach aur working demo. Us ke baad test evidence, current limitations aur retailer value discuss karenge. Detailed technical answers appendix aur Q&A ke liye ready hain.',
points=[('Speaking allocation','Usman problem aur try-on workflow explain karein. Abdurrehman architecture, model integration aur deployment. Ayesha chart-based sizing aur fit limits. Aleesha analytics, proposed business value aur adoption plan.'),('Ten minute rehearsal','Usman 2 minutes, Abdurrehman 2 minutes, Ayesha 2 minutes, Aleesha 2 minutes. Shared demo transitions aur conclusion ke liye 2 minutes reserve. Generation ko other explanations ke saath overlap karein. Ye rehearsal budget hai, official slot duration nahi.'),('Clear delivery','Screen ki har line na parhein. Har slide ka main point explain karein. Model terms pehle simple words mein samjhayein. Screenshots ko recorded kahen. Ek member laptop operate kare taake switching mein time na lage.')],
qas=[('Client ko one sentence mein kya bolenge?','AI-FIT shopper ko apni photo par garment preview aur chart-based size advice deta hai, aur retailer ko usi store ke product-interest insights deta hai.'),('Time kam ho jaye to?','Problem, core workflow, successful result, honest evidence aur business value prioritize karein. Technical appendix Q&A mein rakhein. Panel ke stop signal ka respect karein.')],
show='Presenter View ke notes se rehearsal karein. Handoff bolna practice karein, jaise ab Ayesha sizing decision explain karegi. Sab overall flow samjhein.',
limit='Rubric mein exact presentation duration specified nahi. Panel ka allotted time mile to isi plan ko adjust karein.',
source='Rubric area 7. Final deck has 16 main slides and 3 hidden appendix slides. Team contributions are user-reported.'),
dict(title='Question and Answer Team Understanding',clo='CLO 1 and CLO 5',marks=4,lead='All four members',
need='Who did what aur complete system samajh aaye. Answers direct, accurate aur limits ke bare mein honest hon. Challenge ka professional response dein.',
say='Usman aur Abdurrehman ne clothing try-on aur DeCo/FASHN integration par kaam kiya. Ayesha ne size recommendation aur Aleesha ne analytics cover ki. Website charon ne mil kar integrate ki. Har member overall data flow explain kar sakta hai. Kisi unmeasured claim par ham limitation acknowledge karte hain aur verification ka next step batate hain.',
points=[('Why two models','Different reviewed inputs par output quality differ hui. Rule/reference logic initial engine select karti hai aur bounded fallback possible hai. Controlled universal ranking ya guaranteed best output ka evidence nahi.'),('Why output varies','Pose, occlusion, source clothing, crop aur target garment texture generation ko affect karte hain. Guards aur selected checks risk kam karte hain. Har visual defect reliably detect nahi hota.'),('What 100 percent means','Progress completion ka matlab current request ki checking aur saving complete hona hai. Iska matlab 100 percent model accuracy, exact fabric reconstruction ya correct physical fitting nahi.')],
qas=[('Aapne AI model khud banaya?','Hamne pretrained weights integrate kiye aur preprocessing, routing, validation, application aur user flows par engineering ki. Foundation weights train karne ka claim nahi.'),('Kya model real size measure karta hai?','Current recommendation entered body measurements aur chart targets par based hai. Try-on visual physical fit ya accurate fabric drape measure nahi karta.'),('Why not GAN or one model?','GAN-based try-on valid alternative hai. Hamne task-specific available pretrained models choose kiye. Single-model decision ke liye same benchmark par quality, latency, failure aur license compare karna hoga.')],
show='Short answer dein, phir implementation ya evidence ka reference. Unknown number invent karne ke bajaye batayein ke abhi measure nahi hua aur kaise measure karenge.',
limit='Teammate ki baat interrupt na karein. Disagreement ko calmly clarify karein. Apne module ke ilawa architecture, data aur limits bhi revise karein.',
source='Rubric area 8. Slides 3, 4, 6, 8, 15 and appendix 17. Actual roles supplied by the team.'),
dict(title='Professionalism Ethics and Data Responsibility',clo='CLO 1',marks=2,lead='All four members',
need='Punctuality, preparation aur respectful conduct. Lawful data use, privacy aur bias consider hon. Sources, datasets aur third-party code credit hon.',
say='Ham photo processing se pehle permission lete hain aur private images ke liye authenticated access use karte hain. Customer aur retailer permissions alag hain. Demo mein sirf permitted photos aur suitable accounts use karenge. Models, charts aur third-party code ko credit dete hain. Generated preview ki limits aur commercial license restrictions openly explain karte hain.',
points=[('Privacy and retention','Uploads aur results current local private image storage mein hain. API/image traffic configured tunnel se guzarta hai. Photo expiry aur session cleanup behavior hai, lekin server band ho to exact-time physical deletion guarantee nahi.'),('Fairness and photo choice','Clothing preference user select karta hai. Isay verified gender detection na kahein. Different body sizes, poses, skin tones aur garment types par broader consented testing chahiye. Permission ke baghair private photos reuse na karein.'),('Model rights and credit','DeCo code CC BY NC SA 4.0 aur weights CC BY NC 4.0 ke terms rakhte hain. FASHN repository Apache 2.0 list karti hai, third-party dependencies ke terms bhi review hon. Academic demo paid deployment clearance establish nahi karta.')],
qas=[('Private customer images sab dekh sakte hain?','Application mein private image access authenticated hai. Demo par kisi aur customer ki photos ya credentials expose nahi karenge. Formal security certification ya completed penetration test claim nahi.'),('Data aur model sources kahan hain?','DeCo paper/repository, FASHN repository aur chart reference records sources hain. Exact asset license aur consent record maintain karna zaroori hai. Internet par image available hona reuse permission nahi hota.')],
show='Early arrive karein, charger aur backup ready rakhein. API keys, passwords aur tokens screen par na kholein. Panel ko respectfully answer dein.',
limit='Security, fairness aur legal compliance ko absolute guarantee ke taur par present na karein. Identified controls aur pending reviews clearly batayein.',
source='Rubric area 9. Slide 14. github.com/Levinna/DeCo-VTON and github.com/fashn-AI/fashn-vton-1.5. Size chart reference records.')
]

doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
sec.top_margin=sec.bottom_margin=Inches(.65)
sec.left_margin=sec.right_margin=Inches(.72)
normal=doc.styles['Normal']
normal.font.name='Calibri';normal.font.size=Pt(11)
normal.paragraph_format.space_after=Pt(6)
normal.paragraph_format.line_spacing=1.03
for name,size in [('Title',21),('Heading 1',18),('Heading 2',11.5)]:
 st=doc.styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0)
 st.paragraph_format.space_before=Pt(8);st.paragraph_format.space_after=Pt(4)
def para(t,bold=False,size=None):
 p=doc.add_paragraph();r=p.add_run(t);r.bold=bold
 if size:r.font.size=Pt(size)
 return p
def section(title,body):
 doc.add_heading(title,2);para(body)
for i,p in enumerate(pages):
 if i: doc.add_page_break()
 if i==0:
  doc.add_paragraph('AI FIT Evaluation Preparation',style='Title')
  para('Roman Urdu speaking notes for all four members. Har evaluation area ka alag page hai. Pehle short answer rehearse karein, phir evidence aur Q&A revise karein.',size=10)
 doc.add_heading(p['title'],1)
 para(f"{p['clo']}   |   {p['marks']} marks   |   Lead {p['lead']}",True,10)
 section('Panel kya evaluate karega',p['need'])
 section('Aap kya bol sakte hain',p['say'])
 doc.add_heading('Samajhne ke zaroori points',2)
 for label,body in p['points']:
  par=doc.add_paragraph();par.add_run(label+'. ').bold=True;par.add_run(body)
 doc.add_heading('Possible questions aur answers',2)
 for q,a in p['qas']:
  par=doc.add_paragraph();par.add_run(q+' ').bold=True;par.add_run(a)
 section('Panel ke samne evidence',p['show'])
 par=doc.add_paragraph();par.add_run('Yaad rakhein. ').bold=True;par.add_run(p['limit'])
 para(p['source'],size=9)
footer=sec.footer.paragraphs[0]
footer.alignment=2
footer.add_run('AI FIT evaluation notes  |  ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
for r in footer.runs:r.font.size=Pt(9)
doc.core_properties.title='AI FIT CLO Wise Evaluation Notes'
doc.core_properties.subject='Industry evaluation preparation mapped to the supplied COMSATS rubric'
doc.core_properties.author='AI-FIT Team'
for st in doc.styles:
 for b in list(st.element.iter(qn('w:pBdr'))):
  b.getparent().remove(b)
for par in doc.paragraphs:
 for b in list(par._p.iter(qn('w:pBdr'))):
  b.getparent().remove(b)
doc.save(OUT)
print(OUT)
print('Pages planned',len(pages),'Words',sum(len(str(x).split()) for x in pages))
