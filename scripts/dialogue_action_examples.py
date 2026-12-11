"""Synthetic action-retention examples using Calov's actual intent prompt.
A fixed synthetic date and empty temporary database make the prompt reproducible.
The network is mocked; no tools or real data are accessed.
"""
import io,json,tempfile
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
from calov.conversation import Conversation,Intent
from calov.store import Store
class FixedDate(datetime):
 @classmethod
 def now(cls,tz=None):return cls(2026,1,15,10,0,tzinfo=tz)
def system_prompt():
 captured=[]
 def reply(request,**kwargs):
  captured.append(json.loads(request.data))
  return io.BytesIO(json.dumps({'message':{'content':json.dumps({'action':'chat','reply':'Synthetic response.'})}}).encode())
 with tempfile.TemporaryDirectory() as folder:
  c=Conversation(Store(Path(folder)/'db'),'unused')
  with patch('calov.conversation.urlopen',side_effect=reply),patch('calov.conversation.datetime',FixedDate):c.infer('Put inspect the mockup on my list')
 return captured[0]['messages'][0]['content']
TRAIN_ACTIONS=[
 ('Put proofread the brochure on my list','task',{'title':'proofread the brochure'}),
 ('I have to review the landing page tomorrow','task',{'title':'review the landing page','due':'2026-01-16'}),
 ('Add a task to compare delivery fees for Fida','task',{'title':'compare delivery fees for Fida','project':'Fida'}),
 ('Please make check the invoice an urgent task','task',{'title':'check the invoice','priority':'high'}),
 ('Nudge me in ten minutes to check the upload','reminder',{'title':'check the upload','minutes':10}),
 ('Remind me in one hour to call the supplier','reminder',{'title':'call the supplier','minutes':60}),
 ('Start a focus timer for writing the proposal','start',{'title':'writing the proposal'}),
 ('Begin working on the wireframes','start',{'title':'the wireframes'}),
 ('Stop my work timer','stop',{}),
 ('What is on my task list?','plan',{}),
 ('Show me what I should work on','plan',{}),
 ('Set an alert to check the printer','clarify',{'reply':'When should I remind you to check the printer?'}),
]
VALID_ACTIONS=[
 ('Please add checking the packing list to my tasks','task',{'title':'checking the packing list'}),
 ('Ping me in twenty minutes to send the draft','reminder',{'title':'send the draft','minutes':20}),
 ('Start timing my work on the presentation','start',{'title':'the presentation'}),
 ('Show my to-do list','plan',{}),
]
FINAL_ACTIONS=[
 ('Put inspect the signage on my list','task',{'title':'inspect the signage'}),
 ('Remind me in thirty minutes to check the proof','reminder',{'title':'check the proof','minutes':30}),
 ('Start a timer for testing the mobile app','start',{'title':'testing the mobile app'}),
 ('Stop the current work timer','stop',{}),
 ('List my outstanding tasks','plan',{}),
]
def rows(cases,prefix):
 system=system_prompt();result=[]
 for i,(text,action,fields) in enumerate(cases):
  intent=Intent(action=action,**fields).model_dump()
  result.append({'scenario':prefix+str(i),'messages':[{'role':'system','content':system},{'role':'user','content':text},{'role':'assistant','content':json.dumps(intent)}]})
 return result
