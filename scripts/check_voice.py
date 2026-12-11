from playwright.sync_api import sync_playwright, expect
import json,time
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True,args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/calov-voice-loop.wav','--autoplay-policy=no-user-gesture-required'])
    context=browser.new_context(permissions=['microphone'],viewport={'width':430,'height':740})
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8765/voice')
    expect(page.locator('#runtime')).to_contain_text('English transcription ready')
    page.get_by_role('button',name='Enable microphone').click()
    expect(page.locator('#reply')).to_contain_text('I will remind you',timeout=45000)
    expect(page.locator('#state')).to_have_text('speaking',timeout=10000)
    expect(page.locator('#state')).to_have_text('listening',timeout=30000)
    page.screenshot(path='docs/voice-desktop.png')
    page.get_by_role('button',name='Mute microphone').click()
    expect(page.locator('#state')).to_have_text('muted')
    assert not errors,errors
    print('PASS: microphone speech -> local wake recognition -> automatic reminder creation -> spoken response -> mute')
    browser.close()
