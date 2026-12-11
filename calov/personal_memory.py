"""Explicit, editable facts. No automatic extraction from private documents."""
import re

def handle(store, text):
    clean=text.strip().rstrip('.!?')
    match=re.fullmatch(r'(?:remember|correct memory) that (.{1,80}?) is (.{1,500})',clean,re.I)
    if match:
        key,value=match[1].strip().casefold(),match[2].strip()
        store.set_fact(key,value)
        return {'action':'memory_saved','reply':f'Remembered: {key} is {value}.','entries':[f'{key}: {value}']}
    match=re.fullmatch(r'forget (?:the )?memory (?:about )?(.+)',clean,re.I)
    if match:
        deleted=store.delete_fact(match[1].strip().casefold())
        return {'action':'memory_deleted','reply':'Removed that saved fact.' if deleted else 'No saved fact has that exact name.'}
    if clean.casefold() in ('what do you remember about me','what do you know about me','what have you learned about me','list my saved memories'):
        core=('work roles','primary language','assistant interaction','productivity tracking','local processing preference')
        facts=sorted(store.facts(),key=lambda row:core.index(row['name']) if row['name'] in core else len(core))
        return {'action':'memory_read','reply':'; '.join(f'{r["name"]} is {r["value"]}' for r in facts[:5]) or 'You have no saved personal facts.', 'entries':[f'{r["name"]}: {r["value"]}' for r in facts]}
    match=re.fullmatch(r'what do you (?:remember|know) about (.+)',clean,re.I)
    if match:
        facts=store.relevant_facts(match[1],limit=8,include_core=False)
        return {'action':'memory_read','reply':'; '.join(r['name']+': '+r['value'] for r in facts[:4]) or 'I have no saved fact matching that topic.', 'source':'Explicitly saved local personal facts', 'entries':[r['name']+': '+r['value'] for r in facts]}
    return None
