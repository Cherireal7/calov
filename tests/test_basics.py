import time
from unittest.mock import patch
from calov.conversation import Conversation,Intent
from calov.store import Store

def setup(tmp_path):return Conversation(Store(tmp_path/'db'),'unused')

def test_greeting_thanks_and_end_work_without_model(tmp_path):
 c=setup(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('No model required')):
  assert c.turn('hello')['action']=='chat'
  assert c.turn('thanks')['action']=='chat'
  assert c.turn('goodbye')['action']=='conversation_end'
 assert c.history==[] and c.tool_context is None
 assert c.last_task is None

def test_context_statement_does_not_start_session(tmp_path):
 c=setup(tmp_path)
 with patch.object(c,'infer',return_value=Intent(action='start',title='logo design')):
  assert c.turn("I'm working on a logo")['action']=='clarify'
 assert c.store.snapshot()['sessions']==[]
 with patch.object(c,'infer',return_value=Intent(action='chat',reply='Try a simpler wordmark first.')):
  assert c.turn('I need to understand typography')['action']=='chat'
 assert c.store.snapshot()['tasks']==[]

def test_short_reply_is_conversation_not_action(tmp_path):
 c=setup(tmp_path);c.turn('hello')
 with patch.object(c,'infer',return_value=Intent(action='task',title='Unrequested')):
  assert c.turn('yes')['action']=='clarify'
 assert c.store.snapshot()['tasks']==[]

def test_yes_confirms_only_a_current_preview(tmp_path):
 c=setup(tmp_path)
 assert c.turn('add a task to review the logo and make that task urgent')['action']=='plan_preview'
 assert c.turn('yes')['action']=='batch'
 assert len(c.store.snapshot()['tasks'])==1
 assert c.turn('add a task to check the export and make that task urgent')['action']=='plan_preview'
 c.turn('hello')
 assert c.planner.pending is None
 with patch.object(c,'infer',return_value=Intent(action='chat',reply='What would you like to discuss?')):
  assert c.turn('yes')['action']=='chat'
 assert len(c.store.snapshot()['tasks'])==1

def test_new_topic_clears_only_conversation(tmp_path):
 c=setup(tmp_path);c.turn('add a task to check the export')
 c.turn('new topic')
 assert c.history==[] and c.last_task is None
 assert len(c.store.snapshot()['tasks'])==1


def test_natural_open_task_queries_work_without_model(tmp_path):
 c=setup(tmp_path)
 c.turn('add a task to inspect the signage')
 c.turn('add a task to check the old draft')
 c.turn('mark that done')
 before=c.store.snapshot()
 with patch.object(c,'infer',side_effect=AssertionError('Task reads should not need inference')):
  for text in ['List my outstanding tasks','Could you show my open tasks?','Show me my pending tasks','List my tasks']:
   result=c.turn(text)
   assert result['action']=='plan'
   assert 'inspect the signage' in result['reply']
   assert 'old draft' not in result['reply']
 after=c.store.snapshot()
 assert before['tasks']==after['tasks']
 assert before['sessions']==after['sessions']
 assert before['reminders']==after['reminders']


def test_task_query_normalization_is_not_applied_inside_content():
 from calov.phrasing import normalize
 for text in ['Do not list my tasks','Add a task to list my outstanding tasks','Show my completed tasks']:
  assert normalize(text)==text

def test_extended_acknowledgements_and_corrections_are_not_task_actions(tmp_path):
 c=setup(tmp_path)
 for text in ['Yes, a phone call','No, we use a magic link','Actually the launch moved to July','Sorry, I meant the mobile layout','Make it shorter']:
  with patch.object(c,'infer',return_value=Intent(action='task',title='Should not be created')):
   assert c.turn(text)['action']=='clarify'
 assert not c.store.snapshot()['tasks']

def test_natural_focus_and_remaining_tasks_are_offline(tmp_path):
 c=setup(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('No inference required')):
  assert c.turn('Begin a work session for fixing the navigation')['action']=='start'
  assert c.store.snapshot()['sessions'][0]['label']=='fixing the navigation'
  assert c.turn('Stop my work timer')['action']=='stop'
  assert c.turn('Show me what tasks remain')['action']=='plan'

def test_questions_cannot_become_unrequested_writes(tmp_path):
 c=setup(tmp_path)
 for text in ['Is the design too busy?','Should I change the heading?','Do you think the layout works?','Can I improve this?']:
  with patch.object(c,'infer',return_value=Intent(action='task',title='Unrequested task')):
   assert c.turn(text)['action']=='clarify'
 assert not c.store.snapshot()['tasks']

def test_voice_recovery_and_stop_commands_do_not_need_a_model(tmp_path):
 c=setup(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('These controls must work offline')):
  assert c.turn('run diagnostics')['action']=='diagnostics_requested'
  assert c.turn('stop listening')['action']=='microphone_mute'
  # Returns a desktop request; this test never shuts down the host.
  assert c.turn('stop Calov')['action']=='shutdown_requested'
