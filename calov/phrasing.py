"""Conservative spoken request normalization; quoted content stays unchanged."""
import re

def normalize(text):
    text=text.strip().replace('’',"'")
    # Only polite lead-ins, never negation or a correction embedded in a sentence.
    text=re.sub(r'^(?:(?:could|can|would) you (?:please )?|please )','',text,flags=re.I)
    replacements=[
        (r'^(?:list|show(?: me)?) my (?:open |outstanding |pending )?tasks([.!?]?)$',r'show my tasks\1'),
        (r'^nudge me\b','remind me'),
        (r'^ping me\b','remind me'),
        (r'^put (.+?) on my (?:task )?list([.!?]?)$',r'add a task to \1\2'),
        (r'^add (.+?) to my (?:task )?list([.!?]?)$',r'add a task to \1\2'),
        (r'^begin working on\b','start working on'),
        (r'^pause (?:my |the )?(?:work )?(?:timer|session)([.!?]?)$',r'stop session\1'),
        (r'^how much work have i logged today([.!?]?)$',r'review my day\1'),
        (r'^what is the most important thing on my list([.!?]?)$',r'plan my day\1'),
    ]
    for pattern,replacement in replacements:
        if re.search(pattern,text,re.I):return re.sub(pattern,replacement,text,flags=re.I)
    return text
