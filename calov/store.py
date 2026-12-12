import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path, semantic=False):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with self.connect() as db:
            db.executescript('''
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS tasks (
              id TEXT PRIMARY KEY, title TEXT NOT NULL, project TEXT NOT NULL,
              priority TEXT NOT NULL, due TEXT, status TEXT NOT NULL DEFAULT 'open',
              created TEXT NOT NULL, updated TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions (
              id TEXT PRIMARY KEY, task_id TEXT REFERENCES tasks(id), label TEXT NOT NULL,
              started TEXT NOT NULL, ended TEXT);
            CREATE UNIQUE INDEX IF NOT EXISTS one_active ON sessions((1)) WHERE ended IS NULL;
            CREATE TABLE IF NOT EXISTS reminders (
              id TEXT PRIMARY KEY, title TEXT NOT NULL, due TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'pending');
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY,input_hash TEXT NOT NULL,status TEXT NOT NULL,result TEXT,created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS conversation_state(name TEXT PRIMARY KEY,value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY, user_text TEXT NOT NULL, assistant_text TEXT NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS aliases(phrase TEXT PRIMARY KEY, expansion TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS facts(name TEXT PRIMARY KEY, value TEXT NOT NULL, updated TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS fact_vectors(name TEXT REFERENCES facts(name) ON DELETE CASCADE,model TEXT NOT NULL,content_hash TEXT NOT NULL,vector TEXT NOT NULL,PRIMARY KEY(name,model));
            CREATE TABLE IF NOT EXISTS note_documents(path TEXT PRIMARY KEY,content_hash TEXT NOT NULL,mtime_ns INTEGER NOT NULL,size INTEGER NOT NULL,indexed_at TEXT NOT NULL,characters INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS note_chunks(id INTEGER PRIMARY KEY,path TEXT REFERENCES note_documents(path) ON DELETE CASCADE,position INTEGER NOT NULL,content TEXT NOT NULL,model TEXT NOT NULL,vector TEXT);
            PRAGMA user_version=5;
            ''')
        self.path.chmod(0o600)
        from .semantic_memory import SemanticMemory
        self.semantic=SemanticMemory(self) if semantic else None

    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        return db

    def event(self, db, kind, payload):
        db.execute('INSERT INTO events(kind,payload,created) VALUES(?,?,?)', (kind, json.dumps(payload), now()))

    def snapshot(self):
        with self.connect() as db:
            return {table: [dict(r) for r in db.execute(f'SELECT * FROM {table} ORDER BY rowid DESC')]
                    for table in ('tasks', 'sessions', 'reminders', 'events')}

    def add_task(self, title, project='Personal', priority='normal', due=None):
        ident, stamp = str(uuid.uuid4()), now()
        with self.connect() as db:
            db.execute('INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?)', (ident, title, project, priority, due, 'open', stamp, stamp))
            self.event(db, 'task.created', {'id': ident})
        return ident

    def update_task(self, ident, fields):
        allowed = {'title', 'project', 'priority', 'due', 'status'}
        fields = {k: v for k, v in fields.items() if k in allowed}
        with self.connect() as db:
            old = db.execute('SELECT * FROM tasks WHERE id=?', (ident,)).fetchone()
            if old is None:
                raise ValueError('Task not found')
            fields['updated'] = now()
            db.execute('UPDATE tasks SET ' + ','.join(f'{k}=?' for k in fields) + ' WHERE id=?', (*fields.values(), ident))
            self.event(db, 'task.updated', {'id': ident, 'before': dict(old)})

    def start(self, label, task_id=None):
        with self.connect() as db:
            if task_id and not db.execute('SELECT id FROM tasks WHERE id=?', (task_id,)).fetchone():
                raise ValueError('Task not found')
            if db.execute('SELECT id FROM sessions WHERE ended IS NULL').fetchone():
                raise ValueError('Stop the current session before starting another')
            ident = str(uuid.uuid4())
            db.execute('INSERT INTO sessions VALUES(?,?,?,?,NULL)', (ident, task_id, label, now()))
            self.event(db, 'session.started', {'id': ident})
        return ident

    def stop(self):
        with self.connect() as db:
            row = db.execute('SELECT id FROM sessions WHERE ended IS NULL').fetchone()
            if not row:
                raise ValueError('No active session')
            db.execute('UPDATE sessions SET ended=? WHERE id=?', (now(), row['id']))
            self.event(db, 'session.stopped', {'id': row['id']})

    def remind(self, title, due):
        ident = str(uuid.uuid4())
        with self.connect() as db:
            db.execute('INSERT INTO reminders VALUES(?,?,?,?)', (ident, title, due, 'pending'))
            self.event(db, 'reminder.created', {'id': ident})
        return ident

    def tick(self):
        with self.connect() as db:
            rows = db.execute("SELECT id FROM reminders WHERE status='pending' AND due<=?", (now(),)).fetchall()
            for row in rows:
                db.execute("UPDATE reminders SET status='due' WHERE id=?", (row['id'],))
                self.event(db, 'reminder.due', {'id': row['id']})

    def dismiss(self, ident):
        with self.connect() as db:
            if not db.execute("UPDATE reminders SET status='dismissed' WHERE id=?", (ident,)).rowcount:
                raise ValueError('Reminder not found')
            self.event(db, 'reminder.dismissed', {'id': ident})

    def backup(self, destination):
        with self.connect() as source, sqlite3.connect(destination) as target:
            source.backup(target)

    def reschedule_reminder(self, ident, due):
        with self.connect() as db:
            old=db.execute("SELECT * FROM reminders WHERE id=? AND status!='dismissed'",(ident,)).fetchone()
            if not old:raise ValueError('Reminder not found')
            db.execute("UPDATE reminders SET due=?,status='pending' WHERE id=?",(due,ident))
            self.event(db,'reminder.rescheduled',{'id':ident,'before':dict(old)})

    def restore_task(self, ident, expected_updated, before):
        with self.connect() as db:
            row=db.execute('SELECT * FROM tasks WHERE id=?',(ident,)).fetchone()
            if not row or row['updated']!=expected_updated:
                raise ValueError('Task changed since this action; cannot undo safely')
            if before is None:
                if db.execute('SELECT id FROM sessions WHERE task_id=?',(ident,)).fetchone():
                    raise ValueError('Task has a work session; keep its history')
                db.execute('DELETE FROM tasks WHERE id=?',(ident,))
            else:
                fields={k:before[k] for k in ('title','project','priority','due','status')}
                fields['updated']=now()
                db.execute('UPDATE tasks SET '+','.join(f'{k}=?' for k in fields)+' WHERE id=?',(*fields.values(),ident))
            self.event(db,'task.undone',{'id':ident,'before':dict(row)})

    def preferences(self):
        from .preferences import Preferences
        with self.connect() as db:
            row=db.execute("SELECT value FROM preferences WHERE key='voice'").fetchone()
        return Preferences.model_validate_json(row['value']) if row else Preferences()

    def save_preferences(self, preferences):
        with self.connect() as db:
            db.execute("INSERT INTO preferences VALUES('voice',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(preferences.model_dump_json(),))
            self.event(db,'preferences.updated',preferences.model_dump())

    def switch_session(self, label):
        if not label.strip():raise ValueError('Name the new work session')
        stamp,ident=now(),str(uuid.uuid4())
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            old=db.execute('SELECT * FROM sessions WHERE ended IS NULL').fetchone()
            if old and old['label'].casefold()==label.strip().casefold():return dict(old),False
            if old:
                db.execute('UPDATE sessions SET ended=? WHERE id=?',(stamp,old['id']))
                self.event(db,'session.stopped',{'id':old['id']})
            db.execute('INSERT INTO sessions VALUES(?,?,?,?,NULL)',(ident,None,label.strip(),stamp))
            self.event(db,'session.started',{'id':ident})
        return {'id':ident,'label':label.strip(),'started':stamp},True

    def save_turn(self, user, assistant, retention_days=90):
        from datetime import timedelta
        with self.connect() as db:
            db.execute('INSERT INTO conversations(user_text,assistant_text,created) VALUES(?,?,?)',(user,assistant,now()))
            cutoff=(datetime.now(timezone.utc)-timedelta(days=retention_days)).isoformat()
            db.execute('DELETE FROM conversations WHERE created<?',(cutoff,))

    def recall(self, query, limit=5):
        import re
        words=[w for w in re.findall(r'[^\W_]+',query.casefold()) if len(w)>2][:8]
        if not words:return []
        clauses=' OR '.join('(lower(user_text) LIKE ? OR lower(assistant_text) LIKE ?)' for _ in words)
        args=[value for word in words for value in ('%'+word+'%','%'+word+'%')]
        from datetime import timedelta
        cutoff=(datetime.now(timezone.utc)-timedelta(days=90)).isoformat()
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT * FROM conversations WHERE ('+clauses+') AND created>=? ORDER BY id DESC LIMIT ?',(*args,cutoff,min(limit,10)))]

    def forget_conversations(self):
        with self.connect() as db:
            db.execute('DELETE FROM conversations')
            db.execute("UPDATE requests SET result=NULL,status=CASE WHEN status='processing' THEN 'processing' ELSE 'forgotten' END")

    def set_alias(self,phrase,expansion):
        with self.connect() as db:db.execute('INSERT INTO aliases VALUES(?,?) ON CONFLICT(phrase) DO UPDATE SET expansion=excluded.expansion',(phrase.casefold().strip().rstrip('.!?'),expansion.strip()))

    def alias(self,phrase):
        with self.connect() as db:
            row=db.execute('SELECT expansion FROM aliases WHERE phrase=?',(phrase.casefold().strip().rstrip('.!?'),)).fetchone()
            return row['expansion'] if row else None

    def apply_plan(self,actions,last_task=None,dry_run=False):
        from datetime import date
        last_reminder=None
        db=self.connect()
        try:
            db.execute('BEGIN IMMEDIATE')
            for item in actions:
                action=item['action'];stamp=now();ident=str(uuid.uuid4())
                if action=='task':
                    due=date.fromisoformat(item['due']).isoformat() if item.get('due') else None
                    db.execute('INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?)',(ident,item['title'],item.get('project') or 'Personal',item.get('priority') or 'normal',due,'open',stamp,stamp))
                    last_task=ident
                elif action=='reminder':
                    due=datetime.fromisoformat(item['due'])
                    if due.tzinfo is None or due<=datetime.now(timezone.utc):raise ValueError('Reminder time must be in the future with a time zone')
                    db.execute('INSERT INTO reminders VALUES(?,?,?,?)',(ident,item['title'],due.astimezone(timezone.utc).isoformat(),'pending'))
                    last_reminder=ident
                elif action in ('edit','complete'):
                    target=last_task if item.get('task_id')=='LAST_TASK' else item.get('task_id')
                    if not target or not db.execute('SELECT id FROM tasks WHERE id=?',(target,)).fetchone():raise ValueError('The task reference is unclear')
                    fields={'status':'done'} if action=='complete' else {k:item[k] for k in ('title','due','priority') if item.get(k)}
                    if 'due' in fields:fields['due']=date.fromisoformat(fields['due']).isoformat()
                    if not fields:raise ValueError('No task change specified')
                    fields['updated']=stamp
                    db.execute('UPDATE tasks SET '+','.join(f'{k}=?' for k in fields)+' WHERE id=?',(*fields.values(),target))
                    last_task=target
                elif action in ('start','switch','stop'):
                    current=db.execute('SELECT * FROM sessions WHERE ended IS NULL').fetchone()
                    if action=='start' and current:raise ValueError('A work session is already active; ask to switch instead')
                    if action=='stop' and not current:raise ValueError('No active work session to stop')
                    if current:db.execute('UPDATE sessions SET ended=? WHERE id=?',(stamp,current['id']))
                    if action!='stop':db.execute('INSERT INTO sessions VALUES(?,?,?,?,NULL)',(ident,None,item['title'],stamp))
                else:raise ValueError('Unsupported action in plan')
                self.event(db,'plan.action',item)
            if dry_run:db.rollback()
            else:db.commit()
            return {'last_task':last_task,'last_reminder':last_reminder}
        except BaseException:
            db.rollback();raise
        finally:db.close()

    def set_fact(self,name,value):
        if not name.strip() or len(name)>80 or not value.strip() or len(value)>500:raise ValueError('Use a short fact name and a value under 500 characters')
        with self.connect() as db:
            if not db.execute('SELECT 1 FROM facts WHERE name=?',(name,)).fetchone() and db.execute('SELECT count(*) FROM facts').fetchone()[0]>=100:
                raise ValueError('Personal memory is full; remove a fact first')
            db.execute('INSERT INTO facts VALUES(?,?,?) ON CONFLICT(name) DO UPDATE SET value=excluded.value,updated=excluded.updated',(name,value,now()))
            db.execute('DELETE FROM fact_vectors WHERE name=?',(name,))

    def facts(self):
        with self.connect() as db:return [dict(r) for r in db.execute('SELECT * FROM facts ORDER BY updated DESC LIMIT 100')]

    def delete_fact(self,name):
        with self.connect() as db:return bool(db.execute('DELETE FROM facts WHERE name=?',(name,)).rowcount)

    def aliases(self):
        with self.connect() as db:return [dict(r) for r in db.execute('SELECT * FROM aliases ORDER BY phrase LIMIT 100')]

    def delete_alias(self,phrase):
        with self.connect() as db:return bool(db.execute('DELETE FROM aliases WHERE phrase=?',(phrase.casefold().strip().rstrip('.!?'),)).rowcount)

    def resolve_memory_query(self,query):
        from .memory_matching import resolve
        return resolve(query,self.facts())

    def relevant_facts(self,query,limit=8,include_core=True):
        import re
        stop={'the','and','for','that','this','with','about','what','your','you','my','me','how','can','is','are','do','does','should','have','remember','know','i','in','to','a','an','it','of','on','at','which','our','we','would','could','please'}
        resolved=self.resolve_memory_query(query)
        words=set(re.findall(r"[^\W_]+",resolved['query'].casefold()))-stop
        words-={item['input'] for item in resolved['ambiguous']}
        core={'work roles','primary language','assistant interaction','local processing preference'}
        facts=self.facts()
        semantic=dict((name,score) for score,name in self.semantic.search(resolved['query'],facts)) if self.semantic and not resolved['ambiguous'] else {}
        if self.semantic:facts=self.facts() # Embedding can overlap an explicit update/forget.
        ranked=[]
        for row in facts:
            terms=set(re.findall(r"[^\W_]+",(row['name']+' '+row['value']).casefold()))
            name_terms=set(re.findall(r"[^\W_]+",row['name'].casefold()))
            score=len(words & terms)+2*len(words & name_terms)+4*semantic.get(row['name'],0)
            if score or (include_core and row['name'] in core):ranked.append((score,row))
        ranked.sort(key=lambda item:(-item[0],item[1]['name']))
        result=[];budget=2400
        for _,row in ranked[:limit]:
            size=len(row['name'])+len(row['value'])
            if size>budget:continue
            result.append(row);budget-=size
        return result


    def recent_context(self,hours=24):
        from datetime import timedelta
        cutoff=(datetime.now(timezone.utc)-timedelta(hours=hours)).isoformat()
        with self.connect() as db:
            marker=db.execute("SELECT value FROM conversation_state WHERE name='cleared'").fetchone()
            if marker:cutoff=max(cutoff,marker['value'])
            rows=[dict(r) for r in db.execute('SELECT user_text,assistant_text FROM conversations WHERE created>? ORDER BY id DESC LIMIT 4',(cutoff,))]
        return [message for row in reversed(rows) for message in ({'role':'user','content':row['user_text'][:1000]},{'role':'assistant','content':row['assistant_text'][:1200]})]

    def clear_context(self):
        with self.connect() as db:db.execute("INSERT INTO conversation_state VALUES('cleared',?) ON CONFLICT(name) DO UPDATE SET value=excluded.value",(now(),))


    def begin_request(self,ident,text):
        import hashlib
        digest=hashlib.sha256(text.encode()).hexdigest()
        from datetime import timedelta
        with self.connect() as db:
            db.execute('DELETE FROM requests WHERE created<?',((datetime.now(timezone.utc)-timedelta(days=90)).isoformat(),))
            added=db.execute("INSERT OR IGNORE INTO requests VALUES(?,?,'processing',NULL,?)",(ident,digest,now())).rowcount
            row=dict(db.execute('SELECT * FROM requests WHERE id=?',(ident,)).fetchone())
        if row['input_hash']!=digest:raise ValueError('Request ID already belongs to another command.')
        return bool(added),row

    def finish_request(self,ident,result):
        with self.connect() as db:db.execute("UPDATE requests SET status='complete',result=? WHERE id=?",(json.dumps(result),ident))

    def request_result(self,ident):
        with self.connect() as db:
            row=db.execute('SELECT status,result FROM requests WHERE id=?',(ident,)).fetchone()
        if not row:return {'status':'unknown'}
        return {'status':row['status'],'result':json.loads(row['result']) if row['result'] else None}
