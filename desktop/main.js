const {app,BrowserWindow,globalShortcut,ipcMain,session,systemPreferences,Menu,dialog,powerMonitor} = require('electron');
const {spawn}=require('node:child_process');
const path=require('node:path');
const fs=require('node:fs');
const ROOT=path.resolve(__dirname,'..');
const URL='http://127.0.0.1:8765';
let window,backend,ollama;
let stopping=false,stopped=false;
const {shutdownServices}=require('./shutdown');
async function stopCalov(){
 if(stopping)return;stopping=true;
 const request=async(url,body,headers={})=>{const response=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(body),signal:AbortSignal.timeout(10000)});if(!response.ok)throw Error(String(response.status));return response;};
 let model=process.env.CALOV_MODEL||require('../runtime.json').model;
 try{const auth=await(await fetch(URL+'/bootstrap',{signal:AbortSignal.timeout(2000)})).json();const runtime=await(await fetch(URL+'/api/runtime',{headers:{'x-calov-token':auth.token},signal:AbortSignal.timeout(3000)})).json();if(typeof runtime.model==='string'&&runtime.model)model=runtime.model;}catch{}
 const failures=await shutdownServices({model,request,stopBackend:async()=>{if(backend){try{process.kill(-backend.pid,'SIGTERM');}catch{backend.kill();}}else{const auth=await(await fetch(URL+'/bootstrap',{signal:AbortSignal.timeout(2000)})).json();await request(URL+'/api/shutdown',{}, {'x-calov-token':auth.token});}},stopOwnedOllama:async()=>{if(ollama)ollama.kill();}});
 if(failures.length){console.error('Shutdown:',failures.join('; '));stopping=false;throw Error('Could not fully stop Calov: '+failures.join('; '));}
 stopped=true;app.quit();
}
app.setName('Calov');
if(!app.requestSingleInstanceLock())app.quit();
app.on('second-instance',()=>{if(window){window.show();window.focus();}});
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function ensureService(){
 let running=false;
 try { const r=await fetch(URL+'/bootstrap',{signal:AbortSignal.timeout(1500)});running=r.ok; }catch{}
 if(!running){
  backend=spawn(path.join(ROOT,'.venv/bin/python'),['-m','uvicorn','calov.app:app','--host','127.0.0.1','--port','8765'],{cwd:ROOT,env:{...process.env,PATH:'/opt/homebrew/bin:/usr/bin:/bin:'+process.env.PATH},stdio:'ignore',detached:true});
  backend.on('error',e=>console.error('Backend startup:',e.message));
 }
 try{await fetch('http://127.0.0.1:11434/api/tags',{signal:AbortSignal.timeout(1500)});}catch{
  ollama=spawn('/opt/homebrew/bin/ollama',['serve'],{stdio:'ignore'});
  ollama.on('error',e=>console.error('Local model startup:',e.message));
 }
 const deadline=Date.now()+15000;
 while(Date.now()<deadline){try{const r=await fetch(URL+'/bootstrap',{signal:AbortSignal.timeout(1000)});if(r.ok)return;}catch{}await delay(250);}
 throw Error('Calov local service did not start. Run scripts/run.sh to inspect the error.');
}
app.whenReady().then(async()=>{
 if(process.platform==='darwin')app.dock.setIcon(path.join(__dirname,'assets/icon.png'));
 while(true){try{await ensureService();break;}catch(error){const choice=await dialog.showMessageBox({type:'error',title:'Calov could not start',message:'The local service needs attention.',detail:'Check that the Python environment is installed. You can retry without losing your saved tasks.',buttons:['Retry','Quit'],defaultId:0,cancelId:1});if(choice.response!==0){stopped=true;app.quit();return;}if(backend&&backend.exitCode===null){try{process.kill(-backend.pid,'SIGTERM');}catch{backend.kill();}}}}
 session.defaultSession.setPermissionCheckHandler((wc,permission,origin)=>permission==='media'&&[URL,URL+'/'].includes(origin));
 session.defaultSession.setPermissionRequestHandler((wc,permission,callback,details)=>callback(permission==='media'&&wc.getURL().startsWith(URL+'/voice')&&(!details.mediaTypes||details.mediaTypes.every(type=>type==='audio'))));
 window=new BrowserWindow({width:460,height:780,minWidth:380,minHeight:520,title:'Calov',backgroundColor:'#f7f8fa',titleBarStyle:'hiddenInset',alwaysOnTop:false,webPreferences:{preload:path.join(__dirname,'preload.js'),contextIsolation:true,nodeIntegration:false,sandbox:true,backgroundThrottling:false}});
 window.webContents.on('render-process-gone',async()=>{if(stopping)return;const answer=await dialog.showMessageBox({type:'error',title:'Calov needs to reload',message:'The voice interface stopped unexpectedly.',detail:'Your saved tasks remain intact. Reloading will not repeat a previous command.',buttons:['Reload','Stop Calov'],defaultId:0,cancelId:1});if(answer.response===0&&window&&!window.isDestroyed())await window.loadURL(URL+'/voice');else await stopCalov();});
 window.webContents.setWindowOpenHandler(()=>({action:'deny'}));
 window.webContents.on('will-navigate',(event,url)=>{if(url!==URL+'/voice')event.preventDefault();});
 ipcMain.handle('audio-source',async(event,kind)=>{
  if(event.sender!==window.webContents||!['transcribe','narrate'].includes(kind))throw Error('Invalid audio request');
  const result=await dialog.showOpenDialog(window,{title:kind==='transcribe'?'Choose a recording':'Choose a narration script',properties:['openFile'],filters:[{name:kind==='transcribe'?'Recordings':'Text scripts',extensions:kind==='transcribe'?['wav','mp3','m4a','ogg','flac','mp4','mov','webm']:['txt','md']}]});
  return result.canceled?null:result.filePaths[0];
 });
 ipcMain.handle('microphone-permission',async(event)=>{
  if(event.sender!==window.webContents)throw Error('Untrusted sender');
  return process.platform!=='darwin'||await systemPreferences.askForMediaAccess('microphone');
 });
 ipcMain.handle('shutdown-calov',async(event)=>{if(event.sender!==window.webContents)throw Error('Untrusted sender');await stopCalov();return true;});
 ipcMain.handle('reconnect-service',async(event)=>{if(event.sender!==window.webContents)throw Error('Untrusted sender');await ensureService();return true;});
 ipcMain.handle('approve-critical',async(event)=>{
  if(event.sender!==window.webContents)throw Error('Untrusted sender');
  const auth=await(await fetch(URL+'/bootstrap',{signal:AbortSignal.timeout(3000)})).json();
  const headers={'x-calov-token':auth.token,'Content-Type':'application/json'};
  const pending=(await(await fetch(URL+'/api/approval',{headers,signal:AbortSignal.timeout(3000)})).json()).pending;
  if(!pending)throw Error('This request expired. Ask Calov again.');
  const choice=await dialog.showMessageBox(window,{type:'question',title:'Calov needs your approval',message:pending.title,detail:'Only this specific change will be approved. A spoken yes cannot authorize it.',buttons:['Cancel','Approve this change'],defaultId:0,cancelId:0,noLink:true});
  if(choice.response!==1)return {cancelled:true};
  if(process.platform==='darwin'&&systemPreferences.canPromptTouchID())await systemPreferences.promptTouchID('approve this Calov change');
  const ownerPath=path.join(process.env.CALOV_DATA_DIR||path.join(app.getPath('appData'),'Calov'),'owner-token');
  const ownerToken=fs.readFileSync(ownerPath,'utf8').trim();
  const response=await fetch(URL+'/api/approval',{method:'POST',headers:{...headers,'x-calov-owner-token':ownerToken},body:JSON.stringify({id:pending.id}),signal:AbortSignal.timeout(5000)});
  const result=await response.json();if(!response.ok)throw Error(result.detail||'Approval failed');return result;
 });
 powerMonitor.on('resume',()=>{if(window&&!window.isDestroyed())window.webContents.send('system-resumed');});
 const toggle=()=>{window.show();window.webContents.send('voice-shortcut');};
 globalShortcut.register('CommandOrControl+Shift+Space',toggle);
 Menu.setApplicationMenu(Menu.buildFromTemplate([{label:'Calov',submenu:[{role:'about'},{label:'Talk / interrupt',accelerator:'CommandOrControl+Shift+Space',click:toggle},{type:'separator'},{label:'Stop Calov',accelerator:'CommandOrControl+Q',click:()=>stopCalov().catch(console.error)}]},{role:'editMenu'},{role:'windowMenu'}]));
 await window.loadURL(URL+'/voice');
 // Diagnostics contain only permission/device state and levels, never audio or transcripts.
 const diagnostic=setInterval(async()=>{try{const status=await window.webContents.executeJavaScript(`JSON.stringify({mic:document.getElementById('mic-status')?.textContent,device:document.getElementById('mic-device')?.textContent,level:document.getElementById('mic-level')?.value,state:document.getElementById('state')?.textContent})`);fs.writeFileSync(path.join(app.getPath('userData'),'microphone-status.json'),JSON.stringify({permission:systemPreferences.getMediaAccessStatus('microphone'),...JSON.parse(status)},null,2),{mode:0o600});}catch{}},2000);
 window.on('closed',()=>clearInterval(diagnostic));
}).catch(error=>{console.error(error);app.quit();});
app.on('window-all-closed',()=>{if(!stopping)stopCalov().catch(console.error);});
app.on('before-quit',event=>{if(!stopped&&window){event.preventDefault();if(!stopping)stopCalov().catch(console.error);}});
app.on('will-quit',()=>{globalShortcut.unregisterAll();if(backend)backend.kill();if(ollama)ollama.kill();});
