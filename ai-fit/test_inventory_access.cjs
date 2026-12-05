const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn}=require('node:child_process');const assert=require('node:assert/strict');const fs=require('node:fs');
(async()=>{
 const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/module2_ui_server.py'],{windowsHide:true,stdio:'ignore'});let browser;
 const origin='http://127.0.0.1:5012',out='tmp/evaluation/inventory-access';fs.mkdirSync(out,{recursive:true});
 try{
  let ready=false;for(let i=0;i<100;i++){try{if((await fetch(origin+'/api/bootstrap')).ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,150))}assert(ready);
  browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  const owner=await browser.newContext({viewport:{width:1440,height:1000}}),page=await owner.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(origin);
  let b=await (await page.request.get(origin+'/api/bootstrap')).json();
  let r=await page.request.post(origin+'/api/auth/register',{headers:{'X-CSRF-Token':b.csrf},data:{email:'inventory-owner@example.test',name:'Inventory tester',password:'Inventory-test-123!'}});assert.equal(r.status(),200);
  b=await (await page.request.get(origin+'/api/bootstrap')).json();
  r=await page.request.post(origin+'/api/store',{headers:{'X-CSRF-Token':b.csrf},data:{name:'Disposable inventory store'}});assert.equal(r.status(),200);const store=(await r.json()).store;
  const products=[];
  for(const [name,sku,category] of [['Green Shirt','SHIRT001','upper'],['Classic Jeans','JEAN002','lower'],['Evening Dress','FULL003','overall'],['Green Jacket','JKT004','upper']]){
   r=await page.request.post(origin+'/api/products',{headers:{'X-CSRF-Token':b.csrf},data:{name,sku,category,price:100,stock:3,sizes:['S','M','L']}});assert.equal(r.status(),200);products.push((await r.json()).product);
  }
  await page.goto(origin);await page.locator('[data-view="inventory"]').click();await page.locator('#inventory-count').waitFor();
  assert.match(await page.locator('#inventory-count').innerText(),/4 of 4/);
  await page.locator('#inventory-search').fill('gReEn');assert.equal(await page.locator('[data-edit]').count(),2);
  await page.locator('[data-inventory-filter="lower"]').click();assert.match(await page.locator('#inventory-rows').innerText(),/No garments match/);
  await page.locator('#inventory-search').fill('jean002');assert.equal(await page.locator('[data-edit]').count(),1);
  await page.locator('[data-edit]').click();assert.equal(await page.locator('#product-form [name="sku"]').inputValue(),'JEAN002');
  await page.locator('#product-form [name="name"]').fill('Updated Jeans');await page.locator('#product-form button').click();await page.locator('#modal').waitFor({state:'hidden'});
  await page.waitForFunction(()=>document.querySelector('#inventory-rows')?.textContent.includes('Updated Jeans'));
  assert.equal(await page.locator('#inventory-search').inputValue(),'jean002');
  await page.locator('#clear-inventory-filters').click();
  for(const [category,count] of [['upper',2],['lower',1],['overall',1],['all',4]]){await page.locator(`[data-inventory-filter="${category}"]`).click();assert.equal(await page.locator('[data-edit]').count(),count)}
  await page.screenshot({path:out+'/inventory-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.screenshot({path:out+'/inventory-mobile.png',fullPage:true});
  const guestContext=await browser.newContext(),guest=await guestContext.newPage();guest.on('pageerror',e=>errors.push(e.message));
  await guest.goto(origin+'/?store='+store.id);await guest.locator('#generate').waitFor();
  await page.locator('[data-view="qr"]').click();await page.locator('#store-access-toggle').waitFor();assert.equal(await page.locator('#store-access-toggle').getAttribute('aria-checked'),'true');
  await page.locator('#store-access-toggle').click();await page.waitForFunction(()=>document.querySelector('#store-access-toggle')?.getAttribute('aria-checked')==='false');
  assert.equal(await page.locator('.qr').count(),0);assert.equal(await page.locator('a[href^="/kiosk"]').count(),0);
  await page.screenshot({path:out+'/access-off-mobile.png',fullPage:true});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await guest.getByRole('heading',{name:'Customer access is paused.'}).waitFor({timeout:12000});
  assert.equal((await guest.request.get(origin+'/api/qr/'+store.id)).status(),403);
  assert.equal((await guest.request.get(origin+'/kiosk?store='+store.id)).status(),403);
  const gb=await (await guest.request.get(origin+'/api/bootstrap')).json();
  r=await guest.request.post(origin+'/api/size',{headers:{'X-CSRF-Token':gb.csrf},data:{product:products[0].id,consent:true,units:'in',height_feet:5,height_inches:8,weight:65,chest:38,waist:32}});assert.equal(r.status(),403);
  await page.reload();await page.locator('[data-view="qr"]').click();await page.waitForFunction(()=>document.querySelector('#store-access-toggle')?.getAttribute('aria-checked')==='false');
  await page.locator('#store-access-toggle').click();await page.waitForFunction(()=>document.querySelector('#store-access-toggle')?.getAttribute('aria-checked')==='true');
  await page.setViewportSize({width:1440,height:1000});await page.screenshot({path:out+'/access-on-desktop.png',fullPage:true});
  await guest.reload();await guest.locator('#generate').waitFor();assert.equal((await guest.request.get(origin+'/api/qr/'+store.id)).status(),200);
  assert.deepEqual(errors,[]);
  const result={status:'passed',inventory_name_sku_search:true,combined_filters:true,filtered_edit:true,all_categories:true,access_toggle_persists:true,old_page_paused:true,server_blocks_qr_kiosk_size:true,reopen_same_link:true,mobile_width:390,browser_errors:errors};fs.writeFileSync(out+'/browser-results.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 }finally{if(browser)await browser.close();server.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
