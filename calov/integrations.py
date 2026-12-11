"""Explicit connected reads. Secrets stay in macOS Keychain, never model prompts."""
import json
from datetime import datetime,timedelta,timezone
from urllib.parse import urlparse, urlencode
from urllib.request import Request,build_opener,HTTPRedirectHandler

SERVICE='Calov integrations'
GOOGLE_SCOPES=['https://www.googleapis.com/auth/gmail.readonly','https://www.googleapis.com/auth/calendar.readonly']

class NotConnected(ValueError):pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def secret(name):
    import keyring
    value=keyring.get_password(SERVICE,name)
    if not value:raise NotConnected(f'{name.split("-")[0].title()} is not connected. Complete the local connection setup first.')
    return value

def fetch_json(url,headers=None):
    if urlparse(url).scheme!='https':raise ValueError('Integration requires HTTPS')
    request=Request(url,headers=headers or {})
    with build_opener(NoRedirect()).open(request,timeout=15) as response:
        return json.loads(response.read(2_000_000))

class Connections:
    def google(self,api,version):
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request as GoogleRequest
        from googleapiclient.discovery import build
        import keyring
        credentials=Credentials.from_authorized_user_info(json.loads(secret('google-oauth')),GOOGLE_SCOPES)
        if credentials.expired and credentials.refresh_token:
            credentials.refresh(GoogleRequest())
            keyring.set_password(SERVICE,'google-oauth',credentials.to_json())
        if not credentials.valid:raise NotConnected('Google sign-in expired. Reconnect Google locally.')
        return build(api,version,credentials=credentials,cache_discovery=False)

    def unread_mail(self):
        gmail=self.google('gmail','v1')
        found=gmail.users().messages().list(userId='me',q='is:unread',maxResults=5).execute()
        rows=[]
        for message in found.get('messages',[]):
            detail=gmail.users().messages().get(userId='me',id=message['id'],format='metadata',metadataHeaders=['From','Subject']).execute()
            headers={h['name'].lower():h['value'] for h in detail.get('payload',{}).get('headers',[])}
            rows.append({'id':message['id'],'from':headers.get('from','Unknown sender'),'subject':headers.get('subject','No subject')})
        return rows

    def calendar_today(self):
        from zoneinfo import ZoneInfo
        start=datetime.now(ZoneInfo('Africa/Addis_Ababa')).replace(hour=0,minute=0,second=0,microsecond=0)
        calendar=self.google('calendar','v3')
        result=calendar.events().list(calendarId='primary',timeMin=start.isoformat(),timeMax=(start+timedelta(days=1)).isoformat(),singleEvents=True,orderBy='startTime',maxResults=15).execute()
        return [{'title':e.get('summary','Untitled event'),'start':e.get('start',{}),'source':'Google Calendar · primary'} for e in result.get('items',[])]

    def telegram_identity(self):
        return fetch_json('https://api.telegram.org/bot'+secret('telegram-bot')+'/getMe')

    def telegram_channel(self):
        channel=secret('telegram-channel')
        result=fetch_json('https://api.telegram.org/bot'+secret('telegram-bot')+'/getChat?'+urlencode({'chat_id':channel}))
        if not result.get('ok'):raise ValueError('Telegram read failed')
        chat=result['result']
        if chat.get('type')!='channel':raise ValueError('Configured target is not a channel')
        return {'title':chat.get('title','Channel'),'description':chat.get('description',''),'username':chat.get('username',''),'type':'channel'}

    def fida_kpis(self):
        base=secret('fida-origin').rstrip('/')
        parsed=urlparse(base)
        if parsed.scheme!='https' or parsed.path or parsed.query or parsed.fragment or parsed.username:raise ValueError('Fida origin must be an HTTPS origin without a path')
        return fetch_json(base+'/api/v1/admin/dashboard/kpis',{'Authorization':'Bearer '+secret('fida-token'),'Accept':'application/json'})

    def voice_read(self,text):
        command=text.casefold().strip().rstrip('.!?')
        try:
            if command in ('read my unread emails','check my email','check my emails','read my email','read my emails','any new emails'):
                rows=self.unread_mail()
                return {'reply':'Unread email subjects: '+ '; '.join(r['subject']+' from '+r['from'] for r in rows) if rows else 'No unread emails found.','action':'gmail_read','source':'Gmail · up to 5 unread subjects','entries':[r['subject']+' — '+r['from'] for r in rows]}
            if command in ('what is on my calendar today',"what's on my calendar today",'read my calendar','check my calendar','what meetings do i have today'):
                rows=self.calendar_today()
                return {'reply':'Today’s calendar: '+ '; '.join(r['title']+' at '+str(r['start'].get('dateTime',r['start'].get('date',''))) for r in rows) if rows else 'No events found on your primary calendar today.','action':'calendar_read','source':'Google Calendar · primary · today','entries':[r['title']+' — '+str(r['start'].get('dateTime',r['start'].get('date',''))) for r in rows]}
            if command in ('check my telegram channel','read my telegram channel'):
                result=self.telegram_channel()
                return {'reply':result['title']+'. '+result['description'][:800]+'. This reads channel details, not message history.','action':'telegram_channel','source':'Telegram Bot API · configured channel','entries':[result['title'],result['description']]}
            if command=='check my telegram connection':
                result=self.telegram_identity()
                return {'reply':'Telegram bot connected: '+result['result']['username'],'action':'telegram_status'}
            if command in ('check fida operations','give me the fida kpis','give me a fida report','fida report'):
                result=self.fida_kpis()
                # Read structured values only; no model-driven operations on incoming text.
                return {'reply':'Fida dashboard returned: '+json.dumps(result,ensure_ascii=False)[:1800],'action':'fida_read','source':'Fida · live dashboard KPI response','entries':[json.dumps(result,ensure_ascii=False)[:6000]]}
        except NotConnected as error:return {'reply':str(error),'action':'not_connected'}
        except Exception:
            # Provider errors can contain URLs/tokens; never surface raw exception strings.
            return {'reply':'The connected service could not be read. Check its connection and permissions. No changes were made.','action':'integration_error'}
        return None
