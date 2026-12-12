from calov.knowledge import Knowledge
from calov.store import Store
from calov.files import FileReader
from calov.preferences import Preferences
import pytest

def setup(tmp_path):
 s=Store(tmp_path/'state.db');s.semantic=None
 s.save_preferences(Preferences(file_read_access=True))
 return s,Knowledge(s,FileReader(tmp_path))

def test_selected_notes_provenance_stale_and_forget(tmp_path):
 s,k=setup(tmp_path);p=tmp_path/'launch.md';p.write_text('Mamata booking uses direct Telegram links. No stored reservation step.')
 result=k.index(str(p));assert result['source']==str(p)
 found=k.search('Mamata booking');assert found and found[0]['source']==str(p) and found[0]['indexed_at']
 p.write_text('Mamata booking has changed.');assert not k.search('Mamata booking')
 k.index(str(p));assert k.search('Mamata booking')
 k.forget();assert p.exists() and not k.search('Mamata booking')
 with s.connect() as db:assert db.execute('SELECT count(*) FROM note_chunks').fetchone()[0]==0

def test_notes_respect_access_and_secrets(tmp_path):
 s,k=setup(tmp_path);p=tmp_path/'plan.md';p.write_text('Bakery design procedure')
 k.index(str(p));s.save_preferences(Preferences(file_read_access=False))
 assert not k.search('Bakery')
 with pytest.raises(ValueError):k.index(str(p))
 s.save_preferences(Preferences(file_read_access=True));secret=tmp_path/'.env';secret.write_text('secret')
 with pytest.raises(ValueError):k.index(str(secret))

def test_note_answers_do_not_persist_excerpts(tmp_path,monkeypatch):
 from calov.conversation import Conversation
 from calov.conversation import Intent
 s,k=setup(tmp_path);c=Conversation(s,'unused')
 def infer(text):
  c._private_dialogue=True
  return Intent(action='chat',reply='A selected note contains private design details.')
 monkeypatch.setattr(c,'infer',infer)
 c.turn('Help me with a design')
 assert not s.recent_context()

def test_note_vectors_and_embedding_failure_fall_back(tmp_path):
 s,k=setup(tmp_path)
 class Embedding:
  retry_after=0
  def embed(self,texts,truncate=False):return [[1.,0.] for _ in texts]
 s.semantic=Embedding();p=tmp_path/'guide.md';p.write_text('Prepare artwork for print delivery.')
 k.index(str(p));assert k.search('production checklist')[0]['source']==str(p)
 def fail(*args,**kwargs):raise OSError('offline')
 s.semantic.embed=fail
 assert k.search('artwork') and s.semantic.retry_after>0

def test_forget_index_requires_owner_confirmation_and_keeps_source(tmp_path):
 from calov.conversation import Conversation
 s,k=setup(tmp_path);p=tmp_path/'guide.md';p.write_text('Design delivery checklist.');k.index(str(p))
 c=Conversation(s,'unused')
 assert c.turn('forget my project notes')['action']=='approval_required'
 assert k.list()
 assert c.turn('yes')['action']!='notes_forgotten'
 assert k.list() and p.exists()

def test_forget_scrubs_cached_note_answers_but_retains_request_id(tmp_path):
 s,k=setup(tmp_path);s.begin_request('note-result','explain document')
 s.finish_request('note-result',{'action':'chat','reply':'Private source excerpt','sources':[{'source':'guide.md'}]})
 k.forget();result=s.request_result('note-result')
 assert 'Private' not in str(result) and result['status']=='complete'
 assert not s.begin_request('note-result','explain document')[0]
