import time
import pytest
from unittest.mock import patch
from calov.conversation import Conversation,Intent
from calov.store import Store

def create(tmp_path):return Conversation(Store(tmp_path/'db'),'unused')

def test_history_delete_requires_current_desktop_approval(tmp_path):
 c=create(tmp_path);c.store.save_turn('design a page','Start with its purpose')
 r=c.turn('forget my conversation history');ident=r['approval']['id']
 assert c.store.recall('design')
 assert c.turn('yes')['action']=='approval_required'
 assert c.store.recall('design')
 assert c.approvals.confirm(ident)['action']=='approval_completed'
 assert not c.store.recall('design')
 with pytest.raises(ValueError):c.approvals.confirm(ident)

def test_stale_approval_and_unrelated_turn_cannot_execute(tmp_path):
 c=create(tmp_path);r=c.turn('enable file access');ident=r['approval']['id']
 c.turn('hello')
 with pytest.raises(ValueError):c.approvals.confirm(ident)
 r=c.turn('enable file access');c.approvals.pending['created']=time.monotonic()-121
 with pytest.raises(ValueError):c.approvals.confirm(r['approval']['id'])
 assert not c.store.preferences().file_read_access

def test_fact_deletion_cancellation_and_approval(tmp_path):
 c=create(tmp_path);c.store.set_fact('preferred editor','Zed')
 c.turn('forget memory about preferred editor');c.turn('cancel')
 assert c.store.facts()
 r=c.turn('forget memory about preferred editor');c.approvals.confirm(r['approval']['id'])
 assert not c.store.facts()

def test_context_survives_restart_but_actions_do_not(tmp_path):
 c=create(tmp_path)
 with patch.object(c,'infer',return_value=Intent(action='chat',reply='Try a clear wordmark.')):c.turn('Help me with a bakery logo')
 fresh=create(tmp_path)
 assert 'wordmark' in fresh.turn('where did we leave off')['reply']
 assert fresh.planner.pending is None and fresh.approvals.pending is None
 fresh.turn('new topic')
 assert create(tmp_path).history==[]
 assert fresh.store.recall('bakery')

def test_forgetting_history_erases_response_cache_without_replay(tmp_path):
 c=create(tmp_path);ident='privacy-request-id'
 c.store.begin_request(ident,'read private fixture');c.store.finish_request(ident,{'reply':'PRIVATE_CACHE_FIXTURE'})
 c.store.save_turn('private fixture','PRIVATE_CACHE_FIXTURE')
 result=c.turn('forget my conversation history');c.approvals.confirm(result['approval']['id'])
 assert c.store.request_result(ident)=={'status':'forgotten','result':None}
 fresh,row=c.store.begin_request(ident,'read private fixture')
 assert not fresh and row['status']=='forgotten'

def test_context_is_bounded_and_old_context_is_not_resumed(tmp_path):
 c=create(tmp_path)
 for i in range(7):c.store.save_turn('question '+str(i),'reply '+str(i))
 assert len(create(tmp_path).history)==8
 with c.store.connect() as db:db.execute("UPDATE conversations SET created='2000-01-01T00:00:00+00:00'")
 assert create(tmp_path).history==[]

def test_unsupported_critical_operations_do_not_become_actions(tmp_path):
 c=create(tmp_path)
 with patch.object(c,'infer',side_effect=AssertionError('Unsupported controls should not invoke a model')):
  for text in ['delete my Downloads','format my disk','send an email','post to Telegram','transfer money to someone']:
   assert c.turn(text)['action']=='capability_unavailable'
 assert not c.store.snapshot()['tasks']
 assert c.approvals.pending is None

def test_clearing_context_does_not_remove_personal_facts(tmp_path):
 c=create(tmp_path);c.store.set_fact('preferred editor','Zed');c.store.save_turn('layout discussion','Keep labels clear')
 c.turn('new topic');fresh=create(tmp_path)
 assert fresh.history==[]
 assert fresh.store.facts()[0]['value']=='Zed'
 assert fresh.store.recall('layout')


def test_cancel_also_clears_context_across_restart(tmp_path):
 c=create(tmp_path);c.store.save_turn('layout discussion','Keep labels clear')
 c=create(tmp_path);c.turn('cancel')
 assert create(tmp_path).history==[]
 assert c.store.recall('layout')
