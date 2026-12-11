import os
import tempfile
os.environ['CALOV_DATA_DIR']=tempfile.mkdtemp(prefix='calov-test-')
from fastapi.testclient import TestClient
from calov.app import app, TOKEN

client=TestClient(app)
headers={'x-calov-token':TOKEN}

def test_auth_origin_and_host():
    assert client.get('/api/state').status_code==401
    assert client.get('/api/state',headers=headers).status_code==200
    assert client.get('/bootstrap',headers={'host':'attacker.example'}).status_code==403
    assert client.post('/api/tasks',headers={**headers,'origin':'https://attacker.example'},json={'title':'bad'}).status_code==403

def test_validation():
    assert client.post('/api/tasks',headers=headers,json={'title':''}).status_code==422
    assert client.post('/api/tasks',headers=headers,json={'title':'test','due':'wrong'}).status_code==400
    assert client.post('/api/reminders',headers=headers,json={'title':'test','due':'2026-12-12T10:00:00'}).status_code==400

def test_command_and_edit():
    r=client.post('/api/command',headers=headers,json={'text':'Hey Calov, add task test persistence'})
    assert r.status_code==200
    task=client.get('/api/state',headers=headers).json()['tasks'][0]
    assert task['title']=='test persistence'
    assert client.patch('/api/tasks/'+task['id'],headers=headers,json={'status':'done'}).status_code==200
    assert client.patch('/api/tasks/'+task['id'],headers=headers,json={'status':None}).status_code==400

def test_preferences_api_and_invalid_schedule():
    defaults=client.get('/api/preferences',headers=headers).json()
    assert defaults['timezone']=='Africa/Addis_Ababa'
    response=client.post('/api/preferences',headers=headers,json={**defaults,'quiet_enabled':True,'quiet_start':'22:00','quiet_end':'07:00'})
    assert response.status_code==200 and response.json()['quiet_enabled']
    assert client.post('/api/preferences',headers=headers,json={'timezone':'Not/AZone'}).status_code==422
