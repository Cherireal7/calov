/* Bounded requests and explicit recovery. Never automatically replay an action. */
(function(root){
 async function request(url,options={},timeout=15000){
  const controller=new AbortController();let timedOut=false;
  const forward=()=>controller.abort();
  if(options.signal?.aborted)controller.abort();else options.signal?.addEventListener('abort',forward,{once:true});
  const timer=setTimeout(()=>{timedOut=true;controller.abort();},timeout);
  try{const response=await fetch(url,{...options,signal:controller.signal});const body=await response.arrayBuffer();return new Response([204,205,304].includes(response.status)?null:body,{status:response.status,statusText:response.statusText,headers:response.headers});}
  catch(error){if(timedOut)throw Error('The local service took too long. Check the last result before repeating an action.');throw error;}
  finally{clearTimeout(timer);options.signal?.removeEventListener('abort',forward);}
 }
 root.calovRequest=request;
 if(typeof module!=='undefined')module.exports={request};
})(globalThis);
