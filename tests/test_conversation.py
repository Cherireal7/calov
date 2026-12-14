from datetime import datetime, timedelta, timezone
import pytest
from calov.store import Store
from calov.conversation import Conversation, Intent

@pytest.fixture
def conversation(tmp_path):
    return Conversation(Store(tmp_path/'voice.db'), 'unused')

def test_natural_task_and_followup_reference(conversation):
    conversation.infer=lambda _:Intent(action='task',title='Finish the Fida report',project='Fida',due='2026-12-12')
    reply=conversation.turn('I need to finish the Fida report tomorrow')
    assert reply['action']=='task'
    conversation.infer=lambda _:Intent(action='complete',task_id='LAST_TASK')
    conversation.turn('Actually, that is done')
    assert conversation.store.snapshot()['tasks'][0]['status']=='done'

def test_reminder_missing_time_does_not_write(conversation):
    conversation.infer=lambda _:Intent(action='reminder',title='Call the designer')
    assert 'When' in conversation.turn('Remind me to call the designer')['reply']
    assert not conversation.store.snapshot()['reminders']

def test_reject_unknown_task_reference(conversation):
    assert 'Which task' in conversation.execute(Intent(action='complete',task_id='invented'))
    assert not conversation.store.snapshot()['events']

def test_invalid_date_does_not_write(conversation):
    conversation.infer=lambda _:Intent(action='task',title='Something',due='tomorrow')
    assert conversation.turn('Add something')['action']=='clarify'
    assert not conversation.store.snapshot()['tasks']

def test_past_reminder_does_not_write(conversation):
    past=(datetime.now(timezone.utc)-timedelta(minutes=10)).isoformat()
    assert 'passed' in conversation.execute(Intent(action='reminder',title='Call',due=past))
    assert not conversation.store.snapshot()['reminders']

def test_cancel_clears_context_not_existing_data(conversation):
    conversation.store.add_task('Keep this')
    conversation.history=[{'role':'user','content':'something'}]
    conversation.turn('never mind')
    assert not conversation.history
    assert len(conversation.store.snapshot()['tasks'])==1

def test_voice_corrections_and_undo(conversation):
    conversation.turn('I need to finish the Fida report tomorrow')
    conversation.turn('make it urgent')
    assert conversation.store.snapshot()['tasks'][0]['priority']=='high'
    conversation.turn('undo that')
    assert conversation.store.snapshot()['tasks'][0]['priority']=='normal'
    conversation.turn('rename that to Review the delivery numbers')
    assert conversation.store.snapshot()['tasks'][0]['title']=='Review the delivery numbers'
    conversation.turn('make it today')
    from calov.conversation import ZONE
    assert conversation.store.snapshot()['tasks'][0]['due']==datetime.now(ZONE).date().isoformat()

def test_undo_creation_and_protect_later_changes(conversation):
    conversation.turn('I need to write a brief')
    conversation.turn('undo that')
    assert not conversation.store.snapshot()['tasks']
    conversation.turn('I need to write a brief')
    task=conversation.store.snapshot()['tasks'][0]
    conversation.store.update_task(task['id'],{'title':'Edited elsewhere'})
    conversation.turn('undo that')
    assert conversation.store.snapshot()['tasks'][0]['title']=='Edited elsewhere'

def test_snooze_and_cancel_reminder(conversation):
    conversation.turn('Remind me in ten minutes to check the report')
    old=conversation.store.snapshot()['reminders'][0]
    conversation.turn('snooze that for thirty minutes')
    new=conversation.store.snapshot()['reminders'][0]
    assert new['id']==old['id'] and new['due']>old['due']
    conversation.turn('cancel that reminder')
    assert conversation.store.snapshot()['reminders'][0]['status']=='dismissed'

def test_recap_does_not_claim_unrecorded_work(conversation):
    reply=conversation.turn('review my day')['reply']
    assert '0 tasks' in reply and 'only reflects work recorded' in reply

def test_atomic_voice_session_switch(conversation):
 conversation.turn('start working on design')
 conversation.turn('switch to Fida operations')
 sessions=conversation.store.snapshot()['sessions']
 assert len(sessions)==2
 active=next(s for s in sessions if not s['ended'])
 old=next(s for s in sessions if s['ended'])
 assert active['started']==old['ended']
 conversation.turn('switch to Fida operations')
 assert len(conversation.store.snapshot()['sessions'])==2

def test_ambiguous_completion_asks_then_resolves(conversation):
 conversation.store.add_task('Review Fida report')
 conversation.store.add_task('Review Doxa report')
 reply=conversation.turn('mark report done')['reply']
 assert 'Which one?' in reply
 assert all(t['status']=='open' for t in conversation.store.snapshot()['tasks'])
 conversation.turn('the second one')
 assert sum(t['status']=='done' for t in conversation.store.snapshot()['tasks'])==1

def test_cancel_pending_choice_does_not_complete(conversation):
 conversation.store.add_task('Report one')
 conversation.store.add_task('Report two')
 conversation.turn('mark report done')
 conversation.turn('never mind')
 assert conversation.pending_choice is None
 assert all(t['status']=='open' for t in conversation.store.snapshot()['tasks'])

def test_quiet_hours_by_voice(conversation):
 conversation.turn('set quiet hours from 10 PM to 7 AM')
 p=conversation.store.preferences()
 assert p.quiet_enabled and p.quiet_start=='22:00' and p.quiet_end=='07:00'
 conversation.turn('turn off quiet hours')
 assert not conversation.store.preferences().quiet_enabled

def test_briefing_voice_aliases_use_cache_without_model(conversation,monkeypatch):
    from calov import automation
    monkeypatch.setattr(automation,'latest',lambda store:{'action':'daily_briefing','reply':'Cached briefing.'})
    monkeypatch.setattr(automation,'collect',lambda store:{'action':'daily_briefing','reply':'Refreshed briefing.'})
    for phrase in ('morning briefing','daily briefing','give me my morning briefing'):
        assert conversation.turn(phrase)['reply']=='Cached briefing.'
    assert conversation.turn('refresh my connected briefing')['reply']=='Refreshed briefing.'
