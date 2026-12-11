"""A new synthetic evaluation set frozen after the training candidate is fixed."""
import hashlib,json
from pathlib import Path
from scripts.build_training_data import SYSTEM
ROOT=Path(__file__).resolve().parents[1]
CASES={
 'task':['Log a new to-do for checking the export settings.','Add verifying invoice totals to the work I still need to do.'],
 'reminder':['In forty-five minutes give me a nudge to call the supplier.','At half past four, alert me to inspect the upload.'],
 'start':["Time the work I am about to do on the poster.",'Begin a new focus timer for writing tests.'],
 'stop':['Pause my current focus session; I am taking a break.','Stop the active time tracker now.'],
 'switch':['My timer should now log quality assurance instead of writing.','Change the active focus project from research to illustration.'],
 'plan':['What should get done next from my existing task list?','Put my outstanding work in priority order.'],
 'recap':['Summarize the work time I recorded since this morning.','Tell me which tasks I finished during this workday.'],
 'undo':['Undo your most recent update to my task list.','Restore the previous details of the task you just changed.'],
 'complete':['Mark the storyboard review task as finished.','The invoice check is done; update its task status.'],
 'edit':['Move the testing task deadline to Thursday.','Change the poster task priority from high to normal.'],
 'external':['Read the subjects of the latest messages in my email inbox.','Locate a file called campaign brief in Documents.'],
 'chat':['Explain how a grid helps keep a page layout consistent.','What is a useful way to think about software dependencies?'],
 'clarify':['Take care of that thing somehow.','Create a task, start a timer, and set a reminder as well.'],
}
if __name__=='__main__':
 known=set()
 for folder in ('data','data-v2'):
  for file in (ROOT/'tooling/training'/folder).glob('*.jsonl'):
   known.update(json.loads(line)['messages'][-2]['content'].casefold() for line in file.read_text().splitlines())
 rows=[]
 for label,requests in CASES.items():
  for request in requests:
   assert request.casefold() not in known
   rows.append({'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':request},{'role':'assistant','content':label}]})
 payload=''.join(json.dumps(row)+'\n' for row in rows)
 target=ROOT/'tooling/training/final-eval.jsonl';target.write_text(payload)
 adapter=Path.home()/'Library/Application Support/Calov/training/router-label-adapter-v4/adapters.safetensors'
 with adapter.open('rb') as source:digest=hashlib.file_digest(source,'sha256').hexdigest()
 (ROOT/'tooling/training/final-eval-manifest.json').write_text(json.dumps({'examples':len(rows),'dataset_sha256':hashlib.sha256(payload.encode()).hexdigest(),'frozen_adapter_sha256':digest,'note':'Synthetic evaluation authored after candidate training. No candidate changes after inspecting these results; small set, not production certification.'},indent=2)+'\n')
 print('Frozen 26 new examples and candidate adapter checksum')
