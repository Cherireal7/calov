"""Explicit, editable facts. No automatic extraction from private documents."""
import re

def handle(store, text):
    clean=text.strip().rstrip('.!?')
    # Explicit memory writes only; never interpret a saved value as an action.
    clean=clean.replace('’', "'")
    match=re.fullmatch(r'(?:remember|correct memory)(?: that)? (.{1,80}?) is (.{1,500})',clean,re.I)
    update=re.fullmatch(r'(?:update|change|correct) (?:the )?(?:saved )?memory (?:for |about )?(.{1,80}?) to (.{1,500})',clean,re.I)
    if update:match=update
    if not match:
        natural=re.fullmatch(r'remember(?: that)? I (work as|live in|prefer to be called|mostly speak) (.{1,500})',clean,re.I)
        if natural:
            keys={'work as':'work roles','live in':'home city','prefer to be called':'preferred name','mostly speak':'primary language'}
            key,value=keys[natural[1].casefold()],natural[2].strip()
            store.set_fact(key,value)
            return {'action':'memory_saved','reply':f'Saved {key}: {value}. I will remember this after restarting.','entries':[f'{key}: {value}']}

    if match:
        key,value=match[1].strip().casefold(),match[2].strip()
        previous=next((r['value'] for r in store.facts() if r['name']==key),None)
        store.set_fact(key,value)
        verb='Updated' if previous is not None and previous!=value else 'Remembered'
        return {'action':'memory_saved','reply':f'{verb}: {key} is {value}.','entries':[f'{key}: {value}']}
    match=re.fullmatch(r'forget (?:the )?memory (?:about )?(.+)',clean,re.I)
    if match:
        deleted=store.delete_fact(match[1].strip().casefold())
        return {'action':'memory_deleted','reply':'Removed that saved fact.' if deleted else 'No saved fact has that exact name.'}
    question=clean.casefold()
    if question in ('what did i ask you to remember','what did you just remember','what was my last saved memory'):
        facts=store.facts()
        return {'action':'memory_read','reply':('Your latest saved fact is '+facts[0]['name']+': '+facts[0]['value']) if facts else 'You have no saved personal facts.','source':'Explicitly saved local personal facts'}
    if question in ('will you remember this after restarting','do your memories persist','how long do you remember things'):
        return {'action':'memory_read','reply':'Explicit personal facts and tasks stay saved until changed or removed. I restore up to four recent conversation turns from the last 24 hours. Saved conversation records are available for up to 90 days. Pending approvals and task references do not survive a restart.','source':'Calov memory behavior'}
    lookup=re.fullmatch(r"(?:what is|what's|do you remember) my (.{1,80})",clean,re.I)
    topics={'what should you call me':'name','where do i live':'home city','what do i do for work':'work roles','what language do i speak':'primary language'}
    topic=lookup[1].strip().casefold() if lookup else topics.get(question)
    if topic:
        names=['my '+topic,topic]
        if topic in ('job','role'):names=['work roles','my role','role','my job','job']
        if topic=='name':names=['preferred name','my preferred name','my name','name']
        facts={r['name']:r['value'] for r in store.facts()}
        key=next((n for n in names if n in facts),None)
        # Only personal slots are answered as memory when no matching fact exists.
        if key or topic in ('name','preferred editor','primary language','home city','job','role'):
            return {'action':'memory_read','reply':f'Your {topic} is {facts[key]}.' if key else f'I do not have your {topic} saved. Say remember my {topic} is, followed by the value.','source':'Explicitly saved local personal facts'}
    if clean.casefold() in ('what do you remember about me','what do you know about me','what have you learned about me','list my saved memories'):
        core=('work roles','primary language','assistant interaction','productivity tracking','local processing preference')
        facts=sorted(store.facts(),key=lambda row:core.index(row['name']) if row['name'] in core else len(core))
        return {'action':'memory_read','reply':'; '.join(f'{r["name"]} is {r["value"]}' for r in facts[:5]) or 'You have no saved personal facts.', 'entries':[f'{r["name"]}: {r["value"]}' for r in facts]}
    match=re.fullmatch(r'what do you (?:remember|know) about (.+)',clean,re.I)
    if match:
        resolved=store.resolve_memory_query(match[1])
        if resolved['ambiguous']:
            item=resolved['ambiguous'][0]
            return {'action':'clarify','reply':'Did you mean '+ ' or '.join(item['candidates'])+'? I have more than one close match for '+item['input']+'.'}
        facts=store.relevant_facts(match[1],limit=8,include_core=False)
        return {'action':'memory_read','reply':'; '.join(r['name']+': '+r['value'] for r in facts[:4]) or 'I have no saved fact matching that topic.', 'source':'Explicitly saved local personal facts', 'matches':resolved['matches'], 'entries':[r['name']+': '+r['value'] for r in facts]}
    if re.match(r'^(?:remember\b|correct memory\b|update (?:the )?(?:saved )?memory\b)',clean,re.I):
        return {'action':'clarify','reply':'What should I save? Try: remember my preferred editor is Zed. For a timed alert, say remind me instead.'}
    return None
