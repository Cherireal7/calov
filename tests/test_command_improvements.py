from datetime import datetime,timedelta
from unittest.mock import patch
from calov.conversation import Conversation,Intent,ZONE
from calov.store import Store
from calov.phrasing import normalize

def conversation(tmp_path):return Conversation(Store(tmp_path/'test.db'),'unused')

def test_priority_persists_in_single_task(tmp_path):
 c=conversation(tmp_path)
 c.execute(Intent(action='task',title='Test checkout',priority='high'))
 assert c.store.snapshot()['tasks'][0]['priority']=='high'

def test_casual_compound_preview_and_confirm(tmp_path):
 c=conversation(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('No model needed')),patch.object(c.planner,'infer',side_effect=AssertionError('No model needed')):
  result=c.turn('Could you put review the layout on my list, then make that task high priority?')
  assert result['action']=='plan_preview'
  assert not c.store.snapshot()['tasks']
  assert c.turn('do it')['action']=='batch'
  task=c.store.snapshot()['tasks'][0]
  assert task['title']=='review the layout'
  assert task['priority']=='high'
  assert c.turn('do it')['action']=='clarify'

def test_casual_reminder_and_priority(tmp_path):
 c=conversation(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('No model needed')):
  assert c.turn('Could you nudge me in fifteen minutes to check the report?')['action']=='reminder'
  assert c.turn('Please add a task to review the draft high priority')['action']=='task'
 assert c.store.snapshot()['tasks'][0]['priority']=='high'

def test_negation_not_removed():
 assert normalize('Please do not delete anything')=='do not delete anything'
 assert normalize("I don't want to start a timer")=="I don't want to start a timer"

def test_daily_briefing_grounded(tmp_path):
 c=conversation(tmp_path)
 today=datetime.now(ZONE).date()
 c.store.add_task('Overdue report',due=(today-timedelta(days=1)).isoformat())
 c.store.add_task('Today task',due=today.isoformat())
 answer=c.turn('Give me my morning briefing')
 assert '2 open tasks, 1 due today, and 1 overdue' in answer['reply']
 assert len(answer['entries'])==2

def test_reject_overlong_plan_before_any_changes(tmp_path):
 c=conversation(tmp_path)
 answer=c.turn(' and '.join('add a task to item '+str(i) for i in range(7)))
 assert answer['action']=='clarify'
 assert c.store.snapshot()['tasks']==[]

def test_phrase_shortcut_is_reversible(tmp_path):
 c=conversation(tmp_path)
 assert c.turn('When I say design time I mean start working on design')['action']=='alias_saved'
 assert 'design time' in c.turn('list my phrase shortcuts')['reply']
 assert c.turn('design time')['action']=='start'
 assert c.turn('forget phrase shortcut design time')['action']=='alias_deleted'
 assert c.store.alias('design time') is None
