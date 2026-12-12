"""Synthetic browser stream: early playback, interruption, no queued replay."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8765/voice');page.wait_for_function('() => !!token')
 page.evaluate('''() => {
 window.played=[];window.finished=false;window.releaseSpeech=null;
 speak=async text=>{played.push(text);speaking=true;await new Promise(r=>{releaseSpeech=r;});speaking=false;};
 const originalFetch=window.fetch;
 window.fetch=async(url,options)=>{
 if(url!='/api/conversation/stream')return originalFetch(url,options);
 return new Response(new ReadableStream({start(c){window.streamController=c;options.signal.addEventListener('abort',()=>c.error(new DOMException('Interrupted','AbortError')));}}),{headers:{'content-type':'application/x-ndjson'}});
 };
 window.sendEvent=event=>streamController.enqueue(new TextEncoder().encode(JSON.stringify(event)+'\\n'));
 window.pending=askConversation('Help me with a layout',generation).then(r=>{window.result=r;finished=true;}).catch(e=>{window.failure=e.name;});
 }''')
 page.evaluate("sendEvent({type:'sentence',text:'Start with a clear heading for the screen.'})")
 page.wait_for_function('played.length===1');assert not page.evaluate('finished')
 page.evaluate("sendEvent({type:'sentence',text:'Then put the details below it.'})")
 page.evaluate("() => {generation++;conversationAbort.abort();releaseSpeech();}")
 page.wait_for_function("failure==='AbortError'");assert page.evaluate('played.length')==1
 assert not errors,errors
 b.close();print('PASS: sentence starts before completion; interruption discards queued speech without command replay')
