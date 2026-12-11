/* Suppress speaker playback returning through the microphone, not deliberate retries. */
(function(root){
 function words(text){return text.toLocaleLowerCase().replace(/[^\p{L}\p{N}\s]/gu,' ').split(/\s+/).filter(Boolean);}
 function isPlaybackEcho(input,reply,elapsed,explicit){
  if(explicit||elapsed<0||elapsed>4500)return false;
  const a=words(input),b=words(reply);if(!a.length||!b.length)return false;
  if(a.join(' ')===b.join(' '))return true;
  if(a.length<4)return false;
  const set=new Set(b);return a.filter(w=>set.has(w)).length/a.length>=.85 && a.length<=b.length*1.25;
 }
 root.isPlaybackEcho=isPlaybackEcho;
 if(typeof module!=='undefined')module.exports={isPlaybackEcho};
})(globalThis);
