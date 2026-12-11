"""Held-out semantic routing test; no tools or private data are accessed."""
import argparse,json,time
from pathlib import Path
from mlx_lm import load,generate
from mlx_lm.sample_utils import make_sampler
import mlx.core as mx

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--adapter');p.add_argument('--output',required=True);p.add_argument('--dataset',default='tooling/training/data/test.jsonl')
 args=p.parse_args()
 root=Path(__file__).resolve().parents[1]
 model_path=Path.home()/'Library/Application Support/Calov/training/qwen3-0.6b-4bit'
 model,tokenizer=load(str(model_path),adapter_path=args.adapter)
 results=[]
 for line in (root/args.dataset).read_text().splitlines():
  messages=json.loads(line)['messages'];expected=messages[-1]['content']
  prompt=tokenizer.apply_chat_template(messages[:-1],tokenize=False,add_generation_prompt=True,enable_thinking=False)
  started=time.monotonic()
  output=generate(model,tokenizer,prompt=prompt,max_tokens=12,sampler=make_sampler(temp=0),verbose=False).strip()
  results.append({'request':messages[-2]['content'],'expected':expected,'actual':output,'passed':output==expected,'seconds':round(time.monotonic()-started,3)})
  print(f'{len(results)}: {expected} -> {output!r}',flush=True)
 report={'model':'mlx-community/Qwen3-0.6B-4bit','revision':'73e3e38d981303bc594367cd910ea6eb48349da8','adapter':bool(args.adapter),'dataset':args.dataset,'passed':sum(r['passed'] for r in results),'total':len(results),'peak_memory_gb':round(mx.get_peak_memory()/1e9,3),'scope':'Synthetic label classification only; not live assistant accuracy. No tool execution.','results':results}
 output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='results'}))
if __name__=='__main__':main()
