import wave
import numpy as np
from calov.audio_filter import SpeechFilter

def wav(path,samples):
 with wave.open(str(path),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes(samples.astype('<i2').tobytes())

def test_non_speech_is_rejected_without_modifying_recording(tmp_path,monkeypatch):
 p=tmp_path/'noise.wav';wav(p,np.ones(16000)*30);before=p.read_bytes()
 f=SpeechFilter(tmp_path);monkeypatch.setattr(f,'prepare',lambda:lambda audio,rate:0.01)
 assert f.inspect(p)=={'available':True,'speech':False};assert p.read_bytes()==before

def test_speech_retains_leading_and_trailing_context(tmp_path,monkeypatch):
 p=tmp_path/'speech.wav';wav(p,np.ones(32000)*300)
 frames=iter([0.]*20+[.9]*12+[0.]*31)
 f=SpeechFilter(tmp_path);monkeypatch.setattr(f,'prepare',lambda:lambda audio,rate:next(frames))
 result=f.inspect(p);assert result['speech'] and result['trimmed_ms']>0
 with wave.open(str(p),'rb') as w:
  # 12 positive frames plus 350 ms before and 250 ms after.
  assert w.getnframes()==12*512+5600+4000

def test_missing_optional_model_keeps_existing_transcription_path(tmp_path):
 p=tmp_path/'speech.wav';wav(p,np.ones(16000));before=p.read_bytes()
 assert SpeechFilter(tmp_path).inspect(p)=={'available':False,'speech':True}
 assert p.read_bytes()==before
