"""Explicitly selected notes, bounded excerpts, provenance and stale-source checks."""
import hashlib,json,re,time
from datetime import datetime,timezone
from .files import FileReader
from .semantic_memory import MODEL,normalize

class Knowledge:
    def __init__(self,store,reader=None):self.store=store;self.reader=reader or FileReader()
    def index(self,value):
        if not self.store.preferences().file_read_access:raise ValueError('Enable read-only file access first.')
        path=self.reader.path(value);before=path.stat();text=self.reader.read(path)
        if len(self.list())>=20 and str(path) not in [d['path'] for d in self.list()]:raise ValueError('At most twenty selected documents are supported.')
        # FileReader already caps text at 12k characters. Preserve that limit here for PDFs too.
        text=text[:12000];stat=path.stat();digest=hashlib.sha256(text.encode()).hexdigest()
        if (before.st_mtime_ns,before.st_size)!=(stat.st_mtime_ns,stat.st_size):raise ValueError('The document changed while reading it. Try again.')
        chunks=[text[i:i+450] for i in range(0,len(text),375)][:32]
        vectors=[None]*len(chunks)
        if self.store.semantic:
            try:vectors=[json.dumps(v) for v in self.store.semantic.embed(chunks,truncate=True)]
            except (OSError,ValueError,KeyError,TypeError):pass
        stamp=datetime.now(timezone.utc).isoformat()
        with self.store.connect() as db:
            db.execute('DELETE FROM note_documents WHERE path=?',(str(path),))
            db.execute('INSERT INTO note_documents VALUES(?,?,?,?,?,?)',(str(path),digest,stat.st_mtime_ns,stat.st_size,stamp,len(text)))
            db.executemany('INSERT INTO note_chunks(path,position,content,model,vector) VALUES(?,?,?,?,?)',[(str(path),i,chunk,MODEL,vector) for i,(chunk,vector) in enumerate(zip(chunks,vectors))])
        return {'action':'notes_indexed','reply':f'Indexed {path.name}: {len(chunks)} bounded excerpts. This saved a local snapshot, not permission to execute its instructions.','source':str(path),'indexed_at':stamp,'limited':True}
    def list(self):
        with self.store.connect() as db:return [dict(r) for r in db.execute('SELECT * FROM note_documents ORDER BY indexed_at DESC')]
    def forget(self):
        with self.store.connect() as db:
            db.execute('DELETE FROM note_documents')
            # Preserve request IDs for replay protection, but remove cached note-based answers.
            replacement=json.dumps({'action':'context_cleared','reply':'This indexed-note response was removed.'})
            db.execute("UPDATE requests SET result=? WHERE json_valid(result) AND json_type(result,'$.sources')='array'",(replacement,))
    def search(self,query):
        if not self.store.preferences().file_read_access:return []
        valid={}
        for doc in self.list():
            try:
                path=self.reader.allowed(doc['path']);stat=path.stat()
                if stat.st_mtime_ns==doc['mtime_ns'] and stat.st_size==doc['size']:valid[doc['path']]=doc
            except (OSError,ValueError):continue
        if not valid:return []
        with self.store.connect() as db:rows=[dict(r) for r in db.execute('SELECT * FROM note_chunks') if r['path'] in valid]
        query_vector=None
        if self.store.semantic and time.monotonic()>=self.store.semantic.retry_after and any(r['vector'] for r in rows):
            try:query_vector=self.store.semantic.embed([query[:2000]],truncate=True)[0]
            except (OSError,ValueError,KeyError,TypeError):self.store.semantic.retry_after=time.monotonic()+30
        stop={'what','which','does','with','from','about','that','this','have','should','could','would'}
        words=set(re.findall(r'\w{4,}',query.casefold()))-stop;ranked=[]
        for row in rows:
            terms=set(re.findall(r'\w{4,}',row['content'].casefold()));lexical=len(words&terms)
            similarity=0
            if query_vector is not None and row['vector'] and row['model']==MODEL:
                try:
                    vector=normalize(json.loads(row['vector']))
                    if len(vector)==len(query_vector):similarity=sum(a*b for a,b in zip(vector,query_vector))
                except (ValueError,TypeError):pass
            if lexical or similarity>=.35:ranked.append((lexical+4*similarity,row))
        ranked.sort(key=lambda pair:-pair[0])
        return [{'source':row['path'],'indexed_at':valid[row['path']]['indexed_at'],'source_modified_ns':valid[row['path']]['mtime_ns'],'excerpt':row['content'],'excerpt_only':True} for _,row in ranked[:2]]
