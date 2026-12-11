const test=require('node:test');
const assert=require('node:assert/strict');
const {matchWakePhrase}=require('../calov/web/wake-phrase.js');
test('observed Calum transcription wakes and preserves the command',()=>{
 for(const input of ['Hey Calov, show my tasks.','Hey Calum, show my tasks.','Hey, Calov! show my tasks.']){
  const match=matchWakePhrase(input);assert.ok(match);
  assert.equal(input.slice(match.index+match[0].length),'show my tasks.');
 }
});
test('ordinary name mentions and partial names do not wake',()=>{
 for(const input of ['Calum sent the draft.','Ask Calov about it.','Hey calendar, open.','Hey Calumny.','Hello Calum.'])assert.equal(matchWakePhrase(input),null);
});
