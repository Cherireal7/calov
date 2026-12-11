"""A local daily briefing built from recorded data, without invented activity."""
from datetime import datetime
from zoneinfo import ZoneInfo

def daily(store):
    zone=ZoneInfo(store.preferences().timezone)
    today=datetime.now(zone).date().isoformat()
    snapshot=store.snapshot()
    tasks=sorted((t for t in snapshot['tasks'] if t['status']=='open'),key=lambda t:(t['due'] or '9999',t['priority']!='high',t['created']))
    overdue=[t for t in tasks if t['due'] and t['due']<today]
    due=[t for t in tasks if t['due']==today]
    reminders=sorted((r for r in snapshot['reminders'] if r['status'] in ('pending','due')),key=lambda r:r['due'])
    active=next((s for s in snapshot['sessions'] if not s['ended']),None)
    reply=f'You have {len(tasks)} open tasks, {len(due)} due today, and {len(overdue)} overdue.'
    if tasks:reply+=' Start with '+tasks[0]['title']+'.'
    if active:reply+=' Your active work session is '+active['label']+'.'
    if reminders:
        reminder=reminders[0]
        when=datetime.fromisoformat(reminder['due']).astimezone(zone).strftime('%I:%M %p on %B %d')
        reply+=f' Your next recorded reminder is {reminder["title"]}, {when}.'
    return {'action':'daily_briefing','reply':reply,'source':'Calov local tasks and reminders · '+today,'entries':[t['title']+' · '+t['priority']+(' · due '+t['due'] if t['due'] else '') for t in tasks[:20]]}
