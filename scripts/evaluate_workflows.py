"""End-to-end local workflow checks against disposable stores; never external tools."""
import json,tempfile,time
from pathlib import Path
from unittest.mock import patch
from calov.conversation import Conversation
from calov.store import Store

CASES=[
 {'text':'Could you put review the layout on my list, then make that task high priority?','actions':['task','edit'],'title':'review the layout','priority':'high'},
 {'text':'Please add a task to check the draft high priority','action':'task','title':'check the draft','priority':'high'},
 {'text':'Could you nudge me in fifteen minutes to check the report?','action':'reminder','reminder':'check the report'},
 {'text':'Add a task to check the invoice and remind me in ten minutes to call the designer.','actions':['task','reminder'],'title':'check the invoice','reminder':'call the designer'},
 {'text':'Put review the logo on my list, then begin working on the website.','actions':['task','start'],'title':'review the logo','session':'the website'},
 {'text':'What can you do?','action':'capabilities'},
 {'text':'Give me my morning briefing','action':'daily_briefing'},
]

def main():
 results=[]
 with tempfile.TemporaryDirectory(prefix='calov-workflow-eval-') as folder:
  for i,case in enumerate(CASES):
   c=Conversation(Store(Path(folder)/f'{i}.db'),'qwen3:4b')
   started=time.monotonic()
   try:
    # These fast-path fixtures must not need LLM, network, or system tools.
    with patch.object(c,'infer',side_effect=AssertionError('Unexpected LLM fallback')),patch.object(c.planner,'infer',side_effect=AssertionError('Unexpected planner fallback')):
     result=c.turn(case['text'])
     if 'actions' in case:
      assert result['action']=='plan_preview'
      assert [a['action'] for a in result['plan']]==case['actions']
      assert c.store.snapshot()['tasks']==[]
      assert c.turn('do it')['action']=='batch'
     else:assert result['action']==case['action']
    state=c.store.snapshot()
    if 'title' in case:assert state['tasks'][0]['title']==case['title']
    if 'priority' in case:assert state['tasks'][0]['priority']==case['priority']
    if 'reminder' in case:assert state['reminders'][0]['title']==case['reminder']
    if 'session' in case:assert state['sessions'][0]['label']==case['session']
    results.append({'request':case['text'],'passed':True,'seconds':round(time.monotonic()-started,4)})
   except Exception as error:results.append({'request':case['text'],'passed':False,'error':type(error).__name__})
 report={'scope':'Seven deterministic synthetic workflows, exact arguments and disposable database effects. No microphone or local-model quality claim.','passed':sum(r['passed'] for r in results),'total':len(results),'results':results}
 path=Path(__file__).resolve().parents[1]/'tooling/results/workflows.json';path.parent.mkdir(exist_ok=True);path.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
 if report['passed']!=report['total']:raise SystemExit(1)
if __name__=='__main__':main()
