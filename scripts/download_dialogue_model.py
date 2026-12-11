"""Pinned, verified MLX conversion of the running assistant's Qwen3 4B family."""
import json,shutil,subprocess
from pathlib import Path
from scripts.download_training_model import segmented,verified
ROOT=Path(__file__).resolve().parents[1]

def main():
 manifest=json.loads((ROOT/'tooling/training/dialogue/model-manifest.json').read_text())
 target=Path.home()/'Library/Application Support/Calov/training/qwen3-4b-4bit';target.mkdir(parents=True,exist_ok=True)
 prior=target.parent/'qwen3-0.6b-4bit'
 for entry in sorted(manifest['files'],key=lambda row:row['size']):
  path=target/entry['name']
  if verified(path,entry):continue
  if verified(prior/entry['name'],entry):shutil.copyfile(prior/entry['name'],path);continue
  url=f'https://huggingface.co/{manifest["model"]}/resolve/{manifest["revision"]}/{entry["name"]}?download=true'
  partial=path.with_suffix(path.suffix+'.download')
  if entry['size']>50_000_000:segmented(url,partial,entry['size'],8,chunk_size=32*1024*1024)
  else:subprocess.run(['curl','-L','--fail','-sS','--max-time','180','--continue-at','-','-o',str(partial),url],check=True)
  if not verified(partial,entry):raise ValueError('Downloaded file failed verification: '+entry['name'])
  partial.replace(path);print('Verified '+entry['name'],flush=True)
 print('Qwen3 4B training model verified')
if __name__=='__main__':main()
