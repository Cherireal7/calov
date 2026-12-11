from playwright.sync_api import sync_playwright, expect
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav'])
 page=b.new_page(permissions=['microphone'])
 page.goto('http://127.0.0.1:8765/voice')
 expect(page.locator('#runtime')).to_contain_text('transcription ready')
 page.get_by_role('button',name='Test microphone',exact=True).click()
 expect(page.locator('#mic-status')).to_contain_text('Microphone connected')
 expect(page.locator('#heard')).to_contain_text('Microphone test:',timeout=30000)
 expect(page.locator('#reply')).to_contain_text('No task or reminder was created')
 page.get_by_role('button',name='Mute microphone').click()
 expect(page.locator('#mic-status')).to_have_text('Microphone off')
 print('PASS: microphone status, test-only transcription, mute')
 b.close()
