"""Read-only connected briefings for a narrowly scoped local scheduler."""
import json
import os
import tempfile
import threading
from datetime import datetime, timezone

from .briefing import daily
from .integrations import Connections, NotConnected

_LOCK = threading.Lock()


def collect(store, connections=None):
    connections = connections or Connections()
    base = daily(store)
    sections = {}
    entries = list(base['entries'])
    parts = [base['reply']]
    for name, read in [('gmail', connections.unread_mail),
                       ('calendar', connections.calendar_today)]:
        try:
            rows = read()
            sections[name] = {'status': 'ready', 'items': rows}
            if name == 'gmail':
                labels = [str(row.get('subject', 'No subject'))[:300] + ' from ' +
                          str(row.get('from', 'Unknown sender'))[:200]
                          for row in rows[:5]]
                parts.append('Unread email subjects: ' +
                             ('; '.join(labels) if labels else 'none found') + '.')
            else:
                labels = [str(row.get('title', 'Untitled event'))[:300] + ' at ' +
                          str(row.get('start', {}).get('dateTime',
                              row.get('start', {}).get('date', '')))[:100]
                          for row in rows[:15]]
                parts.append('Today’s calendar: ' +
                             ('; '.join(labels) if labels else 'no events found') + '.')
            entries.extend(name.title() + ': ' + label for label in labels)
        except NotConnected:
            sections[name] = {'status': 'not_connected', 'items': []}
            parts.append(name.title() + ' is not connected.')
        except Exception:
            # Provider errors may contain tokens or URLs: never include them.
            sections[name] = {'status': 'unavailable', 'items': []}
            parts.append(name.title() + ' could not be checked. Its contents are unknown.')
    result = {
        'action': 'daily_briefing', 'reply': ' '.join(parts),
        'source': 'Calov local tasks + read-only Google sources',
        'entries': entries, 'generated_at': datetime.now(timezone.utc).isoformat(),
        'sections': sections, 'external_writes': False, 'llm_used': False,
    }
    path = store.path.parent / 'connected-briefing.json'
    with _LOCK:
        fd, temporary = tempfile.mkstemp(prefix='briefing-', dir=path.parent)
        try:
            with os.fdopen(fd, 'w') as stream:
                json.dump(result, stream, ensure_ascii=False)
            os.chmod(temporary, 0o600)
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
    return result


def latest(store):
    try:
        value = json.loads((store.path.parent / 'connected-briefing.json').read_text())
        age = (datetime.now(timezone.utc) -
               datetime.fromisoformat(value['generated_at'])).total_seconds()
        if not 0 <= age <= 7200:
            raise ValueError('Stale briefing')
        return {**value, 'source': value['source'] + ' · saved ' + value['generated_at']}
    except (OSError, ValueError, KeyError, TypeError):
        result = daily(store)
        result['reply'] += (' No fresh connected briefing is available. Say refresh my '
                            'connected briefing to check Gmail and Calendar.')
        return result
