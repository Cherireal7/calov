"""Synthetic capture checks: late transcription and end-of-conversation handling."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav'])
 page=b.new_page(permissions=['microphone']);turns=[];errors=[]
 page.on('pageerror',lambda error:errors.append(str(error)))
 page.route('**/api/preferences',lambda r:r.fulfill(json={'wake_enabled':False,'quiet_now':True,'followup_seconds':45,'speech_pause_ms':1400}))
 page.route('**/api/transcribe',lambda r:r.fulfill(json={'text':'goodbye'}))
 def turn(route):
  turns.append(route.request.post_data_json)
  route.fulfill(json={'action':'conversation_end','reply':'Talk to you later.'})
 page.route('**/api/conversation{,/stream}',turn)
 page.goto('http://127.0.0.1:8765/voice')
 page.get_by_role('button',name='Enable microphone',exact=True).click()
 page.wait_for_function('() => enabled && !!stream')
 # Stub only playback, leaving the real recorder and transcript submission intact.
 page.evaluate('''() => {speak=async()=>{};forced=false;sessionUntil=Date.now()+200;begin();voiceFrames=10;}''')
 page.wait_for_timeout(500)
 page.evaluate("() => {if(recorder.state==='recording'){voiceFrames=10;recorder.stop();}}")
 page.wait_for_function('() => !busy && !recording')
 assert len(turns)==1,'A reply captured inside the window was discarded after the deadline'
 assert turns[0]['text']=='goodbye'
 assert page.evaluate('sessionUntil')==0,'Goodbye reopened follow-up listening'
 assert not errors,errors
 b.close();print('PASS: capture-start eligibility survives expiry; goodbye reaches backend and ends follow-up listening')
