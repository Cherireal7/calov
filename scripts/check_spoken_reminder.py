from playwright.sync_api import sync_playwright, expect
import json
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True,args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    page=browser.new_page(permissions=['microphone'])
    due={'id':'isolated-reminder-test','title':'Your reminder playback test is complete','due':'2026-01-01T00:00:00+00:00','status':'due'}
    page.route('**/api/state',lambda route:route.fulfill(json={'tasks':[],'sessions':[],'reminders':[due],'events':[]}))
    page.route('**/api/reminders/*/reference',lambda route:route.fulfill(json={'ok':True}))
    page.goto('http://127.0.0.1:8765/voice')
    page.locator('summary').click()
    page.locator('#wake').uncheck()
    page.get_by_role('button',name='Enable microphone').click()
    expect(page.locator('#reply')).to_contain_text('Your reminder playback test is complete',timeout=15000)
    expect(page.locator('#state')).to_have_text('speaking',timeout=10000)
    expect(page.locator('#state')).to_have_text('listening',timeout=30000)
    delivered=page.evaluate('JSON.parse(localStorage.getItem("calov-spoken-reminders"))')
    assert due['id']+'@'+due['due'] in delivered
    page.get_by_role('button',name='Mute microphone').click()
    print('PASS: due reminder spoken to completion, delivery remembered, follow-up listening opens; no real reminder records created')
    browser.close()
