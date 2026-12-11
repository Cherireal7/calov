"""Pinned data-only download with independent file hashes; no remote code."""
import argparse,hashlib,json,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
MODEL='mlx-community/Qwen3-0.6B-4bit'
REVISION='73e3e38d981303bc594367cd910ea6eb48349da8'

def verified(path,entry):
 if not path.exists() or path.stat().st_size!=entry['size']:return False
 if entry['sha256']:
  with path.open('rb') as source:return hashlib.file_digest(source,'sha256').hexdigest()==entry['sha256']
 data=path.read_bytes()
 return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entry['git_blob']

def segmented(url,partial,size,workers):
 prefix=partial.stat().st_size if partial.exists() else 0
 if prefix>=size:return
 directory=partial.with_suffix('.parts');directory.mkdir(exist_ok=True)
 ranges=[(start,min(size,start+4*1024*1024)-1) for start in range(prefix,size,4*1024*1024)]
 def fetch(bounds):
  start,end=bounds;part=directory/f'{start}-{end}'
  if part.exists() and part.stat().st_size==end-start+1:return part
  response=subprocess.run(['curl','-L','--fail','--silent','--show-error','--connect-timeout','20','--max-time','180','--retry','1','--range',f'{start}-{end}','--write-out','%{http_code}','-o',str(part),url],capture_output=True,text=True)
  if response.returncode or response.stdout!='206' or part.stat().st_size!=end-start+1:
   raise RuntimeError(f'Incomplete range {start}-{end}; downloaded parts retained for retry')
  print(f'Downloaded range {start}-{end}',flush=True)
  return part
 with ThreadPoolExecutor(max_workers=workers) as pool:parts=list(pool.map(fetch,ranges))
 assembled=partial.with_suffix('.assembled')
 with assembled.open('wb') as destination:
  if prefix:
   with partial.open('rb') as source:shutil.copyfileobj(source,destination)
  for part in parts:
   with part.open('rb') as source:shutil.copyfileobj(source,destination)
 assembled.replace(partial)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--metadata-only',action='store_true');parser.add_argument('--workers',type=int,choices=range(1,9),default=1);args=parser.parse_args()
 target=Path.home()/'Library/Application Support/Calov/training/qwen3-0.6b-4bit';target.mkdir(parents=True,exist_ok=True)
 root=Path(__file__).resolve().parents[1]
 for entry in json.loads((root/'tooling/training/model-manifest.json').read_text()):
  if args.metadata_only and entry['name'].endswith('.safetensors'):continue
  path=target/entry['name']
  if verified(path,entry):continue
  partial=path.with_suffix(path.suffix+'.download')
  url=f'https://huggingface.co/{MODEL}/resolve/{REVISION}/{entry["name"]}?download=true'
  if args.workers>1 and entry['size']>10_000_000:segmented(url,partial,entry['size'],args.workers)
  else:subprocess.run(['curl','-L','--fail','--silent','--show-error','--connect-timeout','20','--max-time','180','--retry','0','--continue-at','-','-o',str(partial),url],check=True)
  if not verified(partial,entry):raise RuntimeError('Checksum mismatch for '+entry['name'])
  partial.replace(path);print('Verified '+entry['name'],flush=True)
 print(target)
if __name__=='__main__':main()
