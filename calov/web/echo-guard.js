/* Suppress speaker playback returning through the microphone, not deliberate retries. */
(function(root){
 // Adapted from FRIDAY endpointing.py (Apache-2.0), a2cf79205430fcc3a823ad4ee6ae8e25064763bd.
 // Change: milliseconds and explicit user-interruption reset. See THIRD_PARTY.md.
 class PlaybackEchoGate {
  constructor(tailMs=650){if(tailMs<0)throw Error('Negative playback tail');this.tailMs=tailMs;this.reset();}
  start(){this.playing=true;}
  finish(now){this.playing=false;this.releaseAt=Math.max(this.releaseAt,now+this.tailMs);}
  blocks(now){return this.playing||now<this.releaseAt;}
  reset(){this.playing=false;this.releaseAt=0;}
 }
 root.PlaybackEchoGate=PlaybackEchoGate;
 function words(text){return text.toLocaleLowerCase().replace(/[^\p{L}\p{N}\s]/gu,' ').split(/\s+/).filter(Boolean);}
 function isPlaybackEcho(input,reply,elapsed,explicit){
  if(explicit||elapsed<0||elapsed>4500)return false;
  const a=words(input),b=words(reply);if(!a.length||!b.length)return false;
  if(a.join(' ')===b.join(' '))return true;
  if(a.length<4)return false;
  const set=new Set(b);return a.filter(w=>set.has(w)).length/a.length>=.85 && a.length<=b.length*1.25;
 }
 root.isPlaybackEcho=isPlaybackEcho;
 if(typeof module!=='undefined')module.exports={isPlaybackEcho,PlaybackEchoGate};
})(globalThis);
