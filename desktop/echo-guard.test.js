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
const {PlaybackEchoGate}=require('../calov/web/echo-guard');
test('playback and acoustic tail stay blocked until elapsed; explicit interruption resets',()=>{
 const gate=new PlaybackEchoGate(650);gate.start();assert.equal(gate.blocks(1000),true);
 gate.finish(1000);assert.equal(gate.blocks(1649),true);assert.equal(gate.blocks(1650),false);
 gate.start();gate.reset();assert.equal(gate.blocks(1000),false);
});
test('separate playback gates do not leak state between sessions',()=>{
 const a=new PlaybackEchoGate(),b=new PlaybackEchoGate();a.start();assert.equal(a.blocks(0),true);assert.equal(b.blocks(0),false);
});
