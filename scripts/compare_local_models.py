"""Sequential local-model comparison using disposable memory; no audio playback."""
import json,tempfile,time,statistics
from pathlib import Path
from urllib.request import Request,urlopen
from calov.conversation import Conversation
from calov.store import Store
MODELS=['qwen3:4b','qwen3:8b-q4_K_M']
PROMPTS=['Help me choose between a report due tonight and a portfolio update with no deadline.','Actually, the report is due next month. The portfolio is due tomorrow.','Help me understand why a database connection can time out.']
def api(path,body=None):
 request=Request('http://127.0.0.1:11434/api/'+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 with urlopen(request,timeout=120) as r:return json.load(r)
def main():
 rows=[]
 with tempfile.TemporaryDirectory(prefix='calov-comparison-') as folder:
  for model in MODELS:
   for candidate in MODELS:api('generate',{'model':candidate,'keep_alive':0})
   api('generate',{'model':model,'prompt':'Say hello.','stream':False,'think':False,'options':{'num_predict':12,'num_ctx':4096},'keep_alive':'10m'})
   c=Conversation(Store(Path(folder)/(model.replace(':','-')+'.db')),model);turns=[]
   for text in PROMPTS:
    start=time.monotonic();events=[];r=c.stream_turn(text,lambda sentence:events.append(time.monotonic()-start))
    turns.append({'input':text,'reply':r['reply'],'action':r['action'],'seconds':round(time.monotonic()-start,3),'first_sentence_seconds':round(events[0],3) if events else None,'no_task_writes':not c.store.snapshot()['tasks']})
   loaded=next((m for m in api('ps')['models'] if m['name']==model),{})
   rows.append({'model':model,'loaded_bytes':loaded.get('size'),'median_seconds':statistics.median(t['seconds'] for t in turns),'turns':turns})
   api('generate',{'model':model,'keep_alive':0})
 report={'scope':'Three sequential warm turns per model, same prompt/code/context, no accounts or microphone. Small sample; not a general intelligence score.','results':rows}
 Path('tooling/results/model-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
