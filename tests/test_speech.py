import io
import wave
from calov.speech import SpeechOutput

def test_studio_success_does_not_use_native(monkeypatch):
 s=SpeechOutput();monkeypatch.setattr(s,'studio',lambda text:b'voice')
 monkeypatch.setattr(s,'native',lambda text:(_ for _ in ()).throw(AssertionError('Fallback used')))
 assert s.synthesize('Hello','voicestudio')==(b'voice','voicestudio','')

def test_outage_falls_back_and_circuit_prevents_repeated_waits(monkeypatch):
 s=SpeechOutput();calls=[]
 def fail(text):calls.append(text);raise TimeoutError()
 monkeypatch.setattr(s,'studio',fail);monkeypatch.setattr(s,'native',lambda text:b'native')
 assert s.synthesize('Hello','voicestudio')==(b'native','macos','unavailable')
 assert s.synthesize('Again','voicestudio')==(b'native','macos','unavailable')
 assert calls==['Hello']

def test_native_language_and_long_reply_do_not_call_studio(monkeypatch):
 s=SpeechOutput();monkeypatch.setattr(s,'studio',lambda text:(_ for _ in ()).throw(AssertionError('Studio used')))
 monkeypatch.setattr(s,'native',lambda text:b'native')
 assert s.synthesize('Hello','macos')[2]==''
 assert s.synthesize('ሰላም','voicestudio')[2]=='language'
 assert s.synthesize('a'*801,'voicestudio')[2]=='long-reply'

def test_invalid_audio_is_rejected(monkeypatch):
 import calov.speech as module
 class Response:
  def __enter__(self):return self
  def __exit__(self,*args):pass
  def read(self,size):return b'not audio'
 class Opener:
  def open(self,*args,**kwargs):return Response()
 monkeypatch.setattr(module,'build_opener',lambda *args:Opener())
 s=SpeechOutput();monkeypatch.setattr(s,'native',lambda text:b'native')
 assert s.synthesize('Hello','voicestudio')[1:] == ('macos','unavailable')
