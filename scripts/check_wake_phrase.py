"""Observed ASR wake variant through actual browser recorder flow; no real actions."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav'])
 page=b.new_page(permissions=['microphone']);turns=[];errors=[];transcripts=iter(['Calum sent the draft.','Calov.','Hey Calov.','Hey Calum, show my tasks.','Calov, stop listening.'])
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('**/api/preferences',lambda r:r.fulfill(json={'wake_enabled':False,'quiet_now':True,'followup_seconds':45,'speech_pause_ms':1400}))
 page.route('**/api/transcribe',lambda r:r.fulfill(json={'text':next(transcripts)}))
 def turn(route):
  turns.append(route.request.post_data_json);route.fulfill(json={'action':'microphone_mute' if route.request.post_data_json['text']=='stop listening.' else 'chat','reply':'Test response.'})
 page.route('**/api/conversation{,/stream}',turn)
 page.goto('http://127.0.0.1:8765/voice')
 page.get_by_role('button',name='Enable microphone',exact=True).click();page.wait_for_function('() => enabled && !!stream')
 page.evaluate('() => {speak=async()=>{};}')
 for i in range(5):
  page.evaluate('() => {forced=false;sessionUntil=0;begin();voiceFrames=10;}')
  page.wait_for_timeout(350)
  page.evaluate("() => {voiceFrames=10;if(recorder.state==='recording')recorder.stop();}")
  page.wait_for_function('() => !busy && !recording')
  assert len(turns)==max(0,i-2)
 assert turns[0]['text']=='show my tasks.'
 assert turns[1]['text']=='stop listening.'
 assert page.evaluate('!enabled && stream===null && context===null')
 assert page.get_by_role('button',name='Enable microphone',exact=True).is_visible()
 assert not errors,errors
 b.close();print('PASS: ordinary name ignored; Calov and Hey Calov wake; ASR variant submits command; voice mute releases microphone')
