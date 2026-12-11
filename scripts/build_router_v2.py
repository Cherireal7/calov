"""Expand synthetic training phrases; preserve the old test as development data."""
import hashlib,json
from pathlib import Path
from scripts.build_training_data import SYSTEM
ROOT=Path(__file__).resolve().parents[1]
EXTRA={
 'task':['Keep a to-do for reviewing the storyboard.','Please record a task: audit the pricing page.','I have work to do on the release notes. Add it to my list.','Put updating the logo in my backlog.','Create a work item for the next design review.','Track proofreading the article as an unfinished task.'],
 'reminder':['Notify me in five minutes to check the render.','I need an alert at three to call the printer.','Schedule a reminder tomorrow to review inventory.','Give me a reminder after lunch to inspect the export.','Set an alarm in twenty minutes for the review.','At nine, prompt me to join the meeting.'],
 'start':['Clock in for the accessibility audit.','Begin tracking a fresh work session.','Turn on my focus timer for editing.','I am beginning a timed design session.','Measure the time I spend on the newsletter.','Start counting my work time on the catalog.'],
 'stop':['Clock out of my current work timer.','I am taking a break; stop tracking this session.','End my ongoing timed session.','Pause time tracking for now.','Finish the running stopwatch for my work.','I want to stop the focus session.'],
 'switch':['Keep tracking time but change projects to illustration.','Replace the active work session with debugging.','Move the running timer from editing to support.','I am now doing testing instead of design; switch the timer.','Transition my work session to packaging.','Change what my current timer is tracking to documentation.'],
 'plan':['Tell me which open tasks are urgent.','Go through the things on my to-do list.','What deadlines should I focus on next?','Help prioritize my outstanding tasks.','Show the jobs that still need doing.','Which unfinished task should I tackle?'],
 'recap':['Recap my recorded accomplishments.','Show the total time from completed work sessions.','What does my task history say about today?','Summarize the tasks I have completed today.','Give me a rundown of my logged workday.','Look back at the work sessions I finished.'],
 'undo':['Restore the last task before your edit.','Reverse what you just changed on my list.','That task edit was wrong; undo it.','Roll the task back one change.','Take back your most recent task modification.','Revert the previous change to my task.'],
 'complete':['Cross the catalog review off my tasks.','Close out the task for the accessibility audit.','That work item is complete now.','Tick the testing task as done.','Update the invoice task status to finished.','Mark my current task finished.'],
 'edit':['Lower the last task priority.','Push that task deadline to next week.','Give that task a different name: check shipping.','Change the due date on the report task.','Raise the urgency of the previous task.','Reschedule the brand review task for Wednesday.'],
 'external':['Check whether I received a new email.','Look at my afternoon appointments.','Search Downloads for a PDF report.','Tell me what is in that folder.','Read the next message in my inbox.','Turn down my speakers.'],
 'chat':['Why do people use version control?','Explain the difference between serif and sans serif.','Give me ideas for improving a landing page.','What makes a clear visual hierarchy?','How does caching work in a web application?','Good morning, let us chat.'],
 'clarify':['Handle it all however you want.','Change that thing from earlier.','Make something happen.','Add a task and also start a focus session.','Mark a task done and remind me tomorrow.','Do whatever is needed without asking.'],
}
# New wording is frozen before training/evaluation; no failed examples are recycled.
BLIND={
 'task':['Save checking the export settings as a new to-do.','There is another item for my backlog: verify invoice totals.'],
 'reminder':['At 2 PM give me an alert about the courier call.','Send me a reminder in seven minutes to stretch.'],
 'start':['Launch a new timed work session for motion design.','Switch on time tracking for this coding session.'],
 'stop':['Shut off the timer for my ongoing work.','Wrap up the focus session that is running.'],
 'switch':['Reassign my running timer to the photography project.','While keeping a work log, change the active project to retouching.'],
 'plan':['Which items in my backlog need attention soonest?','Give me an order for tackling the remaining tasks.'],
 'recap':['Show me a retrospective of the sessions I logged today.','What have I checked off since the start of today?'],
 'undo':['Restore the task details from before the previous edit.','Can we reverse your most recent modification to the list?'],
 'complete':['The proofread task can come off the open list now.','Set the export-check task status to done.'],
 'edit':['Change the title of the current task to inspect the invoice.','Bring that task deadline forward to today.'],
 'external':['Locate the presentation PDF on my computer.','What events appear on my schedule tomorrow?'],
 'chat':['How would you explain responsive typography to an intern?','Suggest a sensible way to structure a code review.'],
 'clarify':['Do those several things we mentioned.','Add a task and mark another one complete.'],
}

def make(text,label):return {'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':text},{'role':'assistant','content':label}]}
def main():
 base=ROOT/'tooling/training/data';target=ROOT/'tooling/training/data-v2';target.mkdir(exist_ok=True)
 train=[json.loads(x) for x in (base/'train.jsonl').read_text().splitlines()]
 valid=[json.loads(x) for x in (base/'valid.jsonl').read_text().splitlines()]
 train += [make(text,label) for label,phrases in EXTRA.items() for text in phrases]
 blind=[make(text,label) for label,phrases in BLIND.items() for text in phrases]
 old_test={json.loads(x)['messages'][-2]['content'].casefold() for x in (base/'test.jsonl').read_text().splitlines()}
 seen=set();manifest={}
 for split,rows in [('train',train),('valid',valid),('test',blind)]:
  for row in rows:
   text=row['messages'][-2]['content'].casefold()
   assert text not in seen and text not in old_test
   seen.add(text)
  payload=''.join(json.dumps(r)+'\n' for r in rows)
  (target/f'{split}.jsonl').write_text(payload)
  manifest[split]={'rows':len(rows),'sha256':hashlib.sha256(payload.encode()).hexdigest()}
 (target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps(manifest))
if __name__=='__main__':main()
