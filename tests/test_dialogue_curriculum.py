import hashlib,json
from pathlib import Path
from scripts.build_dialogue_training import TRAIN,VALID,build

def test_scenarios_are_disjoint_and_targets_are_spoken_json():
 assert not ({name for name,_ in TRAIN}&{name for name,_ in VALID})
 for row in build(TRAIN)+build(VALID):
  messages=row['messages'];assert messages[0]['role']=='system'
  assert messages[-2]['role']=='user'
  target=json.loads(messages[-1]['content'])
  assert target['action'] in ('chat','clarify')
  assert 0<len(target['reply'].split())<100
  assert '<think>' not in target['reply']

def test_frozen_final_set_is_separate_and_matches_manifest():
 root=Path(__file__).resolve().parents[1]/'tooling/training/dialogue'
 final=root/'final-eval.jsonl';manifest=json.loads((root/'final-eval-manifest.json').read_text())
 assert hashlib.sha256(final.read_bytes()).hexdigest()==manifest['sha256']
 training_inputs={m['content'] for row in build(TRAIN)+build(VALID) for m in row['messages'] if m['role']=='user'}
 final_rows=[json.loads(line) for line in final.read_text().splitlines()]
 assert len(final_rows)==manifest['cases']
 # Generic follow-up words can overlap; the scenario's opening and context cannot.
 for row in final_rows:
  first=next(m['content'] for m in row['messages'] if m['role']=='user')
  assert first not in training_inputs
  assert row['rubric']


def test_frozen_training_inputs_match_experiment_manifest():
 root=Path(__file__).resolve().parents[1]/'tooling/training/dialogue'
 manifest=json.loads((root/'experiment-manifest.json').read_text())
 for name,digest in manifest['files'].items():
  assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
 train=[json.loads(x) for x in (root/'data/train.jsonl').read_text().splitlines()]
 valid=[json.loads(x) for x in (root/'data/valid.jsonl').read_text().splitlines()]
 assert not ({x['scenario'] for x in train}&{x['scenario'] for x in valid})
 assert all(json.loads(x['messages'][-1]['content'])['action'] for x in train+valid)
