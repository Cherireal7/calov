"""Synthetic browser playback-loop regression. No real tasks or microphone recordings."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav'])
 page=b.new_page(permissions=['microphone']);turns=[];transcripts=[]
 page.route('**/api/preferences',lambda r:r.fulfill(json={'wake_enabled':False,'quiet_now':True,'speech_pause_ms':1400}))
 def transcript(r):transcripts.append(1);r.fulfill(json={'text':'Added review the website design.'})
 def turn(r):turns.append(1);r.fulfill(json={'reply':'Okay.'})
 page.route('**/api/transcribe',transcript);page.route('**/api/conversation{,/stream}',turn)
 page.route('**/api/speech',lambda r:r.fulfill(status=503,body='unavailable'))
 page.goto('http://127.0.0.1:8765/voice');page.get_by_role('button',name='Enable microphone',exact=True).click();page.wait_for_function('() => enabled && !!stream')
 page.evaluate("() => {lastSpokenText='Added review the website design.';playbackEnded=Date.now();begin();}")
 page.wait_for_timeout(500);page.evaluate('() => {voiceFrames=10;recorder.stop();}')
 page.wait_for_function("() => document.getElementById('mic-event').textContent === 'Playback echo ignored'")
 assert len(transcripts)==1 and not turns,'Playback triggered a new conversation'
 page.get_by_role('button',name='Talk now or interrupt',exact=True).click();page.wait_for_timeout(500)
 page.evaluate('() => {voiceFrames=10;}');page.get_by_role('button',name='Talk now or interrupt',exact=True).click();page.wait_for_timeout(700)
 assert len(turns)==1,'Deliberate repeat was suppressed'
 b.close();print('PASS: playback echo creates no turn; explicit repeat creates one turn')
