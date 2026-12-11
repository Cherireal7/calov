import io,json,time
from unittest.mock import patch
from calov.conversation import Conversation,Intent
from calov.store import Store
from calov.dialogue import repeated,followup

def response(action,reply):
 return io.BytesIO(json.dumps({'message':{'content':json.dumps({'action':action,'reply':reply})}}).encode())

def setup(tmp_path):
 c=Conversation(Store(tmp_path/'db'),'unused');c.last_turn=time.monotonic()
 c.history=[{'role':'user','content':'How should I improve the checkout?'},{'role':'assistant','content':'Start by removing unnecessary fields from the checkout form.'}]
 return c

def test_repetition_detection_and_non_repeated_answers():
 history=[{'role':'assistant','content':'Start by removing unnecessary fields from the checkout form.'}]
 assert repeated('Start by removing unnecessary fields from the checkout form!',history)
 assert not repeated('Ask only for information needed to complete delivery. Extra fields create more opportunities to abandon the order.',history)
 assert followup("that's not what I meant")
 assert not followup('why not add a task to check the design')

def test_repair_calls_model_once_more_and_stays_chat(tmp_path):
 c=setup(tmp_path)
 with patch('calov.conversation.urlopen',side_effect=[response('chat',c.history[-1]['content']),response('chat','Each extra field adds effort. For example, make an optional company field disappear for personal orders.')]) as call:
  result=c.turn('Why?')
 assert call.call_count==2
 assert 'extra field' in result['reply']
 assert not c.store.snapshot()['tasks']

def test_repair_cannot_execute_model_generated_action(tmp_path):
 c=setup(tmp_path)
 with patch('calov.conversation.urlopen',side_effect=[response('chat',c.history[-1]['content']),response('task','I created a task.')]):
  result=c.turn('Explain that')
 assert result['action']=='clarify'
 assert c.store.snapshot()['tasks']==[]

def test_explanation_cannot_replay_action(tmp_path):
 c=setup(tmp_path)
 with patch('calov.conversation.urlopen',return_value=response('task','Added another task.')):
  assert c.turn('Say that differently')['action']=='clarify'
 assert c.store.snapshot()['tasks']==[]

def test_exact_repeat_does_not_call_model(tmp_path):
 c=setup(tmp_path)
 with patch('calov.conversation.urlopen',side_effect=AssertionError('No model needed')):
  assert c.turn('Repeat your last answer')['reply']==c.history[-1]['content']

def test_fresh_answer_no_extra_generation(tmp_path):
 c=setup(tmp_path)
 with patch('calov.conversation.urlopen',return_value=response('chat','For a delivery checkout, ask for the address before showing available delivery times.')) as call:
  c.turn('What about delivery?')
 assert call.call_count==1
