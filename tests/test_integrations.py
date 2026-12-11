from calov.integrations import Connections,NotConnected,fetch_json
import pytest

def test_google_not_connected_does_not_claim_access(monkeypatch):
    connection=Connections()
    monkeypatch.setattr(connection,'unread_mail',lambda:(_ for _ in ()).throw(NotConnected('Google not connected')))
    assert connection.voice_read('check my email')['action']=='not_connected'

def test_provider_errors_do_not_leak_tokens(monkeypatch):
    connection=Connections()
    monkeypatch.setattr(connection,'telegram_identity',lambda:(_ for _ in ()).throw(RuntimeError('TOKEN_SECRET')))
    result=connection.voice_read('check my telegram connection')
    assert 'TOKEN_SECRET' not in result['reply']

def test_http_is_not_allowed():
    with pytest.raises(ValueError):fetch_json('http://example.com')

def test_unknown_command_does_not_contact_provider():
    assert Connections().voice_read('write some code') is None
