"""Pinned data-only download with independent file hashes; no remote code."""
import hashlib,json,subprocess
from pathlib import Path
MODEL='mlx-community/Qwen3-0.6B-4bit'
REVISION='73e3e38d981303bc594367cd910ea6eb48349da8'

def verified(path,entry):
 if not path.exists() or path.stat().st_size!=entry['size']:return False
 if entry['sha256']:
  with path.open('rb') as source:return hashlib.file_digest(source,'sha256').hexdigest()==entry['sha256']
 data=path.read_bytes()
 return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entry['git_blob']

def main():
 target=Path.home()/'Library/Application Support/Calov/training/qwen3-0.6b-4bit';target.mkdir(parents=True,exist_ok=True)
 root=Path(__file__).resolve().parents[1]
 for entry in json.loads((root/'tooling/training/model-manifest.json').read_text()):
  path=target/entry['name']
  if verified(path,entry):continue
  partial=path.with_suffix(path.suffix+'.download')
  subprocess.run(['curl','-L','--fail','--silent','--show-error','--connect-timeout','20','--max-time','300','--retry','2','-o',str(partial),f'https://huggingface.co/{MODEL}/resolve/{REVISION}/{entry["name"]}?download=true'],check=True)
  if not verified(partial,entry):raise RuntimeError('Checksum mismatch for '+entry['name'])
  partial.replace(path);print('Verified '+entry['name'],flush=True)
 print(target)
if __name__=='__main__':main()
