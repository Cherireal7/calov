"""Offline local-model evaluation. Never operates on the real task database."""
import json,tempfile,time
from pathlib import Path
from calov.store import Store
from calov.conversation import Conversation
root=Path(__file__).resolve().parents[1]
results=[]
with tempfile.TemporaryDirectory(prefix='calov-evaluation-') as temp:
 for i,case in enumerate(json.loads((root/'evals/intent-cases.json').read_text())):
  c=Conversation(Store(Path(temp)/f'{i}.db'),'qwen3:4b')
  start=time.monotonic()
  try:
   if 'actions' in case:
    intents=c.planner.infer(case['text']);actual=[intent.action for intent in intents];expected=case['actions'];output=[intent.model_dump() for intent in intents]
   else:
    intent=c.infer(case['text']);actual=intent.action;expected=case['action'];output=intent.model_dump()
   results.append({**case,'actual':actual,'passed':actual==expected,'seconds':round(time.monotonic()-start,2),'output':output})
  except Exception as error:results.append({**case,'passed':False,'error':type(error).__name__})
  print(f"{i+1}: {'PASS' if results[-1]['passed'] else 'FAIL'}",flush=True)
report={'note':'Action classification only; not a speech accuracy or full semantic correctness benchmark. Synthetic requests; no personal data. No model weights changed.','passed':sum(r['passed'] for r in results),'total':len(results),'results':results}
(root/'docs/intent-evaluation.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'passed':report['passed'],'total':report['total']}))
