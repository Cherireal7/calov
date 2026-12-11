from playwright.sync_api import sync_playwright, expect
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 page=b.new_page()
 settings={'quiet_enabled':True,'quiet_start':'22:00','quiet_end':'07:00','timezone':'Africa/Addis_Ababa','wake_enabled':True,'quiet_manual':False,'quiet_now':False}
 def preferences(route):
  if route.request.method=='POST':settings.update(route.request.post_data_json)
  route.fulfill(json=settings)
 page.route('**/api/preferences',preferences)
 page.goto('http://127.0.0.1:8765/voice')
 page.locator('summary').click()
 expect(page.locator('#quiet-schedule')).to_contain_text('22:00–07:00')
 with page.expect_response(lambda r:r.url.endswith('/api/preferences') and r.request.method=='POST'):
  page.locator('#quiet').check()
 expect(page.locator('#quiet')).to_be_checked()
 page.reload();page.locator('summary').click()
 expect(page.locator('#quiet')).to_be_checked()
 with page.expect_response(lambda r:r.url.endswith('/api/preferences') and r.request.method=='POST'):
  page.locator('#wake').uncheck()
 page.reload();page.locator('summary').click()
 expect(page.locator('#wake')).not_to_be_checked()
 expect(page.locator('#mute-banner')).to_be_visible()
 assert page.locator('#mic-test').count()==0
 print('PASS: saved preference rendering/reload, quiet hours label, muted banner, removed test controls (isolated preference API)')
 b.close()
