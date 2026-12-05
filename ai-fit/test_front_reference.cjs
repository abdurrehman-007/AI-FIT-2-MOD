const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn}=require('node:child_process');const assert=require('node:assert/strict');
(async()=>{const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/full_ui_server.py'],{windowsHide:true,stdio:'ignore'});let browser;
try{
 for(let i=0;i<100;i++){try{if((await fetch('http://127.0.0.1:5013/api/bootstrap')).ok)break}catch{}await new Promise(r=>setTimeout(r,150));}
 browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 const page=await browser.newPage({baseURL:'http://127.0.0.1:5013'});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:5013');let b=await (await page.request.get('/api/bootstrap')).json();
 let r=await page.request.post('/api/auth/register',{headers:{'X-CSRF-Token':b.csrf},data:{name:'Reference tester',email:'front-reference@example.test',password:'LongPass123!abc'}});assert.equal(r.status(),200);
 b=await (await page.request.get('/api/bootstrap')).json();const headers={'X-CSRF-Token':b.csrf};const fixture=await (await page.request.get('/test-fixture')).body();
 r=await page.request.post('/api/store',{headers,data:{name:'Reference test store'}});assert.equal(r.status(),200);
 r=await page.request.post('/api/uploads',{headers,multipart:{kind:'garment',consent:'true',file:{name:'fixture.jpg',mimeType:'image/jpeg',buffer:fixture}}});assert.equal(r.status(),200);const image=(await r.json()).id;
 async function product(name,view){const r=await page.request.post('/api/products',{headers,data:{name,sku:name,category:'upper',price:1000,stock:2,sizes:['M'],image,reference_view:view,sleeve_length:'short',surface:'plain'}});assert.equal(r.status(),200);return (await r.json()).product.id;}
 await product('Back reference','back');await page.goto('http://127.0.0.1:5013');
 const back=page.locator('[data-product]').filter({hasText:'Back reference'});await back.waitFor();assert.equal(await back.isDisabled(),true);assert.match(await back.innerText(),/Front photo needed/);assert.equal(await page.locator('#generate').isDisabled(),true);
 const frontId=await product('Front reference','front');await page.reload();const front=page.locator('[data-product]').filter({hasText:'Front reference'});await front.waitFor();assert.equal(await front.isDisabled(),false);assert.equal(await front.getAttribute('aria-pressed'),'true');assert.equal(await back.isDisabled(),true);
 await page.locator('[data-view="inventory"]').click();await page.locator(`[data-edit="${frontId}"]`).click();assert.equal(await page.locator('[name="sleeve_length"]').inputValue(),'short');assert.equal(await page.locator('[name="surface"]').inputValue(),'plain');await page.locator('[name="sleeve_length"]').selectOption('long');await page.locator('[name="surface"]').selectOption('patterned');await page.locator('#product-form button.primary').click();await page.locator('#modal').waitFor({state:'hidden'});await page.locator(`[data-edit="${frontId}"]`).click();assert.equal(await page.locator('[name="sleeve_length"]').inputValue(),'long');assert.equal(await page.locator('[name="surface"]').inputValue(),'patterned');assert.deepEqual(errors,[]);
 console.log('PASS: back-only reference disabled, clear reason shown, all-back catalog safe, front reference auto-selected.');
}finally{if(browser)await browser.close();server.kill();}})().catch(e=>{console.error(e);process.exitCode=1});
