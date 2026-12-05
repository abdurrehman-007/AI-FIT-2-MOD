const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn}=require('node:child_process');const assert=require('node:assert/strict');const fs=require('node:fs');
(async()=>{const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/full_ui_server.py'],{windowsHide:true,stdio:'ignore'});let browser;
try{
 for(let i=0;i<100;i++){try{if((await fetch('http://127.0.0.1:5013/api/bootstrap')).ok)break}catch{}await new Promise(r=>setTimeout(r,150));}
 browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 const page=await browser.newPage({baseURL:'http://127.0.0.1:5013',viewport:{width:1440,height:1050}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/');await page.getByRole('heading',{name:'Your next look, made personal.'}).waitFor();
 assert.equal(await page.evaluate(()=>getComputedStyle(document.documentElement).getPropertyValue('--green').trim()),'#a95134');
 let b=await (await page.request.get('/api/bootstrap')).json();
 let r=await page.request.post('/api/auth/register',{headers:{'X-CSRF-Token':b.csrf},data:{name:'History tester',email:'history-ui@example.test',password:'LongPass123!abc'}});assert.equal(r.status(),200);
 b=await (await page.request.get('/api/bootstrap')).json();const headers={'X-CSRF-Token':b.csrf};r=await page.request.post('/api/store',{headers,data:{name:'Warm Editorial Studio'}});assert.equal(r.status(),200);
 const fixture=await (await page.request.get('/test-fixture')).body();r=await page.request.post('/api/uploads',{headers,multipart:{kind:'garment',consent:'true',file:{name:'garment.jpg',mimeType:'image/jpeg',buffer:fixture}}});const image=(await r.json()).id;
 const ids=[];for(const [category,name] of [['upper','Everyday shirt'],['lower','Tailored trousers']]){r=await page.request.post('/api/products',{headers,data:{name,sku:name,category,price:2500,stock:3,sizes:['S','M','L'],image}});assert.equal(r.status(),200);ids.push((await r.json()).product.id);}
 await page.goto('/');await page.locator(`[data-product="${ids[0]}"]`).click();await page.locator('#photo-consent').check();await page.locator('#photo-input').setInputFiles({name:'person.jpg',mimeType:'image/jpeg',buffer:fixture});await page.locator('#remove-photo').waitFor();
 let accepted=page.waitForResponse(r=>r.url().endsWith('/api/tryon')&&r.request().method()==='POST');await page.locator('#generate').click();assert.equal((await accepted).status(),202);await page.locator('#share-result').waitFor();await page.locator('[data-history-use]').first().waitFor();
 assert.equal(await page.locator('.photo-panel .photo-history').count(),1);
 const first=(await (await page.request.get('/api/tryon-history')).json()).history[0];const reuseResponse=page.waitForResponse(r=>r.url().endsWith('/api/tryon-history/'+first.id+'/use'));
 await page.locator('[data-history-use]').first().click();const reused=await (await reuseResponse).json();await page.waitForFunction(id=>document.querySelector('#drop-zone img')?.src.endsWith('/media/'+id),reused.id);
 assert.notEqual(reused.id,first.id);assert.equal(reused.source_result,first.id);
 await page.locator(`[data-product="${ids[1]}"]`).click();await page.locator('#generate').click();await page.locator('#share-result').waitFor();await page.waitForFunction(()=>document.querySelectorAll('[data-history-use]').length===2);
 const history=await (await page.request.get('/api/tryon-history')).json();assert.deepEqual(new Set(history.history.map(r=>r.category)),new Set(['upper','lower']));
 await page.reload();await page.waitForFunction(()=>document.querySelectorAll('[data-history-use]').length===2);await page.screenshot({path:'reports/warm-editorial-history-desktop.png',fullPage:true});
 await page.setViewportSize({width:390,height:844});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);await page.screenshot({path:'reports/warm-editorial-history-mobile.png',fullPage:true});
 await page.locator('[data-history-delete]').first().click();await page.waitForFunction(()=>document.querySelectorAll('[data-history-use]').length===1);await page.locator('#logout').click();await page.waitForFunction(()=>document.querySelector('#signin')&&document.querySelectorAll('[data-history-use]').length===0);
 assert.deepEqual(errors,[]);fs.writeFileSync('reports/warm-editorial-history-check.json',JSON.stringify({status:'passed',theme:'Warm Editorial',history_persists_reload:true,reuse_for_new_category:true,private_after_logout:true,mobile_overflow:false,gpu:'mocked; functional flow only'},null,2));console.log('PASS: warm theme, async generation, private persisted history, reuse for another category, removal, mobile layout, logout.');
}finally{if(browser)await browser.close();server.kill();}})().catch(e=>{console.error(e);process.exitCode=1});
