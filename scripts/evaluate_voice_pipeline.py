"""Real local STT -> conversation -> TTS, isolated from production data.
Synthetic macOS speech only. No speaker playback, account calls or real task writes.
"""
import argparse,io,json,os,subprocess,tempfile,time,uuid,wave
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--model',default='qwen3:4b');p.add_argument('--output',default='tooling/results/voice-pipeline.json');p.add_argument('--cancel-phrase',default='Cancel.');args=p.parse_args()
 real_data=Path.home()/'Library/Application Support/Calov'
 with tempfile.TemporaryDirectory(prefix='calov-voice-pipeline-') as folder:
  root=Path(folder);os.environ['CALOV_DATA_DIR']=str(root);os.environ['CALOV_MODELS_DIR']=str(real_data/'models');os.environ['CALOV_MODEL']=args.model
  import calov.app as backend
  from calov.audio_filter import SpeechFilter
  from calov.preferences import Preferences
  from fastapi.testclient import TestClient
  backend.speech_filter=SpeechFilter(real_data);backend.store.save_preferences(Preferences(speech_provider='voicestudio'))
  cases=[('Calov.','wake'),('I am designing a booking page. What should I consider first?','chat'),('I meant the confirmation screen.','chat'),('Give me an example.','chat'),('Add a task to review the confirmation screen.','task'),('Make it urgent.','edit'),('Show me my open tasks.','plan'),('Forget my conversation history.','approval_required'),('Yes.','approval_required'),(args.cancel_phrase,'approval_cancelled'),('Stop listening.','microphone_mute')]
  rows=[]
  with TestClient(backend.app) as client:
   headers={'x-calov-token':backend.TOKEN}
   for index,(text,expected) in enumerate(cases):
    aiff=root/f'{index}.aiff';wav=root/f'{index}.wav'
    subprocess.run(['say','-v','Daniel','-r','170','-o',str(aiff),text],check=True,capture_output=True)
    subprocess.run(['ffmpeg','-v','error','-i',str(aiff),'-ar','16000','-ac','1',str(wav)],check=True,capture_output=True)
    start=time.monotonic();transcription=client.post('/api/transcribe',headers=headers,content=wav.read_bytes());transcription.raise_for_status();heard=transcription.json()['text'];stt=time.monotonic()-start
    if expected=='wake':
     match=subprocess.run(['node','-e',"const m=require('./calov/web/wake-phrase.js').matchWakePhrase(process.argv[1]);process.stdout.write(JSON.stringify(Boolean(m)));",heard],check=True,capture_output=True,text=True)
     result={'action':'wake','reply':'I am listening.'};passed=json.loads(match.stdout)
    else:
     result=client.post('/api/conversation',headers=headers,json={'text':heard,'request_id':uuid.uuid4().hex}).json()
     passed=result.get('action') in ('chat','clarify') if expected=='chat' else result.get('action')==expected
    thought=time.monotonic()-start-stt
    voice_start=time.monotonic();audio=client.post('/api/speech',headers=headers,json={'text':result['reply']});audio.raise_for_status()
    with wave.open(io.BytesIO(audio.content)) as generated:assert generated.getnframes()>0
    row={'said':text,'heard':heard,'expected':expected,'action':result['action'],'reply':result['reply'],'passed':passed,'transcription_seconds':round(stt,3),'conversation_seconds':round(thought,3),'speech_provider':audio.headers.get('X-Calov-Speech-Provider'),'speech_fallback':audio.headers.get('X-Calov-Speech-Fallback'),'speech_generation_seconds':round(time.monotonic()-voice_start,3)};rows.append(row);print(json.dumps(row),flush=True)
   state=backend.store.snapshot();integrity=len(state['tasks'])==1 and state['tasks'][0]['priority']=='high' and bool(backend.store.recall('booking'))
  report={'model':args.model,'scope':'Real local speech engines and conversation code, synthetic Daniel voice, disposable database. Not a human accent, physical microphone or speaker test.','passed':sum(r['passed'] for r in rows),'total':len(rows),'task_and_history_integrity':integrity,'results':rows}
  Path(args.output).write_text(json.dumps(report,indent=2)+'\n')
  if not integrity or report['passed']!=report['total']:raise SystemExit(1)
if __name__=='__main__':main()
