from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import hashlib
from scripts.download_training_model import segmented,verified

def test_segmented_transfer_preserves_prefix_and_checks_whole_hash(tmp_path):
 payload=b'prefix'+b'x'*4_300_000
 target=tmp_path/'model.download';target.write_bytes(payload[:6])
 def curl(args,**kwargs):
  start,end=map(int,args[args.index('--range')+1].split('-'))
  Path(args[args.index('-o')+1]).write_bytes(payload[start:end+1])
  Path(args[args.index('--dump-header')+1]).write_text(f'Content-Range: bytes {start}-{end}/{len(payload)}\r\n')
  return SimpleNamespace(returncode=0,stdout='206')
 with patch('scripts.download_training_model.subprocess.run',side_effect=curl):segmented('https://example.invalid/model',target,len(payload),2)
 entry={'size':len(payload),'sha256':hashlib.sha256(payload).hexdigest()}
 assert verified(target,entry)
 target.write_bytes(b'y'+payload[1:])
 assert not verified(target,entry)

def test_ignored_range_does_not_replace_download(tmp_path):
 import pytest
 target=tmp_path/'model.download';target.write_bytes(b'prefix')
 def curl(args,**kwargs):
  Path(args[args.index('-o')+1]).write_bytes(b'wrong')
  return SimpleNamespace(returncode=0,stdout='200')
 with patch('scripts.download_training_model.subprocess.run',side_effect=curl),pytest.raises(RuntimeError):
  segmented('https://example.invalid/model',target,20,2)
 assert target.read_bytes()==b'prefix'


def test_timed_out_range_resumes_without_discarding_bytes(tmp_path):
 payload=b'abcdefghijklmnop';target=tmp_path/'model.download';requests=[]
 def curl(args,**kwargs):
  start,end=map(int,args[args.index('--range')+1].split('-'));requests.append(start)
  chunk=payload[start:min(start+3,end+1)]
  Path(args[args.index('-o')+1]).write_bytes(chunk)
  Path(args[args.index('--dump-header')+1]).write_text(f'Content-Range: bytes {start}-{end}/{len(payload)}\r\n')
  return SimpleNamespace(returncode=28,stdout='206')
 with patch('scripts.download_training_model.subprocess.run',side_effect=curl):
  segmented('https://example.invalid/model',target,len(payload),1,chunk_size=8)
 assert target.read_bytes()==payload
 assert requests==[0,3,6,8,11,14]


def test_wrong_content_range_never_appended(tmp_path):
 import pytest
 target=tmp_path/'model.download'
 def curl(args,**kwargs):
  Path(args[args.index('-o')+1]).write_bytes(b'wrong')
  Path(args[args.index('--dump-header')+1]).write_text('Content-Range: bytes 10-14/20\r\n')
  return SimpleNamespace(returncode=0,stdout='206')
 with patch('scripts.download_training_model.subprocess.run',side_effect=curl),pytest.raises(RuntimeError):
  segmented('https://example.invalid/model',target,20,1)
 assert not target.exists()
