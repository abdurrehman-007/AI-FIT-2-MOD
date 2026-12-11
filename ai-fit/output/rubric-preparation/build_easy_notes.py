from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

pages=[
('Problem aur zaroorat','Problem Definition and Business Relevance','CLO 2',5,'Usman',
'AI-FIT customer ko apni photo par kapre try karne aur size samajhne mein madad deta hai. Dukandar dekh sakta hai ke customers kin kapron mein dilchaspi le rahe hain. Hamara pehla target chhote aur independent clothing stores hain.',
'Website par photo, garment aur size advice ka connection dikhayein.',
[('Ye project kyun chahiye?','Product ki photo dekh kar customer ko apne upar uska look samajhna mushkil hota hai.'),('Kya sales barhne ka proof hai?','Abhi nahi. Real store mein pilot karke sales aur returns ka farq measure karna hai.')],
'Return reduction aur market numbers ka proof na ho to claim na karein.'),
('Ham ne solution kaise banaya','Solution Design and Methodology','CLO 2',7,'Usman aur Abdurrehman',
'Hamare 3 modules hain. Pehla photo par kapron ka preview banata hai. Doosra customer ki measurements ko size chart se compare karta hai. Teesra store ki activity ke charts dikhata hai. Try-on ke liye DeCo aur FASHN ready-made AI models use kiye hain. Rules input ke hisaab se model choose karte hain.',
'Customer flow aur technical pipeline wali slides dikhayein.',
[('Models khud train kiye?','Nahi. Hamne pretrained models ko website se jora aur input checks, model selection aur result handling banayi.'),('StyleGAN kyun nahi?','Is kaam mein person aur chosen garment dono ko use karna hota hai. Hamne is task ke liye bane models choose kiye. StyleGAN se controlled comparison nahi kiya.')],
'Sizing abhi size charts se chalti hai. RF ya KNN ko active validated fitter na kahein.'),
('Pura system kaise jura hai','Implementation and Integration','CLO 2',8,'Abdurrehman',
'Customer browser mein website use karta hai. Vercel website ka frontend chalata hai. Request ngrok connection se laptop ke Flask backend tak aati hai. GPU kapron ki image banata hai. SQLite mein records aur local private folder mein images save hoti hain. Result website par wapas show hota hai.',
'Photo se generated result aur recent history tak aik complete example dikhayein.',
[('Database konsa hai?','Current database SQLite hai. Firebase active database nahi hai.'),('Laptop band ho to?','Public website aur published inventory browse ho sakti hai. Login, private history aur generation ke liye abhi laptop backend chahiye.')],
'GPU laptop par use hoti hai. Vercel par GPU model run nahi hota.'),
('Live demo kaise dena hai','Live Demonstration Functionality and Interface','CLO 2 and CLO 5',8,'Charon members',
'Ham customer login se start karenge. Photo aur garment select karke generation chalayenge. Is dauran size advice aur analytics explain karenge. Phir result aur recent history dikhayenge. Retailer ke inventory aur QR controls bhi show karenge.',
'Login, upload, generate, history, size advice aur retailer view. Pehle se charger, permitted photos aur demo accounts ready rakhein.',
[('Internet fail ho jaye to?','Local website 127.0.0.1:5050 par demo continue karenge.'),('GPU fail ho jaye to?','Issue batayenge aur doosre modules dikhayenge. Purana result dikhaya to clearly recorded kahenge.')],
'Demo se pehle services check karein. Kisi saved image ko live generation na kahein.'),
('Testing mein kya mila','Testing Validation and Reliability','CLO 3',5,'Usman aur Ayesha',
'Naye chhote test mein 12 synthetic cases try kiye. Matlab reference photos computer se bani hui thin. 9 images return hui aur 3 requests reject hui. Un 9 results ka SSIM 0.8703, PSNR 20.31 dB aur LPIPS 0.1046 tha. Kapron ki length aur shape ke kuch issues bhi mile.',
'Metrics report aur source, target aur generated image ka example dikhayein.',
[('Kya accuracy 87 percent hai?','Nahi. SSIM similarity ka score hai. Ye real-customer accuracy nahi. Background same rehne se bhi score high aa sakta hai.'),('FID aur KID kya aaye?','FID 116.06 aur KID -0.039896. Sirf 9 images ki wajah se ye rough pilot scores hain. Negative KID perfect quality nahi dikhata.')],
'Ye full-frame 512 by 512 synthetic pilot hai. Size recommendation ki real fitting accuracy abhi validate nahi hui. 290 software checks ko 290 generations na kahein.'),
('Business ko kya faida hoga','Business Impact and Industry Readiness','CLO 2 and CLO 1',5,'Aleesha',
'Customer kapron ka look preview kar sakta hai aur size chart samajh sakta hai. Dukandar popular products aur size interest dekh sakta hai. Ham retailer subscription aur optional kiosk setup offer karne ka plan rakhte hain. Real store pilot se demand, cost aur faida measure karna hai.',
'Insights dashboard aur proposed retailer use case samjhayein.',
[('Bohat customers aik saath aa jayein to?','Abhi aik GPU render at a time hota hai. Doosri requests limited wait ya busy message leti hain.'),('Website har waqt kaise chalegi?','Laptop se independent generation ke liye hosted backend aur GPU chahiye. Unki cost aur load test karna hoga.')],
'Subscription price aur sales growth abhi proven nahi. Paid use se pehle model licenses clear karne hain.'),
('Presentation kaise deni hai','Presentation and Communication','CLO 5 and CLO 1',6,'Charon members',
'Ham pehle problem, phir solution, demo, results aur business value explain karenge. Slides ke main points bolenge. Har member apna part explain karega aur time ka khayal rakhega.',
'Usman problem aur try-on. Abdurrehman technology aur deployment. Ayesha sizing. Aleesha analytics aur business value.',
[('Kitni der bolna hai?','Panel ka diya hua time follow karein. Filhal 10-minute rehearsal karein. Rubric mein exact duration nahi di.'),('Time kam ho jaye to?','Problem, working demo, main result aur business value cover karein. Extra technical detail Q&A ke liye rakhein.')],
'Slide ka har lafz na parhein. Handoff clear dein, jaise ab Ayesha sizing explain karegi.'),
('Sawal ka jawab kaise dena hai','Question and Answer Team Understanding','CLO 1 and CLO 5',4,'Charon members',
'Usman aur Abdurrehman ne clothing models par kaam kiya. Ayesha ne sizing aur Aleesha ne analytics cover ki. Website charon ne mil kar banayi. Sab ko apne part ke saath poore system ka basic flow samajhna chahiye.',
'Jawab short dein. Phir zaroorat ho to implementation ya test report dikhayein.',
[('Do models kyun?','Different inputs par results differ karte hain. Rules initial model choose karte hain. Zaroorat par limited retry hoti hai.'),('Result 100 percent complete ka matlab?','Request ki processing aur saving complete hai. Iska matlab 100 percent accuracy ya perfect garment copy nahi.')],
'Jo measure nahi kiya uska number invent na karein. Kahein abhi measure nahi hua aur next test samjha dein.'),
('Privacy aur zimmedari','Professionalism Ethics and Data Responsibility','CLO 1',2,'Charon members',
'Ham photo process karne se pehle permission lete hain. Private results ke liye login aur access controls hain. Customer aur retailer ke roles alag hain. Models aur size charts ke sources ko credit dete hain. Demo mein sirf permitted photos use karenge.',
'Consent option aur roles samjhayein. Password, token ya doosre customer ki private photo screen par na kholein.',
[('Photo kab delete hoti hai?','Expiry aur session cleanup ka system hai. Server band ho to exact waqt par file delete hone ki guarantee nahi.'),('Kya paid product ready hai?','DeCo ke non-commercial terms hain. Paid service se pehle permission ya suitable licensed alternative chahiye.')],
'Time par pohnchein, backup ready rakhein aur respectfully answer dein. Har body aur pose par perfect result claim na karein.')
]
doc=Document();sec=doc.sections[0]
sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
sec.top_margin=sec.bottom_margin=Inches(.75);sec.left_margin=sec.right_margin=Inches(.78)
n=doc.styles['Normal'];n.font.name='Calibri';n.font.size=Pt(14)
n.paragraph_format.line_spacing=1.08;n.paragraph_format.space_after=Pt(10)
for name,size in [('Title',23),('Heading 1',21),('Heading 2',14)]:
 st=doc.styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0)
 st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
for st in doc.styles:
 for b in list(st.element.iter(qn('w:pBdr'))):b.getparent().remove(b)
def label(t):doc.add_heading(t,2)
for i,(title,eng,clo,marks,lead,say,show,qa,remember) in enumerate(pages):
 if i:doc.add_page_break()
 if i==0:
  doc.add_paragraph('AI FIT Asaan Tayari Notes',style='Title')
  p=doc.add_paragraph('Har page ka bolne wala jawab yaad karein. Neeche diye 2 sawal bhi revise karein.');p.runs[0].font.size=Pt(11)
 doc.add_heading(title,1)
 p=doc.add_paragraph(f'{eng}\n{clo}   |   {marks} marks   |   {lead}')
 for r in p.runs:r.font.size=Pt(11)
 label('Ye bolna hai');doc.add_paragraph(say)
 label('Ye dikhana hai');doc.add_paragraph(show)
 label('Do zaroori sawal')
 for q,a in qa:
  p=doc.add_paragraph();p.add_run(q+'\n').bold=True;p.add_run(a)
 label('Bas ye yaad rakhein');doc.add_paragraph(remember)
footer=sec.footer.paragraphs[0];footer.alignment=2
footer.add_run('AI FIT short notes  |  ')
f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');footer._p.append(f)
for r in footer.runs:r.font.size=Pt(9)
doc.core_properties.title='AI FIT Asaan CLO Tayari Notes'
doc.core_properties.author='AI-FIT Team'
out=Path(r'D:/ai-fit/AI-FIT_CLO_Easy_Short_Notes.docx');doc.save(out)
print(out)
print('Words',sum(len(p.text.split()) for p in doc.paragraphs))
