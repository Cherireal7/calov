import io,json
from unittest.mock import patch
from calov.streaming import partial_reply,Sentences
from calov.conversation import Conversation
from calov.store import Store

def test_partial_json_does_not_expose_other_fields_or_actions():
 assert partial_reply('{"action":"task","reply":"Made a task. ') == ''
 assert partial_reply('{"thinking":"PRIVATE","action":"chat","reply":"Hello. ') == ''
 assert partial_reply('{"action":"chat","reply":"Use a clear label. Next')=='Use a clear label. Next'
 assert partial_reply('{"action":"chat","reply":"unfinished \\u12')==''
 assert partial_reply('{"action":"chat","reply":"<think>hidden')==''

def test_sentences_emit_once_and_hold_repeated_openings():
 seen=[];s=Sentences(seen.append,[])
 raw='{"action":"chat","reply":"Start with a single clear confirmation heading. Then show the details.'
 s.feed(raw);s.feed(raw)
 assert seen==['Start with a single clear confirmation heading.']
 s=Sentences(seen.append,[{'role':'assistant','content':'Start with a single clear confirmation heading. More text.'}]);s.feed(raw)
 assert len(seen)==1 and s.blocked

def test_live_stream_path_is_chat_only_and_preserves_full_reply(tmp_path):
 c=Conversation(Store(tmp_path/'db'),'unused');seen=[]
 full='Start with one clear heading for the checkout screen. Put the address below it.'
 raw=json.dumps({'action':'chat','reply':full})
 lines=[json.dumps({'message':{'content':raw[:80]}}),json.dumps({'message':{'content':raw[80:]},'done':True})]
 with patch('calov.conversation.urlopen',return_value=io.BytesIO(('\n'.join(lines)+'\n').encode())):
  result=c.stream_turn('Help me with a checkout screen',seen.append)
 assert seen and result['reply']==full and full.startswith(result['spoken_prefix'])
 assert not c.store.snapshot()['tasks']
 # Direct actions never produce provisional speech.
 seen.clear();assert c.stream_turn('add a task to check the layout',seen.append)['action']=='task';assert seen==[]

def test_chat_schema_rejects_model_action_without_execution(tmp_path):
 c=Conversation(Store(tmp_path/'db'),'unused');seen=[]
 raw=json.dumps({'action':'task','title':'unwanted','reply':'Created an unwanted task.'})
 lines=json.dumps({'message':{'content':raw},'done':True})+'\n'
 with patch('calov.conversation.urlopen',return_value=io.BytesIO(lines.encode())):
  result=c.stream_turn('Help me choose a design',seen.append)
 assert result['action']=='clarify' and not seen and not c.store.snapshot()['tasks']
