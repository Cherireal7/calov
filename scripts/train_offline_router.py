"""Train an offline MLX linear intent classifier; no pretrained model download."""
import hashlib,json,re
from collections import Counter
from pathlib import Path
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def features(text):
 words=re.findall(r"[a-z]+(?:'[a-z]+)?",text.casefold())
 tokens=['w:'+w for w in words]+['b:'+a+' '+b for a,b in zip(words,words[1:])]
 plain=' '.join(words)
 return tokens+['c:'+plain[i:i+4] for i in range(max(0,len(plain)-3))]

def main():
 mx.random.seed(42)
 sets={split:[json.loads(line)['messages'] for line in (ROOT/f'tooling/training/data/{split}.jsonl').read_text().splitlines()] for split in ('train','valid','test')}
 labels=sorted({m[-1]['content'] for m in sets['train']})
 counts=Counter(f for m in sets['train'] for f in set(features(m[-2]['content'])))
 vocab=sorted(f for f,n in counts.items() if n>=2)
 index={f:i for i,f in enumerate(vocab)}
 idf=np.array([np.log((1+len(sets['train']))/(1+counts[f]))+1 for f in vocab],dtype=np.float32)
 def encode(rows):
  data=np.zeros((len(rows),len(vocab)),dtype=np.float32)
  for row,m in enumerate(rows):
   for f,n in Counter(features(m[-2]['content'])).items():
    if f in index:data[row,index[f]]=1+np.log(n)
  data*=idf
  data/=np.maximum(np.linalg.norm(data,axis=1,keepdims=True),1e-9)
  return mx.array(data),mx.array([labels.index(m[-1]['content']) for m in rows])
 train,y=encode(sets['train']);valid,vy=encode(sets['valid']);test,ty=encode(sets['test'])
 model=nn.Linear(len(vocab),len(labels))
 optimizer=optim.Adam(learning_rate=.025)
 def loss_fn(model,x,y):
  return nn.losses.cross_entropy(model(x),y,reduction='mean')+.0001*mx.sum(model.weight**2)
 step=nn.value_and_grad(model,loss_fn)
 initial=float(loss_fn(model,train,y).item());best=float('inf');best_weights=None;best_epoch=0
 for epoch in range(1,201):
  loss,grad=step(model,train,y);optimizer.update(model,grad);mx.eval(model.parameters(),optimizer.state)
  if epoch%10==0:
   val=float(nn.losses.cross_entropy(model(valid),vy,reduction='mean').item())
   if val<best:
    best=val;best_epoch=epoch;best_weights={k:mx.array(v) for k,v in model.parameters().items()};mx.eval(best_weights)
   print(f'Epoch {epoch}: train loss {loss.item():.4f}, validation loss {val:.4f}',flush=True)
 model.update(best_weights);mx.eval(model.parameters())
 predictions=np.array(mx.argmax(model(test),axis=-1));truth=np.array(ty)
 valid_correct=int(mx.sum(mx.argmax(model(valid),axis=-1)==vy).item())
 destination=Path.home()/'Library/Application Support/Calov/training/offline-router';destination.mkdir(parents=True,exist_ok=True,mode=0o700)
 mx.savez(str(destination/'weights.npz'),**model.parameters())
 metadata={'labels':labels,'vocabulary':vocab,'idf':idf.tolist(),'feature_version':1,'seed':42}
 (destination/'features.json').write_text(json.dumps(metadata))
 rows=[{'request':m[-2]['content'],'expected':labels[int(truth[i])],'actual':labels[int(predictions[i])],'passed':bool(truth[i]==predictions[i])} for i,m in enumerate(sets['test'])]
 report={'kind':'MLX linear TF-IDF word/bigram/character intent classifier trained from scratch; NOT language-model fine-tuning','seed':42,'training_examples':len(sets['train']),'validation_examples':len(sets['valid']),'test_examples':len(rows),'selected_epoch':best_epoch,'features':len(vocab),'initial_train_loss':initial,'final_train_loss':float(loss_fn(model,train,y).item()),'validation_correct':valid_correct,'test_correct':sum(r['passed'] for r in rows),'test_total':len(rows),'peak_mlx_memory_mb':round(mx.get_peak_memory()/1e6,2),'deployed':False,'limitations':'Small synthetic template corpus, labels only; no argument extraction, speech or external tool tests. Not enabled in Calov.','results':rows}
 output=ROOT/'tooling/results/offline-router.json';output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))
if __name__=='__main__':main()
