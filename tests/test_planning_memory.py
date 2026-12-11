import pytest
from calov.store import Store
from calov.conversation import Conversation

@pytest.fixture
def c(tmp_path):return Conversation(Store(tmp_path/'test.db'),'unused')

def test_preview_then_atomic_batch(c):
    result=c.turn('Add a task to review the report and remind me in ten minutes to call the designer')
    assert result['action']=='plan_preview'
    assert not c.store.snapshot()['tasks'] and not c.store.snapshot()['reminders']
    result=c.turn('do it')
    assert result['completed']==2
    assert len(c.store.snapshot()['tasks'])==1 and len(c.store.snapshot()['reminders'])==1
    c.turn('do it')
    assert len(c.store.snapshot()['tasks'])==1

def test_batch_followup_reference(c):
    c.turn('I need to review the report and make it urgent')
    c.turn('do it')
    assert c.store.snapshot()['tasks'][0]['priority']=='high'

def test_invalid_plan_is_all_or_nothing(c):
    result=c.turn('Add a task to review the report and stop my work session')
    assert result['action']=='clarify'
    assert not c.store.snapshot()['tasks']

def test_cancel_plan(c):
    c.turn('Add task one and add task two')
    c.turn('cancel')
    assert c.turn('do it')['action']=='clarify'
    assert not c.store.snapshot()['tasks']

def test_missing_time_does_not_create_partial_task(c):
    result=c.turn('Add a task to review the report and remind me to call the designer')
    assert result['action']=='clarify'
    assert not c.store.snapshot()['tasks']

def test_memory_persists_and_deletes(c):
    c.turn('I need to review the Fida plan')
    restarted=Conversation(Store(c.store.path),'unused')
    assert 'Fida' in restarted.turn('what did we discuss about Fida')['reply']
    approval=restarted.turn('forget my conversation history')
    if approval.get('approval'): restarted.approvals.confirm(approval['approval']['id'])
    assert not restarted.store.recall('Fida')
    assert len(restarted.store.snapshot()['tasks'])==1

def test_phrase_correction_is_explicit_and_persistent(c):
    c.turn('when I say morning priorities I mean plan my day')
    restarted=Conversation(Store(c.store.path),'unused')
    assert restarted.turn('morning priorities')['action']=='plan'

def test_conjunction_in_task_name_not_split(c):
    assert len(c.planner.clauses('Add task design and development'))==1

def test_failure_after_preview_rolls_back(c):
    c.turn('Add task new task and start working on design')
    c.store.start('Other work')
    result=c.turn('do it')
    assert result['action']=='clarify'
    assert not c.store.snapshot()['tasks']

def test_observed_create_then_priority_regression(c):
    c.infer=lambda _:(_ for _ in ()).throw(AssertionError('Should use deterministic known pattern'))
    result=c.turn('Create a task to review the report and make that task high priority.')
    assert result['action']=='plan_preview'
    c.turn('do it')
    assert c.store.snapshot()['tasks'][0]['priority']=='high'

def test_memory_deletion_does_not_remove_aliases(c):
    c.turn('when I say daily focus I mean plan my day')
    approval=c.turn('forget my conversation history')
    if approval.get('approval'): c.approvals.confirm(approval['approval']['id'])
    assert c.store.alias('daily focus')=='plan my day'
