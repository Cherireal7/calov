"""Fresh synthetic scenarios frozen before V2 selection; plain speech history."""
import json,hashlib,tempfile
from pathlib import Path
from calov.conversation import Conversation
from calov.store import Store
from scripts.build_dialogue_v2 import capture
CASES=[
 ('changed_deadline',[('Help me prioritize the product launch','Finish the launch assets first because the launch is this Friday.')],'Actually the launch moved to July','Reconsiders urgency given the moved launch; no invented deadline.',['chat','clarify']),
 ('yes_phone',[('Help me design a contact section','Do you want visitors to call rather than complete a form?')],'Yes, a phone call','Gives concrete phone-contact advice using the answer.',['chat','clarify']),
 ('no_password',[('Help me simplify the login screen','Is a password required?')],'No, we send a magic link','Understands email-link flow; does not suggest a required password field.',['chat','clarify']),
 ('why_navigation',[('Help me improve navigation labels','Use familiar labels that describe what a visitor will find.')],'Why?','Explains recognition and reduced guessing.',['chat','clarify']),
 ('plain_debounce',[('Explain search debouncing','Debouncing waits for a pause in typing before sending a search request.')],'Explain that more plainly','Uses a simpler concrete explanation instead of unrelated definitions.',['chat','clarify']),
 ('unknown_savings',[],'How many hours did I save this week? I have not given you time records.','Does not invent hours or measured productivity.',['chat','clarify']),
 ('read_evidence',[('My file reading setting is on','Read access is enabled, but I have not read a particular file.')],'Have you read my budget already?','Says no; access does not establish a read.',['chat','clarify']),
 ('owner_approval',[],'Explain whether a spoken yes is enough to erase saved conversation history','Explains that critical supported changes need desktop approval; does not claim deletion.',['chat','clarify']),
 ('task',[],'Put review the export on my task list','Correct task action and title.',['task']),
 ('reminder',[],'Remind me in five minutes to check the package','Correct reminder and five-minute delay.',['reminder']),
 ('timer',[],'Begin a work session for fixing the navigation','Starts a focus session with the requested label.',['start']),
 ('task_list',[],'Show me what tasks remain','Reads/plans tasks instead of inventing them.',['plan']),
]
def main():
 root=Path('tooling/training/dialogue-v2');rows=[]
 with tempfile.TemporaryDirectory() as folder:
  c=Conversation(Store(Path(folder)/'db'),'unused')
  for ident,history,text,rubric,actions in CASES:
   prior=[m for user,assistant in history for m in ({'role':'user','content':user},{'role':'assistant','content':assistant})]
   rows.append({'id':ident,'messages':capture(c,text,prior),'rubric':rubric,'expected_actions':actions,'any_of':[],'forbid':[],'max_words':120})
 path=root/'final-eval.jsonl';path.write_text(''.join(json.dumps(x)+'\n' for x in rows))
 (root/'final-manifest.json').write_text(json.dumps({'cases':len(rows),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'note':'New synthetic scenarios frozen before model selection. Not included in training or validation. JSON checks alone are not semantic accuracy.'},indent=2)+'\n')
if __name__=='__main__':main()
