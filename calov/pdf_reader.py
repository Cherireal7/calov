"""Isolated, bounded text extraction. Input is bytes, never an executable path."""
import io,sys
from pypdf import PdfReader
if __name__=='__main__':
 reader=PdfReader(io.BytesIO(sys.stdin.buffer.read(5_000_001)))
 if reader.is_encrypted:raise ValueError('Encrypted PDF')
 text=''
 for page in reader.pages[:8]:
  text+=(page.extract_text() or '')+'\n'
  if len(text)>=12000:break
 sys.stdout.write(text[:12000])
