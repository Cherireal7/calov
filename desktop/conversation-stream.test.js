const {test}=require('node:test');const assert=require('node:assert/strict');
const {readConversation}=require('../calov/web/conversation-stream.js');
test('sentences arrive before completion and preserve UTF-8 across chunks',async()=>{
 let controller,finished=false,events=[];
 global.fetch=async()=>new Response(new ReadableStream({start(c){controller=c;}}),{headers:{'content-type':'application/x-ndjson'}});
 const request=readConversation({body:{text:'help'},headers:{},onSentence:text=>events.push(text)}).then(r=>{finished=true;return r;});
 const bytes=new TextEncoder().encode(JSON.stringify({type:'sentence',text:'A clear label — then details.'})+'\n');
 for(const b of bytes)controller.enqueue(Uint8Array.of(b));
 await new Promise(r=>setImmediate(r));assert.equal(events.length,1);assert.equal(finished,false);
 controller.enqueue(new TextEncoder().encode(JSON.stringify({type:'done',result:{reply:'A clear label — then details. More.'}})+'\n'));controller.close();
 assert.equal((await request).reply,'A clear label — then details. More.');
});
test('a broken response fails without replaying the command',async()=>{
 let calls=0;global.fetch=async()=>{calls++;return new Response('{"type":"sentence","text":"One sentence."}\n',{headers:{'content-type':'application/x-ndjson'}});};
 await assert.rejects(readConversation({body:{},headers:{},onSentence:()=>{}}),/ended early/);assert.equal(calls,1);
});
