/* Read public sentence events; no command retries on a lost connection. */
(function(root){
 async function readConversation({body,headers,signal,onSentence}){
  const response=await fetch('/api/conversation/stream',{method:'POST',headers,body:JSON.stringify(body),signal});
  if(!response.ok){const error=await response.json();throw Error(error.detail||'Conversation unavailable.');}
  if(!response.headers.get('content-type')?.includes('application/x-ndjson'))return response.json();
  const reader=response.body.getReader(),decoder=new TextDecoder();let pending='',result=null;
  try{while(true){const chunk=await reader.read();pending+=decoder.decode(chunk.value||new Uint8Array(),{stream:!chunk.done});if(pending.length>100000)throw Error('Response exceeded the stream limit.');
   let boundary;while((boundary=pending.indexOf('\n'))>=0){const line=pending.slice(0,boundary);pending=pending.slice(boundary+1);if(!line.trim())continue;const event=JSON.parse(line);
    if(event.type==='sentence'&&!result)onSentence(event.text);
    else if(event.type==='done')result=event.result;
    else if(event.type==='error')throw Error(event.message);
   }
   if(chunk.done)break;
  }
  if(!result)throw Error('The response ended early. Check the last result before repeating an action.');return result;
  }finally{await reader.cancel().catch(()=>{});reader.releaseLock();}
 }
 root.readCalovConversation=readConversation;
 if(typeof module!=='undefined')module.exports={readConversation};
})(globalThis);
