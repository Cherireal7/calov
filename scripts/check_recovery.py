"""Fault-injected browser checks. All task and approval endpoints are mocked."""
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav'])
 page=b.new_page(permissions=['microphone'],viewport={'width':390,'height':780});errors=[];turns=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('**/api/preferences',lambda r:r.fulfill(json={'wake_enabled':False,'quiet_now':True,'followup_seconds':45,'speech_pause_ms':1400,'file_read_access':False}))
 page.route('**/api/transcribe',lambda r:r.fulfill(json={'text':'hello'}))
 def answer(route):
  turns.append(route.request.post_data_json)
  route.fulfill(json={'action':'chat','reply':'Your written answer remains available.'})
 page.route('**/api/conversation{,/stream}',answer)
 page.route('**/api/speech',lambda r:r.fulfill(status=503,json={'detail':'Synthetic speech failure'}))
 page.route('**/api/requests/**',lambda r:r.fulfill(json={'status':'complete','result':{'action':'chat','reply':'Your written answer remains available.'}}))
 page.route('**/api/diagnostics',lambda r:r.fulfill(json={'checks':[{'name':'Local service','ok':True,'detail':'Connected.'}]}))
 page.route('**/api/approval/cancel',lambda r:r.fulfill(json={'action':'approval_cancelled'}))
 page.goto('http://127.0.0.1:8765/voice')
 page.get_by_role('button',name='Talk now or interrupt',exact=True).click()
 page.wait_for_function('() => recording')
 page.wait_for_timeout(400);page.evaluate("() => {voiceFrames=10;recorder.stop();}")
 expect(page.locator('#recovery-panel')).to_be_visible()
 expect(page.locator('#reply')).to_have_text('Your written answer remains available.')
 assert len(turns)==1 and len(turns[0]['request_id'])>8
 page.locator('#check-result').click()
 expect(page.locator('#recovery-panel')).to_be_hidden();assert len(turns)==1
 page.evaluate("() => {renderApproval({action:'approval_required',approval:{title:'Delete saved conversation history?'}});}")
 page.locator('#approve-owner').click()
 expect(page.locator('#recovery-message')).to_contain_text('desktop app')
 page.locator('#cancel-approval').click();expect(page.locator('#approval-panel')).to_be_hidden()
 page.locator('#settings-open').click();page.get_by_text('Diagnostics & troubleshooting',exact=True).click();page.locator('#run-diagnostics').click()
 expect(page.locator('#diagnostic-results')).to_contain_text('Local service')
 page.locator('#settings-close').click()
 page.screenshot(path='docs/recovery-light.png')
 page.evaluate("() => {document.documentElement.dataset.theme='dark';}")
 page.screenshot(path='docs/recovery-dark.png')
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 assert not errors,errors
 b.close();print('PASS: speech failure preserves answer; lost result checked without replay; desktop-only approval; diagnostics; narrow layout')
