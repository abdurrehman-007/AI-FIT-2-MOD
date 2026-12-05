const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const out='tmp/evaluation/size-advisor';fs.mkdirSync(out,{recursive:true});
(async()=>{
 const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/module2_ui_server.py'],{windowsHide:true,stdio:'ignore'});
 let browser;
 try{
  let ready=false;
  for(let i=0;i<100;i++){try{if((await fetch('http://127.0.0.1:5012/api/bootstrap')).ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,150))}
  assert(ready,'Disposable UI server did not start');
  browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:5012');await page.locator('[data-view="size"]').click();
  const data=await (await page.request.get('http://127.0.0.1:5012/api/products?store=demo')).json();
  for(const category of ['upper','lower','overall']){
   await page.locator('#size-category').selectOption(category);
   await page.locator('#size-product').selectOption(data.products.find(p=>p.category===category).id);
   for(const [key,value] of Object.entries({height_feet:'5',height_inches:'8',weight:'65',chest:'38',waist:'32',hips:'40'})){
    if(await page.locator(`[name="${key}"]`).count())await page.locator(`[name="${key}"]`).fill(value);
   }
   await page.locator('[name="consent"]').check();await page.locator('#size-form button').click();
   await page.locator('.fit-advisor').waitFor();
   assert.match(await page.locator('.fit-advisor').innerText(),/Why this size\?/);
   assert.equal(await page.locator('.fit-advisor tbody tr').count(),category==='overall'?3:2);
   assert.equal(await page.locator('.size-alternative').count(),2);
   assert.match(await page.locator('.fit-advisor').innerText(),/Measurement check/);
   assert.match(await page.locator('#size-output').innerText(),/Fitting confidence unavailable/);
   assert.doesNotMatch(await page.locator('.fit-tag').innerText(),/Perfect/);
   await page.screenshot({path:`${out}/${category}-desktop.png`,fullPage:true});
  }
  // A response for old measurements must not replace the edited state.
  let release,arrived;
  const held=new Promise(r=>release=r),requested=new Promise(r=>arrived=r);
  await page.route('**/api/size',async route=>{const response=await route.fetch();arrived();await held;await route.fulfill({response});},{times:1});
  await page.locator('#size-form button').click();await requested;
  await page.locator('[name="waist"]').fill('33');
  assert.equal(await page.locator('#size-output .big').count(),0);
  const done=page.waitForResponse(r=>r.url().endsWith('/api/size'));
  release();await done;
  await page.waitForFunction(()=>!document.querySelector('#size-form button').disabled);
  assert.equal(await page.locator('#size-output .big').count(),0);
  assert.match(await page.locator('#size-output').innerText(),/Measurements updated/);
  await page.locator('#size-form button').click();await page.locator('.fit-advisor').waitFor();
  assert.equal(await page.locator('.fit-advisor tbody tr').filter({hasText:'Waist'}).locator('td').first().innerText(),'33');
  await page.setViewportSize({width:390,height:844});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.screenshot({path:`${out}/mobile.png`,fullPage:true});
  assert.deepEqual(errors,[]);
  const result={status:'passed',categories:['upper','lower','overall'],measurement_comparisons:true,alternatives:true,stale_response_blocked:true,mobile_width:390,browser_errors:errors};
  fs.writeFileSync(`${out}/browser-results.json`,JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 }finally{if(browser)await browser.close();server.kill();}
})().catch(e=>{console.error(e);process.exitCode=1});
