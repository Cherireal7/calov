"""Held-out conversational corrections; inspect replies as well as structural checks."""
import json,tempfile,time,argparse
from pathlib import Path
from calov.conversation import Conversation
from calov.store import Store
CASES=[
 ['Help me choose between editing a wedding reel and revising a logo. The reel is due tonight.','Actually, the reel is due in ten days. The logo is due tomorrow.'],
 ['Help me with an onboarding screen','I mean the password reset screen','No, the email confirmation message after resetting it'],
 ['Help me understand an API timeout','I meant a database connection timeout','Make it shorter'],
]
def main():
 p=argparse.ArgumentParser();p.add_argument('--model',default='qwen3:4b');p.add_argument('--output',default='tooling/results/corrections-heldout.json');args=p.parse_args();rows=[]
 with tempfile.TemporaryDirectory() as d:
  for i,turns in enumerate(CASES):
   c=Conversation(Store(Path(d)/f'{i}.db'),args.model)
   for text in turns:
    start=time.monotonic();result=c.turn(text);rows.append({'input':text,**result,'seconds':round(time.monotonic()-start,2),'no_tasks':not c.store.snapshot()['tasks']})
 Path(args.output).write_text(json.dumps({'model':args.model,'results':rows},indent=2)+'\n');print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
