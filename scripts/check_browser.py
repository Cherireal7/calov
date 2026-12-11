from playwright.sync_api import sync_playwright, expect
from pathlib import Path
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    page.on('pageerror', lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8765')
    expect(page.locator('#runtime')).not_to_have_text('Checking local runtime…')
    page.get_by_role('textbox',name='Task title',exact=True).fill('Review Fida delivery report')
    page.locator('#task-project').fill('Fida')
    page.get_by_role('button',name='Add task',exact=True).click()
    page.get_by_text('Review Fida delivery report',exact=True).wait_for()
    page.get_by_role('button',name='Focus',exact=True).click()
    page.get_by_role('button',name='Stop session',exact=True).wait_for()
    page.reload()
    page.get_by_role('button',name='Stop session',exact=True).wait_for()
    page.get_by_role('button',name='Stop session',exact=True).click()
    page.get_by_role('button',name='Complete task',exact=True).click()
    page.locator('#status-filter').select_option('done')
    page.get_by_role('button',name='Reopen task',exact=True).wait_for()
    page.locator('#command').fill('add task Prepare the Doxa brief')
    page.get_by_role('button',name='Send',exact=True).click()
    page.get_by_text('Added: Prepare the Doxa brief',exact=True).wait_for()
    page.locator('#status-filter').select_option('open')
    page.screenshot(path='docs/dashboard-desktop.png',full_page=True)
    page.set_viewport_size({'width':390,'height':844})
    page.screenshot(path='docs/dashboard-mobile.png',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile overflow'
    assert not errors, errors
    print('PASS: create, focus, reload recovery, stop, complete, command capture, mobile layout; no JS errors')
    browser.close()
