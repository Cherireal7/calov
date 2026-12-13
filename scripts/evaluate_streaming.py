"""Real local first-sentence/TTS timing; synthetic prompts, no speaker playback."""
import argparse,json,tempfile,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from calov.conversation import Conversation
from calov.store import Store
from calov.speech import SpeechOutput

def main():
 parser=argparse.ArgumentParser();parser.add_argument("--model",default="qwen3:4b");parser.add_argument("--output",default="tooling/results/streaming-latency.json");args=parser.parse_args()
 rows=[]
 with tempfile.TemporaryDirectory() as folder,ThreadPoolExecutor(max_workers=1) as pool:
  for index,text in enumerate(['Help me understand why an API request needs a timeout','Help me with a mobile checkout address form','How should I structure a client design handoff?']):
   c=Conversation(Store(Path(folder)/f'{index}.db'),args.model);start=time.monotonic();events=[];audio=[]
   def sentence(value):
    events.append({'seconds':round(time.monotonic()-start,3),'text':value})
    if len(events)==1:
     def synth():
      data,provider,reason=SpeechOutput().synthesize(value,'voicestudio')
      return {'seconds':round(time.monotonic()-start,3),'bytes':len(data),'provider':provider,'fallback':reason}
     audio.append(pool.submit(synth))
   result=c.stream_turn(text,sentence);done=time.monotonic()-start
   rows.append({'input':text,'first_sentence':events[0]['seconds'] if events else None,'complete_seconds':round(done,3),'first_audio':audio[0].result() if audio else None,'reply':result['reply'],'prefix_matches':result['reply'].startswith(result.get('spoken_prefix',''))})
 report={'model':args.model,'scope':'Synthetic text to real Ollama stream and VoiceStudio WAV; no microphone or speaker test.','results':rows}
 Path(args.output).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
