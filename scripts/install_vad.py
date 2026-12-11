"""Install only the checksum-pinned Silero detector; never execute downloaded code."""
import hashlib,os,tempfile
from pathlib import Path
from urllib.request import urlopen
from calov.vendor.friday.vad import VAD_MODEL_DIRECTORY,VAD_MODEL_FILE,VAD_MODEL_URL,VAD_MODEL_SIZE,VAD_MODEL_SHA256,VAD_MODEL_REVISION
root=Path(os.environ.get('CALOV_DATA_DIR',Path.home()/'Library/Application Support/Calov'))
destination=root/'models'/VAD_MODEL_DIRECTORY;destination.mkdir(parents=True,exist_ok=True,mode=0o700)
with urlopen(VAD_MODEL_URL,timeout=60) as response:data=response.read(VAD_MODEL_SIZE+1)
if len(data)!=VAD_MODEL_SIZE or hashlib.sha256(data).hexdigest()!=VAD_MODEL_SHA256:raise RuntimeError('VAD checksum mismatch; nothing installed')
with tempfile.NamedTemporaryFile(dir=destination,delete=False) as f:
 f.write(data);temporary=Path(f.name)
os.replace(temporary,destination/VAD_MODEL_FILE)
with urlopen(f'https://raw.githubusercontent.com/snakers4/silero-vad/{VAD_MODEL_REVISION}/LICENSE',timeout=30) as response:license=response.read().decode()
(destination/'LICENSE').write_text(license)
Path('calov/vendor/friday/SILERO-LICENSE').write_text(license)
print('Installed verified Silero VAD model (2.3 MB) outside the repository.')
