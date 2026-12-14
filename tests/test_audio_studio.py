import io,json,wave
from pathlib import Path
from unittest.mock import patch
import pytest
from calov.store import Store
from calov.files import FileReader
from calov.preferences import Preferences
from calov.audio_studio import AudioStudio

def studio(tmp_path):
 s=Store(tmp_path/'state.db');s.save_preferences(Preferences(file_read_access=True));return AudioStudio(s,'unused',FileReader(tmp_path))
def wav():
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b'\x01\x00'*16000)
 return b.getvalue()

def test_narration_preserves_source_and_pauses(tmp_path):
 a=studio(tmp_path);p=tmp_path/'script.txt';text='First passage.\n\nSecond passage.';p.write_text(text);out=tmp_path/'out';out.mkdir()
 a.request=lambda *args,**kwargs:wav()
 r=a.narrate(p,out,a.profiles()['business'])
 assert p.read_text()==text and 'narration.wav' in r['files']
 with wave.open(str(out/'narration.wav')) as w:assert w.getnframes()==39200
 with pytest.raises(ValueError):
  p.write_text('ሰላም');a.narrate(p,out,a.profiles()['business'])

def test_protected_sources_and_disabled_access(tmp_path):
 a=studio(tmp_path);p=tmp_path/'.env';p.write_text('secret')
 with pytest.raises(ValueError):a.source(str(p),'narrate')
 p=tmp_path/'script.txt';p.write_text('test');link=tmp_path/'link.txt';link.symlink_to(p)
 with pytest.raises(ValueError):a.source(str(link),'narrate')
 a.store.save_preferences(Preferences(file_read_access=False))
 with pytest.raises(ValueError):a.source(str(p),'narrate')

def test_task_extraction_requires_separate_preview_and_confirmation(tmp_path):
 from calov.conversation import Conversation
 a=studio(tmp_path);c=Conversation(a.store,'unused');c.audio_studio=a
 with a.store.connect() as db:db.execute('INSERT INTO audio_jobs VALUES(?,?,?,?,?,?,?)',('abcdef123456','transcribe','complete','{"source":"meeting.wav"}',json.dumps({'notes':{'tasks':['Review the artwork'],'summary':'Review proposed','decisions':[],'questions':[]}}),'',1))
 assert not a.store.snapshot()['tasks']
 result=c.turn('review audio tasks');assert result['action']=='plan_preview' and not a.store.snapshot()['tasks']
 assert c.turn('do it')['action']=='batch'
 assert len(a.store.snapshot()['tasks'])==1
 c.turn('do it');assert len(a.store.snapshot()['tasks'])==1

def test_interrupted_jobs_not_replayed_and_remote_asr_rejected(tmp_path):
 a=studio(tmp_path)
 with a.store.connect() as db:db.execute('INSERT INTO audio_jobs VALUES(?,?,?,?,?,?,?)',('abcdef123456','transcribe','running','{"source":"x.wav"}','{}','',1))
 a.recover();assert a.get()['status']=='interrupted'
 a.request=lambda *args,**kwargs:json.dumps({'target':'remote'}).encode()
 with pytest.raises(ValueError,match='local'):a.ready('transcribe')

def test_job_failure_is_visible_and_never_claims_success(tmp_path):
 a=studio(tmp_path);p=tmp_path/'script.txt';p.write_text('Test narration')
 with patch('calov.audio_studio._JOBS.put_nowait'):
  result=a.submit('narrate',str(p));ident=result['job_id']
 a.ready=lambda *a:None
 a.request=lambda *a,**kw:b'not audio'
 a.run(ident);assert a.get(ident)['status']=='failed';assert not a.status(ident)['artifacts']

def test_silence_never_reaches_recognizer(tmp_path):
 a=studio(tmp_path);p=tmp_path/'silent.wav';out=tmp_path/'out';out.mkdir()
 with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(bytes(32000))
 with patch('calov.audio_studio.httpx.Client',side_effect=AssertionError('Must not send silence')):
  result=a.transcribe(p,out,'en')
 assert result['speech_detected'] is False and not a.store.snapshot()['tasks']

def test_wrong_script_amharic_output_does_not_become_tasks(tmp_path):
 a=studio(tmp_path);p=tmp_path/'sample.wav';p.write_bytes(wav());out=tmp_path/'out';out.mkdir()
 class Response:
  def raise_for_status(self):pass
  def json(self):return {'text':'wrong script only'}
 class Client:
  def __init__(self,*a,**k):pass
  def __enter__(self):return self
  def __exit__(self,*a):pass
  def post(self,*a,**k):return Response()
 with patch('calov.audio_studio.httpx.Client',Client),patch.object(a,'extract',side_effect=AssertionError('Do not extract from wrong-language output')):
  result=a.transcribe(p,out,'am')
 assert result['review_required'] and 'notes' not in result
