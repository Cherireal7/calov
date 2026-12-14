import os
import tempfile
os.environ['CALOV_SEMANTIC_MEMORY']='0'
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

def test_request_ids_prevent_duplicate_actions():
 import uuid
 from calov.app import store
 ident=uuid.uuid4().hex
 body={'text':'add a task to inspect the duplicate guard','request_id':ident}
 a=client.post('/api/conversation',headers=headers,json=body)
 b=client.post('/api/conversation',headers=headers,json=body)
 assert a.status_code==200 and a.json()==b.json()
 assert sum(t['title']=='inspect the duplicate guard' for t in store.snapshot()['tasks'])==1
 assert client.get('/api/requests/'+ident,headers=headers).json()['status']=='complete'
 assert client.post('/api/conversation',headers=headers,json={**body,'text':'add a task to do something else'}).status_code==400

def test_pending_request_never_reexecutes():
 import uuid
 from calov.app import store
 ident=uuid.uuid4().hex;store.begin_request(ident,'add a task to never duplicate')
 assert client.post('/api/conversation',headers=headers,json={'text':'add a task to never duplicate','request_id':ident}).status_code==409
 assert not any(t['title']=='never duplicate' for t in store.snapshot()['tasks'])

def test_renderer_token_cannot_approve_critical_request():
 from calov.app import OWNER_TOKEN,store
 store.set_fact('approval test','value')
 preview=client.post('/api/conversation',headers=headers,json={'text':'forget memory about approval test'}).json()
 ident=preview['approval']['id']
 assert client.post('/api/approval',headers=headers,json={'id':ident}).status_code==403
 assert client.post('/api/approval',headers={**headers,'x-calov-owner-token':OWNER_TOKEN},json={'id':ident}).status_code==200
 assert client.post('/api/approval',headers={**headers,'x-calov-owner-token':OWNER_TOKEN},json={'id':ident}).status_code==400
 assert 'owner' not in str(client.get('/bootstrap').json()).casefold()

def test_diagnostics_reports_offline_model_and_muted_output():
 from unittest.mock import patch
 with patch('calov.app.urlopen',side_effect=OSError('offline')),patch('calov.mac_controls.handle',return_value={'action':'mac_control','reply':'Speaker settings: output volume:0, output muted:true'}):
  data=client.get('/api/diagnostics',headers=headers).json()
 assert next(c for c in data['checks'] if c['name']=='Local AI')['ok'] is False
 assert next(c for c in data['checks'] if c['name']=='Mac speakers')['ok'] is False
 assert next(c for c in data['checks'] if c['name']=='Local service')['ok'] is True


def test_diagnostics_identifies_voicestudio_outage_without_synthesizing():
 from unittest.mock import patch
 from calov.app import store
 original=store.preferences()
 try:
  store.save_preferences(original.model_copy(update={'speech_provider':'voicestudio'}))
  with patch('calov.app.urlopen',side_effect=OSError('offline')) as request,patch('calov.mac_controls.handle',return_value={'action':'mac_control','reply':'output volume:50, output muted:false'}):
   data=client.get('/api/diagnostics',headers=headers).json()
  check=next(c for c in data['checks'] if c['name']=='VoiceStudio output')
  assert not check['ok'] and 'fallback' in check['detail']
  assert any(call.args[0]=='http://127.0.0.1:3900/health' for call in request.call_args_list)
  assert not any('audio/speech' in call.args[0] for call in request.call_args_list)
 finally:store.save_preferences(original)

def test_semantic_diagnostics_reports_local_model_and_index():
 import io,json
 from unittest.mock import patch
 import calov.app as backend
 from calov.semantic_memory import SemanticMemory,MODEL
 payload=json.dumps({'models':[{'name':backend.MODEL},{'name':MODEL}]}).encode()
 response=io.BytesIO(payload);response.status=200
 with patch.object(backend.store,'semantic',SemanticMemory(backend.store)),patch('calov.app.urlopen',return_value=response),patch('calov.mac_controls.handle',return_value={'action':'mac_control','reply':'output volume:50, output muted:false'}):
  data=client.get('/api/diagnostics',headers=headers).json()
 entry=next(c for c in data['checks'] if c['name']=='Semantic memory')
 assert entry['ok'] and 'cached locally' in entry['detail']

def test_stream_actions_and_replay_are_atomic():
 import uuid,json
 from calov.app import store
 body={'text':'add a task to verify stream deduplication','request_id':uuid.uuid4().hex}
 first=client.post('/api/conversation/stream',headers=headers,json=body)
 events=[json.loads(line) for line in first.text.splitlines()]
 assert first.status_code==200 and [e['type'] for e in events]==['done']
 second=client.post('/api/conversation/stream',headers=headers,json=body)
 assert second.text==first.text
 assert sum(t['title']=='verify stream deduplication' for t in store.snapshot()['tasks'])==1
 assert client.post('/api/conversation/stream',headers=headers,json={'text':'hello'}).status_code==400

def test_stream_critical_action_has_no_provisional_confirmation():
 import uuid,json
 response=client.post('/api/conversation/stream',headers=headers,json={'text':'forget my project notes','request_id':uuid.uuid4().hex})
 events=[json.loads(line) for line in response.text.splitlines()]
 assert [e['type'] for e in events]==['done']
 assert events[0]['result']['action']=='approval_required'

def test_audio_artifacts_require_auth_and_manifest_membership():
 import json,uuid,time
 from calov.app import conversation
 a=conversation.audio_studio;ident=uuid.uuid4().hex[:12];folder=a.root/ident;folder.mkdir();(folder/'transcript.txt').write_text('Synthetic transcript')
 with a.store.connect() as db:db.execute('INSERT INTO audio_jobs VALUES(?,?,?,?,?,?,?)',(ident,'transcribe','complete','{"source":"test.wav"}',json.dumps({'files':['transcript.txt']}),'',time.time()))
 url=f'/api/audio/jobs/{ident}/files/transcript.txt'
 assert client.get(url).status_code==401
 assert client.get(url,headers=headers).text=='Synthetic transcript'
 assert client.get(f'/api/audio/jobs/{ident}/files/input.wav',headers=headers).status_code==404
 assert client.get('/api/audio/jobs/missing',headers=headers).status_code==404
 assert client.get('/api/audio/narrators',headers=headers).json()['business']['language']=='en'
 assert client.put('/api/audio/narrators/business',headers=headers,json={'model':'remote','voice':'unknown'}).status_code==422

def test_scheduler_token_is_restricted_to_read_only_briefing(monkeypatch):
 from calov.app import AUTOMATION_TOKEN
 monkeypatch.setattr('calov.automation.collect',lambda s:{'reply':'Synthetic briefing','external_writes':False})
 narrow={'x-calov-automation-token':AUTOMATION_TOKEN}
 assert client.get('/api/automation/briefing',headers=narrow).status_code==200
 assert client.get('/api/state',headers=narrow).status_code==401
 assert client.post('/api/tasks',headers=narrow,json={'title':'Unwanted'}).status_code==401
 assert client.post('/api/automation/briefing',headers=narrow).status_code==401
 assert client.get('/api/automation/briefing').status_code==401
 assert client.get('/api/automation/briefing',headers={**narrow,'origin':'https://example.com'}).status_code==403
