"""Evaluate intent parsing only, against a disposable database. Never execute actions."""
import json,sys,tempfile
from pathlib import Path
from calov.store import Store
from calov.conversation import Conversation
case=json.loads(sys.argv[1])
with tempfile.TemporaryDirectory(prefix='calov-eval-') as temp:
    c=Conversation(Store(Path(temp)/'eval.db'),'qwen3:4b')
    if case.get('multi'):
        actions=[intent.action for intent in c.planner.infer(case['text'])]
    else:
        actions=[c.infer(case['text']).action]
    print(json.dumps(actions))
