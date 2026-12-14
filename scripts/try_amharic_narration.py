"""Personal noncommercial MMS Amharic listening test; not a VoiceStudio engine.
Requires torch, transformers, scipy and uroman in an isolated experiment environment.
Download facebook/mms-tts-amh JSON and safetensors files separately; this script is offline.
"""
import argparse,json,time
from pathlib import Path

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--model-dir',required=True);parser.add_argument('--output',required=True);args=parser.parse_args()
 import torch
 from transformers import VitsModel,AutoTokenizer,set_seed
 from scipy.io.wavfile import write
 root=Path(args.output);root.mkdir(parents=True,exist_ok=True)
 model=VitsModel.from_pretrained(args.model_dir,local_files_only=True,use_safetensors=True)
 tokenizer=AutoTokenizer.from_pretrained(args.model_dir,local_files_only=True)
 texts=['ሰላም፣ እንዴት ነህ? ዛሬ ምን ልርዳህ?','ዛሬ ያሉኝን ሥራዎች አሳየኝ። ከዚያ የነገውን ስብሰባ አስታውሰኝ።']
 rows=[]
 for i,text in enumerate(texts,1):
  target=root/f'amharic-{i}.wav'
  if target.exists():raise ValueError('Choose a new output folder; samples will not be overwritten.')
  set_seed(42);start=time.monotonic();inputs=tokenizer(text,return_tensors='pt')
  with torch.no_grad():audio=model(**inputs).waveform[0].cpu().numpy()
  write(str(target),model.config.sampling_rate,audio)
  rows.append({'text':text,'file':target.name,'duration':round(len(audio)/model.config.sampling_rate,2),'generation_seconds':round(time.monotonic()-start,2)})
 (root/'samples.json').write_text(json.dumps({'model':'facebook/mms-tts-amh','license':'CC-BY-NC-4.0','scope':'Personal listening trial; pronunciation needs human review. Not enabled for production narration.','samples':rows},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
