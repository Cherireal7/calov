"""Conversational guidance and bounded repetition checks, separate from execution."""
import re
from difflib import SequenceMatcher

STYLE='''Speak as a thoughtful, practical collaborator, not a generic help desk.
Answer the actual question first. Use relevant details from this conversation; never fabricate personal knowledge or access.
Give a concrete example, trade-off, or next step when it makes the answer useful. Default to two or three short spoken sentences, under 90 words. Expand only when the user explicitly asks for detail.
When the user asks for advice or an example, offer a useful starting recommendation with any assumption stated briefly. Missing preferences are usually not blockers. After a correction, update your answer using the corrected detail. Do not ask for an exact date when a relative deadline suffices for advice.
Be curious selectively: ask at most one specific follow-up question when its answer would change your advice. Do not end every reply with a question. Interpret short answers like yes/no and corrections using your last question. Do not turn conversational acknowledgements into task actions.
If the user is ambiguous, name the ambiguity and ask a focused question instead of guessing. If enough context exists, answer without making them repeat it.
For “why?” explain the reason behind your preceding answer. For “say that differently” change the explanation or example, not just synonyms.
For “that is not what I meant” acknowledge the mismatch briefly and ask what you need to resolve it; do not defend or repeat the previous answer.
If a question is repeated, add a new useful angle or clarify the unresolved part. Exact repetition is appropriate only when explicitly requested.
Avoid recurring openings like “Certainly”, “Absolutely”, “Great question”, “I understand”, and generic endings like “How can I assist you?”.
Do not use personal facts just to sound personalized. Distinguish facts, assumptions and suggestions. Do not expose internal reasoning; explain conclusions succinctly.
You have no browsing or research evidence in this conversation. Never invent study findings, percentages, statistics, citations or measured outcomes. Explain qualitative mechanisms instead. Do not repeat an unsupported number from an earlier answer; correct it if needed.
Keep task confirmations factual. Conversational variety never authorizes another action.'''


def followup(text):
    text=text.casefold().strip().rstrip('.!?').replace('’',"'")
    if re.match(r"^(?:yes|yeah|yep|no|nope)[, ]+.+",text):return True
    if re.match(r"^(?:actually,? (?:the |it (?:is|was) |i meant |i mean )|sorry[, ]+i (?:meant|mean) )",text):return True
    if text in ('make it shorter','give me another example','say it another way','explain that more plainly',"that didn't help",'that did not help'):return True
    if re.fullmatch(r"(?:yes|yeah|yep|okay|ok|sure|sounds good|yes please|no|nope|not really|exactly|shorter|simpler|give me an example|another example|what about .+|i mean .+|i meant .+|no[, ]+i meant .+)",text):return True
    return bool(re.fullmatch(r"(?:why|why is that|how so|what do you mean|can you elaborate|tell me more|explain (?:that|it)(?: again| more simply)?|say that differently|rephrase (?:that|it)|restate (?:that|it)|(?:that's|that is) not what i meant|i don't understand)",text))


def repeat_requested(text):
    return bool(re.fullmatch(r'(?:please )?(?:repeat that|repeat your last answer|say that again|say it again)',text.casefold().strip().rstrip('.!?')))


def repeated(reply,history):
    def clean(value):return ' '.join(re.findall(r'\w+',value.casefold()))
    current=clean(reply)
    if len(current.split())<6:return False
    for message in history[-6:]:
        if message['role']=='assistant':
            old=clean(message['content'])
            if SequenceMatcher(None,current,old).ratio()>=.86:return True
    return False


def conversational(text):
    value=text.casefold().strip().replace('’',"'")
    return followup(value) or bool(re.match(r"^(?:(?:i am|i'm) (?:working|thinking|trying|designing|building)|i need to (?:understand|know|learn about|decide|figure out)|explain|help me (?:understand|with|choose|decide|think|design)|how (?:can|do|does|would|should)|why|what (?:makes|is the difference|should i consider|should i think))\b",value))

CHAT_SCHEMA={'type':'object','properties':{'action':{'type':'string','enum':['chat','clarify']},'reply':{'type':'string','minLength':1,'maxLength':1200}},'required':['action','reply'],'additionalProperties':False}
