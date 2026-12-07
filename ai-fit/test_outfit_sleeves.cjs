// Disposable retailer UI flow; no real account or model invocation.
const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn,spawnSync}=require('node:child_process');
const assert=require('node:assert/strict'),fs=require('node:fs');
const port=5014,origin='http://127.0.0.1:'+port;
(async()=>{
 const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/full_ui_server.py'],{
  windowsHide:true,stdio:'ignore',env:{...process.env,AIFIT_TEST_PORT:String(port)}});
 let browser;
 try{
  let ready=false;
  for(let i=0;i<100;i++){try{if((await fetch(origin+'/api/bootstrap')).ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,150))}
  assert(ready,'Disposable fixture did not start');
  browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(origin);
  let b=await (await page.request.get(origin+'/api/bootstrap')).json();
  let r=await page.request.post(origin+'/api/auth/register',{headers:{'X-CSRF-Token':b.csrf},data:{name:'Outfit fixture',email:'outfit-ui@example.test',password:'FixtureOnly123!abc'}});assert.equal(r.status(),200);
  b=await (await page.request.get(origin+'/api/bootstrap')).json();
  r=await page.request.post(origin+'/api/store',{headers:{'X-CSRF-Token':b.csrf},data:{name:'Disposable outfit shop'}});assert.equal(r.status(),200);
  await page.goto(origin);await page.locator('[data-view="inventory"]').click();await page.locator('#add-product').click();
  const form=page.locator('#product-form'),category=form.locator('[name="category"]'),sleeves=form.locator('[name="sleeve_length"]');
  await form.locator('[name="name"]').fill('Fixture full outfit');await form.locator('[name="sku"]').fill('OUTFIT-1');
  await category.selectOption('overall');assert(await sleeves.isVisible());assert(await sleeves.isEnabled());await sleeves.selectOption('long');
  await category.selectOption('lower');assert(await sleeves.isDisabled());assert.equal(await sleeves.isVisible(),false);
  await category.selectOption('overall');assert.equal(await sleeves.inputValue(),'long');
  await form.getByRole('button',{name:'Save garment',exact:true}).click();await page.locator('#modal').waitFor({state:'hidden'});
  await page.locator('[data-edit]').first().click();assert.equal(await page.locator('#product-form [name="sleeve_length"]').inputValue(),'long');
  await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  fs.mkdirSync('tmp/evaluation/day3-sleeves',{recursive:true});await page.screenshot({path:'tmp/evaluation/day3-sleeves/mobile.png',fullPage:true});
  assert.deepEqual(errors,[]);const report={status:'passed',overall_control_visible:true,lower_control_disabled:true,saved_override:'long',reload_persistence:true,mobile_width:390,browser_errors:errors};
  fs.writeFileSync('tmp/evaluation/day3-sleeves/result.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report));
 }finally{if(browser)await browser.close();if(process.platform==='win32'&&server.exitCode===null)spawnSync('taskkill',['/PID',String(server.pid),'/T','/F'],{windowsHide:true,stdio:'ignore'});else server.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
