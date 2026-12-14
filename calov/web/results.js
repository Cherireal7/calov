/* Untrusted file and provider text is never interpreted as HTML. */
window.calovResults={
 clear(){document.getElementById('results').hidden=true;document.getElementById('result-items').replaceChildren();document.getElementById('result-source').textContent='';},
 render(answer){
  this.clear();
  const rows=answer.entries||answer.files||answer.sources||answer.plan?.map(item=>[item.action,item.title,item.priority,item.due].filter(Boolean).join(' · '))||[];
  if(!answer.source&&!rows.length&&!answer.artifacts?.length)return;
  document.getElementById('results').hidden=false;
  document.getElementById('result-source').textContent=answer.source||'Results from '+String(answer.action||'Calov').replaceAll('_',' ');
  for(const row of rows.slice(0,30)){
   const item=document.createElement('li');
   item.textContent=typeof row==='object'?JSON.stringify(row):String(row);
   document.getElementById('result-items').append(item);
  }
  for(const file of (answer.artifacts||[])){
   if(!/^\/api\/audio\/jobs\/[a-f0-9]{12}\/files\/[a-z.-]+$/.test(file.url))continue;
   const item=document.createElement('li'),button=document.createElement('button');button.textContent='Download '+file.name;
   button.onclick=async()=>{try{const response=await calovRequest(file.url,{headers:{'x-calov-token':token}});if(!response.ok)throw Error('Download unavailable');const url=URL.createObjectURL(await response.blob());const a=document.createElement('a');a.href=url;a.download=file.name;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);}catch(e){button.textContent=e.message;}};
   item.append(button);document.getElementById('result-items').append(item);
  }
  document.getElementById('result-note').textContent=answer.excerpt_only?'Based on a limited document excerpt.':answer.limited?'Limited scan; more files may exist.':'Only the returned results are shown.';
 }
};
