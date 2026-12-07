// HTTPS phone/tablet browser flows against a disposable fixture. GPU is mocked.
const {chromium,devices}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs'),assert=require('node:assert/strict');
const port=5015,local='http://127.0.0.1:'+port,publicOrigin='https://mobile.example.com';
const out='tmp/evaluation/mobile-qr';fs.mkdirSync(out,{recursive:true});
(async()=>{
 const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/full_ui_server.py'],{windowsHide:true,stdio:'ignore',env:{...process.env,AIFIT_TEST_PORT:String(port)}});
 let browser;
 try{
  let ready=false;for(let i=0;i<100;i++){try{if((await fetch(local+'/api/bootstrap')).ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,150))}assert(ready);
  browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  const owner=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];owner.on('pageerror',e=>errors.push(e.message));
  await owner.goto(local);
  async function ownerPost(path,data){const b=await (await owner.request.get(local+'/api/bootstrap')).json();return owner.request.post(local+'/api'+path,{headers:{'X-CSRF-Token':b.csrf},data})}
  assert.equal((await ownerPost('/auth/register',{name:'QR fixture owner',email:'qr-owner@example.test',password:'FixtureOnly123!abc'})).status(),200);
  const st=await (await ownerPost('/store',{name:'Mobile QR fixture shop'})).json();
  const fixture=await (await owner.request.get(local+'/test-fixture')).body();let b=await (await owner.request.get(local+'/api/bootstrap')).json();
  let r=await owner.request.post(local+'/api/uploads',{headers:{'X-CSRF-Token':b.csrf},multipart:{kind:'garment',consent:'true',file:{name:'fixture.jpg',mimeType:'image/jpeg',buffer:fixture}}});assert.equal(r.status(),200);const image=(await r.json()).id;
  r=await ownerPost('/products',{name:'QR fixture garment',sku:'QR-1',category:'upper',price:1000,stock:5,sizes:['S','M','L'],image});assert.equal(r.status(),200);const product=(await r.json()).product;
  await owner.goto(local);await owner.locator('[data-view="qr"]').click();await owner.locator('#mobile-store-link').waitFor();
  const mobileUrl=await owner.locator('#mobile-store-link').inputValue(),kioskUrl=await owner.locator('#open-kiosk-link').getAttribute('href');
  assert.equal(mobileUrl,publicOrigin+'/?store='+st.store.id);assert.equal(kioskUrl,publicOrigin+'/kiosk?store='+st.store.id);
  assert.doesNotMatch(await owner.locator('#content').innerText(),/Use the same Wi-Fi/);
  await owner.evaluate(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>window.fixtureCopied=text}}));await owner.locator('#copy-mobile-link').click();assert.equal(await owner.evaluate(()=>window.fixtureCopied),mobileUrl);
  await owner.screenshot({path:out+'/owner-qr.png',fullPage:true});
  async function mobileContext(device){const context=await browser.newContext({...devices[device]});await context.route(publicOrigin+'/**',async route=>{const u=new URL(route.request().url());const response=await route.fetch({url:local+u.pathname+u.search});await route.fulfill({response})});return context}
  async function account(page,action,email){return page.evaluate(async({action,email})=>{const b=await(await fetch('/api/bootstrap')).json();const r=await fetch('/api/auth/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':b.csrf},body:JSON.stringify({name:'Mobile fixture customer',email,password:'FixtureOnly123!abc'})});return r.status},{action,email})}
  const phoneContext=await mobileContext('iPhone 13'),phone=await phoneContext.newPage();phone.on('pageerror',e=>errors.push(e.message));await phone.goto(mobileUrl);await phone.locator('[data-product]').first().waitFor();
  assert.equal(await phone.locator('#store-select').inputValue(),st.store.id);assert(await phone.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.equal(await account(phone,'register','qr-customer@example.test'),200);await phone.reload();await phone.locator('[data-product]').first().waitFor();
  await phone.locator('#photo-consent').check();await phone.locator('#photo-input').setInputFiles({name:'fixture-person.jpg',mimeType:'image/jpeg',buffer:fixture});await phone.locator('#remove-photo').waitFor();await phone.locator('#generate').click();await phone.locator('#share-result').waitFor();
  const history=await phone.evaluate(async()=>({status:(await fetch('/api/tryon-history')).status,data:await(await fetch('/api/tryon-history')).json()}));assert.equal(history.status,200);assert.equal(history.data.history.length,1);
  await phone.screenshot({path:out+'/phone-result.png',fullPage:true});
  await owner.locator('#store-access-toggle').click();await owner.getByRole('heading',{name:'Customer access is off',exact:true}).waitFor();
  await phone.getByRole('heading',{name:'Customer access is paused.',exact:true}).waitFor({timeout:15000});
  const blocked=await phone.evaluate(async({id,sid})=>{const b=await(await fetch('/api/bootstrap')).json();return{qr:(await fetch('/api/qr/'+sid)).status,size:(await fetch('/api/size',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':b.csrf},body:JSON.stringify({product:id,consent:true})})).status}},{id:product.id,sid:st.store.id});assert.equal(blocked.qr,403);assert.equal(blocked.size,403);
  await owner.locator('#store-access-toggle').click();await owner.getByRole('heading',{name:'Customer access is on',exact:true}).waitFor();await phone.reload();await phone.locator('[data-product]').first().waitFor();assert.equal(await owner.locator('#mobile-store-link').inputValue(),mobileUrl);
  const tabletContext=await mobileContext('iPad Mini'),tablet=await tabletContext.newPage();tablet.on('pageerror',e=>errors.push(e.message));await tablet.goto(kioskUrl);assert.equal(await account(tablet,'login','qr-customer@example.test'),200);await tablet.reload();await tablet.locator('#reset-kiosk').waitFor();
  await tablet.locator('#photo-consent').check();await tablet.locator('#photo-input').setInputFiles({name:'fixture-person.jpg',mimeType:'image/jpeg',buffer:fixture});await tablet.locator('#remove-photo').waitFor();await tablet.locator('#generate').click();await tablet.locator('#share-result').waitFor();
  const prior=await tablet.evaluate(async()=>{const d=await(await fetch('/api/tryon-history')).json();return d.history[0].url});assert(prior);
  await tablet.locator('#reset-kiosk').click();await tablet.locator('#kiosk-signin').waitFor();assert.equal(await tablet.evaluate(async()=>(await fetch('/api/tryon-history')).status),401);assert.equal(await tablet.locator('[data-history-use]').count(),0);
  assert.equal(await account(tablet,'register','qr-next-customer@example.test'),200);await tablet.reload();const next=await tablet.evaluate(async old=>({history:await(await fetch('/api/tryon-history')).json(),oldImage:(await fetch(old)).status}),prior);assert.deepEqual(next.history.history,[]);assert([401,403,404].includes(next.oldImage));assert(await tablet.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await tablet.screenshot({path:out+'/tablet-next-customer.png',fullPage:true});assert.deepEqual(errors,[]);
  const report={status:'passed',public_mobile_and_kiosk_urls:true,phone_viewport:390,tablet_viewport:768,cross_origin_browser_fixture:true,guest_catalog:true,customer_signin_upload_history:true,access_off_blocks_old_links:true,same_link_restored_on_enable:true,kiosk_logout_and_next_customer_isolated:true,gpu:'mocked for browser flow',physical_mobile_data_test:'requires user phone',browser_errors:errors};fs.writeFileSync(out+'/result.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report));
 }finally{if(browser)await browser.close();if(process.platform==='win32'&&server.exitCode===null)spawnSync('taskkill',['/PID',String(server.pid),'/T','/F'],{windowsHide:true,stdio:'ignore'});else server.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
