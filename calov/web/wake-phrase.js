/* A leading invocation only. Bare Calov needs a pause/punctuation or stands alone. */
(function(root){
 function matchWakePhrase(text){
  return text.match(/^\s*(?:hey[,\s]+(?:calov|kalov|kalev|caleb|calum|callov|cal off|call off|cal of)\b[,.!?\s]*|(?:calov|kalov|callov)(?:[,.!?:]+\s*|\s+(?!(?:is|was|means|said)\b)|\s*$))/i);
 }
 root.matchWakePhrase=matchWakePhrase;
 if(typeof module!=='undefined')module.exports={matchWakePhrase};
})(globalThis);
