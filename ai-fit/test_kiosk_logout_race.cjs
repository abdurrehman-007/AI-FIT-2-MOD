const {chromium}=require(process.env.AIFIT_PLAYWRIGHT||'playwright');
const {spawn,spawnSync}=require('node:child_process');const assert=require('node:assert/strict');const fs=require('node:fs');
(async()=>{
 const port=5019,origin='http://127.0.0.1:'+port;
 const server=spawn('.gpu-runtime/Scripts/python.exe',['-B','scripts/full_ui_server.py'],{env:{...process.env,AIFIT_TEST_PORT:String(port)},windowsHide:true,stdio:'ignore'});let browser;
 try{
  for(let i=0;i<100;i++){try{if((await fetch(origin+'/api/bootstrap')).ok)break}catch{}await new Promise(r=>setTimeout(r,100));}
  browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});const page=await browser.newPage();
  const api=page.request;let b=await(await api.get(origin+'/api/bootstrap')).json();let r=await api.post(origin+'/api/auth/register',{headers:{'X-CSRF-Token':b.csrf},data:{name:'Kiosk race test',email:'kiosk-race@example.test',password:'FixtureOnly123!abc'}});assert.equal(r.status(),200);
  let release,observed;const gate=new Promise(r=>release=r),started=new Promise(r=>observed=r);let refreshedCookie=false;
  await page.route('**/api/tryon-history?*',async route=>{const response=await route.fetch();refreshedCookie=Boolean(response.headers()['set-cookie']);observed();await gate;await route.fulfill({response}).catch(()=>{});});
  await page.goto(origin+'/kiosk');await started;await page.locator('#reset-kiosk').click();await page.locator('#kiosk-signin').waitFor();release();await page.waitForTimeout(300);
  assert.equal(refreshedCookie,false,'Read-only history must not renew the signed-in cookie');b=await(await api.get(origin+'/api/bootstrap')).json();assert.equal(b.user,null);await page.locator('#kiosk-signin').click();await page.locator('#account-password').waitFor();
  fs.writeFileSync('reports/kiosk-logout-race-check.json',JSON.stringify({status:'passed',late_history_cannot_restore_login:true,sign_in_available_after_end_session:true,gpu:'mocked isolated fixture'},null,2));console.log('PASS: delayed history cannot restore kiosk login; next user can sign in.');
 }finally{if(browser)await browser.close();if(process.platform==='win32'&&server.exitCode===null)spawnSync('taskkill',['/PID',String(server.pid),'/T','/F'],{windowsHide:true,stdio:'ignore'});else server.kill();}
})().catch(e=>{console.error(e);process.exitCode=1});
