"""Sequential base evaluation and training; no candidate is deployed.
Run only after the pinned model download has completed successfully.
"""
import hashlib,json,subprocess
from pathlib import Path
from urllib.request import Request,urlopen
from scripts.download_training_model import verified

def main():
 root=Path(__file__).resolve().parents[1];model=Path.home()/'Library/Application Support/Calov/training/qwen3-4b-4bit'
 manifest=json.loads((root/'tooling/training/dialogue/model-manifest.json').read_text())
 for entry in manifest['files']:
  if not verified(model/entry['name'],entry):raise RuntimeError('Model verification failed: '+entry['name'])
 experiment_root=root/'tooling/training/dialogue'
 experiment=json.loads((experiment_root/'experiment-manifest.json').read_text())
 for name,digest in experiment['files'].items():
  if hashlib.sha256((experiment_root/name).read_bytes()).hexdigest()!=digest:raise RuntimeError('Frozen experiment input changed: '+name)
 results=root/'tooling/results';results.mkdir(exist_ok=True)
 # Release only Calov's model residency; do not stop the shared Ollama service.
 try:
  req=Request('http://127.0.0.1:11434/api/generate',data=json.dumps({'model':'qwen3:4b','keep_alive':0}).encode(),headers={'Content-Type':'application/json'})
  with urlopen(req,timeout=30) as response:response.read()
 except OSError:pass
 for name,command in [('dialogue-base',[str(root/'.venv-tools/bin/python'),'-m','scripts.evaluate_dialogue_training','--output',str(results/'dialogue-base.json')]),('dialogue-training',['sh','scripts/train_dialogue.sh'])]:
  print('Starting '+name,flush=True)
  with (results/(name+'.log')).open('w') as log:subprocess.run(command,cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True)
  print('Completed '+name,flush=True)
 print('Training finished. Select a checkpoint using validation only, then evaluate. Nothing deployed.',flush=True)
if __name__=='__main__':main()
