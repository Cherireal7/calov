"""Select a saved adapter by validation loss only; freeze its checksum."""
import argparse,hashlib,json,re,shutil
from pathlib import Path

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--version',choices=['v1','v2'],default='v1');args=parser.parse_args()
 root=Path(__file__).resolve().parents[1];training=Path.home()/'Library/Application Support/Calov/training'
 source=training/('dialogue-qwen3-4b-'+args.version);selected=training/('dialogue-qwen3-4b-selected-'+args.version)
 log=(root/('tooling/results/dialogue-training.log' if args.version=='v1' else 'tooling/results/dialogue-v2-training.log')).read_text()
 log=re.sub(r'\x1b\[[0-9;]*m','',log)
 values=[{'step':int(step),'validation_loss':float(loss)} for step,loss in re.findall(r'^\s*(\d+)\s+val\s+([0-9.]+)',log,re.M)]
 choices=[row for row in values if (source/f"{row['step']:07d}_adapters.safetensors").exists()]
 if not choices:raise RuntimeError('No saved checkpoint with validation evidence')
 best=min(choices,key=lambda row:(row['validation_loss'],row['step']))
 selected.mkdir(exist_ok=False)
 shutil.copyfile(source/f"{best['step']:07d}_adapters.safetensors",selected/'adapters.safetensors')
 shutil.copyfile(source/'adapter_config.json',selected/'adapter_config.json')
 report={'method':'Lowest validation loss among saved checkpoints; final test responses are not used for selection.','selected_step':best['step'],'validation_loss':best['validation_loss'],'validation_history':values,'adapter_sha256':hashlib.sha256((selected/'adapters.safetensors').read_bytes()).hexdigest(),'deployed':False}
 (root/('tooling/training/dialogue/selection.json' if args.version=='v1' else 'tooling/training/dialogue-v2/selection.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
