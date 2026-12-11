"""Run locally; credentials never enter chat or command-line arguments."""
import argparse,getpass,json
import keyring
from calov.integrations import SERVICE,GOOGLE_SCOPES

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('service',choices=['google','telegram','fida','disconnect'])
    parser.add_argument('--client-file',help='Path to Google Desktop OAuth client JSON')
    args=parser.parse_args()
    if args.service=='google':
        if not args.client_file:parser.error('--client-file is required')
        from google_auth_oauthlib.flow import InstalledAppFlow
        credentials=InstalledAppFlow.from_client_secrets_file(args.client_file,GOOGLE_SCOPES).run_local_server(port=0,access_type='offline',prompt='consent')
        keyring.set_password(SERVICE,'google-oauth',credentials.to_json())
        print('Google connected for read-only Gmail and Calendar access. Credentials saved in Keychain.')
    elif args.service=='telegram':
        token=getpass.getpass('Telegram bot token (hidden): ').strip()
        if not token or ':' not in token:parser.error('Invalid bot token format')
        keyring.set_password(SERVICE,'telegram-bot',token)
        channel=input('Channel @username or numeric ID (optional): ').strip()
        if channel:keyring.set_password(SERVICE,'telegram-channel',channel)
        print('Bot credential saved. No personal-account access or message sending is enabled.')
    elif args.service=='fida':
        from urllib.parse import urlparse
        origin=input('Verified Fida API HTTPS origin: ').strip().rstrip('/')
        url=urlparse(origin)
        if url.scheme!='https' or url.path or not url.hostname or url.username or url.query or url.fragment:parser.error('Use an HTTPS origin only')
        token=getpass.getpass('Authorized Fida API token (hidden): ').strip()
        if not token:parser.error('Token required')
        keyring.set_password(SERVICE,'fida-origin',origin)
        keyring.set_password(SERVICE,'fida-token',token)
        print('Fida credentials saved for the read-only KPI adapter. No operational writes are enabled.')
    else:
        target=input('Disconnect google, telegram, or fida: ').strip()
        names={'google':['google-oauth'],'telegram':['telegram-bot','telegram-channel'],'fida':['fida-origin','fida-token']}.get(target)
        if not names:parser.error('Unknown connection')
        for name in names:
            try:keyring.delete_password(SERVICE,name)
            except keyring.errors.PasswordDeleteError:pass
        print('Local credentials removed. Revoke provider access separately if needed.')

if __name__=='__main__':main()
