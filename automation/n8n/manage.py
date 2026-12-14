#!/usr/bin/env python3
"""Run isolated n8n; keep the narrow credential out of source and argv."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path.home() / 'Library/Application Support/Calov'
BIN = DATA / 'n8n-runtime/node_modules/.bin/n8n'
env = dict(os.environ, N8N_USER_FOLDER=str(DATA / 'n8n-data'),
           N8N_LISTEN_ADDRESS='127.0.0.1', N8N_HOST='localhost', N8N_PORT='5678',
           GENERIC_TIMEZONE='Africa/Addis_Ababa', TZ='Africa/Addis_Ababa',
           N8N_DIAGNOSTICS_ENABLED='false', N8N_PERSONALIZATION_ENABLED='false',
           N8N_VERSION_NOTIFICATIONS_ENABLED='false', N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS='true')

# Keep n8n's Node 24 requirement separate from the user's default Node.
node24 = Path.home() / '.local/share/fnm/node-versions/v24.22.3/installation/bin'
if (node24 / 'node').exists():
    env['PATH'] = str(node24) + os.pathsep + env.get('PATH', '')

def run(*args):
    subprocess.run([str(BIN), *args], env=env, check=True)

def main():
    if not BIN.exists():
        sys.exit('Install first: npm install --prefix "$HOME/Library/Application Support/Calov/n8n-runtime" n8n@2.50.9 --no-audit --no-fund')
    action = sys.argv[1] if len(sys.argv) > 1 else 'help'
    if action == 'start':
        os.execve(str(BIN), [str(BIN), 'start'], env)
    elif action == 'provision':
        token_path = DATA / 'automation-token'
        if not token_path.exists(): sys.exit('Start Calov once before provisioning.')
        fd, name = tempfile.mkstemp(prefix='n8n-credential-', suffix='.json', dir=DATA)
        try:
            with os.fdopen(fd, 'w') as stream:
                json.dump([{'id':'calov-briefing-readonly','name':'Calov briefing read-only',
                            'type':'httpHeaderAuth','data':{'name':'x-calov-automation-token',
                            'value':token_path.read_text().strip()}}], stream)
            run('import:credentials', '--input='+name)
        finally:
            os.unlink(name)
        run('import:workflow', '--input='+str(ROOT / 'automation/n8n/morning-briefing.json'))
    elif action == 'test':
        run('execute', '--id=calovMorningBriefing')
    else:
        print('Usage: python3 automation/n8n/manage.py start|provision|test\nStop the foreground server with Ctrl+C. No login service is installed.')

if __name__ == '__main__': main()
