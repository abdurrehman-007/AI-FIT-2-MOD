const C={navy:'#0F1A2B',cream:'#F4F1EA',teal:'#0E7C6B',mint:'#2BB3A3',white:'#FFFFFF',ink:'#122238',muted:'#53606B'};
function text(s,t,x,y,w,h,size=26,color=C.ink,bold=false){
 const sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=t;sh.text.style={fontFamily:'Calibri',fontSize:size,color,bold,verticalAlignment:'top'};sh.text.insets=0;return sh;
}
function frame(s,title,dark=false){
 s.background.fill=dark?C.navy:C.cream;
 text(s,title,68,54,1144,88,40,dark?C.mint:C.teal,true);
}
function note(s,t){s.speakerNotes.text=t;}
function foot(s,t,dark=false){text(s,t,68,650,1144,42,16,dark?'#CED7E2':C.muted);}
function pairs(s,rows,dark=false){
 let y=174;
 for(const [a,b] of rows){text(s,a,68,y,285,66,27,dark?C.white:C.teal,true);text(s,b,375,y,815,88,26,dark?'#E2E8F0':C.ink);y+=112;}
}
function grid(s,headers,rows,{top=172,height=380,widths=null,dark=false,size=23}={}){
 const all=[headers,...rows];const t=s.tables.add({rows:all.length,columns:headers.length,left:68,top,width:1144,height,values:all,...(widths?{columnWidths:widths}:{})});
 t.borders.assign({fill:dark?'#33445C':'#D2CEC5',width:1});
 for(let r=0;r<all.length;r++)for(let c=0;c<headers.length;c++){
  let cell=t.getCell(r,c);cell.fill=r===0?(dark?'#213751':C.teal):(dark?(r%2?'#18283E':'#122238'):(r%2?'#FFFFFF':'#E7ECE5'));
  cell.text.style={fontFamily:'Calibri',fontSize:size,color:r===0||dark?C.white:C.ink,bold:r===0};
 }
 return t;
}
function clear(p,s){p.delete([...s.shapes.items,...s.images.items,...s.tables.items,...s.charts.items].map(e=>e.toSnapshot().aid));}
export async function batch1({presentation:p}){
 const s=p.slides.getItem(1);clear(p,s);frame(s,'Problem and objectives');
 pairs(s,[
 ['Shopper task','Preview a specific garment and understand the relevant size chart.'],
 ['Retailer task','Maintain products and identify which garments attract interest.'],
 ['Our objective','Connect try-on, chart-based sizing and store analytics in one browser workflow.']
 ]);
 foot(s,'Initial target is an independent-retailer pilot. Market demand and return reduction need validation.');
 note(s,'Usman | 45 seconds. Describe appearance and size uncertainty as the problem hypothesis. We have no representative interviews or measured sales uplift in the supplied evidence. Removed unverified market percentages from the original. Rubric Problem Definition and Business Relevance, 5 marks. Transition to architecture.');
 return {slides:p.slides.items.length};
}
export async function batch2({presentation:p}){
 let s=p.slides.getItem(2);clear(p,s);frame(s,'Current architecture and integrated workflow',true);
 grid(s,['Layer','Current implementation'],[
 ['Customer browser','Vercel frontend and published public catalog'],
 ['Public API path','Vercel proxy to ngrok HTTPS to laptop Flask / Waitress'],
 ['Compute and storage','Local CUDA worker, SQLite metadata and private image files'],
 ['Application loop','Upload, generate, verify, save, history and scoped analytics']
 ],{height:380,widths:[320,824],dark:true});
 foot(s,'Local browser 5050  |  Public laptop API 5051  |  GPU worker 8001',true);
 note(s,'Abdurrehman | 45 seconds. Source app.py, storage.py, sharing.py, scripts/run_public_backend.py and scripts/run_live.py. Vercel does not run the GPU. Catalog browsing can survive a laptop outage, but login, private history and online generation need the API. UI is HTML/CSS/JavaScript, API Python/Flask, inference PyTorch/CUDA. No Power BI claim.');
 s=p.slides.getItem(3);clear(p,s);frame(s,'Module 1   Virtual try-on');
 grid(s,['Stage','Implemented behavior'],[
 ['Input','Permitted photo, selected garment and clothing preference'],
 ['Preparation','Pose checks, human parsing and garment background removal'],
 ['Inference','Rule / reference-based DeCo or FASHN selection'],
 ['Verification','Pose and selected sleeve / surface checks with bounded retry'],
 ['Save','Private result, progress, history and reusable input']
 ],{height:380,widths:[220,924],size:22});
 foot(s,'Image preview is approximate. Passing checks does not certify every garment detail or physical fit.');
 note(s,'Usman | 45 seconds. Sources gpu_service/local_windows.py, preprocessing.py, clothing_mask.py, sleeve_surface.py. Usually one engine generates the initial candidate. Retry can add latency. 100 percent progress means image verified and saved, not 100 percent accuracy. No foundation-model training by the team. Models and code credited in appendix.');
 s=p.slides.getItem(5);clear(p,s);frame(s,'Module 2   Size guidance from body charts',true);
 pairs(s,[
 ['Inputs','Upper, lower or overall category with relevant entered measurements.'],
 ['Decision','Compare body-chart targets and listed available sizes. Explain adjacent options.'],
 ['Evidence limit','Chart-based advice is active. Independent fitting accuracy and calibrated confidence are unavailable.']
 ],true);
 foot(s,'References include Pakistani EshalPreet womenswear and international LC Waikiki men / women charts.',true);
 note(s,'Ayesha | 45 seconds. Sources sizing.py, reports/SIZE_ADVISOR_2026-12-03.md, datasets/pakistan_charts/ALL_CATEGORY_REFERENCES.md. Upper uses chest/bust and waist, lower uses waist and hips, overall combines core fields. Charts are body targets, not finished garment ease. Height and weight do not invent missing tape measurements. Research RF has 200 trees, KNN up to 7 neighbours, but neither is a verified active production fitting model. Removed National chart and Perfect claims.');
 s=p.slides.getItem(7);clear(p,s);frame(s,'Module 3   Store interaction analytics');
 pairs(s,[
 ['Interest','Try-on counts, popular products and categories, and size-interest distribution.'],
 ['Retail records','Store-scoped events and retailer-entered sales / return records.'],
 ['Decision support','Identify products or size charts to investigate, then compare with actual retail outcomes.']
 ]);
 foot(s,'Recorded or demo figures do not establish causal sales uplift, measured return reduction or demand forecasting.');
 note(s,'Aleesha | 45 seconds. Sources analytics.py and app.py /api/analytics. Aggregation uses Python and SQLite with browser charts. No verified Power BI integration, learned body-type segmentation or causal return impact. Linked conversion depends on recorded events and window/store scope. Demo sale previews are not earned revenue. Raw measurements are not retained as analytics events.');
 return {edited:4};
}
export async function batch3({presentation:p}){
 let s=p.slides.getItem(9);clear(p,s);frame(s,'Deployment and operational limits',true);
 grid(s,['Available now','Current boundary'],[
 ['Vercel frontend and catalog','Public catalog is a published snapshot'],
 ['Local GPU and authenticated API','Laptop, internet and tunnel must be running'],
 ['One active GPU render','Bounded waiting and busy responses protect capacity'],
 ['Local fallback','Run 127.0.0.1:5050 when the public network path fails']
 ],{height:360,widths:[500,644],dark:true,size:23});
 foot(s,'A fixed URL does not guarantee always-on service or unlimited simultaneous generation.',true);
 note(s,'Abdurrehman | 40 seconds. Current site https://ai-fit-2-mod.vercel.app. Local startup D:/ai-fit/START-AI-FIT-LIVE.bat. Backend uses Waitress on 5051. One GPU lock, at most two waiting interactive requests and a 90 second acquisition timeout are process-local limits. Background audit was stopped after 40 cases to release the GPU. Separate API/storage and durable GPU queue are proposed production work.');
 s=p.slides.getItem(10);clear(p,s);frame(s,'Business model and measurable client value');
 pairs(s,[
 ['Proposed offer','Retailer subscription with a usage allowance and optional kiosk onboarding.'],
 ['Pilot measures','Accepted previews, conversion, returns and support time against an agreed baseline.'],
 ['Commercial gate','Validate demand, cost per accepted preview, model rights and service capacity.']
 ]);
 foot(s,'Pricing and business uplift are hypotheses. No paid pilot outcome or willingness-to-pay result is claimed.');
 note(s,'Aleesha | 40 seconds. Cost includes GPU time and idle capacity, API/database hosting, storage, transfer, support and licenses. Cost per accepted preview equals total scoped operating cost divided by accepted previews in the same period. No validated pricing or ROI supplied. DeCo code/weights have non-commercial terms, so permission or an appropriately licensed alternative is required before selling that stack. Original AWS values were unverified planning assumptions, not deployed bills.');
 s=p.slides.getItem(11);clear(p,s);frame(s,'Conclusion and next validation steps',true);
 pairs(s,[
 ['Working prototype','Try-on, chart-based sizing and analytics are connected through a browser application.'],
 ['Known limits','Design fidelity, variable retry latency and independent fitting validation remain.'],
 ['Next stage','Freeze a visual benchmark, collect confirmed fittings and run a consented retailer pilot.']
 ],true);
 foot(s,'Questions are welcome. We can show the implementation, recorded results and remaining acceptance gates.',true);
 note(s,'Ayesha | 25 seconds. Conclude with scope and evidence. Do not state universal accuracy, exact garment copying, consistent 20 second latency or commercial readiness. Informal 80 percent completion is not a measured acceptance score. After this slide the appendix is for questions only.');
 return {edited:3};
}
export async function evidence({presentation:p}){
 let s=p.slides.add({width:1280,height:720});frame(s,'Testing and reliability evidence');
 grid(s,['Check','Recorded result'],[
 ['Software regression suites','93 application + 172 GPU-service + 25 helper checks'],
 ['Five-photo male / unisex audit','40 of 170 combinations tested, 34 returned images'],
 ['Rejections','6 total, including 5 missing-leg / ankle input guards'],
 ['Recent targeted latency','Denim 53 s, green 88 s, puffer 140 s with retry']
 ],{height:360,widths:[470,674],size:23});
 foot(s,'34 / 40 is an 85% image-return rate. Visible defects remain, so this is not visual accuracy.');
 note(s,'Usman | 45 seconds. Evidence dated 7 December 2026, reports/CURRENT_PROJECT_STATUS_2026-12-07.json and instance/five-photo-audit. The first 40 use a fingerprint older than the last sleeve guard. The later three targeted tests are scoped on the updated code. No claim that all 170 were tested. Software suites are not real GPU-generation counts. Six selected app cases also saved outputs and private history on 7 December. Initial audit has no full-outfit cases.');
 s=p.slides.add({width:1280,height:720});frame(s,'Published pretrained model benchmarks',true);
 grid(s,['Authors dataset','SSIM ↑','LPIPS ↓','FID ↓'],[
 ['VITON-HD paired','0.880','0.047','4.438'],
 ['DressCode paired','0.914','0.031','2.175']
 ],{top:190,height:210,widths:[500,210,210,224],dark:true,size:26});
 text(s,'DeCo-VTON authors reported results at 512 × 384',68,145,1144,40,25,'#E2E8F0');
 text(s,'These are external baseline results. AI-FIT uses its own preprocessing, resolution and routing.',68,440,1144,90,27,C.white);
 foot(s,'AI-FIT paired SSIM / PSNR evaluation is pending. SSIM 0.880 is not 88% accuracy.',true);
 note(s,'Abdurrehman | 35 seconds. Source DeCo paper v2, Tables 1 and 2, https://arxiv.org/html/2511.18775v2#S5.T1 . Authors benchmarks are not reproduced local scores or evidence of our modifications. Local DeCo adapter uses 512x768 and FASHN 576x864. Official script supports paired PSNR, SSIM and LPIPS, but those paper tables do not report PSNR. FASHN official research page has qualitative comparisons, no numerical SSIM/PSNR table verified here. https://fashn.ai/research/vton-1-5 .');
 s=p.slides.add({width:1280,height:720});frame(s,'Privacy ethics and responsible use');
 pairs(s,[
 ['Photos and access','Permission before processing, authenticated private media and customer / retailer roles.'],
 ['Retention','Photo expiry and customer-session cleanup. Avoid displaying private credentials or customer images.'],
 ['Rights and fairness','Credit models and chart sources. Broader body / pose testing and commercial rights review remain.']
 ]);
 foot(s,'DeCo has non-commercial restrictions. Academic demonstration does not establish permission for paid use.');
 note(s,'Sources app.py, storage.py and upstream model licenses. https://github.com/Levinna/DeCo-VTON#-license lists CC-BY-NC-SA 4.0 code and CC-BY-NC 4.0 weights. FASHN https://github.com/fashn-AI/fashn-vton-1.5 lists Apache-2.0 with third-party licenses. Review exact releases and dependencies. Images travel through Vercel/ngrok transport. Access expiry is not guaranteed exact-time physical deletion while server is off. No security certification or completed penetration test claimed.');
 s=p.slides.add({width:1280,height:720});frame(s,'Live demonstration and team contributions',true);
 grid(s,['Member','Lead contribution'],[
 ['Usman and Abdurrehman','Clothing try-on, DeCo / FASHN integration'],
 ['Ayesha','Size recommendation and chart explanations'],
 ['Aleesha','Analytics and interpretation'],
 ['All four','Website integration']
 ],{top:155,height:290,widths:[420,724],dark:true,size:24});
 text(s,'Demo flow',68,480,1144,45,28,C.mint,true);
 text(s,'Customer upload → garment → generation → private history\nSize advice → retailer insights → QR / kiosk access',68,531,1144,90,26,C.white);
 note(s,'All four actual roles are user-reported. No invented contribution percentages. Begin generation earlier if time is limited, explain sizing and analytics while GPU works, then return to saved result. Ten-minute core rehearsal is an assumption because rubric has no slot duration. Use permitted demo accounts and tested input. If network fails, use local application. If inference fails, label recorded evidence clearly as recorded and continue other modules. User confirmed phone/shared kiosk flow on 6 December.');
 return {slides:p.slides.items.length};
}
export async function appendix({presentation:p}){
 let s=p.slides.add({width:1280,height:720});frame(s,'Appendix   Model choice and image metrics');
 pairs(s,[
 ['Why DeCo and FASHN','Different reviewed cases behave differently. Routing is rule-based and fallback is conditional.'],
 ['Why not StyleGAN','Generic image synthesis needs task-specific person and garment conditioning for this workflow.'],
 ['What to measure','Paired SSIM / PSNR and LPIPS, collection-level FID / KID, plus garment-focused human review.']
 ]);
 foot(s,'No controlled StyleGAN benchmark was run. Do not transfer external results to the AI-FIT pipeline.');
 note(s,'Sources https://github.com/NVlabs/stylegan2-ada-pytorch and official DeCo/FASHN implementations. GAN-based try-on is a valid alternative and can be fast. We chose task-specific pretrained assets, not a measured universal winner. SSIM/PSNR need a suitable aligned target person image wearing the target garment. Comparing an old-shirt input with a new-shirt output is not a fidelity benchmark. High background similarity can hide garment errors. FID/KID apply to suitable collections. Foundation weights were not trained or fine-tuned by the team.');
 s=p.slides.add({width:1280,height:720});frame(s,'Appendix   Cost and production planning',true);
 grid(s,['Cost driver','Planning requirement'],[
 ['GPU service','Benchmark runtime, acceptance rate and utilization on proposed hardware'],
 ['API database and storage','Budget persistence, private access, backups and image retention'],
 ['Transfer and operations','Include bandwidth, monitoring, support and applicable taxes'],
 ['Commercial use','Resolve model / asset rights before paid rollout']
 ],{height:350,widths:[390,754],dark:true,size:23});
 text(s,'Cost per accepted preview = scoped operating cost ÷ accepted previews',68,565,1144,65,27,C.white);
 foot(s,'AWS L4 / L40S were proposed options only. No verified deployed cloud bill or service price is claimed.',true);
 note(s,'Original source had AWS rates and PKR280/USD with four previews/hour. They were not deployed measurements or verified current quotes, so omitted from the decision slide. Future quotes need region, date, plan, GPU and non-GPU cost, transfer, taxes, utilization and accepted throughput. Do not treat theoretical GPU speed as a capacity promise.');
 s=p.slides.add({width:1280,height:720});frame(s,'Appendix   Rubric coverage and evidence');
 grid(s,['Rubric area','Where it is covered'],[
 ['Problem 5 + methodology 7','Problem, architecture and three module explanations'],
 ['Integration 8 + live demo 8','Recorded module examples, application workflow and fallback'],
 ['Validation 5 + business 5','Test scope, published baselines, limits and pilot proposal'],
 ['Presentation 6 + Q&A 4 + ethics 2','Team roles, appendix answers, privacy and model rights']
 ],{height:350,widths:[460,684],size:22});
 foot(s,'Source is the supplied COMSATS BDA FYP-II Industry Expert Evaluation Rubric. Total 50 marks.');
 note(s,'Primary rubric C:/Users/DELL/Downloads/FYP-II-Industry Expert Evaluation Rubric.docx. Project sources app.py, sizing.py, analytics.py, storage.py, gpu_service/local_windows.py and reports/CURRENT_PROJECT_STATUS_2026-12-07.json. Upstream https://arxiv.org/html/2511.18775v2 , https://github.com/Levinna/DeCo-VTON , https://fashn.ai/research/vton-1-5 , https://github.com/NVlabs/stylegan2-ada-pytorch . The rubric supplies marks, not a guaranteed grade. Each member should understand all three modules.');
 return {slides:p.slides.items.length};
}
export async function finish({presentation:p}){
 for(let i of [4,6,8]){
  const s=p.slides.getItem(i);
  for(const sh of [...s.shapes.items]){if(sh.text){}}
  if(i===4){
   const shapes=s.shapes.items.filter(x=>x.text?.toString?.().includes('Before: DeCo'));
   for(const sh of shapes)sh.text='Recorded lower-garment comparison from earlier project testing. Selected example only, with remaining detail differences.';
  }else{
   if(i===6){
    for(const im of s.images.items)im.position={left:350,top:150,width:710,height:475};
   }else{
    s.images.items[0].position={left:314,top:153,width:652,height:415};
    if(s.images.items[1])s.images.items[1].position={left:314,top:487,width:256,height:146};
   }
   foot(s,i===6?'Recorded size-advice interface. This screenshot does not establish physical-fitting accuracy.':'Recorded dashboard example. Displayed demo values are not measured commercial outcomes.',i===8);
  }
  note(s,(i===4?'Usman':i===6?'Ayesha':'Aleesha')+' | Brief recorded example. Screenshot retained from the supplied presentation. Demonstrate the current application live if available. This is not a newly generated benchmark. '+(i===4?'Do not infer universal fidelity or exact engine attribution from this selected comparison.':i===6?'Recommendations remain chart-based, with no validated fitting probability.':'Demo and recorded values do not establish real sales uplift, body-type ML segmentation or causal return reduction.'));
 }
 const old=p.slides.items.map(s=>s.id);
 p.slides.reorder([0,1,2,3,4,5,6,7,8,12,13,9,10,14,15,11,16,17,18].map(i=>old[i]));
 p.slides.getItem(0).speakerNotes.text='Usman | 20 seconds. Original cover, project branding and names retained. Academic industrial evaluation. Introduce the three modules and actual contribution. No new model-training claim.';
 const moduleOld=p.slides.getItem(7);
 const moduleNote=moduleOld.speakerNotes.text;
 const order=p.slides.items.map(s=>s.id);
 const fresh=p.slides.add({width:1280,height:720});
 frame(fresh,'Module 3   Store interaction analytics');
 pairs(fresh,[
 ['Interest','Try-on counts, popular products and categories, and size-interest distribution.'],
 ['Retail records','Store-scoped events and retailer-entered sales / return records.'],
 ['Decision support','Identify products or size charts to investigate, then compare with actual retail outcomes.']
 ]);
 foot(fresh,'Recorded or demo figures do not establish causal sales uplift, measured return reduction or demand forecasting.');
 note(fresh,moduleNote);
 p.slides.delete(moduleOld.id);
 order[7]=fresh.id;p.slides.reorder(order);
 for(let i=16;i<19;i++)p.slides.getItem(i).hidden=true;
 if(typeof p.render==='function')await p.render({montage:true});
 return {slides:p.slides.items.length,core:16,appendix:3};
}
