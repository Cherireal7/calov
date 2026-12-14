"""Audio workflow UI fixture. No real source files or generation requests."""
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':390,'height':780});errors=[];writes=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 profiles={'business':{'model':'mlx-audio','voice':'am_michael','language':'en','speed':1,'pause_ms':450}}
 def narrators(route):
  if route.request.method=='PUT':writes.append(route.request.post_data_json);route.fulfill(json=route.request.post_data_json)
  else:route.fulfill(json=profiles)
 page.route('**/api/audio/narrators*',narrators)
 page.route('**/api/audio/narrators/*',narrators)
 page.route('**/api/audio/jobs',lambda r:r.fulfill(json={'action':'audio_queued','job_id':'abcdef123456','reply':'Queued transcription.'}))
 page.route('**/api/audio/jobs/abcdef123456',lambda r:r.fulfill(json={'action':'audio_status','status':'complete','reply':'Transcription complete. No tasks created.','source':'Synthetic source','entries':['Review proposed tasks'],'artifacts':[{'name':'transcript.txt','url':'/api/audio/jobs/abcdef123456/files/transcript.txt'}]}))
 page.route('**/api/audio/jobs/abcdef123456/files/transcript.txt',lambda r:r.fulfill(body='Synthetic transcript',content_type='text/plain'))
 page.goto('http://127.0.0.1:8765/voice');page.wait_for_function('() => !!token')
 page.evaluate("window.calovDesktop={chooseAudioFile:async()=>'/synthetic/recording.wav'}")
 page.locator('#settings-open').click();page.get_by_text('Audio studio',exact=True).click()
 page.locator('#audio-speed').fill('0.95');page.locator('#audio-save').click();expect(page.locator('#audio-message')).to_have_text('Narrator pacing saved.')
 assert writes and writes[-1]['speed']==.95
 page.locator('#audio-recording').click();expect(page.locator('#audio-message')).to_contain_text('Transcription complete',timeout=10000)
 page.locator('#settings-close').click()
 with page.expect_download() as info:page.get_by_role('button',name='Download transcript.txt').click()
 assert info.value.suggested_filename=='transcript.txt'
 assert not errors,errors
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 b.close();print('PASS: native source selection hook, profile persistence, job completion, authenticated download and narrow layout')
