"""Local speech-presence filtering, with request-local recurrent state."""
import threading
import wave
import numpy as np
from .vendor.friday.vad import SileroOnnxVad,pinned_vad_model_path

class SpeechFilter:
 def __init__(self,data_root):
  self.root=data_root;self.session=None;self.lock=threading.Lock()
 def prepare(self):
  with self.lock:
   if self.session is None:
    path=pinned_vad_model_path(self.root)
    self.session=SileroOnnxVad(path).session
  # Share only the inference session, never recurrent audio state between requests.
  return SileroOnnxVad('verified-session',session=self.session)
 def inspect(self,path,trim=True):
  try:vad=self.prepare()
  except (OSError,RuntimeError,ImportError):return {'available':False,'speech':True}
  with wave.open(str(path),'rb') as audio:
   if audio.getframerate()!=16000 or audio.getnchannels()!=1 or audio.getsampwidth()!=2:
    return {'available':False,'speech':True}
   samples=np.frombuffer(audio.readframes(audio.getnframes()),dtype='<i2').astype(np.float32)/32768
  hits=[]
  for offset in range(0,len(samples),512):
   chunk=samples[offset:offset+512]
   if len(chunk)<512:chunk=np.pad(chunk,(0,512-len(chunk)))
   if vad(chunk,16000)>=.5:hits.append(offset)
  # Require 96 ms of speech, preserving short acknowledgements.
  if len(hits)<3:return {'available':True,'speech':False}
  if not trim:return {'available':True,'speech':True,'trimmed_ms':0}
  start=max(0,hits[0]-5600);end=min(len(samples),hits[-1]+512+4000)
  trimmed=(samples[start:end]*32768).clip(-32768,32767).astype('<i2')
  with wave.open(str(path),'wb') as audio:
   audio.setnchannels(1);audio.setsampwidth(2);audio.setframerate(16000);audio.writeframes(trimmed.tobytes())
  return {'available':True,'speech':True,'trimmed_ms':round((len(samples)-len(trimmed))/16)}
