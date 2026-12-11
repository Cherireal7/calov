"""Measure actual VoiceStudio WAV output; no fallback and no audible playback."""
import argparse,io,json,time,wave
from pathlib import Path
from urllib.request import Request,urlopen

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('tooling/results/voicestudio-tts.json'));args=p.parse_args();rows=[]
 for engine,voice in [('kittentts','expr-voice-2-m'),('mlx-audio','bm_george')]:
  for text in ['I am listening.','Your task is saved. What would you like to work on next?','The confirmation screen should show the booking details clearly. Put the date, location, and next step where people can find them.']:
   start=time.monotonic();row={'engine':engine,'voice':voice,'input':text}
   try:
    req=Request('http://127.0.0.1:3900/v1/audio/speech',data=json.dumps({'model':engine,'voice':voice,'input':text,'response_format':'wav','language':'en'}).encode(),headers={'Content-Type':'application/json'})
    with urlopen(req,timeout=120) as response:data=response.read(16000001)
    if len(data)>16000000:raise ValueError('Oversized speech output')
    with wave.open(io.BytesIO(data)) as w:duration=w.getnframes()/w.getframerate();rate=w.getframerate()
    if duration<=0:raise ValueError('Empty audio')
    row.update(seconds=round(time.monotonic()-start,3),audio_seconds=round(duration,3),sample_rate=rate,passed=True)
    target=args.output.parent/(engine+'-'+str(len(rows))+'.wav');target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
   except Exception as e:row.update(passed=False,error=str(e),seconds=round(time.monotonic()-start,3))
   rows.append(row);print(json.dumps(row),flush=True)
 args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps({'scope':'Actual VoiceStudio HTTP output. WAV validity and latency only, not subjective voice quality. First call may include cold loading. No active-engine preferences changed.','results':rows},indent=2)+'\n')
 if not all(r['passed'] for r in rows):raise SystemExit(1)
if __name__=='__main__':main()
