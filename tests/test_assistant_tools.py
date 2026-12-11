from unittest.mock import patch
from calov.store import Store
from calov.conversation import Conversation
from calov.mac_controls import handle
from calov.integrations import Connections

def test_memory_correction_survives_restart(tmp_path):
    db=tmp_path/'memory.sqlite3'
    c=Conversation(Store(db),'unused')
    assert c.turn('Remember that my preferred editor is VS Code')['action']=='memory_saved'
    c.turn('Correct memory that my preferred editor is Zed')
    c=Conversation(Store(db),'unused')
    assert 'Zed' in c.turn('What do you remember about me')['reply']
    assert 'VS Code' not in c.turn('What do you remember about me')['reply']
    approval=c.turn('Forget memory about my preferred editor')
    if approval.get('approval'): c.approvals.confirm(approval['approval']['id'])
    assert c.store.facts()==[]

def test_file_reference_cleared_and_access_checked(tmp_path):
    c=Conversation(Store(tmp_path/'db'),'unused')
    assert c.turn('summarize that file')['action']=='clarify'
    import time
    c.last_source=(str(tmp_path/'test.txt'),time.monotonic())
    assert c.turn('read that file')['action']=='file_access_disabled'
    c.reset()
    assert c.last_source is None

def test_mac_controls_reject_arbitrary_commands():
    with patch('calov.mac_controls.subprocess.run') as run:
        assert handle('open Terminal and delete files') is None
        assert handle('volume 101')['action']=='clarify'
        assert handle('open Safari; curl example.com') is None
        run.assert_not_called()

def test_mac_allowlist():
    with patch('calov.mac_controls.sys.platform','darwin'),patch('calov.mac_controls.subprocess.run') as run:
        assert handle('set volume to 20 percent')['action']=='mac_control'
        assert run.call_args.args[0]==['/usr/bin/osascript','-e','set volume output volume 20']

def test_provider_results_and_secret_errors():
    c=Connections()
    with patch.object(c,'unread_mail',return_value=[{'subject':'Test','from':'Sender'}]):
        answer=c.voice_read('Any new emails?')
        assert answer['entries']==['Test — Sender']
    with patch.object(c,'telegram_channel',side_effect=RuntimeError('secret-token')):
        assert 'secret-token' not in str(c.voice_read('check my telegram channel'))

def test_telegram_only_configured_channel():
    with patch('calov.integrations.secret',side_effect=lambda key: '@example' if key=='telegram-channel' else 'token'),patch('calov.integrations.fetch_json',return_value={'ok':True,'result':{'type':'private','title':'Personal'}}):
        assert Connections().voice_read('read my telegram channel')['action']=='integration_error'
