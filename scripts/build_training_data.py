"""Synthetic routing corpus, never sourced from user files or chat history."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LABELS=['task','reminder','start','stop','switch','plan','recap','undo','complete','edit','external','chat','clarify']
SYSTEM='Classify a request to Calov. Reply with exactly one label: '+', '.join(LABELS)+'. Task means add work; reminder means timed notification; start/stop/switch mean focus sessions; plan lists tasks; recap reviews logged work; undo reverses a task change; complete finishes a task; edit changes a task; external requests email, calendar, messaging, files or computer tools; clarify means ambiguous, incomplete or multiple actions. Never execute the request. /no_think'
TRAIN={
 'task':['Add a task to {x}.','I need to {x}.','Put {x} on my to-do list.','Please track that I have to {x}.','Create an urgent task to {x}.','Remember to {x} tomorrow.'],
 'reminder':['Remind me in ten minutes to {x}.','Nudge me in an hour to {x}.','Set a reminder for 4 PM to {x}.','Alert me tomorrow morning to {x}.','Ping me after thirty minutes to {x}.','Tell me at noon to {x}.'],
 'start':['Start working on {x}.','Begin a focus session for {x}.','Start the timer for {x}.','I am starting work on {x}.','Track my time on {x}.','Let us begin working on {x}.'],
 'stop':['Stop my work session.','End the focus timer.','Pause the work timer.','I am done tracking time for now.','Finish this focus session.','Stop recording my work time.'],
 'switch':['Switch my work session to {x}.','Change focus to {x}.','I am moving from design to {x}.','Stop the current session and switch to {x}.','Now track my time against {x} instead.','I am switching work to {x}.'],
 'plan':['What should I work on first?','Show my task list.','Plan my day.','List my open tasks.','What work is due next?','Tell me my priorities.'],
 'recap':['Review my day.','How much time did I track today?','Give me a summary of completed work.','What did I finish today?','Show today’s work log.','How many tasks did I get done?'],
 'undo':['Undo the last task change.','Reverse my latest task edit.','Undo that.','Revert that task update.','Cancel the change you just made to that task.','Put that task back how it was.'],
 'complete':['Mark the task {x} complete.','Finish the task named {x}.','Mark that task done.','The task {x} is finished.','Set the last task to completed.','Check off {x} on my task list.'],
 'edit':['Make that task urgent.','Move that task to tomorrow.','Rename the last task to {x}.','Set that task to normal priority.','Change the task deadline to Friday.','Update the task name to {x}.'],
 'external':['Read my unread emails.','What is on my Google calendar?','Find files named {x}.','Summarize the first PDF.','Open Notes.','Read the Telegram channel details.','Give me the delivery dashboard report.','Set speaker volume to forty percent.'],
 'chat':['Hello, how are you?','Explain typography hierarchy.','What makes an interface accessible?','Tell me a short joke.','What is the difference between a function and a class?','Thank you for helping.'],
 'clarify':['Do the thing.','Move it over there.','Add a task and send an email.','Change something.','Take care of all of it.','Make that better.'],
}
VALID={
 'task':['Keep a task for me to {x}.'], 'reminder':['In twenty minutes, remind me to {x}.'],
 'start':['Kick off a work timer for {x}.'],'stop':['End time tracking now.'],
 'switch':['Move my active focus session over to {x}.'],'plan':['Which task is most pressing?'],
 'recap':['Summarize the work I have recorded.'],'undo':['Roll back the previous task edit.'],
 'complete':['The task called {x} can be marked finished.'],'edit':['Reschedule that task for next Tuesday.'],
 'external':['Check my Gmail inbox.'],'chat':['Describe the benefits of reusable components.'],
 'clarify':['Handle that stuff for me.'],
}
TEST={
 'task':['Could we put {x} down as something to do?','I have a new to-do: {x}.'],
 'reminder':['Give me a heads-up in forty minutes to {x}.','At six tonight, notify me to {x}.'],
 'start':['Clock me in for {x}.','Begin measuring how long I spend on {x}.'],
 'stop':['Clock me out of this focus session.','I would like the current work timer ended.'],
 'switch':['Keep timing, but move from the logo project to {x}.','Replace my active session with {x}.'],
 'plan':['What unfinished work should get my attention?','Run through the tasks waiting for me.'],
 'recap':['What does my activity record say I accomplished?','How did the workday go according to my logged sessions?'],
 'undo':['That last task edit was a mistake; restore it.','Go back to the task state before your last change.'],
 'complete':['Cross {x} off the to-do list.','We can close out the task {x}.'],
 'edit':['Make the last task less urgent.','Push the deadline of that task back a day.'],
 'external':['Look through Downloads for the brand guidelines.','Do I have appointments this afternoon?'],
 'chat':['Why is whitespace useful in design?','How does a database index speed things up?'],
 'clarify':['You know that one thing? Do it.','Add a task, start a timer, and remind me later.'],
}
SUBJECTS={'train':['review the landing page','prepare the social post','test the checkout','outline the brand guide'], 'valid':['check the navigation'], 'test':['review the onboarding flow']}

def build():
 destination=ROOT/'tooling/training/data';destination.mkdir(parents=True,exist_ok=True)
 seen=set();manifest={}
 for split,groups in [('train',TRAIN),('valid',VALID),('test',TEST)]:
  rows=[]
  for label,templates in groups.items():
   for template in templates:
    for subject in SUBJECTS[split] if '{x}' in template else ['']:
     text=template.format(x=subject)
     assert text.casefold() not in seen,'Cross-split duplication'
     seen.add(text.casefold())
     rows.append({'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':text},{'role':'assistant','content':label}]})
  payload=''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows)
  (destination/f'{split}.jsonl').write_text(payload)
  manifest[split]={'examples':len(rows),'sha256':hashlib.sha256(payload.encode()).hexdigest()}
 (destination/'manifest.json').write_text(json.dumps({'synthetic':True,'task':'single-label routing only; no execution or argument extraction','splits':manifest},indent=2)+'\n')
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':build()
