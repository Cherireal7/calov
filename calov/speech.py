"""Local speech output. VoiceStudio is an optional, independently managed service."""
import io
import json
import subprocess
import tempfile
import threading
import time
import wave
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

class SpeechOutput:
    def __init__(self):
        self.retry_after=0
        self.lock=threading.Lock()

    def studio(self,text):
        request=Request('http://127.0.0.1:3900/v1/audio/speech',data=json.dumps({
            'model':'kittentts','voice':'expr-voice-2-m','input':text,
            'response_format':'wav','speed':1.0,'language':'en'
        }).encode(),headers={'Content-Type':'application/json'})
        with build_opener(NoRedirect()).open(request,timeout=12) as response:
            data=response.read(16_000_001)
        if len(data)>16_000_000:raise ValueError('Speech response too large')
        with wave.open(io.BytesIO(data),'rb') as audio:
            if not audio.getnframes():raise ValueError('Empty speech response')
        return data

    @staticmethod
    def native(text):
        with tempfile.TemporaryDirectory(prefix='calov-speech-') as temp:
            target,wav=Path(temp)/'speech.aiff',Path(temp)/'speech.wav'
            subprocess.run(['say','-o',str(target),'--',text],check=True,timeout=60,capture_output=True)
            subprocess.run(['ffmpeg','-v','error','-i',str(target),str(wav)],check=True,timeout=30,capture_output=True)
            return wav.read_bytes()

    def synthesize(self,text,provider):
        # English-only preset must not silently mispronounce Ethiopic script.
        reason=''
        if provider=='voicestudio':
            if any('\u1200'<=c<='\u137f' for c in text):reason='language'
            elif len(text)>800:reason='long-reply'
            else:
                with self.lock:
                    if time.monotonic()<self.retry_after:reason='unavailable'
                    else:
                        try:return self.studio(text),'voicestudio',''
                        except Exception:
                            self.retry_after=time.monotonic()+60
                            reason='unavailable'
        return self.native(text),'macos',reason
