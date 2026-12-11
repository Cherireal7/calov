const {execFile}=require('node:child_process');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
module.exports=class CalovProvider{
 id(){return 'calov-local-intents';}
 async callApi(prompt){return new Promise(resolve=>{
  execFile(path.join(root,'.venv/bin/python'),['-m','scripts.promptfoo_provider',prompt],{cwd:root,timeout:180000,maxBuffer:100000},(error,stdout)=>{
   if(error)return resolve({error:'Local intent evaluation failed: '+error.code});
   resolve({output:stdout.trim()});
  });
 });}
};
