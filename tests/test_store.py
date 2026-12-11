import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone
import pytest
from calov.store import Store

@pytest.fixture
def store(tmp_path):
    return Store(tmp_path/'test.db')

def test_persistence_and_restore(store, tmp_path):
    ident=store.add_task('Review Fida','Fida')
    store.update_task(ident, {'status':'done'})
    store.backup(tmp_path/'backup.db')
    restored=Store(tmp_path/'backup.db')
    assert restored.snapshot()['tasks'][0]['status']=='done'
    assert len(restored.snapshot()['events'])==2

def test_single_session_and_restart(store):
    store.start('Design')
    restarted=Store(store.path)
    with pytest.raises(ValueError): restarted.start('Code')
    restarted.stop()
    restarted.start('Code')
    assert sum(not s['ended'] for s in restarted.snapshot()['sessions'])==1

def test_missed_reminder_is_recovered_once(store):
    due=(datetime.now(timezone.utc)-timedelta(minutes=1)).isoformat()
    ident=store.remind('Call',due)
    restarted=Store(store.path)
    restarted.tick(); restarted.tick()
    assert restarted.snapshot()['reminders'][0]['status']=='due'
    assert len([e for e in restarted.snapshot()['events'] if e['kind']=='reminder.due'])==1
    restarted.dismiss(ident)
    restarted.tick()
    assert restarted.snapshot()['reminders'][0]['status']=='dismissed'

def test_invalid_task_does_not_end_session(store):
    store.start('Real work')
    with pytest.raises(ValueError):store.start('Wrong','missing')
    assert store.snapshot()['sessions'][0]['ended'] is None
