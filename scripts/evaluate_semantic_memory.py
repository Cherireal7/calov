"""Local embedding integration test with synthetic facts and held-out paraphrases."""
import json,tempfile,time
from pathlib import Path
from calov.store import Store
from calov.semantic_memory import MODEL
FACTS={
 'Orchid client':'Wedding photography and social media. Deliver two reels and three posts every week.',
 'Atlas tours':'Tour and travel booking website. Travelers book directly through Telegram.',
 'Acme branding':'Business promotional designs use the official purple palette.',
 'Editor preference':'The preferred code editor is VS Code.',
 'Video workflow':'Deliver a finished video. Do not provide separate scene exports or editing handoff kits.',
}
CASES=[
 ('weekly social deliverables for the bridal photographer','Orchid client'),
 ('which channel handles holiday reservations','Atlas tours'),
 ('brand visual identity colour','Acme branding'),
 ('preferred programming tool','Editor preference'),
 ('final output expected from the filmmaker','Video workflow'),
 ('how do black holes evaporate',None),
 ('ingredients for sourdough starter',None),
 ('how long does a giraffe sleep',None),
]
def main():
 rows=[]
 with tempfile.TemporaryDirectory(prefix='calov-semantic-eval-') as folder:
  s=Store(Path(folder)/'db',semantic=True)
  for k,v in FACTS.items():s.set_fact(k,v)
  lexical=Store(s.path)
  for query,expected in CASES:
   before=[r['name'] for r in lexical.relevant_facts(query,include_core=False)]
   start=time.monotonic();after=[r['name'] for r in s.relevant_facts(query,include_core=False)]
   row={'query':query,'expected':expected,'keyword_results':before,'hybrid_results':after,'passed':expected in after if expected else not after,'seconds':round(time.monotonic()-start,3)}
   rows.append(row);print(json.dumps(row),flush=True)
  with s.connect() as db:count=db.execute('SELECT count(*) FROM fact_vectors').fetchone()[0]
  assert count==len(FACTS)
 report={'model':MODEL,'scope':'Fresh synthetic paraphrases after initial threshold probes; tiny integration set, not a general semantic accuracy benchmark. No personal facts or files.','passed':sum(r['passed'] for r in rows),'total':len(rows),'results':rows}
 target=Path('tooling/results/semantic-memory.json');target.parent.mkdir(exist_ok=True);target.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
