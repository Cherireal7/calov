"""Extract only public reply sentences from chat-only structured model output."""
import json,re
from .dialogue import repeated

def partial_reply(raw):
    match=re.match(r'^\s*\{\s*"action"\s*:\s*"(?:chat|clarify)"\s*,\s*"reply"\s*:\s*"',raw)
    if not match:return ''
    tail=raw[match.end():];escaped=False;end=None
    for i,char in enumerate(tail):
        if char=='"' and not escaped:end=i;break
        if char=='\\' and not escaped:escaped=True
        else:escaped=False
    fragment=tail[:end] if end is not None else tail
    try:value=json.loads('"'+fragment+'"')
    except (ValueError,TypeError):return ''
    return '' if '<think' in value.casefold() else value

class Sentences:
    def __init__(self,emit,history):self.emit=emit;self.history=history;self.sent='';self.blocked=False
    def feed(self,raw):
        text=partial_reply(raw)
        if self.blocked or not text.startswith(self.sent):return
        rest=text[len(self.sent):]
        for match in re.finditer(r'[.!?]\s+',rest):
            piece=rest[:match.end()]
            if len(piece)<35:continue
            if not self.sent and any(m['role']=='assistant' and m['content'].strip().casefold().startswith(piece.strip().casefold()) for m in self.history):
                self.blocked=True;return
            if repeated(piece,self.history):self.blocked=True;return
            self.emit(piece.strip());self.sent+=piece;return
