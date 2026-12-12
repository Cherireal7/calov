"""Browser regression: early submit, adjustable endpointing, voice-request interruption.
Uses synthetic microphone input and mocked action endpoints; never changes real tasks.
"""
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav'])
 page=b.new_page(permissions=['microphone']);errors=[];requests=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('**/api/preferences',lambda r:r.fulfill(json={'wake_enabled':False,'quiet_manual':True,'quiet_now':True,'quiet_enabled':False,'speech_language':'en','speech_provider':'voicestudio','speech_pause_ms':650}))
 def transcribe(r):
  requests.append(r.request.post_data_buffer);r.fulfill(json={'text':'hello'})
 page.route('**/api/transcribe',transcribe)
 page.route('**/api/conversation{,/stream}',lambda r:r.fulfill(json={'reply':'Hello.'}))
 page.goto('http://127.0.0.1:8765/voice')
 page.evaluate('''() => {const original=window.fetch;window.fetch=(url,options)=>url==='/api/speech'?new Promise((resolve,reject)=>{options.signal.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError')));}):original(url,options);}''')
 page.get_by_role('button',name='Talk now or interrupt',exact=True).click()
 page.wait_for_function('() => recording === true');page.wait_for_timeout(650)
 page.get_by_role('button',name='Talk now or interrupt',exact=True).click()
 page.wait_for_function("() => document.body.dataset.state === 'voicing'")
 assert len(requests)==1 and len(requests[0])>0,'Manual finish did not submit audio'
 page.get_by_role('button',name='Talk now or interrupt',exact=True).click()
 page.wait_for_function('() => !speaking && !busy')
 # Drive the VAD with controlled silence after several speech frames.
 page.evaluate('''() => {if(recorder?.state==='recording')recorder.stop();generation++;busy=false;sessionUntil=Date.now()+20000;forced=true;begin();voiceFrames=8;analyser.getFloatTimeDomainData=a=>a.fill(0);lastLoud=Date.now();started=Date.now()-1000;}''')
 page.wait_for_timeout(350);assert page.evaluate('recording'),'Cut off before allowed pause'
 page.wait_for_timeout(500);assert not page.evaluate('recording'),'Did not finish after quick pause'
 assert not errors,errors
 b.close();print('PASS: submit-on-second-tap, pending voice abort, 650 ms silence endpoint')
