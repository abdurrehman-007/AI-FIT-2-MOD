import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const deps='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const skill='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const base='D:/ai-fit/ai-fit/output/customer-technical-flows';
await fs.mkdir(base+'/build',{recursive:true});await fs.mkdir(base+'/final',{recursive:true});
const {Presentation,PresentationFile}=await import(pathToFileURL(deps+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs').href);
const {finalizePresentation}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs').href);
const p=Presentation.create({slideSize:{width:1280,height:720}});
const C={navy:'#0F1A2B',cream:'#F4F1EA',teal:'#0E7C6B',mint:'#2BB3A3',ink:'#122238',muted:'#53606B',white:'#FFFFFF'};
function text(s,t,x,y,w,h,size,color,bold=false,align='left'){
 const q=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 q.text=t;q.text.style={typeface:'Calibri',fontSize:size,color,bold,verticalAlignment:'top',alignment:align};q.text.insets=0;return q;
}
function connect(s,a,b,dark=false){
 return s.shapes.connect(a,b,{kind:'straight',fromSide:'right',toSide:'left',line:{fill:dark?C.mint:C.teal,width:2.5},tail:{type:'triangle',width:'med',length:'med'}});
}
function node(s,title,detail,x,y,w=164,h=184,dark=false){
 const q=s.shapes.add({geometry:'roundRect',position:{left:x,top:y,width:w,height:h},fill:dark?'#1A2C42':C.white,line:{fill:dark?'#466074':'#CAD4CE',width:1.3}});
 text(s,title,x+10,y+18,w-20,57,25,dark?C.white:C.ink,true,'center');
 text(s,detail,x+10,y+83,w-20,h-90,22,dark?'#CED7E2':C.muted,false,'center');
 return q;
}
function small(s,title,x,y,w,dark=false){
 const q=s.shapes.add({geometry:'roundRect',position:{left:x,top:y,width:w,height:64},fill:dark?'#1A2C42':'#E5EEE7',line:{fill:dark?'#466074':'#CAD4CE',width:1}});
 text(s,title,x+10,y+17,w-20,34,24,dark?C.white:C.ink,false,'center');return q;
}
function title(s,t,subtitle,dark=false){
 s.background.fill=dark?C.navy:C.cream;
 text(s,t,68,52,1144,62,43,dark?C.mint:C.teal,true);
 text(s,subtitle,68,117,1144,43,26,dark?'#CED7E2':C.muted);
}
let s=p.slides.add();title(s,'Customer flow','How a shopper uses AI-FIT');
const customer=[
 ['Enter store','Website or QR\nSign in'],
 ['Add photo','Preference\nand permission'],
 ['Choose\ngarment','Filter the\ncollection'],
 ['Generate','View progress\nand estimate'],
 ['View look','See the\ngenerated result'],
 ['Recent looks','Reuse a result\nfor another try-on']
];
let prev=null;
customer.forEach(([a,b],i)=>{
 const x=68+i*196;text(s,String(i+1).padStart(2,'0'),x,185,164,30,21,C.teal,true,'center');
 const q=node(s,a,b,x,225);if(prev)connect(s,prev,q);prev=q;
});
text(s,'Optional size guidance',68,451,1144,38,27,C.teal,true);
const sizes=['Choose garment','Enter measurements','View size advice'];prev=null;
sizes.forEach((a,i)=>{const q=small(s,a,68+i*396,503,352);if(prev)connect(s,prev,q);prev=q;});
text(s,'Generation needs the live GPU service. Offline or busy requests show a status message.',68,638,1144,40,21,C.muted);
s.speakerNotes.text='Roman Urdu explanation. Customer website ya public QR se store open karta hai. Collection browse kar sakta hai, phir sign in karke clothing preference aur permitted photo provide karta hai. Garment select karne ke baad progress dekhta hai. Returned result private recent looks mein milta hai aur next input ban sakta hai. Optional sizing flow same signed-in customer ke liye hai. Entered body measurements ko relevant garment/category chart se compare kiya jata hai. Size advice physical fitting ki guarantee nahi. The single-row main flow shows successful processing. Input validation, GPU busy/offline and generation rejection can interrupt it. Sources current app.py, templates/index.html, static/app.js and sizing.py in D:/ai-fit/ai-fit. User-requested simplified customer diagram.';

s=p.slides.add();title(s,'Technical pipeline','Current application architecture and processing flow',true);
text(s,'Virtual try-on',68,183,1144,32,24,C.mint,true);
const tech=[
 ['Browser','Vercel\nfrontend'],
 ['Flask API','Proxy + ngrok\nAuthentication'],
 ['Prepare\ninputs','Pose, parsing\nand garment prep'],
 ['GPU\ninference','Select DeCo\nor FASHN'],
 ['Check\noutput','Quality checks\nBounded retry'],
 ['Save and\nreturn','Private image\nand history']
];prev=null;
tech.forEach(([a,b],i)=>{const q=node(s,a,b,68+i*196,228,164,184,true);if(prev)connect(s,prev,q,true);prev=q;});
for(const [label,items,y] of [
 ['Size guidance',['Measurements','Chart comparison','Size advice'],461],
 ['Store analytics',['Store events','Python + SQLite','Retailer insights'],555]
]){
 text(s,label,68,y+15,235,40,25,C.mint,true);prev=null;
 items.forEach((a,i)=>{const q=small(s,a,320+i*306,y,280,true);if(prev)connect(s,prev,q,true);prev=q;});
}
text(s,'GPU inference runs on the laptop. Output checks may trigger a retry or reject a result.',68,659,1144,33,20,'#CED7E2');
s.speakerNotes.text='Roman Urdu explanation. Browser Vercel par hosted interface use karta hai. Public request Vercel API proxy aur ngrok HTTPS tunnel se local Flask/Waitress API tak jati hai. API authentication aur validation ke baad localhost CUDA worker ko request bhejti hai. Pose checks, human parsing aur garment preparation hoti hai. Rule/reference logic DeCo ya FASHN choose karti hai. Usually one model creates the initial image. Selected output checks may trigger bounded retry or rejection. Accepted technical output privately save hota hai aur metadata/history update hoti hai. This simplified processing flow omits return network hops and the retry loop to keep the main reading direction left to right. Sizing and analytics are separate CPU/application paths, not mandatory GPU processing stages. Sizing uses charts rather than a validated production RF/KNN fitter. Analytics aggregates store-scoped SQLite events for retailer charts. Private images are local files, metadata in SQLite. Vercel does not host the GPU. Sources app.py, storage.py, sizing.py, analytics.py, gpu_service/local_windows.py, clothing_mask.py and preprocessing.py in D:/ai-fit/ai-fit.';
const candidate=base+'/build/candidate.pptx';
await(await PresentationFile.exportPptx(p)).save(candidate);
for(let i=0;i<2;i++){
 const b=await p.export({slide:p.slides.getItem(i),format:'png',scale:1});
 await fs.writeFile(base+'/build/slide-'+(i+1)+'.png',new Uint8Array(await b.arrayBuffer()));
}
const result=await finalizePresentation({workspaceDir:base,candidatePath:candidate,finalPath:base+'/final/AI-FIT_Customer_Flow_and_Technical_Pipeline.pptx',
 pythonExecutable:deps+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',
 layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:2,
 requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:['Calibri']},verifyArtifactToolImport:true,
 receiptPath:base+'/build/validation.json'});
await fs.copyFile(result.finalPath,'D:/ai-fit/AI-FIT_Customer_Flow_and_Technical_Pipeline.pptx');
console.log(result.finalPath);
