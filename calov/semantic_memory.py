"""Local saved-fact vectors. No document crawling, cloud endpoint or action execution."""
import hashlib,json,math,sqlite3,threading,time
from urllib.request import Request,build_opener,HTTPRedirectHandler

MODEL='all-minilm:22m'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def fingerprint(row):return hashlib.sha256((row['name']+'\n'+row['value']).encode()).hexdigest()

def normalize(vector):
    if not isinstance(vector,list) or not 1<=len(vector)<=4096:raise ValueError('Invalid vector')
    if any(type(x) not in (int,float) or not math.isfinite(x) for x in vector):raise ValueError('Invalid values')
    length=math.sqrt(sum(x*x for x in vector))
    if not length or not math.isfinite(length):raise ValueError('Invalid vector magnitude')
    return [x/length for x in vector]

class SemanticMemory:
    def __init__(self,store):
        self.store=store;self.lock=threading.Lock();self.retry_after=0;self.last_error=None
    def embed(self,texts,truncate=False):
        request=Request('http://127.0.0.1:11434/api/embed',data=json.dumps({'model':MODEL,'input':texts,'truncate':truncate,'keep_alive':0}).encode(),headers={'Content-Type':'application/json'})
        with build_opener(NoRedirect()).open(request,timeout=4) as response:
            raw=response.read(2000001)
        if len(raw)>2000000:raise ValueError('Oversized vector response')
        vectors=json.loads(raw)['embeddings']
        if len(vectors)!=len(texts):raise ValueError('Mismatched vector count')
        result=[normalize(v) for v in vectors]
        if len({len(v) for v in result})!=1:raise ValueError('Mismatched dimensions')
        return result
    def search(self,query,facts):
        if not facts or time.monotonic()<self.retry_after:return []
        with self.lock:
            try:
                with self.store.connect() as db:
                    cached={r['name']:dict(r) for r in db.execute('SELECT * FROM fact_vectors WHERE model=?',(MODEL,))}
                missing=[r for r in facts if r['name'] not in cached or cached[r['name']]['content_hash']!=fingerprint(r)]
                if missing:
                    vectors=self.embed([r['name']+': '+r['value'] for r in missing])
                    with self.store.connect() as db:
                        for row,vector in zip(missing,vectors):
                            current=db.execute('SELECT name,value FROM facts WHERE name=?',(row['name'],)).fetchone()
                            if current is None or fingerprint(current)!=fingerprint(row):continue
                            value={'name':row['name'],'content_hash':fingerprint(row),'vector':json.dumps(vector)}
                            db.execute('INSERT OR REPLACE INTO fact_vectors VALUES(?,?,?,?)',(row['name'],MODEL,value['content_hash'],value['vector']))
                            cached[row['name']]=value
                query_vector=self.embed([query[:2000]])[0]
                scores=[]
                # Re-read authoritative rows: deleted/updated facts must never surface from an old index.
                live={r['name']:r for r in self.store.facts()}
                for row in facts:
                    name=row['name'];record=cached.get(name)
                    if name not in live or fingerprint(live[name])!=fingerprint(row) or not record or record['content_hash']!=fingerprint(row):continue
                    vector=normalize(json.loads(record['vector']))
                    if len(vector)!=len(query_vector):continue
                    score=sum(a*b for a,b in zip(vector,query_vector))
                    if score>=.30:scores.append((score,name))
                scores.sort(reverse=True);self.last_error=None
                return [item for item in scores[:3] if scores[0][0]-item[0]<=.10]
            except (OSError,ValueError,KeyError,TypeError,sqlite3.Error):
                self.retry_after=time.monotonic()+30;self.last_error='Local semantic memory unavailable; keyword matching remains active.'
                return []
