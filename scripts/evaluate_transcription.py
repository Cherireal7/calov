"""Synthetic English speech through the running transcription endpoint.
Never submits commands to conversation or changes user tasks/preferences.
"""
import json,re,subprocess,tempfile,time,wave
from pathlib import Path
from urllib.request import Request,urlopen
CASES=['Hey Calov.', 'Hey Calov, show my tasks.', 'Hey Calov, what should I work on first?', 'Hello Calov.','I meant the typography.','Give me another example.','Make it shorter.','Remind me in fifteen minutes to review the draft.','Add a task to check the homepage.','No, that is not what I meant.','Goodbye.']
def words(s):return re.findall(r"[a-z0-9]+",s.casefold())
def normalized(s):
 s=s.casefold().replace('fifteen','15').replace('homepage','home page')
 return words(s)
def distance(a,b):
 row=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  nxt=[i]
  for j,y in enumerate(b,1):nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(x!=y)))
  row=nxt
 return row[-1]
def main():
 token=(Path.home()/'Library/Application Support/Calov/local-token').read_text().strip();rows=[]
 with tempfile.TemporaryDirectory(prefix='calov-speech-eval-') as folder:
  root=Path(folder)
  for i,expected in enumerate(CASES+['']):
   wav=root/f'{i}.wav'
   if expected:
    aiff=root/f'{i}.aiff';subprocess.run(['say','-v','Daniel','-r','170','-o',str(aiff),expected],check=True,capture_output=True)
    subprocess.run(['ffmpeg','-v','error','-i',str(aiff),'-ar','16000','-ac','1',str(wav)],check=True,capture_output=True)
   else:
    with wave.open(str(wav),'wb') as out:out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000);out.writeframes(b'\0'*64000)
   start=time.monotonic();request=Request('http://127.0.0.1:8765/api/transcribe',data=wav.read_bytes(),headers={'x-calov-token':token,'Content-Type':'audio/wav'})
   with urlopen(request,timeout=100) as response:result=json.load(response)
   actual=result.get('text','');row={'expected':expected,'actual':actual,'seconds':round(time.monotonic()-start,3),'word_errors':distance(words(expected),words(actual)),'reference_words':len(words(expected)),'normalized_word_errors':distance(normalized(expected),normalized(actual)),'normalized_reference_words':len(normalized(expected))}
   rows.append(row);print(json.dumps(row),flush=True)
 report={'scope':'Synthetic macOS Daniel speech at 170 wpm and silence, actual running transcription endpoint. Not a human-accent or noisy-room test.','word_error_rate':sum(x['word_errors'] for x in rows)/sum(x['reference_words'] for x in rows),'normalized_word_error_rate':sum(x['normalized_word_errors'] for x in rows)/sum(x['normalized_reference_words'] for x in rows),'normalization':'Case/punctuation removed; fifteen/15 and homepage/home page treated as equivalent. Wake name not normalized.','silence_rejected':rows[-1]['actual']=='','results':rows}
 Path('tooling/results/transcription-baseline.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
