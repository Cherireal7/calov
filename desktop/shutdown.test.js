const {test}=require('node:test');
const assert=require('node:assert/strict');
const {shutdownServices}=require('./shutdown');
test('stops backend, unloads only Calov model, then stops owned Ollama',async()=>{
 const calls=[];const failures=await shutdownServices({stopBackend:async()=>calls.push('backend'),request:async(url,body)=>{assert.equal(body.model,'qwen3:4b');assert.equal(body.keep_alive,0);calls.push('unload');},stopOwnedOllama:async()=>calls.push('owned-ollama')});
 assert.deepEqual(calls,['backend','unload','owned-ollama']);assert.deepEqual(failures,[]);
});
test('attempts remaining cleanup and reports a backend failure',async()=>{
 let unloaded=false;const failures=await shutdownServices({stopBackend:async()=>{throw Error('denied');},request:async()=>{unloaded=true;},stopOwnedOllama:async()=>{}});assert.equal(unloaded,true);assert.match(failures[0],/backend/);
});
test('unloads the actual selected model rather than a hard-coded default',async()=>{
 let unloaded;
 await shutdownServices({model:'qwen3.5:4b-q4_K_M',stopBackend:async()=>{},request:async(_url,body)=>{unloaded=body.model;},stopOwnedOllama:async()=>{}});
 assert.equal(unloaded,'qwen3.5:4b-q4_K_M');
});
