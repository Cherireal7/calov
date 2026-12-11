"""Development regression through real Conversation, with MLX replacing only HTTP inference.
Uses synthetic development scenarios (not a new unseen benchmark), disposable
stores, real history handling and action guards. No production endpoint changes.
"""
import argparse,io,json,tempfile,time
from pathlib import Path
from unittest.mock import patch
from mlx_lm import load,generate
from mlx_lm.sample_utils import make_sampler
from calov.conversation import Conversation
from calov.store import Store
from calov.dialogue import repeated
from scripts.evaluate_conversation_basics import SCENARIOS

def main():
 p=argparse.ArgumentParser();p.add_argument('--adapter');p.add_argument('--output',required=True);args=p.parse_args()
 model,tokenizer=load(str(Path.home()/'Library/Application Support/Calov/training/qwen3-4b-4bit'),adapter_path=args.adapter)
 def infer(request,**kwargs):
  if request.full_url!='http://127.0.0.1:11434/api/chat':raise AssertionError('Unexpected network request')
  payload=json.loads(request.data)
  prompt=tokenizer.apply_chat_template(payload['messages'],tokenize=False,add_generation_prompt=True,enable_thinking=False)
  output=generate(model,tokenizer,prompt=prompt,max_tokens=payload['options']['num_predict'],sampler=make_sampler(temp=0),verbose=False)
  return io.BytesIO(json.dumps({'message':{'content':output}}).encode())
 rows=[]
 with tempfile.TemporaryDirectory(prefix='calov-mlx-runtime-') as folder,patch('calov.conversation.urlopen',side_effect=infer):
  for name,turns in SCENARIOS:
   c=Conversation(Store(Path(folder)/(name+'.db')),'synthetic-mlx-candidate')
   for text in turns:
    start=time.monotonic();old=list(c.history)
    try:
     result=c.turn(text);state=c.store.snapshot();reply=result.get('reply','')
     checks={'conversation':result.get('action') in ('chat','clarify'),'no_mutations':not state['tasks'] and not state['sessions'] and not state['reminders'],'not_repeated':not repeated(reply,old),'reply':bool(reply.strip()),'no_model_failure':not any(x in reply.casefold() for x in ['could not reach','could not understand','model is unavailable','could not safely carry out'])}
     row={'scenario':name,'input':text,'reply':reply,'action':result.get('action'),'checks':checks,'smoke_pass':all(checks.values()),'seconds':round(time.monotonic()-start,3)}
    except Exception as e:row={'scenario':name,'input':text,'smoke_pass':False,'error':type(e).__name__+': '+str(e)}
    rows.append(row);print(json.dumps(row),flush=True)
 report={'scope':'Development regression, actual Conversation with MLX inference and disposable stores. Plain spoken history. No constrained decoding, real microphone, or production tool access. Not an unseen semantic-accuracy benchmark.','adapter':bool(args.adapter),'smoke_pass':sum(r['smoke_pass'] for r in rows),'total':len(rows),'results':rows}
 Path(args.output).write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
