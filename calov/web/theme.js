(()=>{
 const system=matchMedia('(prefers-color-scheme: dark)');
 let choice=localStorage.getItem('calov-theme')||'light';
 function apply(){document.documentElement.dataset.theme=choice==='system'?(system.matches?'dark':'light'):choice;window.dispatchEvent(new Event('calov-theme'));}
 apply();system.addEventListener('change',apply);
 addEventListener('DOMContentLoaded',()=>{const select=document.getElementById('theme');select.value=choice;select.addEventListener('change',()=>{choice=select.value;localStorage.setItem('calov-theme',choice);apply();});});
})();
