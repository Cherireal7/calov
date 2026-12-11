const test=require('node:test');const assert=require('node:assert/strict');
const {request}=require('../calov/web/recovery.js');
test('timeout aborts a hung fetch and never retries the request',async()=>{
 const previous=global.fetch;let calls=0;
 global.fetch=(_url,options)=>{calls++;return new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new Error('aborted'))));};
 try{await assert.rejects(request('/test',{method:'POST'},10),/took too long/);assert.equal(calls,1);}finally{global.fetch=previous;}
});
test('explicit interruption is forwarded',async()=>{
 const previous=global.fetch;const abort=new AbortController();
 global.fetch=(_url,options)=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new Error('interrupted'))));
 try{const work=request('/test',{signal:abort.signal},1000);abort.abort();await assert.rejects(work,/interrupted/);}finally{global.fetch=previous;}
});
test('timeout also covers a stalled response body',async()=>{
 const previous=global.fetch;
 global.fetch=async(_url,options)=>({arrayBuffer:()=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new Error('body stalled'))))});
 try{await assert.rejects(request('/test',{},10),/took too long/);}finally{global.fetch=previous;}
});
