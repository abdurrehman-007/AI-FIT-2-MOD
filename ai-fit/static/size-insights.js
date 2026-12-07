/* Customer-facing sizing and store activity controls. */
function garmentPicker(products,id){
 const chosen=products.find(p=>p.id===id);
 return `<div class="field full garment-picker"><strong>Garment</strong><input type="hidden" name="product" id="size-product" value="${esc(chosen?.id||'')}"><details id="size-picker"><summary aria-label="Choose garment">${esc(chosen?.name||'No garments in this category')}</summary><label>Search garments<input type="search" id="size-search" autocomplete="off" placeholder="Type a garment name or SKU"></label><div class="picker-layout"><div class="picker-options" aria-label="Matching garments"></div><figure id="picker-preview"></figure></div></details></div>`;
}
function bindGarmentPicker(products,id,choose){
 const box=$('#size-picker'),input=$('#size-search'),options=box.querySelector('.picker-options'),preview=$('#picker-preview');
 const show=p=>{preview.innerHTML=p?`${p.image?productArt(p):'<span>No product photo</span>'}<figcaption>${esc(p.name)}</figcaption>`:''};
 const draw=()=>{const q=input.value.toLowerCase().trim();const list=products.filter(p=>(p.name+' '+(p.sku||'')).toLowerCase().includes(q));
 options.innerHTML=list.map(p=>`<button type="button" data-garment="${esc(p.id)}" aria-pressed="${p.id===id}">${esc(p.name)}</button>`).join('')||'<p>No matching garments.</p>';
 show(list.find(p=>p.id===id)||list[0]);for(const b of options.querySelectorAll('button')){const p=list.find(p=>p.id===b.dataset.garment);b.onpointerenter=b.onfocus=()=>show(p);b.onclick=()=>{choose(p.id);document.querySelector('#size-picker summary')?.focus()}}};
 box.ontoggle=()=>{if(box.open)input.focus()};input.oninput=draw;input.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();options.querySelector('button')?.focus()}};
 box.onkeydown=e=>{if(e.key==='Escape'){e.preventDefault();box.open=false;box.querySelector('summary').focus()}};draw();
}
const fitOrder=['XS','S','M','L','XL','XXL'];
function chartReading(values,row){
 const keys=Object.keys(values).filter(k=>Number.isFinite(row[k])),g=keys.filter(k=>!['inseam','sleeve'].includes(k));
 const gap=k=>Math.round((row[k]-values[k])*100)/100;
 const tight=g.filter(k=>gap(k)<-.2),loose=g.filter(k=>gap(k)>1.2),very=g.filter(k=>gap(k)>=4);
 const bits=[];const names=a=>a.map(k=>(sizeLabels[k]||k).toLowerCase()).join(' and ');
 if(tight.length)bits.push('May feel tight at the '+names(tight)+'.');
 if(loose.length){const baggy=very.length>=2&&!tight.length;bits.push(baggy?'May look baggy around the '+names(very)+'.':'May feel loose at the '+names(loose)+'.')}
 if(!bits.length)bits.push('Likely to sit close to your measurements.');
 for(const k of keys.filter(k=>['inseam','sleeve'].includes(k)&&Math.abs(gap(k))>1))bits.push((k==='sleeve'?'Sleeves':'Trouser legs')+(gap(k)>0?' may run long.':' may run short.'));
 return {tight,loose,text:bits.join(' ')};
}
function chartSummary(values,chart,sizes,choice,source){
 const keys=Object.keys(values),g=keys.filter(k=>!['sleeve','inseam'].includes(k));
 const pick=v=>{const fitting=sizes.filter(s=>g.every(k=>v[k]<=chart[s][k]+.2));return [...(fitting.length?fitting:sizes)].sort((a,b)=>{const dist=s=>keys.reduce((n,k)=>n+((v[k]-chart[s][k])/(g.includes(k)?1:2))**2,0);return dist(a)-dist(b)||fitOrder.indexOf(a)-fitOrder.indexOf(b)})[0]};
 const read=chartReading(values,chart[choice]),outside=read.tight.length||sizes.every(s=>g.every(k=>chart[s][k]-values[k]>1.2));
 const changes=[...keys.map(k=>[k]),keys].some(group=>[-.5,.5].some(delta=>{const v={...values};for(const k of group)v[k]=Math.max(sizeLimits[k][0],Math.min(sizeLimits[k][1],v[k]+delta));return pick(v)!==choice}));
 const limited=/illustrative|legacy|general reference/i.test(source||'');
 const [rating,why]=outside?['Low','No close match in the available sizes. Check the measurements with the retailer.']:changes?['Moderate','A half-inch measurement change can alter the recommended size.']:limited?['Moderate','The recommendation is stable, but the chart is a general reference.']:sizes.length===1?['Moderate','Only one available size could be compared.']:read.loose.length?['Moderate','The size accommodates you, with room around some measurements.']:['High','Your measurements closely match and the same size was selected in all half-inch checks.'];
 return {pick,reading:read.text,confidence:`<p class="chart-confidence"><strong>Fit confidence from the chart: ${rating}</strong><br>${why} Fabric and cut can change the actual fit.</p>`,alternatives:sizes.filter(s=>s!==choice).map(s=>`<div class="size-alternative"><b>${esc(s)}</b><p>${esc(chartReading(values,chart[s]).text)}</p></div>`).join('')};
}
function summaryForResult(r){return chartSummary(Object.fromEntries(r.advice.dimensions.map(d=>[d.field,d.measurement])),Object.fromEntries(r.comparisons.map(c=>[c.size,c])),r.comparisons.filter(c=>c.available).map(c=>c.size),r.size,r.chart_status)}
function activityPanel(){return `<section class="panel section-space"><div class="panel-head"><h2>Store activity log</h2><label>Events <select id="activity-kind"><option value="all">All events</option><option value="login">Customer sign-ins</option><option value="tryon">Try-ons</option><option value="sale">Sales</option><option value="return">Returns</option></select></label></div><div class="table-wrap"><table><thead><tr><th>Event</th><th>Date and time (Pakistan)</th><th>Customer</th><th>Reference / Try-on ID</th></tr></thead><tbody id="activity-body"></tbody></table></div><div class="panel-body toolbar"><button id="activity-prev">Previous</button><span id="activity-page" role="status"></span><button id="activity-next">Next</button></div></section>`}
function bindActivity(days){const body=$('#activity-body'),sel=$('#activity-kind'),prev=$('#activity-prev'),next=$('#activity-next'),label=$('#activity-page');let page=1,seq=0;
 const load=async()=>{const n=++seq;prev.disabled=next.disabled=true;try{const r=await api('/analytics/activity?days='+days+'&page='+page+'&kind='+sel.value);if(n!==seq||!body.isConnected)return;
 const fmt=new Intl.DateTimeFormat('en-GB',{dateStyle:'medium',timeStyle:'medium',timeZone:'Asia/Karachi'});
 body.innerHTML=r.rows.map(e=>`<tr><td>${esc(({login:'Customer sign-in',tryon:'Try-on',sale:'Sale',return:'Return'})[e.kind])}</td><td>${esc(fmt.format(new Date(e.time*1000)))}</td><td>${e.customer?esc(e.customer.name)+'<br>'+esc(e.customer.email):'—'}</td><td>${esc(e.reference||e.tryon||e.id)}${e.reference&&e.tryon?'<br>Try-on '+esc(e.tryon):''}</td></tr>`).join('')||'<tr><td colspan="4">No matching events in this period.</td></tr>';
 label.textContent='Page '+page+' of '+r.pages;prev.disabled=page<=1;next.disabled=page>=r.pages}catch(e){if(n===seq&&body.isConnected)label.textContent=e.message}};
 sel.onchange=()=>{page=1;load()};prev.onclick=()=>{page--;load()};next.onclick=()=>{page++;load()};load();
}
