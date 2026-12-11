// Only Calov's backend and model are stopped. An existing shared Ollama server stays available.
async function shutdownServices({request,stopBackend,stopOwnedOllama,model='qwen3:4b'}) {
 const failures=[];
 try {await stopBackend();}catch(error){failures.push('backend: '+error.message);}
 try {await request('http://127.0.0.1:11434/api/generate',{model,keep_alive:0});}catch(error){failures.push('model unload: '+error.message);}
 await stopOwnedOllama();
 return failures;
}
module.exports={shutdownServices};
