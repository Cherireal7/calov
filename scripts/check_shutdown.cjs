const {_electron}=require('../.venv/lib/python3.12/site-packages/playwright/driver/package');
const path=require('node:path');
(async()=>{
 const app=await _electron.launch({executablePath:path.resolve('desktop/node_modules/electron/dist/Electron.app/Contents/MacOS/Electron'),args:[path.resolve('desktop')]});
 const page=await app.firstWindow();await page.waitForSelector('#shutdown',{state:'attached'});
 await page.locator('#mute').filter({hasText:'Mute microphone'}).waitFor({timeout:15000});await page.locator('#mute').click();
 await page.waitForSelector('#mute-banner:not([hidden])');
 if(await page.locator('#mic-test').count())throw Error('Test control remains');
 await page.reload();await page.waitForSelector('#mute-banner:not([hidden])');
 await page.locator('summary').click();
 const closed=app.waitForEvent('close',{timeout:20000});
 await page.locator('#shutdown').click();await closed;
 let backendAlive=false;try{await fetch('http://127.0.0.1:8765/');backendAlive=true;}catch{}
 if(backendAlive)throw Error('Backend still running');
 const running=await(await fetch('http://127.0.0.1:11434/api/ps')).json();
 if(running.models.some(m=>m.name==='qwen3:4b'))throw Error('Calov model still loaded');
 console.log('PASS: mute visible and persists; microphone test removed; Stop Calov closes Electron, stops backend and unloads model');
})().catch(e=>{console.error(e);process.exitCode=1;});
