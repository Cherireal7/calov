"""Compare frozen classifier checkpoints on the same synthetic evaluation split."""
import argparse,json
from pathlib import Path
import numpy as np
from scripts.train_offline_router import features
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]

def evaluate(name,rows):
 folder=Path.home()/'Library/Application Support/Calov/training'/name
 meta=json.loads((folder/'features.json').read_text());weights=np.load(folder/'weights.npz',allow_pickle=False)
 index={f:i for i,f in enumerate(meta['vocabulary'])};results=[]
 for row in rows:
  messages=row['messages'];text=messages[-2]['content'];expected=messages[-1]['content']
  vector=np.zeros(len(index),dtype=np.float32)
  for feature,count in Counter(features(text)).items():
   if feature in index:vector[index[feature]]=1+np.log(count)
  vector*=np.array(meta['idf']);vector/=max(np.linalg.norm(vector),1e-9)
  logits=weights['weight']@vector+weights['bias'];actual=meta['labels'][int(np.argmax(logits))]
  results.append({'request':text,'expected':expected,'actual':actual,'passed':actual==expected})
 return {'checkpoint':name,'passed':sum(r['passed'] for r in results),'total':len(rows),'results':results}

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--dataset',default='tooling/training/data-v2/test.jsonl');args=parser.parse_args()
 rows=[json.loads(line) for line in (ROOT/args.dataset).read_text().splitlines()]
 result={'scope':'Both frozen offline classifiers on the same v2 synthetic test. Not a comparison with production Qwen or speech accuracy.','dataset':args.dataset,'models':[evaluate(name,rows) for name in ('offline-router','offline-router-v2')]}
 (ROOT/'tooling/results/router-comparison-v2.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps([{k:v for k,v in r.items() if k!='results'} for r in result['models']]))
if __name__=='__main__':main()
