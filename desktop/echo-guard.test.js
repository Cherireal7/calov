const test=require('node:test'),assert=require('node:assert/strict');
const {isPlaybackEcho}=require('../calov/web/echo-guard');
test('speaker replay is rejected only in the short echo window',()=>{
 assert.equal(isPlaybackEcho('Added review the website design.','Added review the website design.',200,false),true);
 assert.equal(isPlaybackEcho('review the website design','Added review the website design.',300,false),true);
 assert.equal(isPlaybackEcho('Added review the website design.','Added review the website design.',5000,false),false);
});
test('explicit repeats and different follow-up commands remain usable',()=>{
 assert.equal(isPlaybackEcho('Added review the website design.','Added review the website design.',200,true),false);
 assert.equal(isPlaybackEcho('Make that task high priority','Added review the website design.',200,false),false);
 assert.equal(isPlaybackEcho('yes','Yes I can help',200,false),false);
});
