import time
from unittest.mock import patch
from calov.conversation import Conversation,Intent
from calov.store import Store

def make(tmp_path):return Conversation(Store(tmp_path/'memory.db'),'unused')

def test_natural_identity_and_correction_survive_restarts(tmp_path):
 c=make(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('Memory operations must work offline')):
  assert c.turn('Remember my name is Alex')['action']=='memory_saved'
  assert c.turn('Remember I mostly speak English')['action']=='memory_saved'
  assert 'English' in c.turn('What is my primary language?')['reply']
  c.turn('Remember my preferred editor is Zed')
  result=c.turn('Update memory about my preferred editor to VS Code')
  assert 'Updated' in result['reply']
  assert c.turn('repeat that')['reply']==result['reply']
 fresh=make(tmp_path)
 with patch.object(fresh,'infer',side_effect=AssertionError('Do not invent saved values')):
  assert 'Alex' in fresh.turn("What's my name?")['reply']
  assert 'VS Code' in fresh.turn('What is my preferred editor?')['reply']
  assert 'VS Code' in fresh.turn('what did I ask you to remember')['reply']
 assert len(fresh.store.facts())==3
 assert not fresh.store.snapshot()['tasks']

def test_memory_missing_or_incomplete_is_not_a_task(tmp_path):
 c=make(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('No inference for incomplete memory')):
  assert 'do not have' in c.turn('do you remember my name')['reply']
  assert c.turn('Remember that')['action']=='clarify'
  assert c.turn('Remember to call someone')['action']=='clarify'
 assert not c.store.facts() and not c.store.snapshot()['tasks']

def test_idle_keeps_recent_dialogue_but_expires_action_targets(tmp_path):
 c=make(tmp_path)
 c.turn('add a task to review the layout')
 with patch.object(c,'infer',return_value=Intent(action='chat',reply='Keep the delivery address fields grouped.')):
  c.turn('Help me with a checkout screen')
 c.last_turn=time.monotonic()-601
 assert 'delivery address' in c.turn('where did we leave off')['reply']
 with patch.object(c,'infer',side_effect=AssertionError('Do not guess an old task')):
  assert c.turn('make it urgent')['action']=='clarify'
 assert c.store.snapshot()['tasks'][0]['priority']=='normal'
 fresh=make(tmp_path)
 assert 'delivery address' in fresh.turn('where did we leave off')['reply']

def test_idle_drops_pending_multi_action_approval(tmp_path):
 c=make(tmp_path);c.turn('add a task to check the logo and make that task urgent')
 assert c.planner.pending
 c.last_turn=time.monotonic()-601
 with patch.object(c,'infer',return_value=Intent(action='chat',reply='What would you like to do?')):c.turn('yes')
 assert not c.planner.pending and not c.store.snapshot()['tasks']

def test_contextless_repairs_and_social_greetings_work_offline(tmp_path):
 c=make(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('No context to invent')):
  for text in ['why','explain that','make it shorter','give me another example']:
   assert c.turn(text)['action']=='clarify'
  for text in ['hey there','good evening','are you listening']:
   assert c.turn(text)['action']=='chat'
 assert not c.store.snapshot()['tasks']

def test_facts_persist_after_context_clear_and_forgetting_still_needs_owner(tmp_path):
 c=make(tmp_path);c.turn('Remember I prefer to be called Alex')
 c.turn('new topic');c=make(tmp_path)
 assert 'Alex' in c.turn('what should you call me')['reply']
 result=c.turn('forget memory about preferred name')
 assert result['action']=='approval_required'
 assert c.turn('yes')['action']=='approval_required'
 assert c.store.facts()
 c.approvals.confirm(result['approval']['id'])
 assert not make(tmp_path).store.facts()
