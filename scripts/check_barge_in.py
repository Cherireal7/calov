from playwright.sync_api import sync_playwright,expect
import time
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
 page=b.new_page(permissions=['microphone'])
 settings={'quiet_enabled':False,'quiet_start':'22:00','quiet_end':'07:00','timezone':'Africa/Addis_Ababa','wake_enabled':False,'quiet_manual':False,'quiet_now':False,'speech_language':'en','barge_in':True}
 page.route('**/api/preferences',lambda route:route.fulfill(json=settings))
 page.route('**/api/state',lambda route:route.fulfill(json={'tasks':[],'sessions':[],'reminders':[],'events':[]}))
 page.goto('http://127.0.0.1:8765/voice')
 page.get_by_role('button',name='Enable microphone').click()
 expect(page.locator('#mute')).to_have_text('Mute microphone')
 # Inject sustained microphone energy deterministically; this tests control flow, not physical echo rejection.
 page.evaluate("""async () => {
   const notice=document.getElementById('mic-event');
   const interrupted=new Promise((resolve,reject)=>{
     const observer=new MutationObserver(()=>{if(notice.textContent.includes('Please repeat your request')){observer.disconnect();resolve(true);}});
     observer.observe(notice,{childList:true,subtree:true,characterData:true});
     setTimeout(()=>{observer.disconnect();reject(Error('No interruption detected'));},10000);
   });
   analyser.getFloatTimeDomainData=values=>values.fill(0.1);
   void speak('This is a deliberately long local spoken reply for testing interruption without issuing any tasks or reminders.');
   await interrupted;
 }""")
 page.get_by_role('button',name='Mute microphone').click()
 expect(page.locator('#mute-banner')).to_be_visible()
 print('PASS: experimental energy interruption cancels speech and mute releases input. Physical echo rejection remains untested.')
 b.close()
