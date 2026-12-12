"""One-shot, expiring approvals. Only the desktop owner-confirmation channel executes."""
import re,secrets,time

class Approvals:
 def __init__(self,conversation):self.conversation=conversation;self.pending=None
 def snapshot(self):
  if self.pending and time.monotonic()-self.pending['created']>=120:self.pending=None
  return {k:v for k,v in self.pending.items() if k not in ('created','operation','argument')} if self.pending else None
 def handle(self,text):
  text=text.casefold().strip().rstrip('.!?')
  if self.snapshot():
   if text in ('cancel','never mind','nevermind','do not proceed'):
    self.pending=None;return {'action':'approval_cancelled','reply':'Cancelled. Nothing changed.'}
   if text in ('yes','confirm','do it','approve','go ahead'):
    return self.response()
   self.pending=None
  operation=argument=title=None
  if text in ('forget my conversation history','delete my conversation history','delete my saved conversation history','erase my conversation history'):operation='history';title='Delete saved conversation history?'
  elif text in ('forget my project notes','forget indexed documents'):
   operation='notes';title='Remove all selected project notes from Calov memory?'
  elif text in ('enable file access','enable local file reading') and not self.conversation.store.preferences().file_read_access:
   operation='file_access';title='Enable bounded read-only file access?'
  else:
   match=re.fullmatch(r'forget (?:the )?memory (?:about )?(.+)',text)
   if match:operation='fact';argument=match[1].strip();title='Forget the saved fact: '+argument+'?'
  if operation:
   self.pending={'id':secrets.token_urlsafe(24),'created':time.monotonic(),'operation':operation,'argument':argument,'title':title}
   self.conversation.planner.pending=None
   return self.response()
  return None
 def response(self):
  return {'action':'approval_required','reply':self.pending['title']+' Confirm on this Mac to continue, or say do not proceed. A spoken yes will not approve this change.','approval':self.snapshot()}
 def confirm(self,ident):
  if not self.snapshot() or not secrets.compare_digest(self.pending['id'],ident):raise ValueError('This approval expired or was replaced. Ask again; nothing changed.')
  request=self.pending;self.pending=None
  c=self.conversation
  if request['operation']=='history':
   c.store.forget_conversations();c.reset();reply='Saved conversation history deleted. Tasks and personal facts are unchanged.'
  elif request['operation']=='fact':
   removed=c.store.delete_fact(request['argument']);c.reset();reply='Removed that saved fact.' if removed else 'No saved fact has that exact name.'
  elif request['operation']=='notes':
   from .knowledge import Knowledge
   Knowledge(c.store).forget();c.reset();reply='Removed indexed project notes. Source files are unchanged.'
  elif request['operation']=='file_access':
   from .preferences import Preferences
   fields=c.store.preferences().model_dump();fields['file_read_access']=True;c.store.save_preferences(Preferences(**fields));reply='Read-only file access enabled. Protected locations remain excluded.'
  else:raise ValueError('Unknown approval operation')
  return {'action':'approval_completed','reply':reply}
