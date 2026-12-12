import io,json
from unittest.mock import patch
from calov.store import Store
from calov.conversation import Conversation

def setup(tmp_path):
 s=Store(tmp_path/'db');s.set_fact('ZEWED work','Two reels and three posts weekly.')
 s.set_fact('Mamata project','Tour website with direct booking links.')
 return s,Conversation(s,'unused')

def test_typo_deletion_transposition_and_case(tmp_path):
 s,c=setup(tmp_path)
 for name in ['Zewd','Zewde','ZEWED']:
  result=c.turn('what do you remember about '+name)
  assert result['action']=='memory_read' and 'Two reels' in result['reply']
 assert 'Tour website' in c.turn('what do you know about Mamta')['reply']

def test_exact_names_win_and_ambiguity_does_not_guess(tmp_path):
 s,c=setup(tmp_path);s.set_fact('Zewad project','Different client.')
 assert c.turn('what do you know about Zewd')['action']=='clarify'
 assert 'Two reels' in c.turn('what do you know about Zewed')['reply']
 s.set_fact('preferred editor','Zed')
 assert s.resolve_memory_query('Zed')['matches']==[]
 assert not s.relevant_facts('unrelatedplanet',include_core=False)

def test_followup_prompt_receives_fuzzy_memory_without_action_rewrite(tmp_path):
 s,c=setup(tmp_path)
 body={'message':{'content':json.dumps({'action':'chat','reply':'ZEWED has two reels and three posts weekly.'})}}
 with patch('calov.conversation.urlopen',return_value=io.BytesIO(json.dumps(body).encode())) as call:
  result=c.turn('What about Zewd?')
  payload=json.loads(call.call_args.args[0].data)
 assert 'Two reels' in payload['messages'][0]['content']
 assert payload['messages'][-1]['content']=='What about Zewd?'
 assert not s.snapshot()['tasks']

def test_typo_resolution_does_not_rename_saved_facts_or_action_targets(tmp_path):
 s,c=setup(tmp_path)
 c.turn('add a task to call Zewd')
 assert s.snapshot()['tasks'][0]['title']=='call Zewd'
 assert len(s.facts())==2
