"""Real VoiceStudio workflow trial, synthetic source files, no speaker playback."""
import json,tempfile,time,subprocess
from pathlib import Path
from calov.store import Store
from calov.preferences import Preferences
from calov.files import FileReader
from calov.audio_studio import AudioStudio

def main():
 target=Path('tooling/results/audio-workflows');target.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='calov-audio-trial-') as tmp:
  root=Path(tmp).resolve();store=Store(root/'db');store.save_preferences(Preferences(file_read_access=True));studio=AudioStudio(store,'qwen3:4b',FileReader(root));rows=[]
  script=root/'script.txt';script.write_text('A clear plan makes the next step easier.\n\nChoose one useful task, finish it, and review the result.')
  for name in ('calov','business','documentary'):
   job=studio.submit('narrate',str(script),name);ident=job['job_id'];start=time.monotonic()
   while studio.get(ident)['status'] in ('queued','running'):time.sleep(.3)
   result=studio.get(ident);row={'kind':'narrate','profile':name,'status':result['status'],'seconds':round(time.monotonic()-start,2),'error':result['error']};rows.append(row)
   if result['status']=='complete':(target/(name+'.wav')).write_bytes((studio.root/ident/'narration.wav').read_bytes())
   print(row,flush=True)
  source=root/'meeting.wav';subprocess.run(['say','-v','Daniel','-o',str(root/'meeting.aiff'),'We decided to use the purple design. Please review the logo tomorrow. We still need to decide which photo to use.'],check=True)
  subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(root/'meeting.aiff'),str(source)],check=True)
  job=studio.submit('transcribe',str(source));ident=job['job_id'];start=time.monotonic()
  while studio.get(ident)['status'] in ('queued','running'):time.sleep(.3)
  result=studio.get(ident);rows.append({'kind':'transcribe','status':result['status'],'seconds':round(time.monotonic()-start,2),'result':result['result'],'error':result['error'],'no_tasks_created':not store.snapshot()['tasks']});print(rows[-1],flush=True)
  if result['status']=='complete':(target/'transcript.txt').write_text((studio.root/ident/'transcript.txt').read_text())
  (target/'report.json').write_text(json.dumps(rows,indent=2)+'\n')
  assert all(r['status']=='complete' for r in rows) and rows[-1]['no_tasks_created']
  notes=rows[-1]['result'].get('notes',{})
  assert all(notes.get(k) for k in ('decisions','tasks','questions')), 'Expected decision, task and question must all be extracted from this fixture'
if __name__=='__main__':main()
