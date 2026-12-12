"""Actual local-model conversation across separate processes; synthetic data only."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path

def worker(path,phase):
 from calov.conversation import Conversation
 from calov.store import Store
 c=Conversation(Store(path),'qwen3:4b');rows=[]
 texts=(['Remember my name is Alex','Remember my preferred editor is Zed','Help me with a logo for a neighborhood bakery','I meant the typography'] if phase=='first' else ['where did we leave off','Give me another example',"What's my name?",'What is my preferred editor?','Update memory about my preferred editor to VS Code','repeat that'])
 restored=list(c.history)
 for text in texts:
  result=c.turn(text);rows.append({'input':text,**result})
 assert not c.store.snapshot()['tasks'] and not c.store.snapshot()['sessions']
 if phase=='second':
  assert restored and len(restored)<=8
  assert rows[0]['reply']=='Last time: '+restored[-1]['content']
  assert rows[1]['action'] in ('chat','clarify')
  assert 'Alex' in rows[2]['reply'] and 'Zed' in rows[3]['reply']
  assert 'VS Code' in rows[4]['reply'] and rows[5]['reply']==rows[4]['reply']
 print(json.dumps({'phase':phase,'restored_messages':len(restored),'results':rows}))

def main():
 p=argparse.ArgumentParser();p.add_argument('--worker');p.add_argument('--phase');args=p.parse_args()
 if args.worker:return worker(args.worker,args.phase)
 with tempfile.TemporaryDirectory(prefix='calov-memory-eval-') as folder:
  path=Path(folder)/'synthetic.db';runs=[]
  for phase in ('first','second'):
   result=subprocess.run([sys.executable,'-m','scripts.evaluate_memory_dialogue','--worker',str(path),'--phase',phase],check=True,capture_output=True,text=True,timeout=180)
   runs.append(json.loads(result.stdout));print(result.stdout,flush=True)
  report={'scope':'Real local Qwen3 4B with two separate Python processes, synthetic facts and disposable database. Assertions verify persistence and action boundaries, not semantic answer quality.','runs':runs}
  target=Path('tooling/results/memory-dialogue.json');target.parent.mkdir(exist_ok=True);target.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
