from pathlib import Path
import pytest
from calov.files import FileReader

def test_read_search_list_patterns_are_read_only(tmp_path):
 (tmp_path/'Documents').mkdir();p=tmp_path/'Documents'/'proposal.md';p.write_text('Design review: use clear labels.')
 r=FileReader(tmp_path);before=p.stat().st_mtime_ns
 result=r.find('proposal');assert result['files']==[str(p)]
 assert r.handle('read result 1','unused')['reply'].endswith('Design review: use clear labels.')
 assert r.handle('list Documents','unused')['entries']==['proposal.md']
 assert '1 .md' in r.handle('analyze Documents','unused')['reply']
 assert p.stat().st_mtime_ns==before

def test_protected_paths_symlinks_and_traversal_are_denied(tmp_path):
 r=FileReader(tmp_path)
 for name in ['.env','credentials.json','private.key']:
  p=tmp_path/name;p.write_text('secret')
  with pytest.raises(ValueError):r.read(p)
 (tmp_path/'Library').mkdir();(tmp_path/'Library'/'note.txt').write_text('secret')
 with pytest.raises(ValueError):r.read(tmp_path/'Library'/'note.txt')
 p=tmp_path/'note.md';p.write_text('okay');(tmp_path/'link.md').symlink_to(p)
 with pytest.raises(ValueError):r.read(tmp_path/'link.md')
 with pytest.raises(ValueError):r.path('../outside.txt')
 assert r.find('secret')['files']==[]

def test_file_limits_and_no_write_commands(tmp_path):
 r=FileReader(tmp_path);p=tmp_path/'huge.txt';p.write_bytes(b'a'*5_000_001)
 with pytest.raises(ValueError):r.read(p)
 assert r.handle('delete huge.txt','unused') is None
 assert r.handle('rename huge.txt','unused') is None

def test_pdf_worker_reads_text_without_modifying_source(tmp_path):
 from pypdf import PdfWriter
 from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
 w=PdfWriter();page=w.add_blank_page(width=300,height=300)
 font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
 page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
 stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 20 200 Td (Hello from the test PDF) Tj ET');page[NameObject('/Contents')]=w._add_object(stream)
 p=tmp_path/'sample.pdf'
 with p.open('wb') as f:w.write(f)
 before=p.read_bytes();assert 'Hello from the test PDF' in FileReader(tmp_path).read(p);assert p.read_bytes()==before

def test_voice_routing_and_disabled_access(tmp_path,monkeypatch):
 from calov.conversation import Conversation
 from calov.store import Store
 from calov.preferences import Preferences
 c=Conversation(Store(tmp_path/'state.sqlite3'),'unused');c.files=FileReader(tmp_path)
 monkeypatch.setattr(c,'infer',lambda _:(_ for _ in ()).throw(AssertionError('Model should not run')))
 assert c.turn('find proposal')['action']=='file_access_disabled'
 c.store.save_preferences(Preferences(file_read_access=True));(tmp_path/'proposal.md').write_text('Verified document')
 assert c.turn('find proposal')['action']=='file_search'
 assert 'Verified document' in c.turn('read result 1')['reply']
 assert c.store.recall('Verified document')==[]
