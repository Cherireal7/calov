"""Compare installed MLX Whisper Turbo with Calov using synthetic speech.
Run with VoiceStudio's Python interpreter; requires mlx_whisper and numpy.
No real microphone recordings, actions, account requests or preference changes.
"""
import argparse,json,os,subprocess,tempfile,time
from pathlib import Path
from urllib.request import Request,urlopen

CASES=['Calov.','Hey Calov, show my tasks.','Cancel.','Do not proceed.','Add a task to review the design tomorrow.','I meant the confirmation screen.','Make it urgent.','Stop listening.','']
def main():
 p=argparse.ArgumentParser();p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,default=Path('tooling/results/voicestudio-asr.json'));args=p.parse_args()
 if not args.snapshot.is_dir():p.error('Supply the completed installed model snapshot directory.')
 os.environ['HF_HUB_OFFLINE']='1'
 import mlx_whisper
 import numpy as np
 token=json.load(urlopen('http://127.0.0.1:8765/bootstrap'))['token'];rows=[]
 with tempfile.TemporaryDirectory(prefix='calov-asr-benchmark-') as temp:
  root=Path(temp)
  for voice in ['Daniel','Samantha']:
   for i,text in enumerate(CASES):
    aiff=root/'source.aiff';wav=root/'source.wav'
    if text:
     subprocess.run(['say','-v',voice,'-r','170','-o',str(aiff),text],check=True,capture_output=True)
     subprocess.run(['ffmpeg','-y','-v','error','-i',str(aiff),'-ar','16000','-ac','1',str(wav)],check=True,capture_output=True)
    else:
     subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','anullsrc=r=16000:cl=mono','-t','1.5',str(wav)],check=True,capture_output=True)
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(wav),'-f','f32le','-'],check=True,capture_output=True).stdout
    audio=np.frombuffer(raw,np.float32)
    start=time.monotonic()
    result=mlx_whisper.transcribe(audio,path_or_hf_repo=str(args.snapshot),language='en',word_timestamps=False,temperature=0,initial_prompt='Calov, Fida, Doxa, Addis Ababa.')
    seconds=time.monotonic()-start
    start=time.monotonic()
    req=Request('http://127.0.0.1:8765/api/transcribe',data=wav.read_bytes(),headers={'x-calov-token':token})
    baseline=json.load(urlopen(req,timeout=100))
    row={'voice':voice,'input':text,'mlx_text':result['text'].strip(),'mlx_seconds':round(seconds,3),'calov_text':baseline['text'],'calov_seconds':round(time.monotonic()-start,3),'first_mlx_call':not rows};rows.append(row);print(json.dumps(row),flush=True)
 report={'scope':'Synthetic English speech; includes one cold MLX load. No human accent/noise or Amharic accuracy claim. Calov route includes conversion and VAD; MLX is tested without Calov VAD and timings begin after decoding. Empty input cases are generated silence.','snapshot_revision':args.snapshot.name,'results':rows}
 args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
