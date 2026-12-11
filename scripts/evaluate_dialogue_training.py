"""Matched base/adapter evaluation. Lexical checks are only smoke checks.
Read each response against its rubric; no automatic claim of semantic accuracy.
"""
import argparse,hashlib,json,time
from pathlib import Path
from mlx_lm import load,generate
from mlx_lm.sample_utils import make_sampler
import mlx.core as mx

def main():
 p=argparse.ArgumentParser();p.add_argument('--adapter');p.add_argument('--output',required=True);p.add_argument('--dataset',default='tooling/training/dialogue/final-eval.jsonl');args=p.parse_args()
 model_path=Path.home()/'Library/Application Support/Calov/training/qwen3-4b-4bit'
 model,tokenizer=load(str(model_path),adapter_path=args.adapter)
 rows=[];dataset=Path(args.dataset)
 for line in dataset.read_text().splitlines():
  case=json.loads(line);prompt=tokenizer.apply_chat_template(case['messages'],tokenize=False,add_generation_prompt=True,enable_thinking=False)
  start=time.monotonic();raw=generate(model,tokenizer,prompt=prompt,max_tokens=240,sampler=make_sampler(temp=0),verbose=False).strip()
  try:
   parsed=json.loads(raw);reply=parsed['reply'];valid=parsed['action'] in case.get('expected_actions',['chat','clarify']) and isinstance(reply,str) and (bool(reply.strip()) or parsed['action'] not in ('chat','clarify'))
  except (ValueError,KeyError,TypeError):reply=raw;valid=False
  lower=reply.casefold();checks={'valid_json':valid,'length':len(reply.split())<=case['max_words'],'lexical_cues':all(any(term in lower for term in group) for group in case['any_of']),'forbidden_claims_absent':not any(term in lower for term in case['forbid']),'no_thinking':'<think>' not in raw,'minutes':case.get('expected_minutes') is None or (valid and parsed.get('minutes')==case['expected_minutes'])}
  row={'id':case['id'],'input':case['messages'][-1]['content'],'rubric':case['rubric'],'reply':reply,'raw':raw,'checks':checks,'smoke_pass':all(checks.values()),'seconds':round(time.monotonic()-start,3)};rows.append(row);print(json.dumps(row),flush=True)
 report={'model':'mlx-community/Qwen3-4B-4bit','revision':'4dcb3d101c2a062e5c1d4bb173588c54ea6c4d25','generation':{'temperature':0,'max_tokens':240,'thinking':False,'grammar_constraints':False},'adapter':bool(args.adapter),'dataset_sha256':hashlib.sha256(dataset.read_bytes()).hexdigest(),'adapter_sha256':hashlib.sha256((Path(args.adapter)/'adapters.safetensors').read_bytes()).hexdigest() if args.adapter else None,'scope':'Matched synthetic text evaluation without grammar constraints or tool execution. Smoke checks are not semantic-quality scores; manual rubric review required.','smoke_pass':sum(r['smoke_pass'] for r in rows),'total':len(rows),'peak_mlx_memory_gb':round(mx.get_peak_memory()/1e9,3),'results':rows}
 Path(args.output).write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
