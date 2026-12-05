const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn}=require('node:child_process');const assert=require('node:assert/strict');const fs=require('node:fs');
(async()=>{
 const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/module2_ui_server.py'],{windowsHide:true,stdio:'ignore'});let browser;
 const out='tmp/evaluation/chart-references';fs.mkdirSync(out,{recursive:true});
 try{
  let ready=false;for(let i=0;i<100;i++){try{if((await fetch('http://127.0.0.1:5012/api/bootstrap')).ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,150))}assert(ready);
  browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1050}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:5012');
  let b=await (await page.request.get('http://127.0.0.1:5012/api/bootstrap')).json();
  let response=await page.request.post('http://127.0.0.1:5012/api/auth/register',{headers:{'X-CSRF-Token':b.csrf},data:{email:'reference-ui@example.test',name:'Reference tester',password:'ReferenceTest-123!'}});assert.equal(response.status(),200);
  b=await (await page.request.get('http://127.0.0.1:5012/api/bootstrap')).json();
  response=await page.request.post('http://127.0.0.1:5012/api/store',{headers:{'X-CSRF-Token':b.csrf},data:{name:'Disposable chart reference store'}});assert.equal(response.status(),200);
  const store=(await response.json()).store;
  const presets=(await (await page.request.get('http://127.0.0.1:5012/api/chart-presets')).json()).presets;
  const products=[];
  await page.goto('http://127.0.0.1:5012');await page.locator('[data-view="inventory"]').click();
  for(const [category,profile] of [['upper','lcwaikiki-men'],['lower','lcwaikiki-women'],['overall','lcwaikiki-men']]){
   await page.locator('#add-product').click();
   await page.locator('#product-form [name="name"]').fill('Reference '+category);await page.locator('#product-form [name="sku"]').fill('ref-'+category);
   await page.locator('#product-form [name="category"]').selectOption(category);
   await page.locator(`#product-form option[value="${profile}"]`).waitFor({state:'attached'});
   await page.locator('#product-form [name="size_chart_profile"]').selectOption(profile);
   assert.match(await page.locator('#product-chart-scope').innerText(),/General body targets/);
   await page.locator('#product-form [name="sizes"]').fill('XS|S|M|L|XL|XXL');
   const saved=page.waitForResponse(r=>r.url().endsWith('/api/products')&&r.request().method()==='POST');
   await page.locator('#product-form button').click();response=await saved;assert.equal(response.status(),200);
   products.push({...(await response.json()).product,profile});await page.locator('#modal').waitFor({state:'hidden'});
  }
  // Editing a product retains the selected profile after its asynchronous options load.
  await page.locator(`[data-edit="${products[0].id}"]`).click();
  await page.locator('#product-form option[value="lcwaikiki-women"]').waitFor({state:'attached'});
  assert.equal(await page.locator('#product-form [name="size_chart_profile"]').inputValue(),products[0].profile);
  await page.locator('#close-modal').click();
  await page.locator('[data-view="size"]').click();
  for(const product of products){
   const target=presets.find(p=>p.id===product.profile).charts[product.category].M;
   await page.locator('#size-category').selectOption(product.category);await page.locator('#size-product').selectOption(product.id);
   for(const [key,value] of Object.entries({height_feet:5,height_inches:8,weight:65,...target}))await page.locator(`[name="${key}"]`).fill(String(Number(Number(value).toFixed(2))));
   await page.locator('[name="consent"]').check();await page.locator('#size-form button').click();await page.locator('.fit-advisor').waitFor();
   assert.equal(await page.locator('#size-output .big').innerText(),'M');
   assert.match(await page.locator('#size-output').innerText(),/LC Waikiki/);
   assert.equal(await page.locator('#size-output a').getAttribute('href'),'https://www.lcwaikiki.rs/en/static/sizechart');
   await page.screenshot({path:`${out}/${product.category}.png`,fullPage:true});
  }
  const after=(await (await page.request.get('http://127.0.0.1:5012/api/products?store='+store.id)).json()).store;
  assert.deepEqual(after.charts,store.charts);
  await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.screenshot({path:`${out}/mobile.png`,fullPage:true});assert.deepEqual(errors,[]);
  const result={status:'passed',product_assignment:true,profile_persists:true,categories:['upper','lower','overall'],source_shown:true,store_charts_unchanged:true,mobile_width:390,browser_errors:errors};
  fs.writeFileSync(`${out}/browser-results.json`,JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 }finally{if(browser)await browser.close();server.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
