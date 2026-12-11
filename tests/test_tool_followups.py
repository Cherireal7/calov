import io,json,time
from unittest.mock import patch
from calov.conversation import Conversation
from calov.store import Store
from calov.files import FileReader

def setup(tmp_path):
 c=Conversation(Store(tmp_path/'db'),'unused');c.files=FileReader(tmp_path)
 approval=c.turn('enable file access')
 if approval.get('approval'): c.approvals.confirm(approval['approval']['id'])
 (tmp_path/'note.md').write_text('PRIVATE_FIXTURE. Use short labels for checkout fields.')
 c.turn('find note.md');c.turn('read result one')
 return c

def test_tool_followup_is_grounded_but_not_persisted(tmp_path):
 c=setup(tmp_path)
 body={'message':{'content':json.dumps({'action':'chat','reply':'PRIVATE_FIXTURE recommends short labels to keep the form understandable.'})}}
 with patch('calov.conversation.urlopen',return_value=io.BytesIO(json.dumps(body).encode())) as request:
  answer=c.turn('Explain that')
  prompt=json.loads(request.call_args.args[0].data)['messages'][0]['content']
  assert 'PRIVATE_FIXTURE' in prompt
 assert answer['source'].endswith('note.md')
 assert c.store.recall('PRIVATE_FIXTURE')==[]
 assert not any('PRIVATE_FIXTURE' in m['content'] for m in c.history)
 assert not c.store.snapshot()['tasks']

def test_tool_context_expires_and_clears_on_unrelated_turn(tmp_path):
 c=setup(tmp_path)
 approval=c.turn('enable file access')
 if approval.get('approval'): c.approvals.confirm(approval['approval']['id'])
 assert c.tool_context is None
 c.turn('read result one');c.tool_context['created']=time.monotonic()-301
 result=c.turn('repeat that')
 assert 'PRIVATE_FIXTURE' not in result['reply']
 assert c.tool_context is None

def test_repeating_tool_output_is_not_a_second_tool_execution(tmp_path):
 c=setup(tmp_path)
 with patch.object(c.files,'handle',side_effect=AssertionError('Do not reread')):
  assert 'PRIVATE_FIXTURE' in c.turn('repeat your last answer')['reply']
 c.turn('disable file access')
 assert c.tool_context is None


def test_personal_fact_followup_does_not_use_an_old_topic(tmp_path):
 c=Conversation(Store(tmp_path/'db'),'unused')
 c.store.set_fact('work roles','Private example role')
 c.turn('what do you know about me')
 assert 'Private example role' in c.tool_context['data']['reply']
 answer=c.turn('repeat that')
 assert 'Private example role' in answer['reply']
 assert c.store.recall('Private example role')==[]
