/* Explicit greeting plus a bounded set of observed transcription variants. */
(function(root){
 function matchWakePhrase(text){
  return text.match(/\bhey[,\s]+(?:calov|kalov|kalev|caleb|calum|callov|cal off|call off|cal of)\b[,.!?\s]*/i);
 }
 root.matchWakePhrase=matchWakePhrase;
 if(typeof module!=='undefined')module.exports={matchWakePhrase};
})(globalThis);
