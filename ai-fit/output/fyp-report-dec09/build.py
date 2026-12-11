from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import json
root=Path(r'D:\ai-fit')
app=root/'ai-fit'
out=app/'output/fyp-report-dec09'
d=Document(); sec=d.sections[0]; sec.page_width=Inches(8.5);sec.page_height=Inches(11); sec.left_margin=sec.right_margin=Inches(.93);sec.top_margin=Inches(.88);sec.bottom_margin=Inches(.82)
sec.header_distance=sec.footer_distance=Inches(.4)
styles=d.styles
def fmt(style,font,sz,color):
 st=styles[style];st.font.name=font;st.font.size=Pt(sz);st.font.color.rgb=RGBColor.from_string(color);return st
norm=fmt('Normal','Calibri',12,'192A38');norm.paragraph_format.space_after=Pt(8);norm.paragraph_format.line_spacing=1.13
for key,font,sz,c in [('Title','Cambria',32,'000000'),('Heading 1','Cambria',25,'162D42'),('Heading 2','Calibri',15,'087468')]:
 st=fmt(key,font,sz,c);st.font.bold=True;st.paragraph_format.space_before=Pt(9);st.paragraph_format.space_after=Pt(7)
 pp=st.element.get_or_add_pPr()
 for el in list(pp):
  if el.tag==qn('w:pBdr'):pp.remove(el)
def little(p,t):
 r=p.add_run(t);r.font.name='Calibri';r.font.size=Pt(9.5);r.font.color.rgb=RGBColor.from_string('486574')
def field(p):
 e=OxmlElement('w:fldSimple');e.set(qn('w:instr'),'PAGE');p._p.append(e)
little(sec.header.paragraphs[0],'COMSATS UNIVERSITY ISLAMABAD     /     BS BUSINESS DATA ANALYTICS')
p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;little(p,'AI-FIT     /     Final year project report       '); field(p)
def para(t):return d.add_paragraph(t)
def h(t):d.add_heading(t,2)
def ch(n,t):
 d.add_page_break();p=d.add_paragraph();little(p,'PROJECT REPORT     /     '+n);d.add_heading(t,1)
def table(cols,rows,widths):
 t=d.add_table(rows=0,cols=len(cols));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,w in enumerate(widths):t.columns[i].width=Inches(w)
 for j,row in enumerate([cols]+rows):
  cells=t.add_row().cells
  for i,(cell,v) in enumerate(zip(cells,row)):
   cell.width=Inches(widths[i]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   x=OxmlElement('w:shd');x.set(qn('w:fill'),'203E52' if not j else ('EDF3F3' if j%2 else 'F8FAFA'));cell._tc.get_or_add_tcPr().append(x)
   p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4);r=p.add_run(v);r.font.size=Pt(10.7);r.bold=not j;r.font.color.rgb=RGBColor.from_string('FFFFFF' if not j else '192A38')
 return t
def link(p,title,url):
 hyp=OxmlElement('w:hyperlink');hyp.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
 r=OxmlElement('w:r');pr=OxmlElement('w:rPr');c=OxmlElement('w:color');c.set(qn('w:val'),'076858');pr.append(c);u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u);r.append(pr);el=OxmlElement('w:t');el.text=title;r.append(el);hyp.append(r);p._p.append(hyp)
d.core_properties.title='AI-FIT Final Year Project Report';d.core_properties.author='Muhammad Usman Fakhar, Abdur Rehman, Aleesha Malik and Ayesha Imran'
p=d.add_paragraph();little(p,'FINAL YEAR PROJECT     /     DECEMBER 2026')
d.add_paragraph('AI-FIT',style='Title')
d.add_heading('AI-Based Virtual Try-On and Intelligent Size Recommendation System',1)
para('Muhammad Usman Fakhar, Abdur Rehman, Aleesha Malik and Ayesha Imran')
para('Supervisor  •  Dr. Ayyaz Mehmood')
h('Abstract')
para('A shopper choosing a shirt online has two different questions. How would this particular shirt look on me, and which of the retailer’s sizes should I try? We built AI-FIT to answer both questions from the same product listing. A shopper can generate a preview from a personal photograph, consult the store’s body chart and try another garment using a saved look. The retailer can then see which items people tried and connect individual try-ons to recorded sales and returns.')
para('The project combines two pretrained clothing renderers, an explainable size recommendation method and a store analytics dashboard. A browser delivers the catalog while a local GPU processes private try-on requests. We evaluated the image pipeline against paired synthetic references and exercised the application through automated checks and mobile kiosk use. This report describes the December 2026 implementation and the evidence behind its results.')
h('Contents')
for s in ['2   Retail problem, objectives and users','3   Virtual try-on and a worked image example','4   Size recommendation with a worked chart example','5   Retail analytics and business use','6   Architecture, deployment and data handling','7   Evaluation methods and results','8   Project contribution and sources']:
 p=d.add_paragraph(s);p.paragraph_format.space_after=Pt(1)
ch('01','Retail problem and product design')
para('A catalog photograph shows one person wearing one sample size. Someone shopping for the same garment must judge how its collar, sleeves and length might look on them. Even after deciding that they like the style, they still need the measurements behind the size label. A store owner faces a related question. Which garments attract interest, and which of those interactions lead to an order? These decisions shaped the three modules of AI-FIT.')
h('Objectives and deliverables')
table(['Objective','What the project delivers'],[
('Show a garment on the shopper','A private preview linked to the original product and a recent look that the shopper can reuse.'),
('Explain a size choice','A comparison of entered body measurements with the retailer’s chart and the sizes listed for the product.'),
('Make interest visible to the retailer','Product rankings and dated activity records that connect a recorded sale or return to its reference.')],[2.15,4.44])
h('How a shopper uses the store')
para('A shopper opens the store link or scans its QR code. In Virtual Try-On they choose a clothing preference, select a photo, give permission for processing and select a garment. Search and two separate sets of filters narrow the collection by audience and by garment category. During generation, the shopper can follow progress or stop the request. They can open a completed preview in Recent Looks and use it as the input for another garment.')
h('How a retailer manages the same catalog')
para('The retailer account adds Store Insights, Inventory and In-store Access to the two shopper pages. Staff can maintain product records, import inventory from CSV, edit size charts and switch customer access on or off. In the saved Rang House catalog, 54 products comprise 17 tops, 18 bottoms and 19 full outfits. The same snapshot contains 16 male, 23 female and 15 unisex listings. Both counts describe the same inventory from different perspectives. [7]')
ch('02','Virtual try-on')
para('Each request pairs a person image with a catalog garment. AI-FIT reads the product category and the garment reference, checks the visible body region and prepares the inputs for a renderer. Pose landmarks help locate shoulders, arms, hips and legs. Clothing masks identify where a change is intended. The shopper selects their clothing preference directly. This selection controls catalog matching and also allows unisex garments.')
h('How the two models are used')
para('The GPU service has adapters for DeCo-VTON and FASHN VTON v1.5 [1, 2]. The automatic route chooses an initial renderer using the garment category and properties of its reference. That choice matters for a shirt whose closed front, neck opening and sleeve coverage should remain recognisable. If a candidate introduces an inner layer or changes an opening, the service can retry through the other renderer. The project team implemented routing, image preparation and output checks around the pretrained weights.')
h('A recorded denim try-on')
m=json.loads((app/'instance/module1-metrics-2026-12-08/manifest.json').read_text());case=next(c for c in m['cases'] if c['case']=='male-22-upper')
t=d.add_table(rows=1,cols=3);t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
for cell,f,label in zip(t.rows[0].cells,[Path(case['person']),Path(case['garment']),app/'instance/module1-metrics-2026-12-08/outputs/male-22-upper.jpg'],['Person input','Catalog reference','AI-FIT output']):
 p=cell.paragraphs[0];p.alignment=1;p.add_run().add_picture(str(f),width=Inches(1.98));p=cell.add_paragraph();p.alignment=1;little(p,label)
para('Figure 1. Actual inputs and saved output from pilot case male-22-upper. The FASHN route returned the preview in 51.9 seconds. The first two images come from the CURVTON sample [3].')
para('When a result is ready, the application saves it privately before showing completion. This lets the progress indicator communicate a concrete event. A shopper who selects the result again starts a new try-on with that saved image as the person input.')
ch('03','Size recommendation')
para('Find My Size starts with a product. The shopper can search by name and hover over a result to see the garment photo. Selecting the item determines which body measurements the form requests and which sizes the advisor can recommend. The active recommendation method uses retailer body charts and runs on the application CPU.')
table(['Garment category','Body measurements required'],[('Top','Chest or bust, and waist'),('Bottom','Waist and hips'),('Full outfit','Chest or bust, waist and hips')],[2.15,4.44])
h('How the recommendation is calculated')
para('The backend validates the measurements in inches, reads the category chart and considers sizes that appear in both the chart and the product listing. It first looks for sizes whose circumference targets accommodate the entered values within a 0.2-inch tolerance. It ranks qualifying sizes by their measurement differences. Where the chart includes sleeve or inseam length, those dimensions receive less weight than circumference in the distance calculation.')
para('The shopper sees the recommended label, an explanation by measurement and up to two alternatives. A sensitivity check repeats the calculation with half-inch changes. If a change moves the recommendation to a neighbouring size, the interface can identify which measurement is worth taking again.')
h('Worked example')
para('Suppose a shirt is available in S, M and L and its retailer uses the saved LC Waikiki men’s reference [5]. A shopper enters a 38.5-inch chest and a 36.5-inch waist. The M row specifies approximately 38.58 and 36.61 inches. Both are close to the entered values. The S row specifies 36.22 and 34.65 inches, while L allows 40.94 and 38.58 inches. The rule chooses M and the comparison explains in which measurements the neighbouring sizes differ.')
para('The reference library also includes EshalPreet womenswear [4] and LC Waikiki womenswear [5]. A retailer can review a reference and save the chart appropriate to its garments. Reference measurements expressed in centimetres are converted using 2.54 centimetres per inch.')
ch('04','Store insights and business use')
para('Store Insights gives the retailer a view of activity that a product catalog alone cannot supply. For example, a green shirt may be tried repeatedly while only some of those try-ons can be linked to orders. The dashboard keeps both figures so the retailer can investigate where interest becomes a purchase.')
h('From a customer action to a dashboard figure')
para('The application records store events with a timestamp and relevant references. When the store owner opens Insights, the Python backend selects that store’s records for the chosen 7-, 30- or 90-day period. It groups events by product, category or date and returns the summaries to the browser. These are descriptive calculations on recorded activity.')
table(['Dashboard measure','How a retailer can read it'],[
('Most tried-on garments','The overall ranking and each of the three category rankings show up to ten items by recorded try-ons.'),
('Linked conversion','Distinct try-on IDs linked to a sale divided by recorded try-ons in the selected period.'),
('Recorded returns','Return events are tied to original sale references. Counts can be reviewed beside sales for the period.'),
('Retail activity','A paginated log shows dated logins, try-ons, sales and returns. Account details are masked in the login view.')],[2.08,4.51])
h('A business model for independent apparel stores')
para('The intended client is a retailer that already owns a catalog and sells through an existing channel. A proposed subscription would cover the storefront tools and reporting, with generation usage informing a compute allowance. A retail pilot could evaluate adoption using the number of shoppers who try an item, the share of try-ons linked to an order and returns recorded against those orders. These are proposed commercial measures. Demonstration sales shown in the interface are identified separately from recorded retail events.')
ch('05','Architecture and data handling')
para('The public site and the image renderer perform different jobs. Vercel serves the browser interface and a published catalog. A signed-in generation request travels through the application API to a GPU service on the project laptop. This arrangement keeps browsing light on a customer’s phone and assigns image processing to the machine configured for inference.')
table(['Component','Implementation and responsibility'],[
('Browser and public site','HTML, CSS and vanilla JavaScript on Vercel. The published catalog supports product browsing, search, filters and chart estimates.'),
('Application API','A same-site proxy and an HTTPS ngrok tunnel reach the Flask application, served by Waitress for public access. The API checks the session, store and ownership of private records.'),
('Image generation','PyTorch with CUDA on an NVIDIA GeForce RTX 3060 Laptop GPU with 6 GB VRAM. The service admits one active render and reports its progress to the app.'),
('Persistence','SQLite stores JSON records keyed by collection and identifier. Private image files are held separately and served through an ownership-checked route.')],[1.72,4.87])
h('Private photos and shared devices')
para('Customers give permission before submitting a photo. Their private history is separate from the public product catalog. Results have a 24-hour expiry window, and signing out clears the session’s recent looks. A shared kiosk can therefore begin a new customer session without displaying the previous shopper’s results. Sizing events keep the selected category and size while the detailed body measurements are used for the current recommendation.')
h('Access from a phone')
para('The store QR contains the public store address. Scanning it over mobile data opens the same storefront that a desktop user visits. The retailer controls customer entry from In-store Access. With the local service running, the site can authenticate users, process try-ons and retrieve private history. During offline browsing the site uses its published catalog and displays service status when a shopper requests generation.')
ch('06','Evaluation methods and results')
para('We used three kinds of evidence. Software checks exercise the application and GPU-service logic. A photo and garment audit records whether a request returns an image. A paired pilot measures the similarity of a saved image to its corresponding reference. Each test answers a different question.')
h('Image comparison pilot')
para('On 8 December 2026, the local pipeline attempted 12 person and garment pairs from the CURVTON synthetic sample [3]. Nine returned images, three in each garment category. Three requests ended without an output. We compared each returned image with its paired synthetic target at 512 by 512 pixels over the whole frame. The table reports means for those nine pairs. [6]')
table(['Category','Pairs','SSIM ↑','PSNR ↑ (dB)','LPIPS ↓'],[('Tops','3','0.9034','22.10','0.0856'),('Bottoms','3','0.9114','21.51','0.0663'),('Full outfits','3','0.7961','17.31','0.1619'),('All outputs','9','0.8703','20.31','0.1046')],[1.68,.73,1.12,1.64,1.42])
para('SSIM measures similarity in image structure. PSNR expresses pixel agreement in decibels. LPIPS compares visual features using a pretrained network. For the same two nine-image collections, exploratory distribution estimates were FID 116.0600 and raw KID −0.039896. KID uses an unbiased estimator that can take negative values. All five measures describe image comparisons.')
h('Application verification')
para('The December 7 status record lists 93 application checks, 172 GPU-service checks and 25 previously completed helper checks. Browser checks covered role-specific navigation, inventory search, category rankings, chart advice and logout cleanup. The team also reported completing sign-in, upload, generation, history and sign-out on a phone and on a shared kiosk.')
para('A separate five-photo male and unisex audit recorded 34 returned images in 40 attempted combinations, an 85% image-return rate for that run. The three targeted garment retests recorded approximately 53 seconds for denim, 88 seconds for the green shirt and 140 seconds for the puffer with a retry. These are individual observations tied to those inputs. [7]')
ch('07','Project contribution and sources')
para('AI-FIT brings a catalog, private image generation, chart advice and retail reporting into one workflow. Its connecting element is the product record. A shopper selects it for a preview, the size advisor uses its category and available sizes, and the retailer sees its identifier again in activity reports. This gives the retailer a practical way to follow a garment from first interest to a recorded transaction.')
h('Team contributions')
para('Muhammad Usman Fakhar and Abdur Rehman worked on the clothing try-on module and the integration of DeCo-VTON and FASHN. Ayesha Imran worked on the size recommendation module. Aleesha Malik worked on store analytics. All four members contributed to the website.')
h('Third-party work and data')
for n,lab,url,desc in [
(1,'DeCo-VTON official implementation','https://github.com/Levinna/DeCo-VTON','Pretrained virtual try-on model and upstream implementation.'),
(2,'FASHN AI official VTON v1.5 repository','https://github.com/fashn-AI/fashn-vton-1.5','Pretrained pixel-space clothing renderer.'),
(3,'CURVTON dataset card and sample','https://huggingface.co/datasets/curvton2/curvton2','Person images, garment references and synthetic paired targets for the local pilot.'),
(4,'EshalPreet size guide','https://eshalpreet.com/pages/size-guide','Womenswear body-chart reference.'),
(5,'LC Waikiki body size guide','https://www.lcwaikiki.rs/en/static/sizechart','Men’s and women’s body measurements for category chart presets.')]:
 p=d.add_paragraph();p.add_run('['+str(n)+'] ');link(p,lab,url);p.add_run('. '+desc)
h('Project evidence')
para('[6] AI-FIT Module 1 local metrics, 8 December 2026. AI-FIT_Module1_Metrics.json and AI-FIT_Module1_Per_Image_Metrics.csv contain the paired scores and per-image observations. The pilot manifest records the source image identifiers and dataset revision.')
para('[7] AI-FIT implementation and verification records. The Rang House catalog snapshot, December 7 project status, size advisor report, browser checks and offline website notes document the features and test results described here. The implementation is organised in app.py, storage.py, sizing.py, analytics.py and gpu_service.')
p=d.add_paragraph();p.add_run('Project website   ');link(p,'AI-FIT virtual fitting room','https://ai-fit-2-mod.vercel.app')
final=root/'AI-FIT_Final_Project_Report_Dec2026.docx'
d.save(final)
